# Setup and build notes

These commands are for Windows PowerShell, from the project folder. The current local release check used Python 3.12.10; the earlier standalone check used 3.12.14. Other Python versions have not been verified.

## Basic setup

```powershell
$resumeRuntime = Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer'
python -m venv (Join-Path $resumeRuntime 'venv')
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') -m pip install -r requirements.txt
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') server.py --port 4195
```

Open http://127.0.0.1:4195. No model or PDF build tools are needed for the calculations, registered synthetic PDF uploads, shipped preview images or JSON exports. Close the server terminal with Ctrl+C when finished.

## Package download trouble

On the machine used for the local check, `files.pythonhosted.org` failed to establish a secure connection. The underlying network cause remains unresolved. A one-install HTTPS mirror workaround downloaded the same pinned pypdf 6.21.4 wheel, verified against the hash fetched from [official PyPI metadata](https://pypi.org/pypi/pypdf/6.21.4/json).

If the normal install fails with that connection error, the tested command is:

```powershell
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') -m pip --isolated install --disable-pip-version-check --no-cache-dir --index-url https://pypi.tuna.tsinghua.edu.cn/simple --only-binary=:all: --require-hashes -r requirements-verified.txt
```

The [Tsinghua mirror](https://mirrors.tuna.tsinghua.edu.cn/help/pypi/) is used for that command only. Certificate checks stay enabled, the version is unchanged, and no global pip configuration is written. `requirements-verified.txt` pins the runtime dependency and its official wheel hash. If the dependency changes later, check its official metadata and update both requirement files deliberately; don't reuse this hash for another version.

Package installation and model setup need internet access for public downloads. Resume analysis itself runs locally. These commands do not send resume files to a package host.

## Local model

```powershell
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') scripts/setup_local_model.py
.\scripts\start_local_model.ps1
```

Setup downloads and verifies:

| Asset | Official source | Pinned version |
| --- | --- | --- |
| Windows CPU runtime | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b12375) | b12375 |
| Qwen weights | [Qwen/Qwen2.5-1.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9) | Q4_K_M at revision 91cad51170dc346986eccefdc2dd33a9da36ead9 |

The runtime archive is about 25 MB and the model about 1.1 GB. Exact URLs and SHA-256 values are pinned in `scripts/setup_local_model.py`; verified files and a source receipt stay under `LOCALAPPDATA/ResumeExperienceAnalyzer/model`. A checksum mismatch stops setup instead of replacing an existing asset.

The start script uses the verified assets in the machine-local runtime directory. The Git working folder carries only the project files.

The model runs on `127.0.0.1:4193`, with the alias `resume-local`, offline mode, no web UI and prompt caching disabled. The app uses that fixed endpoint, bypasses proxies, refuses redirects and has no cloud fallback. A matching existing model is reused; another service is left alone. The app uses port4195 by default.

The start command prints the process ID and writes model logs under `LOCALAPPDATA/ResumeExperienceAnalyzer/model`. To stop the model, stop that specific process in Task Manager, after checking its path belongs to this project. Closing the app server does not stop the separate model process. The standalone check records its own cleanup separately.

## Run checks

```powershell
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') -m unittest discover -s tests -v
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') scripts/check_candidate.py
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') -m pip check
```

For actual local inference, start the model first, then run `scripts/run_v2_comparison.py`. This compares unchanged authored references and records fresh timestamped output in ignored `qa/v2-comparison/`. A historical first-run receipt may be present in a development checkout but is excluded from the source package; its absence does not prevent a new comparison. Frozen packets and baseline modules are still hash-checked before execution.

The earlier `scripts/check_ai_evidence.py` is also retained for its ten-example development check. Run the candidate check first so the ignored `qa/` parent exists. These scripts make real local model calls; their small authored comparisons are not independent accuracy benchmarks.

## Rebuild synthetic PDFs and previews

The package includes the authored PDFs and rendered page images. Rebuilding them is optional and requires the separate build dependencies:

```powershell
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') -m pip install -r requirements-dev.txt
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') scripts/build_full_examples.py
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') scripts/build_synthetic_pdfs.py
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') scripts/build_pdf_previews.py
```

Generators write PDFs and manifests. To preserve the reviewed files, use a separate working copy for a rebuild. Don't rebuild or replace frozen cases, baseline code or historical results to make a check pass. PDF previews are registered, hash-checked images rendered from the synthetic PDFs with [pypdfium2](https://pypdfium2.readthedocs.io/en/stable/python_api.html).

## Files and history

| Path | Purpose |
| --- | --- |
| `analysis.py` | Role/date parsing, calendar-month unions and local explanations |
| `pdf_io.py`, `preview_io.py`, `synthetic_only.py` | Registered synthetic inputs, PDF byte/text checks and preview binding |
| `local_ai.py`, `ai_evidence.py` | Local quote selection, evidence checks and label assembly |
| `server.py`, `web/` | Local routes and the review interface |
| `data/` | Invented browser examples, PDFs/images and separately frozen evaluation cases |
| `baseline/fresh-test-v1/` | Preserved first-run modules, cases and reference manifest |
| `docs/V2_COMPARISON.md`, `docs/FRESH_TEST_RESULTS.md` | Earlier outcomes, failures, revisions and limits |
| `docs/WORDING_DEMOS.md`, `docs/images/` | The two wording demonstrations and preserved walkthrough images |
| `.local/`, `qa/` | Ignored assets, model logs and local check receipts |

Historical reports describe the version and licensing status at the time they were written. The current source edition is an MIT-licensed public research demo; [LICENSE-STATUS.md](../LICENSE-STATUS.md) owns that current status. None of the setup/build commands publishes a repository or website.
