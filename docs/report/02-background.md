# 2. Background and related work

> **Status:** final after reviewer sign-off (T-011). Owner: Hayredin. Reviewer: Yohannes. Every
> claim is mapped in [`../../sources/evidence-map.md`](../../sources/evidence-map.md); the numbers in
> this chapter are definitions, arithmetic from stated sizes, or quoted dataset facts — not
> measurements. Y re-reviewed on 2026-12-19 and applied three scope corrections for the excluded
> semantic workload (D-017).

## 2.1 Semantic search and vector embeddings

Semantic search retrieves items by meaning rather than by literal term overlap. A typical pipeline has
six stages: ingest and clean the source collection, segment it into units small enough to embed, encode
each unit into a vector with an embedding model, build an index over those vectors, encode the query
with the *same* model, and retrieve the nearest indexed vectors, optionally reranking a shortlist with
a slower model. The index is therefore one component of a chain. The embedding model, the segment
length and the similarity function decide what "nearest" means before any index is involved, and a
weakness at any of those stages cannot be repaired by a faster index. Fig. 1 summarises the chain
and shows the two paths that share the embedding model.

![Fig. 1](../../figures/fig-01-semantic-search-pipeline.pdf)

**Fig. 1.** The semantic-search pipeline: the offline index build (top) and the online query path
(bottom). The same embedding model encodes the source collection and the query, and the index feeds
the ANN search. Conceptual diagram, not a measured result.

An embedding is a fixed-length vector of real numbers produced by a model trained so that related
inputs receive nearby vectors. Sentence-BERT, for example, fine-tunes a transformer with a siamese
objective and produces sentence-level vectors that can be compared directly with cosine similarity,
avoiding a full cross-encoder pass for every candidate pair [11]. The dimension is a property of the
model: `all-MiniLM-L6-v2` outputs 384-dimensional vectors and truncates inputs longer than 256 word
pieces by default [31], whereas the SIFT descriptors used in this study are 128-dimensional and come
from a different, hand-engineered feature extractor [15]. Dimension is thus not a quality label;
128-d and 384-d vectors appear in the same retrieval problem with different provenance.

Three uses frame the rest of the report. Sentence-BERT-style models supply the text embeddings
discussed for the planned semantic workload, which was excluded at the Day-4 freeze (D-017; [11],
[31]). CLIP maps images and text into a shared space, which is why vector search
is not restricted to text [13]. Retrieval-augmented generation retrieves passages from an external
index and conditions a generator on them, so retrieval recall and latency become part of the
application's behaviour [12]. In each case the operation is the same: given a query vector, return the
stored vectors closest to it under a chosen metric.

For this report, **high-dimensional** is used precisely and narrowly: the one measured workload is
128-dimensional SIFT1M. The 384-d MiniLM embeddings of the excluded semantic workload and 960-d GIST
are outside the measured scope. These are moderate dimensions by the standards of the literature, and
the report does not describe 128-d data as
"very high" without qualification. The difficulty of nearest-neighbour search depends on the
distribution of the data and on the number of points as much as on the nominal dimension, as the next
section explains.

## 2.2 The curse of dimensionality

The phrase "curse of dimensionality" names a measurable effect, not a metaphor. Beyer *et al.* analyse
when nearest-neighbour search is meaningful and show that, for a broad class of data distributions, the
distance to the nearest point and the distance to the farthest point converge as dimensionality grows:
their ratio tends to one, so the contrast that a search structure relies on disappears [1]. A tree or
a space-partitioning index prunes by comparing distances; when nearly every point is almost equally
distant, there is little to prune.

The result is conditional, and the condition matters. Beyer *et al.* identify distributions in which
the effect does not hold, so some high-dimensional workloads retain enough contrast for indexing to
remain meaningful [1]. It is therefore incorrect to claim that "all indexes fail" in high dimension. The
defensible statement is narrower: for many distributions, increasing dimensionality weakens the
distance contrast that exact partitioning depends on, and the effect must be checked on the data at
hand rather than assumed from the dimension alone. This is one reason the present study measures
recall on real datasets instead of arguing from dimension.

Exact search makes the cost concrete. Comparing a query with all `N` base vectors requires `N`
distance computations over `d` components, so the cost is `Θ(N·d)` per query [3]. At `N = 10^6` and
`d = 128` that is 1.28 × 10^8 component operations per query before overhead; over 10,000 queries it
is 1.28 × 10^12. A linear scan is exact and simple, and remains the right choice for small collections
or strict correctness. That it cannot deliver interactive query rates at this scale on one node is an
expectation, not a result of this study; Chapter 6 measures what the systems actually deliver.

