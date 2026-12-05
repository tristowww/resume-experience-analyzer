# Local release check

November 25, 2026. The app runs locally. This report records the local check completed before private GitHub sync.

## Working home during the local check

The active code is now in a personal Git checkout outside OneDrive, on branch `codex/prepare-public-release`. The Project Hub uses this checkout as its Research and Projects route. The preceding working copy is retained as an archive, and its pre-edit source hashes/snapshot stay in ignored local QA. Protected originals were not moved or copied into the repository.

## Git and source checks

- The checker accepts both a `.git` directory and a `.git` metadata file. It reports configured-remote presence from local metadata, without printing URLs or contacting a remote. Publication remains unverified by that check.
- Indexed entries must belong to the checked regular source files. Force-tracked QA/model artifacts are rejected even when their folders are excluded from the source scan.
- Four new Git regression tests were added separately. All 66 preceding tests are unchanged; all **70 tests pass**.
- `.gitattributes` preserves file bytes, including frozen evidence, when cloning. The final local commit/index and a local clone were checked against the source hashes. At the time of the local check, there was no app remote and no push had been made.
- License, citation metadata, third-party notices, registered synthetic PDFs/page images and existing walkthrough images pass the source checks.

## Current-machine runtime check

The release check used Windows and Python 3.12.10. Dependencies, model files and runtime logs remain in `LOCALAPPDATA/ResumeExperienceAnalyzer`, outside the repository.

The direct official PyPI file host still failed its secure connection. The documented one-install HTTPS mirror workaround installed the same pinned pypdf 6.21.4 wheel with its exact official hash. No certificate check or global pip setting was changed. `pip check` passed.

The current setup script downloaded its pinned official llama.cpp runtime and Qwen weights into the machine-local directory, verified both hashes, and started the model offline on loopback4193. All 52 extracted runtime files matched the verified archive. No cloud model or API key was used.

The local app served all 12 synthetic examples, all 13 exact registered PDFs, and their preview images. Each PDF completed the allowlisted read route. Actual local AI checks for Riley and Casey returned supported, retained the original unclear rule label for comparison, and left their 58- and 45-month calculations unchanged.

The browser check uploaded Riley's bundled PDF, displayed the source next to the calculation, ran local AI, showed the disagreement and authored explanation, and downloaded the analysis. The saved JSON retained 58 months, the AI draft and the separately labeled authored explanation. Browser warnings/errors were absent. New browser evidence stays in ignored QA; prior walkthrough screenshots remain unchanged.

These are bounded synthetic development/release checks. They do not establish independent model accuracy, general resume parsing or hiring suitability. Earlier 36-case inference results remain historical; this release smoke check did not rewrite those references or reports.

## Preservation and release boundary

Existing frozen case packets, reference manifests, baseline modules, test files, analysis/review modules, PDFs/images and historical reports remain byte-identical to the preceding working copy. Only the checker and current navigation/setup notes were edited; the four new Git tests, byte-preserving Git attributes, this report and source map were added separately. Exact changed-file and archive inventories remain in owner-only QA.

The source-only Git commit excludes original documents, credentials, QA archives, environments, executables, runtime/model weights and logs. Temporary local check processes were stopped afterward. The README and citation still describe an unreleased version. After reviewing the local checks, Teresa authorized private sync of the reviewed source and synthetic example files through [Resume Experience Analyzer](https://github.com/tristowww/resume-experience-analyzer) on `main`. Public release, hosting and release metadata remain separate decisions.


## December 4, 2026: public repository authorization

Teresa approved making the reviewed source and synthetic examples public on GitHub after the readiness review. The current README, project guides, citation and status metadata now describe the public research demo. The citation includes the actual repository URL and keeps the evidence-v2 version; no DOI or tagged-release date was invented.

The local app, optional model and synthetic-only boundaries are unchanged. Original files, frozen packets/reference manifests, existing tests, baseline and analysis/review code, PDFs/images, historical reports and upstream license texts remain preserved. Only current presentation/status metadata and the corresponding registered metadata hashes changed. The earlier dated checks above retain their historical meaning.

Visibility is changed only after the final source checks and remote commit verification. GitHub metadata readback and anonymous access checks are recorded in owner-only local QA. This approval covers public source visibility, not website hosting or real applicant data.
