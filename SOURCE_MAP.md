# Source map

This is the synthetic-only, evidence-v2 Resume Experience Analyzer. The repository root owns the working code and shareable documentation. Its existing Research and Projects directory entry points to this working copy.

| Source | Role and boundary |
| --- | --- |
| [README](README.md), [revision metadata](revision.json) | Current purpose, setup and evidence-v2 version of the public research demo. |
| [Current release check](docs/RELEASE_CHECK.md) | Verified local Git, runtime and preservation checks, plus the dated public-visibility authorization. |
| [Synthetic browser inputs](data/synthetic_cases.json), [fuller examples](data/synthetic_portfolio_examples.json), [wording demos](data/wording_demo_examples.json) | Authored fictional documents. Only registered synthetic PDFs/text may enter PDF and AI routes. |
| [Frozen first-run packet](data/fresh_synthetic_tests.json), [its manifest](data/fresh_synthetic_tests.manifest.json) | Evaluation-only inputs and references; keep byte-unchanged. |
| [V2 neighboring cases](data/v2_neighbor_tests.json), [their manifest](data/v2_neighbor_tests.manifest.json) | Separately frozen authored development checks; expectations do not enter model requests. |
| [Historical first-run report](docs/FRESH_TEST_RESULTS.md), [v2 comparison](docs/V2_COMPARISON.md), [standalone check](docs/STANDALONE_CHECK.md) | Preserve their dates, observed failures, outcomes and limits. Historical storage/license wording describes its own run. |
| [License](LICENSE), [citation](CITATION.cff), [third-party notices](THIRD_PARTY_NOTICES.md) | Current MIT adoption, requested scholarly credit and retained upstream terms. |

The original Resume Rater App and any real documents remain outside this repository. They are not required for this demo. Their approved owner-only locators and access restrictions are recorded in `qa/source-locations.json` on the owner's verified computer. Do not import, execute, copy, upload or redistribute those original files, credentials or real PDFs. The Git repository excludes that locator record.

The existing detailed task history was carried into ignored `qa/TASK_STATE.md`. Local receipts, preservation inventories, the earlier source snapshot and browser captures remain under ignored `qa/`. They are not release files. Model files, installed packages and logs stay in the current computer's `LOCALAPPDATA/ResumeExperienceAnalyzer` folder.

The new Git compatibility tests are separate from the preserved tests and frozen case packets. `.gitattributes` disables text conversion so registered hashes survive checkout. The source checker reports local Git state; it does not infer publication or query remote visibility.
