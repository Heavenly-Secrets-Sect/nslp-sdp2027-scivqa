# Cycles: nslp-sdp2027-scivqa
One card per cycle (one hypothesis, one release/round). Append only. The paper's ablation table is built from these.

```
## C<n> · <date> · release <tag>
H: <one sentence> | kill if: <criterion>
Run: <config diff vs C<n-1>>, seeds=<n>, GPU-h=<x> (ledger: <spent>/<envelope>)
Result: dev <metric> mean±CI vs baseline <b> and vs best-so-far <c>
Why: <1-2 lines: error slice or critic finding; write "unexplained" if so>
Decision: continue | pivot | park | promote   -> next H: <one line>
Needs user: none | <exact question>
```

## C0 · 2026-12-02 · no release (local, Mac M4 Pro)
H: lexical and dense retrieval over captions+paragraphs with a tuned abstain threshold beat the empty and random baselines; frozen CLIP image fusion adds at least 3 F1 points over BM25 | kill if: fusion gains under 3 macro-F1 points over BM25
Run: first cycle, 7 variants (empty, random, bm25, bge-small, e5-small, bge+clip, bm25+clip), seeds=3 (fold assignment only), GPU-h=0 (ledger: 0/envelope n/a); empty/empty = 1 (UNVERIFIED)
Result: grouped-CV macro-F1 all / answerable / unanswerable (mean of 3 seeds): empty .250/.000/1.000; random .015/.020/.000; BM25 .432/.371/.613; bge .304/.320/.256; e5 .287/.292/.271; bge+clip .384/.372/.422; bm25+clip .407/.415/.380. With empty/empty = 0: BM25 .279, bm25+clip .312, empty .000.
Why: BM25 wins overall through better abstention (raw top score is informative; the z-scored fused top score is not). CLIP fusion lifts answerable macro-F1 by 4.4 points (above the 3-point bar) and micro-F1 by 2.7 but loses overall. The ranking BM25 vs bm25+clip flips with the empty policy, so the unverified rule matters. Dense small models underperform BM25 (captions are number heavy). Not significance-tested (exploratory).
Decision: continue -> next H: separate the abstain gate (raw BM25 top score, or a classifier on score features) from the ranker (bm25+clip) and measure answerable and unanswerable independently.
Needs user: none (registration approval to read the submission format and the empty-gold rule)
