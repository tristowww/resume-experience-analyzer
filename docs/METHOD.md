# How the estimate is calculated

The sections below retain the v1 method/history. This folder is the separate evidence-v2 revision; see [the v2 comparison](V2_COMPARISON.md) for its changes and current checks. The frozen v1 modules live under `baseline/fresh-test-v1/`.

The question is which employment dates and tasks are actually supported by the supplied invented resume. Keep two questions separate: how much calendar time is documented, and which documented work supports the specific task requirement?

## Dates

The parser reads entries from WORK EXPERIENCE, WORK or EXPERIENCE and stops at education, projects, document notes, skills or references. Each entry uses a title line, then an explicit date range, then task text. Unsupported layouts return an input error rather than a guessed total.

Dates must be whole-month boundaries. `2022-01-01 to 2024-01-01` contributes 24 months. The start is inclusive and the end is exclusive. Month-only dates have the same month-boundary interpretation. Role dates also accept English abbreviated or full month names, such as Jun 2023 - Present or January 2022 to June 2023; these normalize to the same month boundaries. Year-only dates and unknown month words are not guessed. Present uses the selected reference month, so the result does not drift with the wall clock. Invalid dates, reversed intervals, partial-month dates and dates after the reference month need review.

The app sorts the known intervals and merges any that overlap or touch. It adds their lengths after merging, so concurrent jobs contribute one instance of each calendar month. Gaps contribute no months. These are calendar-time estimates, not full-time-equivalent estimates. No rounding or assumption about hours is applied.

If a listed role has missing or invalid dates, the overall total is unknown. The known subtotal remains visible. An unknown subtotal is not imputed as zero. When no dated roles are available, the known subtotal is zero while the complete total remains unknown.

## Task evidence

The invented job requires SQL, Python and survey-analysis/reporting tasks. The rule looks for all of those in listed duties, excluding sentences with simple negation/instruction terms. It labels explicit support, explicit absence, or unclear evidence. This is a transparent example rule, not a general natural-language inference system. It is not validated for real applicant decisions. Complex negation or paraphrases can require manual review.

Relevant time is the union of supported role intervals. If another role’s relevance is unclear, or supported work lacks dates, the full relevant total stays unknown and the supported subtotal remains visible. A role explicitly outside this requirement does not make its missing duration relevant. The full employment total can still be unknown in that situation.

For this scoped interpretation, each supported role’s full listed tenure counts toward the demonstrated task exposure. The resume does not establish hours spent on the task. The estimate must not be described as years spent exclusively doing that task.

## Review and state

Changing a relevance decision requires an evidence note. The result marks that label as your review, while preserving the original document evidence. A reviewer clarification is not silently inserted as resume evidence. Dates themselves are changed only in the displayed invented input text.

Changing the example, resume text or reference month clears results and explanations immediately. Only Analyze calculates a new result. In-flight responses are ignored if their inputs have changed. Each endpoint is stateless: it recomputes from the supplied current text and does not retain chat or documents between requests.

The question helper supports explanations of totals, overlaps, relevance and missing dates. It recomputes the current result before answering and does not use a model or stale chat history. Downloaded results include the input, calculation, evidence and any actual reviewer notes.

## Data boundary

All bundled documents, organizations and people are invented. The original project, its existing PDFs and environment file were not copied. The app does not save text, uploads, questions or review entries. All expected fixture values are authored references, not measured general model performance.

## Synthetic PDF uploads

Eleven generated PDFs correspond to two fuller resumes, eight short test cases and a shared invented job description. The fuller examples include summary, skills, employment, education and projects; only the work-history roles contribute to employment time. Their byte hashes are allowlisted before parsing. A verified file is parsed in memory with pinned pypdf, checked for readable text and page/size limits, and compared with the canonical fixture. Original line structure is restored only after normalized text matches. A renamed arbitrary PDF or edited sample cannot bypass the hash check. New examples need their own provenance/registration step.

## Local-model review