Approximate nearest-neighbour (ANN) search accepts a small probability of missing a true neighbour in
exchange for a large reduction in work. Its quality is measured by **recall@k**: the fraction of the
exact top-`k` that an approximate answer contains [10]. Recall is defined *against exact search*, which
is why exact search remains part of the system: it produces the ground truth without which "recall"
has no meaning. Recall is also not relevance. It measures fidelity to exact vector search, not whether
a retrieved passage answers a user's question; a system can have recall@10 of 1.0 and still return ten
semantically poor results if the embedding is poor. The distinction is maintained throughout this
report, and §2.3 fixes the metric conventions that the benchmark uses.

## 2.3 Similarity metrics

Three metrics cover the systems in scope. They are defined below and are not interchangeable in
general.

**Metrics used in this study.**

| Metric | Definition | Ranking direction | When the ranking matches cosine |
|---|---|---|---|
| Euclidean (L2) | `‖x − y‖₂` | lower is closer | both vectors unit norm |
| Inner product | `x · y` | higher is closer | both vectors unit norm |
| Cosine | `x · y / (‖x‖ ‖y‖)` | higher is closer | by definition |

For unit-norm vectors the three rankings coincide. Writing the squared Euclidean distance as
`‖x − y‖² = ‖x‖² + ‖y‖² − 2x·y` shows that, when `‖x‖ = ‖y‖ = 1`, it equals `2 − 2x·y`: minimizing
distance is the same as maximizing inner product, which is the same as maximizing cosine. When the
vectors are not normalized, the three diverge, and the choice becomes part of the experiment rather
than a convenience.

Two consequences follow for the implementation. First, a system that reports a *distance* (lower is
better) and one that reports a *similarity* (higher is better) can produce identical rankings while
their score columns look opposite; the adapter must record which convention it used and the analysis
must not mix them. Second, the metric must match the embedding model. `all-MiniLM-L6-v2` is fine-tuned
with a contrastive objective computed on cosine similarity [31]; the planned semantic workload would
therefore have used cosine on L2-normalized vectors, where cosine and inner product coincide and the
vector norm cannot distort the score, but it was excluded at the Day-4 freeze (D-017). SIFT1M, by
contrast, is distributed for Euclidean search and its official ground truth is computed with squared
Euclidean distance [16]; those vectors are used as provided, without normalization.

Finally, the word "recall" is used in two different senses in this literature. The TEXMEX dataset page
defines recall@R as the fraction of queries whose *single* nearest neighbour appears in the top `R`
positions [16], while this report uses recall@`k` as the overlap between the returned `k` neighbours
and the exact `k` neighbours. The two numbers are not comparable, and the report states which one it
reports wherever a figure or table could be misread.

## 2.4 Prior studies, benchmarks and research gap

The related work was located by searching IEEE Xplore, the ACM Digital Library, arXiv and the official
documentation of each candidate system for *vector database*, *approximate nearest neighbour*,
*semantic search* and *benchmark*, then following citations from the primary papers. Peer-reviewed
papers and versioned documentation were included; marketing pages were excluded as performance
evidence. The search covered 1998–2026, because the algorithmic foundations predate the products.

**ANN-Benchmarks** is the closest methodological precedent. It fixes a dataset and a ground truth,
sweeps each library's parameters, and reports recall as a function of query throughput rather than a
single latency number, because an operating point without its recall is not comparable [10]. Its scope
is index implementations: it does not model persistence, filtering semantics or transactions. Those
omissions are precisely where database products differ.

**VectorDBBench** extends benchmarking to vector database systems and is a useful design reference for
workload generation and metric collection [30]. Its published numbers are not reused here: they were
produced on different hardware, with different dataset versions and tuning budgets, and a comparison
across those conditions would not be a measurement. The same rule excludes vendor benchmarks and
release-note speed-ups, which are labelled E3 and are never aggregated into a ranking [19], [23], [25],
[27].

**Surveys** of vector database management systems map the design space — storage layout, index
families, query processing — and name filtering, updates and cost as open problems rather than solved
features [9]. That framing is adopted here: the comparison in Chapter 6 is not only "which system is
fastest" but "which system supports the operation the application needs, at what resource cost".
**SIFT1M** is a standard evaluation set in this literature [10], [16], which is why it was chosen for
the primary workload; it provides comparability with prior results at the price of being a
non-semantic, hand-engineered feature set.

**Gap.** The literature offers strong evidence on index algorithms and growing evidence on individual
products, but independent comparisons *across categories* — a relational extension, a NoSQL document
store, a native vector database and an in-process library — on the same hardware, data, recall target
and harness are scarce, and vendor-published comparisons are not independent. This study addresses
that gap narrowly: one host, CPU only, one primary dataset (SIFT1M; the semantic series was not
executed), four measured systems and a reproducible harness with raw logs. It does not claim universal
rankings. What it contributes is a transparent method, a fixed-parameter comparison that states the
recall each system reached, resource accounting and a functional assessment that a reader can
reproduce or dispute.
