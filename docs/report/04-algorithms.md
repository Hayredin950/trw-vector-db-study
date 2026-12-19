# 4. Indexing and search algorithms

> **Status:** draft for review (T-018). Owner: Bemnet. Worker: Hayredin. Reviewer: Bemnet. Every
> statement here is a property of a published algorithm or of version-specific documentation; no
> number in this chapter is a measurement of ours. Measured trade-offs begin in Chapter 6.

Chapter 3 established which systems exist and what each documents. This chapter establishes what the
index structures inside them actually do, because a latency comparison that does not say which
algorithm produced it is not interpretable. It moves from the exact scan that defines correctness
(§4.1), through the two families measured here — graph indexes (§4.2) and inverted-file indexes with
compression (§4.3) — to the families documented but not measured (§4.4); §4.5 connects algorithms to
systems, §4.6 defines the trade-off space the results are plotted in, and §4.7 covers the filtered and
hybrid queries that production workloads actually issue.

## 4.1 Exact search and the definition of recall

Given a query vector `q`, a set of `N` base vectors `x_i ∈ R^d` and a metric, exact k-nearest
neighbour search returns the `k` vectors with the smallest distance to `q`. The only correct
algorithm is to compare the query with every base vector: `Θ(N·d)` distance components per query [3].
A heap or a partial sort keeps the `k` smallest distances in `O(N log k)` additional time and `O(N)`
auxiliary space, but the distance computation dominates. At `N = 10^6` and `d = 128` that is 128
million component differences per query before any overhead, which is why a linear scan is not an
interactive strategy at million scale.

Exact search is nevertheless part of every approximate system's definition, because **recall@k** —
the fraction of the exact top-`k` that an approximate answer contains — is defined against it [10].
Without exact ground truth the word "recall" has no referent, and an approximate configuration cannot
be ranked against another. In this study the official SIFT1M ground truth is checked against an independent NumPy exact scan on
a 200-query sample (§5.3).

Exact search is also a defensible production choice, not merely a pedagogical baseline: for small
collections, strict correctness, low query volume, or a filter selective enough that a few hundred
candidates survive, the scan is simpler and fast enough, and it removes a class of approximation
error. It is the fallback when no ANN index meets the recall target.

## 4.2 Hierarchical Navigable Small World (HNSW)

HNSW builds a hierarchy of proximity graphs. The top layers are sparse and contain long links that
allow the search to move far across the space in a few hops; the bottom layer contains every point
and its links are short. A query enters at the top layer, greedily moves to the closest neighbour it
can reach, uses that point as the entry for the next layer down, and repeats until it reaches the
bottom layer, where a bounded best-first search refines the candidate set [3]. The authors report
logarithmic search behaviour in the number of points, which is the property that makes the structure
attractive at million scale [3]. Fig. 3(a) shows the layered graph and the descent from the entry
point.

Three parameters control the structure and the search, and they trade three different resources:

| Parameter | Controls | Raising it |
|---|---|---|
| `M` | links kept per node | more memory (`M·N` links), better recall, slower build |
| `efConstruction` | candidate list while inserting | better graph quality, slower build |
| `efSearch` | candidate list while querying | higher recall, higher latency |

The distance metric is a fourth, non-tunable choice: it must be the metric the embedding model was
trained for, and a mismatch (L2 against a cosine-trained model, for example) degrades results
regardless of `efSearch`.

HNSW inserts incrementally, which is why it is the default index in most vector stores: a new point
is linked into each layer it reaches without rebuilding the graph. Deletion is the weak point.
Removing a node from the graph would require repairing the links of its neighbours, so systems
commonly mark the point deleted (a tombstone) and filter it at query time, with a periodic rebuild to
reclaim space. A workload with heavy churn therefore degrades in both recall and memory unless the
deployment rebuilds.

The second weak point is filtered search. A strict metadata filter can disconnect the graph: if the
neighbours of a matching point do not match the filter, the traversal cannot pass through them, and
the search terminates on a tiny connected component. Systems answer this either by traversing the
graph and accepting only matching points (filter-aware search), or by falling back to iterative
scans that keep pulling candidates until enough matches are found [18], [20]. §4.7 returns to this.

## 4.3 Inverted File (IVF) and product quantization (PQ)

**IVF** partitions the space instead of linking it. k-means is run on the base vectors to produce
`nlist` coarse centroids; each vector is assigned to its nearest centroid, forming a list. At query
time the query is compared with the centroids, the `nprobe` closest lists are selected, and only the
vectors in those lists are scanned [4] (Fig. 3(b)). Recall rises with `nprobe` and so does latency, which makes `nprobe` the accuracy dial, exactly as
`efSearch` is for HNSW. The index is compact
compared with a graph, but it requires a training pass over representative data before any vector can
be indexed, and an update that moves a vector between coarse regions must maintain both the
assignment and the list.

