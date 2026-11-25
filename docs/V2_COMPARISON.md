# Evidence v2 comparison

I kept the first run as it was, including the two failures, and made these changes in a separate folder. The model and month calculation are the same. This version changes the evidence checks and the format used for selecting quotes.

## The two requested fixes

| Role wording | Frozen v1 result | Final v2 result | Expected |
| --- | --- | --- | --- |
| Used SQL and Python, not R, for survey analysis. | unclear | supported | supported |
| Queried questionnaire responses with SQL and wrote Python scripts to summarize response distributions. | unclear | supported | supported |

The negative check now separates limited clauses and phrases instead of rejecting an entire sentence because it contains “not.” A statement about R doesn't erase SQL and Python. Actual negatives, including “not Python” and “SQL was not used,” still count as explicit negatives. This is a limited lexical check, not a general account of every possible negation.

The task check also recognizes analysis of questionnaire responses, data, results or records, including querying and summarizing. Questionnaire scheduling alone stays unclear. Coursework and future plans don't establish performed work. Evidence stays within each role; it isn't borrowed from another job, a global skills list or education.

The model selects exact eligible source sentences. The response schema now requires a quote when eligible evidence exists and permits an empty field only when it doesn't. This matches the validation rule rather than letting the model omit evidence and then failing verification. Code still validates source membership, builds labels and explanations, and blocks unresolved positive/negative conflicts. There is no reference-label fallback. No training or weight change was performed.

## Actual local runs

All inputs are fictional. The 12-case packet and its expectations are byte-identical to v1. I authored and froze 14 additional development neighbors before changing the v2 code or running inference. Expected labels and rationales are removed from model inputs. Both packets stay out of the ten-example browser selector.

| Group | Final expected label lists matched | Model calls | Errors |
| --- | ---: | ---: | ---: |
| Unchanged frozen packet | 12/12 | 14 | 0 |
| New development neighbors | 14/14 | 14 | 0 |
| Original browser examples | 10/10 | 15 | 0 |

The final run covered 36 cases and 43 roles, using 43 actual loopback model calls. All 12 frozen calculation references matched. The month totals and reviewer decisions were unchanged. This is a small development comparison of the hybrid pipeline, informed by known failures. It is not independent model accuracy, a general parser validation or evidence of hiring suitability.

### The intermediate run is retained too

The first v2 attempt fixed both requested examples, but quote omissions caused verification errors: 11/12 frozen cases, 12/14 neighbors and 9/10 original examples completed with the expected labels. Four cases failed visibly; no fabricated draft was supplied. A recorded diagnostic showed the model leaving SQL/Python fields blank despite an eligible source sentence. The stricter schema above addressed that omission. I kept the first attempt, its code hashes and the diagnostic, then ran all 36 cases again without changing the cases or expectations. The historical first-attempt summary marks failed drafts as incomplete; those flags don't establish that date totals changed.

### New neighboring cases

| Case | Expected | Final v2 |
| --- | --- | --- |
| `v2-neighbor-not-excel` | supported | supported |
| `v2-neighbor-rather-than-r` | supported | supported |
| `v2-neighbor-not-python` | no_match | no_match |
| `v2-neighbor-not-sql` | no_match | no_match |
| `v2-neighbor-not-questionnaire-analysis` | no_match | no_match |
| `v2-neighbor-not-r-separate` | supported | supported |
| `v2-neighbor-questionnaire-responses` | supported | supported |
| `v2-neighbor-responses-to-questionnaire` | supported | supported |
| `v2-neighbor-questionnaire-scheduling` | unclear | unclear |
| `v2-neighbor-questionnaire-course` | unclear | unclear |
| `v2-neighbor-questionnaire-plan` | unclear | unclear |
| `v2-neighbor-explicit-no-duties` | no_match | no_match |
| `v2-neighbor-passive-sql-negative` | no_match | no_match |
| `v2-neighbor-not-only` | supported | supported |

## Preservation and checks

- All 67 candidate-file hashes in the unchanged v1 folder match the pre-v2 inventory. Its frozen packet, reference manifest, four review modules and first-run receipt are unchanged. Copies of the six frozen inputs/modules are also under `baseline/fresh-test-v1/` here.
- All 15 true-original baseline file hashes match. The complete 22-file original tree, including seven pre-existing bytecode caches, is unchanged during this revision. No original code, credentials or PDFs were imported, run or copied.
- The original ten synthetic browser examples, eleven PDFs and eleven rendered page images are unchanged in this folder.
- All 64 automated unit/regression/integrity checks pass separately from actual inference. JavaScript syntax and the bounded candidate scan pass. The scan checks file types, registered asset hashes, imports and common credential patterns; it is not arbitrary-secret detection.
- The separate browser on port4195 shows the v2 marker and the synthetic two-page PDF beside the unchanged 89 total/70 supported-month calculation. This UI check used the calculation action; the model comparisons above were run through the same local review function separately.

The [original first-run report](FRESH_TEST_RESULTS.md) remains unchanged at 10/12. The [frozen packet](../data/fresh_synthetic_tests.json), [new cases](../data/v2_neighbor_tests.json), [new pre-run manifest](../data/v2_neighbor_tests.manifest.json) and [final run summary](../data/v2_run_summary.json) are inspectable. Raw requests/responses and preservation inventories stay in ignored `qa/`, not the candidate files.

## Reproduce locally

With the existing pinned Qwen2.5-1.5B-Instruct Q4_K_M model running offline at `127.0.0.1:4193`:

```sh
python -m unittest discover -s tests -v
python scripts/check_candidate.py
python scripts/run_v2_comparison.py
python server.py --port 4195
```

The existing model assets can be reused read-only from the sibling v1 folder. V2 logs stay here. No new model download, API key or cloud inference was used. App code is local and unpublished, with no Git repository/remote or software license assigned. Licensing remains unresolved before any release.

The first document rule still uses its earlier narrow keyword approach. Its course/plan relevance errors are outside these evidence-review fixes. Ambiguous language, longer negation scopes and other task paraphrases still need review; passing these cases doesn't settle those limits.

## Run provenance

Final run: `run-20261115T184011647392Z.json`. UTC completion: `2026-11-15T18:42:33.377461+00:00`. Receipt SHA-256: `2e12fcab13aee56a78148bfe094f520d54f7e2b7f88c6efd317bec718dca6540`.

| Review file | Final v2 SHA-256 |
| --- | --- |
| `analysis.py` | `98d4a3507f0dd8a90faf5c0b93f521c450ddfaf287a2e3aa3aaa17e5c26017fc` |
| `ai_evidence.py` | `8f75de71ecb4308fc1e0ec88e9ee0839ad3adca6a2b90ea882c48a8985c4bbd4` |
| `local_ai.py` | `0c68b325ad73e30e621248501436210d55781df0a7ce901b0e2105fcf74e76de` |
| `synthetic_only.py` | `6041aedeceef5ef6844a8375c98439dd932307d39d18fab83aa1bbc7ecb8ec85` |

Intermediate receipt: `run-20261115T183626809195Z.json` (SHA-256 `b59430a4a19fa47d30e87a87cfa0588797fc198b5e1586ee7a66e8f5f2671ee0`). Frozen v1 first-run receipt SHA-256: `a90475723c0199b2a45216cf7a385a7db102e364c9bf6e3c40c2a6a15c8ee224`.
