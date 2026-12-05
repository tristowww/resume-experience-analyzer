# Resume Experience Analyzer

I wanted to make it easier to see which parts of a resume support a job requirement. This demo pulls out the listed roles and dates, shows how the experience estimate was calculated, and leaves unclear details open for review. An optional local model takes a second look at the task evidence, with the source wording beside its suggestions.

All resumes, employers, schools and accomplishment figures are made up. The app runs locally without API keys or cloud inference. I’m sharing the code and invented examples so you can inspect the method, try it locally and see where the rule and AI review disagree.

![An invented resume beside its source evidence and explanation](docs/images/wording-not-r-authored-notes.jpg)

## Start the demo

Release-checked on **Windows with Python 3.12.10**. The earlier standalone check used Python 3.12.14. From the project folder, run these commands in PowerShell:

```powershell
$resumeRuntime = Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer'
python -m venv (Join-Path $resumeRuntime 'venv')
$resumePython = Join-Path $resumeRuntime 'venv/Scripts/python.exe'
& $resumePython -m pip install -r requirements.txt
& $resumePython server.py --port 4195
```

Open http://127.0.0.1:4195. Choose an invented resume and select **Analyze this example**. The calculation, PDF upload, preview and analysis download work without a model. Only the bundled synthetic PDFs are accepted.

For a fuller walkthrough, choose **Two-page resume: Morgan Reed** and count through **November 2026**. The dates support **89 calendar months**. Roles covering **70 months** document the analysis requirement; the coordinator role still needs a closer look. Open **Try a synthetic PDF** to download and upload the matching sample. Check the source beside the results, then use **Download this analysis** to keep the current inputs, calculations and review notes.

If the package download fails, see the [setup notes](docs/SETUP.md#package-download-trouble) for the tested HTTPS mirror command with the exact official package hash. No global pip setting is needed.

## Add local AI review

In another PowerShell terminal, from this same project folder:

```powershell
$resumePython = Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe'
& $resumePython scripts/setup_local_model.py
.\scripts\start_local_model.ps1
```

Setup downloads a pinned Windows CPU runtime and Qwen2.5-1.5B-Instruct Q4_K_M weights, about 1.1 GB in total. Both files are hash-verified and kept on the current computer under `LOCALAPPDATA/ResumeExperienceAnalyzer/model`. The [setup notes](docs/SETUP.md#local-model) list their official sources and explain how to stop the model. A separate copy can set itself up without the earlier development folder.

Back in the demo, select **Refresh model status**, then **Run local AI review**. The model selects source sentences for SQL, Python and survey-analysis tasks, one role at a time. Code checks those quotes and builds the displayed labels and explanations. The review stays separate from the first document rule, the month calculation and any decision you make yourself.

The first two menu choices show the wording changes:

| Example | What to inspect |
| --- | --- |
| **Riley Quinn: not R** | SQL and Python are listed; the negative phrase refers to R. |
| **Casey Park: questionnaire analysis** | Querying and summarizing questionnaire responses documents the analysis task. |

The earlier document rule leaves both roles unclear. The checked AI-assisted draft marks them supported and flags the disagreement in amber. Each example has a short **Why they differ** note, labeled as an authored explanation and kept separate from model output. See the [wording walkthrough](docs/WORDING_DEMOS.md) for both examples and screenshots.

To change a relevance decision yourself, add an evidence note and select **Apply my review**. AI never applies its label automatically. Changing inputs clears earlier results; editing the resume text also hides its nonmatching PDF. The export keeps the current AI draft and authored notes separately when they apply.

## How I’m counting

I combine overlapping job dates before adding up the months and leave gaps out. Starts count; end boundaries don't. “Present” uses the reference month you choose. Missing dates stay unknown, with a supported subtotal shown. These are calendar months in the listed roles, not hours spent on each task or a full-time-equivalent estimate.

The parser expects a structured work-history section with a role, month/year date range and duties. Evidence is checked within each role. A global skills list, coursework or a future plan doesn't establish that the work was performed. The earlier document rule can still overcount relevance for a course or plan, so its totals need a separate evidence review.

The model's quotes must match eligible source wording. An unverified draft gets one focused retry, then a visible failure. These are narrow evidence checks: the project doesn't establish candidate quality, hiring suitability or general parsing accuracy. Arbitrary PDFs, real applicant data and other job requirements are outside this edition's allowlist.

Uploads, edits and prompts stay in memory. Refreshing clears browser changes; downloading explicitly saves a result. The app and optional model use loopback addresses. This server is for local review.

The [source map](SOURCE_MAP.md) explains which files are synthetic inputs, frozen references and local-only provenance.

## Checks and development record

```powershell
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') -m unittest discover -s tests -v
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') scripts/check_candidate.py
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') -m pip check
```

With the local model running, the existing development comparison can be rerun:

```powershell
& (Join-Path $env:LOCALAPPDATA 'ResumeExperienceAnalyzer/venv/Scripts/python.exe') scripts/run_v2_comparison.py
```

The [standalone check](docs/STANDALONE_CHECK.md) records the current setup and inference results, including their limits. The [v2 comparison](docs/V2_COMPARISON.md) explains the evidence changes. The preserved [first-run report](docs/FRESH_TEST_RESULTS.md) still records its two failures. The 12 frozen cases and 14 neighboring development cases stay out of the browser menu; their small authored references are not an independent benchmark.

The [method](docs/METHOD.md), [earlier validation notes](docs/VALIDATION.md) and [setup/build notes](docs/SETUP.md) keep the implementation and development history available. The original application, frozen files and earlier screenshots remain unchanged. Weights, executables, environments, credentials and local receipts are excluded from the source package.

## License and citation

This cleaned project's own contributions are available under [MIT](LICENSE), copyright 2026 Teresa Ristow. Third-party components retain their own terms; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Runtime binaries, weights, installed packages and font files are not bundled.

If you use or build on this project, please cite Teresa Ristow's *Resume Experience Analyzer*, version `evidence-v2`, using [CITATION.cff](CITATION.cff). The formal citation is requested separately from MIT's required copyright/license notice. The citation includes the repository URL. Please cite the version you use.