The user selected a local model, with no API keys or cloud service. Qwen2.5-1.5B-Instruct Q4_K_M runs through a pinned official llama.cpp CPU runtime in offline mode on 127.0.0.1:4193. Assets are downloaded once into ignored .local/ with hash verification. Documents are not sent to download hosts. No original credentials are used or exposed.

An AI request requires unchanged registered synthetic resume/job text and a separate click. One local request examines one role's full original duty text, separate from the first document rule's filtered evidence. No reviewer notes, rule labels, authored reference labels/totals or document-instruction sections enter the prompt. The optional question is a focus cue for selecting task evidence, not unrestricted chat.

A narrow code check finds eligible source sentences for SQL, Python and survey-analysis/reporting evidence. Common negation, uncertainty, training-only and future-plan wording is excluded conservatively. A learning-study or training-survey context is not itself a course claim; 'without manual steps' does not negate SQL/Python. The local model selects exact source sentences in four structured fields: the three requirements and a separate explicit-absence statement. The JSON schema limits selections to eligible sentences or empty strings. Code verifies the quoted sentence, criterion and source membership. An omitted positive candidate or invalid quote triggers one focused retry for that role. A second failure blocks the entire draft; no partial output or document-rule fallback is fabricated.

The displayed labels and explanations are assembled in code from the checked evidence. All three verified requirements yield supported; an explicit qualified negative can yield no_match; otherwise the result is unclear. Unknown evidence is described as 'not established for this role', never as absence of a skill from the resume. Free-form model explanations and summaries are no longer displayed, preventing the observed claim that SQL/Python were missing despite a source quote containing them. This is AI-assisted evidence selection with deterministic validation/label assembly, not an independent generative relevance judgment or general NLI system. Its conservative lexical checks still have limits and require review.

The UI and JSON export show criterion-level evidence, the method, model-call count and separate original-rule comparisons/reviewer decisions. No AI label changes month totals or actual reviewer decisions. Drafts remain tied to current inputs. Invalid/truncated responses fail visibly and never fall back to cloud inference. The same pinned local model/runtime are used; no model training or weight change was performed.

The two presentation samples use distinct modern sans-serif and traditional serif PDF layouts. Name/contact headers, role headings, bullets, natural dates and page breaks are presentation choices. A small disclosure on every page identifies all details and accomplishment figures as fictional. The previous samples are retained in ignored qa/versions/. Bullet glyphs are normalized only after the file hash is approved; extracted content still must match the authored text.


## PDF preview and AI/rule comparison

The server serves pre-rendered local PNG pages of the ten registered synthetic resume PDFs. A build-only pypdfium2 step produces eleven page images. A separate manifest binds each page image hash to its source PDF hash. The server checks the current PDF and page hashes before serving; stale or unknown previews fail visibly. The browser makes only same-origin requests. Its existing CSP, object prohibition and loopback/Host/Origin checks remain unchanged. No iframe, CDN or uploaded-file rendering service is used. Previews support page navigation, zoom and a direct link to the bundled PDF. They sit alongside the analysis on wide screens and stack above it on narrow screens.

Only an unchanged selected synthetic text is shown with its PDF. Editing its content hides the PDF instead of presenting the original as a representation of edited text. Results and preview requests are bound to the current input generation and analysis ID.

Each role retains its original rule_relevance before reviewer overrides. After a validated local AI response, comparisons report the original document rule, AI label, disagreement boolean and optional actual reviewer decision. Matching AI/reviewer labels can still disagree with the original rule. Amber borders and explicit text flag differences in the result summary, source role cards and AI comparison. Agreement is not semantic validation. No AI label is applied to calculations or review decisions. Clearing/changing inputs, questions or a new analysis clears stale comparisons; JSON export includes current comparisons with the current AI draft.

## Fresh evaluation packet

Twelve new fictional cases are registered separately from the ten browser examples. The model guard checks the frozen case-file hash and removes expected labels/rationales from its matching inputs. The runner verifies the recorded review-module hashes before executing. References were written before the first local run; no review code or expectations were tuned afterward. The fresh report retains both observed failures. Arithmetic references describe the existing document rule, not independent relevance truth. See [fresh results](FRESH_TEST_RESULTS.md).
