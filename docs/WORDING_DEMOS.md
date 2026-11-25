# Try the two wording fixes

I added two new fictional resumes so the evidence changes are easier to see in the local demo. Each has its own one-page PDF. The names, employers, schools, projects and accomplishment figures are made up.

Open http://127.0.0.1:4195/ and choose either of the first two entries in **Invented resume**. Select **Analyze this example**, then **Run local AI review**. Expand the tool or task evidence to inspect the exact sentence beside the PDF.

| Menu choice | What to look for | Document rule | Checked AI-assisted draft | Calendar time |
| --- | --- | --- | --- | ---: |
| Wording fix: not R (Riley Quinn) | “not R” doesn't negate the stated SQL/Python work | Needs a closer look | Supported | 58 months |
| Wording fix: questionnaire analysis (Casey Park) | Analysis of questionnaire responses counts as task evidence | Needs a closer look | Supported | 45 months |

The amber flag shows that the two methods disagree. The summary and reviewer decision still use the earlier document rule until you make a decision yourself. The AI draft doesn't change the month calculation or apply its label automatically.

Each new example now includes a short **Why they differ** note beside the AI/rule labels, after a completed review confirms that disagreement. These are authored explanations of the two demo behaviors, kept separate from the model's source quotes:

- **Riley:** The rule drops the sentence because of “not R.” The AI review keeps SQL and Python because the sentence only rules out R.
- **Casey:** The rule looks for “survey,” so it misses this wording. The AI review recognizes that analyzing questionnaire responses fits the same task.

The notes appear only for these two unchanged synthetic examples when the rule is unclear and the AI draft is supported. They don't change the review method, source quotes, dates or decisions. The screenshots below show the current notes. The earlier views remain saved under their original filenames.

## Not R

Riley's role says: “Used SQL and Python, not R, to analyze survey responses and prepare quarterly reports.” The local model selected that exact sentence for SQL, Python and the analysis task. All three quotes passed the existing v2 evidence checks.

![Riley's synthetic PDF beside the supported evidence and rule disagreement](images/wording-not-r-authored-notes.jpg)

[Open Riley's synthetic PDF](../data/pdfs/demo-not-r-riley-quinn.pdf).

## Questionnaire analysis

Casey's role says: “Queried questionnaire response tables with SQL and used Python to summarize item-level distributions.” The task evidence is recognized even though this work sentence doesn't use the word survey.

![Casey's synthetic PDF beside the recognized questionnaire-response evidence](images/wording-questionnaire-authored-notes.jpg)

[Open Casey's synthetic PDF](../data/pdfs/demo-questionnaire-casey-park.pdf).

## Keep the explanation with the download

After the local review finishes, select **Download this analysis**. The file now includes the same **Why they differ** text you see on screen, in a separate `authored_notes` section. Each note is labeled `authored_demo_explanation` and linked to its example and role. The original `ai_review` is kept intact.

A download before AI review contains an empty notes list. Changing the example or clearing the AI draft also clears its notes, so an earlier explanation doesn't carry into a new analysis.

## Checks and preservation

Both examples were run through the browser using the existing offline local model. Each completed in one model call, with explicit SQL, Python and task evidence. Both displayed the rule disagreement, and the exported analyses retained the original 58/45 calendar-month totals and document-rule decisions. The checked browser log contained no warnings or errors. PDF uploads for all twelve browser examples pass byte/text round-trip checks, and all thirteen page images pass the source/image hash checks. The two new PDF layouts were rendered and visually inspected.

All 66 automated checks pass, including the new cases' registration, separation from frozen inputs, source eligibility and month calculations. JavaScript syntax and the bounded candidate scan pass separately. These are authored demonstrations and regression checks, not an independent accuracy benchmark.

The original ten examples, eleven PDFs and eleven page images are unchanged. Both frozen evaluation packets and their expected results are unchanged and remain outside the menu. The frozen provenance test, baseline module copies, original first-run report, v2 comparison report and prior run summary are unchanged. The calculation and evidence-review code in `analysis.py`, `ai_evidence.py` and `local_ai.py` is unchanged; the admission helper now registers the two new demo inputs separately. All 67 v1 candidate hashes and the complete 22-file true-original tree match the prior inventories. All 80 pre-extension v2 candidate files are also retained in an ignored local version snapshot.

The [new source examples](../data/wording_demo_examples.json) contain only invented data. `EXAMPLES` retains the original ten; `DEMO_EXAMPLES` adds the new two; the browser serves both lists with the new choices first. This doesn't expose either evaluation packet or its expectations. Existing edited/unknown-resume rejection remains in place. No new model weights, API keys, cloud inference, publication, Git remote or license assignment.

## Rebuild only these PDFs

```sh
python scripts/build_wording_demo_pdfs.py
```

The script verifies existing registered artifacts and adds only the missing new demos. It leaves earlier PDF/page bytes untouched. Full rebuild scripts also include the two new authored inputs. The existing [v2 comparison](V2_COMPARISON.md) remains the historical 36-case run; these two browser reviews are a separate extension, not a rewrite of that result.

Earlier browser exports, from before authored notes were added to downloads, remain unchanged in ignored `qa/`. Their SHA-256 values:

- `wording-demo-riley.json`: `98bc6214f35d943638d860f7a8dde63140d055e6e34785232badc1f84de86a60`
- `wording-demo-casey.json`: `fa06f5ecaea2d2747bfd0aba9bc8a63b01105591d80776034a1cd1d70a5a0b93`

The refreshed screenshots are additional files. Earlier [Riley](images/wording-fix-not-r.jpg) and [Casey](images/wording-fix-questionnaire.jpg) screenshots and earlier export receipts remain unchanged.


## Authored-note export check

Both new downloads contain the exact note displayed beside their completed AI/rule comparison. Each note is in `authored_notes`, labeled as an authored demo explanation with its example ID, role ID and the two compared labels. The model's original role output and calculation match the earlier exports. No note was moved into the AI output.

Downloads before AI review had empty note lists, including after switching from Riley to Casey. A separate check put Riley's registered synthetic text under Casey's selected menu choice; the completed review still exported no authored note. The note is tied to the actual matching example as well as the current review, so a different example's explanation isn't carried along. All three checks used synthetic inputs and the existing offline model. The checked browser log contained no warnings or errors.

All 66 automated checks and JavaScript syntax pass. The two refreshed walkthrough images are new files, and all four earlier screenshots remain unchanged. All 90 previous candidate files were archived before editing; only the JavaScript, README, this walkthrough and the screenshot manifest were updated. All other 86 prior files, including the frozen packets, references, PDF/page assets, prior results and core review/calculation modules, are unchanged. The 67 v1 candidate files and complete 22-file true-original tree still match the prior inventories. App remains local and unpublished.

New download receipts:

- `wording-demo-riley-with-notes.json`: `c5459d7d328478d2bafd4410997d62fd01339ec69a48bd829f557711ba7c0c53`
- `wording-demo-casey-with-notes.json`: `86e6aa45f03fc1e6e3a7849a8adfc02e8d4d99b9b996b9f077b4db3add8ab469`