**Product quantization** compresses the vectors themselves. A `d`-dimensional vector is split into
`m` sub-vectors of dimension `d/m`; a codebook of `2^nbits` centroids is learned for each sub-vector;
each sub-vector is then replaced by the identifier of its nearest centroid [4]. A 128-dimensional
float32 vector of 512 bytes becomes 16 bytes at `m = 16, nbits = 8`, a 32-fold reduction, at the cost
of reconstructing distances from quantized codes rather than computing them (Fig. 3(c)).

**IVF-PQ** combines the two: coarse lists bound the search, quantized codes bound the memory. This is
the classic billion-scale configuration for a single machine [4], [5]. Approximation enters twice —
the right list may not be probed, and the distance inside a list is quantized — and both effects are
controlled by `nprobe`, `m` and `nbits`. Training data quality matters: codebooks learned on a
distribution that does not resemble the base vectors produce codes that do not preserve neighbourhoods.
SIFT1M ships 100,000 learning vectors for precisely this purpose, which is enough to train a small
IVF index and is the reason the dataset remains usable as a training set as well as a test set [16].

![Fig. 3](../../figures/fig-03-index-concepts.pdf)

**Fig. 3.** Index concepts: (a) the layered graph of HNSW, with an entry point at the top and search
descending layer by layer; (b) IVF, where a query probes the `nprobe` nearest coarse lists;
(c) PQ, where each sub-vector of `x` is replaced by the identifier of its nearest codebook centroid.
Conceptual diagram, not a measured result.

## 4.4 LSH, ScaNN and DiskANN

**Locality-sensitive hashing** chooses a hash family in which nearby points collide with higher
probability than distant ones, concatenates several hash functions into one key, and searches only the
bucket the query hashes to, with multiple tables raising recall at the cost of memory [2]. It is
simple, parallel and training-free, and it made approximate search practical before graph indexes. Its
weakness is the phenomenon that motivates this study: as dimensionality grows, the ratio between the
nearest and the farthest distance approaches one, so discrimination weakens and the hash family must
be tuned to the data distribution [1], [2]. LSH is background here; no system in the comparison
exposes it as its primary index.

**ScaNN** targets maximum inner-product search. It partitions the space and quantizes
anisotropically: the quantizer is trained to preserve the *ranking* of inner products rather than to
minimize reconstruction error uniformly, because the ranking is what the query needs [7]. The result
is strong inner-product recall at high compression, with the same training requirement as PQ. It is
one of the index types Milvus documents [24]; it is not measured in this study because Milvus is
documented rather than deployed (§3.3, D-016).

**DiskANN** attacks the memory problem from the storage side. The graph is laid out so that a
compact in-memory structure guides traversal while the full vectors, and much of the graph, reside on
SSD; the design targets billion-point indexes on a single node with far less RAM than an all-in-memory
graph [29]. Its latency depends on SSD throughput and random-read behaviour, which is exactly what a
cloud block device does not guarantee. It is documented as a Milvus index type [24] and is out of
scope for SIFT1M, which fits comfortably in memory on the benchmark host; measuring a disk-resident
index on a dataset that never needs the disk would report the wrong thing.

## 4.5 Which families the compared systems offer

