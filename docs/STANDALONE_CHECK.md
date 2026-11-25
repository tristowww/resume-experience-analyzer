# Standalone local check

November 16, 2026 (Eastern time; raw receipt timestamps use November 17 UTC).

I checked a separate source-package copy with no sibling development folder. It downloaded its own pinned runtime and model, verified their hashes, started local inference, and ran the existing synthetic comparison. No original application code, real resumes or credentials were needed.

## Setup

- Windows with Python 3.12.14; the PDF dependency is pypdf 6.21.4.
- Fresh official downloads: llama.cpp Windows CPU release b12375 and Qwen2.5-1.5B-Instruct Q4_K_M at revision 91cad51170dc346986eccefdc2dd33a9da36ead9. Both SHA-256 values matched the setup script's pins. All 52 extracted runtime files also matched the verified archive before launch.
- Runtime and weights were created under the package's own ignored `.local/`. The possible sibling fallback path did not exist. The running process path pointed to this package's runtime, with its own model path and loopback4193 arguments.
- A new `.venv/` was created inside the package to check the README's layout. Its hash-required dependency install used the documented HTTPS mirror workaround. System-site packages and user-site imports were disabled for the check. No global package, certificate or network settings changed.
- All 66 automated tests, the candidate check and pip check passed in that environment. The source candidate has 125 files. Only pip and pypdf were installed in the venv; model inference uses the separately downloaded runtime.

The direct PyPI package-host connection issue remains unresolved. The [setup notes](SETUP.md#package-download-trouble) keep the tested mirror command separate from the normal install. Official model/runtime downloads worked directly.

## Actual inference

| Existing authored group | Case label lists matched | Model calls | Errors |
| --- | ---: | ---: | ---: |
| Frozen first-run cases | 12/12 | 14 | 0 |
| Frozen v2 development neighbors | 14/14 | 14 | 0 |
| Original browser examples | 10/10 | 15 | 0 |

The comparison covered 36 cases, 43 roles and 43 real loopback model calls. All 12 frozen calculation references matched. Before/after calculation results were unchanged in every case. Expectations were not sent to the model.

I also checked both newer wording examples through the standalone app's actual `/api/ai-review` route. Riley and Casey returned supported, disagreed with the earlier unclear document rule, and retained their 58- and 45-month date totals. A further Riley inference from the new in-project venv checked that the documented environment can call the separately started local model.

These are repeated checks of small authored development cases, with code checking model-selected quotes and building the labels. They are not new independent evidence of accuracy or hiring suitability. The [earlier comparison](V2_COMPARISON.md) and [first-run failures](FRESH_TEST_RESULTS.md) remain unchanged.

## Two packaging assumptions fixed

The comparison script tried to hash a historical receipt in `qa/`, which is intentionally excluded from the source package. It now records that receipt's absence explicitly and still hash-checks the frozen packets and baseline modules before running. It creates its output folder when no `qa/` parent exists. No historical receipt was copied into the package or invented.

The candidate checker also treated an in-project virtual environment as source. It now excludes the already-ignored `.venv/` and `venv/` folders. The check passed with a real environment present, and a disposable unregistered PDF outside those folders was still rejected. Other file/type/hash/import/credential-pattern gates are unchanged.

## Record and preservation

The current README is shorter, with the purpose, one existing screenshot, quick start and optional AI setup first. Detailed setup, rebuild guidance and file descriptions are in [SETUP.md](SETUP.md). Earlier README/source files were archived locally before editing; existing history, walkthroughs and images remain available.

Among the 122 earlier candidate files, only README.md, scripts/run_v2_comparison.py and scripts/check_candidate.py changed. The other 119 remain byte-identical. This check adds SETUP.md, this report and requirements-verified.txt. Frozen inputs/expectations, every test file, baseline modules, runtime analysis/review code, PDFs/images and historical reports remain unchanged. All 67 recorded v1 files and the complete 22-file original tree retain their prior hashes.

The raw inference receipt is `run-20261117T005927751266Z.json`, SHA-256 `c2871c57409947fead22bd3da21e2f3659ab4bfd97fe9cd93943ab733d25fbaf`. Requests, responses, process/download receipts, preservation checks and the updated source ZIP stay in local review storage, outside the source candidate. The earlier 122-file ZIP is preserved. The temporary standalone app server and the model process started for this check were stopped afterward.

Everything remains local and unpublished. No app Git repository or remote was created, and no runtime binaries or model weights were added to the source package.
