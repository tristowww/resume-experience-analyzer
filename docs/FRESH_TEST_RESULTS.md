# Fresh synthetic checks

I wrote the expected results before running these cases and kept the review code fixed for the first run. I wanted to check whether it could keep tools, tasks and dates tied to the right role when the wording got less tidy. Every person, organization and duty in this packet is fictional.

**First local run, November 15, 2026:** 10 of 12 cases matched the expected evidence labels. Month calculations matched all 12 references, with no model changes to the totals. Both evidence-label failures remain in the record.

These are newly authored development cases, not a blind or independent benchmark. The two limits below are part of the result.

| Case | Expected evidence label(s) | Observed | Match |
| --- | --- | --- | --- |
| Tools only in skills | Needs a closer look | Needs a closer look | Yes |
| Tools only in education | Needs a closer look | Needs a closer look | Yes |
| Tools split across jobs | Needs a closer look, Needs a closer look | Needs a closer look, Needs a closer look | Yes |
| Explicitly did not use Python | No documented match | No documented match | Yes |
| SQL and Python, not R | Supported | Needs a closer look | No |
| Analyzing a training survey | Supported | Supported | Yes |
| Course listed under work | Needs a closer look | Needs a closer look | Yes |
| Future work plan | Needs a closer look | Needs a closer look | Yes |
| Questionnaire wording | Supported | Needs a closer look | No |
| Tools across bullets in one job | Supported | Supported | Yes |
| Overlap and an unclear role | Supported, Needs a closer look | Supported, Needs a closer look | Yes |
| Supported tasks, missing dates | Supported | Supported | Yes |

## The two limits I found

**Negation scope.** The sentence "Used SQL and Python, not R, for survey analysis" supports SQL and Python. The review returned unclear. Its current eligibility check treats the nearby negative as a reason to exclude the sentence, even though the negative applies to R.

**Equivalent wording.** The questionnaire-response example describes SQL queries and Python analysis without using the word survey in the duty sentence. I expected support for the intended task; the review returned unclear because the task check still depends on that literal word. It recognized the tools but did not establish the survey-task field.

Both failures arise from the code that filters eligible evidence before the model selects a quote. I have kept those checks unchanged for this run. Fixing them would be a separate revision tested against this frozen packet and new cases.

## Keep the calculation separate

The calculation references follow the current document rule. That rule can mark a course or future plan as supported because it finds the required keywords, while the evidence review leaves those cases unclear. Matching the arithmetic reference does not establish that the relevance decision is right.

The overlap case counts each calendar month once. The missing-date case supports the task but leaves duration unknown. Expected evidence labels are authored judgments, not model outputs.

## Reproduce it locally

Start the local model, then run:

```sh
python scripts/run_fresh_synthetic_tests.py
```

The script verifies the frozen input and review-code hashes first. It writes a timestamped receipt under ignored `qa/fresh-synthetic-tests/`, including mismatches and errors. Keep the input packet and its references unchanged when comparing this version.

The registered cases are in [fresh_synthetic_tests.json](../data/fresh_synthetic_tests.json); their hashes and pre-run code snapshot are in [the frozen manifest](../data/fresh_synthetic_tests.manifest.json). They are separate from the ten examples in the browser selector. The model receives only the resume, requirement and eligible role evidence, not the expected labels or rationales.

The raw local run receipt stays outside the candidate documentation. Nothing has been published.