Table 1 in §3.5 lists, per system, the index families that the pinned version documents. Read
algorithmically, that matrix says something simple: a graph index (HNSW) is documented by five of the
six systems — pgvector, Redis, Qdrant, Milvus and FAISS — while MongoDB documents its vector index as
an ANN index without naming the family in that table; an exact or flat scan is a documented index
type in Redis, Milvus and FAISS; IVF appears in the systems that inherited a classical
information-retrieval design (pgvector, Milvus and FAISS); and the remaining families (ScaNN,
DiskANN, and Redis's SVS-VAMANA) are differentiators of individual products rather than of the
category.

**Table 2.** Index families, their parameters and their role in this study.

| Family | What it optimises | Build parameters | Query parameters | Where it appears here |
|---|---|---|---|---|
| Exact / flat | correctness; no build | none | `k` | ground truth; FAISS `IndexFlatL2` [22] |
| HNSW | latency at high recall | `M`, `efConstruction` | `efSearch` | pgvector [18], Qdrant [20], FAISS [22]; Milvus [24]; Redis vector sets [26] |
| IVF | build cost and memory | `nlist`, training set | `nprobe` | pgvector `IVFFlat` [18]; FAISS [22]; Milvus [24] |
| IVF-PQ | memory at billion scale | `nlist`, `m`, `nbits` | `nprobe` | FAISS [22]; Milvus [24] |
| ScaNN | inner-product recall at high compression | partition and quantizer training | candidate budget | Milvus only, documented [24] |
| DiskANN | RAM at billion scale | graph layout, SSD residency | search list size | Milvus only, documented [24] |

The parameter names in Table 2 are the algorithmic ones. Products rename them: pgvector exposes
`m`, `ef_construction` and `ef_search` [18], Qdrant exposes `m`, `ef_construct` and `hnsw_ef` [20],
Milvus documents `M`, `efConstruction` and `ef` [24], and FAISS constructs the same structure through
`IndexHNSWFlat` [22]. Chapter 6 reports the product-specific name for every parameter it sets, because
"we tuned `efSearch`" is not reproducible if the system calls the knob something else.

Two consequences follow for the design. A fair comparison holds the *design choice* constant rather
than the knob name: every HNSW run fixes `efConstruction` and treats the query-time parameter as the
accuracy dial, whatever the product calls it. And a system that does not expose a parameter cannot be tuned as
finely, which is a functional difference reported in Chapter 6, not a defect to be worked around.

## 4.6 Accuracy, speed and memory

The three axes of comparison are recall@k, latency (or its reciprocal, throughput) and the resources
required: index size on disk, resident memory, and build time. They are not independent. Raising
`efSearch` buys recall with latency; raising `M` buys recall with memory and build time; adding
quantization buys memory at the cost of recall. A configuration is **dominated** if another
configuration has at least as much recall with no more latency and no more memory. The useful object
is therefore the Pareto frontier of non-dominated configurations, not a single row of a table.

Two reporting rules follow. Latency should be compared at fixed recall (iso-recall), by interpolating
between the swept configurations that bracket the target, because comparing one system at recall 0.99
with another at 0.90 compares two different tasks [10]. That interpolation needs a sweep; where the
core series measures a single pre-registered point per system, Chapter 6 reports the recall each
system actually achieved at that point and says whether the point happened to be iso-recall within a
stated tolerance, rather than presenting an interpolated number that was never measured. The second
rule always applies: a recall figure is reported with the parameter that produced it, so a reader can
see whether a fast result is fast because the index is good or because it was told to approximate
aggressively.

Memory deserves the same care, because the fastest index may not fit. An HNSW graph keeps on the
order of `2M` links per point on the bottom layer, so at a million points and 128 dimensions the raw
vectors are 512 MB and the graph is of the same order; a 16-byte PQ code per vector is 16 MB. The
difference between fitting the host and not is one parameter, which is why §5.4 fixes the grid before
any measurement (RQ2).

## 4.7 Filtered and hybrid vector search

A metadata filter changes the problem statement: the correct answer is the top-`k` **among the
vectors that pass the filter**, so the ground truth must be recomputed after applying the same filter.
Evaluating recall against unfiltered ground truth overstates a filter-aware system, so a filtered
evaluation must recompute ground truth for the same predicate; the adapters here implement no
filter, so that comparison remains documented rather than measured (§6.2, §7.4).

Three strategies exist [18], [20], [27]:

| Strategy | Mechanism | Failure mode |
|---|---|---|
| post-filter | ANN search, then discard non-matching results | recall collapses at low selectivity: too few of the `k·c` candidates match |
| pre-filter | restrict the candidate set, then search within it | expensive for broad filters; may bypass the ANN index entirely |
| filter-aware / inline | traverse the index, accepting only matching points, or iterate until enough matches appear | needs index support; a strict filter can disconnect a graph |

The strategies differ in where the cost lands rather than in whether there is a cost. Post-filtering
is cheap to implement and degrades predictably; pre-filtering preserves exactness over the filtered
set and degrades in latency; filter-aware traversal preserves both and requires the index to
cooperate. pgvector 1.0's iterative index scans are an example of the third strategy becoming the
default behaviour [18], Qdrant exposes payload filtering as a first-class part of the query [20], and
MongoDB documents pre-filtering inside its `$vectorSearch` stage [27]. The protocol fixes three
selectivities — 1 %, 10 % and 50 % — so that the three strategies would be compared on the same
queries; the filter axis was not executed in this study, so §6.2 and §7.4 report it as a gap.

Hybrid **retrieval** is a different axis from hybrid **storage** (§3.4). Dense vectors capture
semantic similarity but lose exact terms, names and numbers; lexical retrieval such as BM25 captures
those and loses paraphrase. A hybrid system runs both and fuses the ranked lists. Reciprocal rank
fusion sums `1/(c + rank)` across lists; distribution-based score fusion normalizes the score
distributions before combining them [20]. Both are functional capabilities evaluated in Chapter 6 as
documented features, not as measured latency, because a measured fusion comparison would need a
relevance-judged corpus rather than SIFT1M's synthetic descriptors.

Real semantic search is rarely unfiltered and rarely single-mode, so a benchmark of unfiltered
vector-only queries reports the best case for every system and the wrong number for most deployments.
