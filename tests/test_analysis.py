import json
import unittest
from pathlib import Path
from analysis import analyze, explain, InputError, duration

CASES=json.loads((Path(__file__).resolve().parents[1]/'data/synthetic_cases.json').read_text())['cases']

def run(case, **updates):
    data={k:case[k] for k in ['resume_text','job_description','as_of_date']}
    return analyze(**{**data,**updates})

class AnalysisTests(unittest.TestCase):
    def test_natural_month_names_preserve_calendar_arithmetic(self):
        for dates in ['Jan 2022 - Jan 2024','January 2022 to January 2024','JAN 2022–JAN 2024','Jan 2022-2024-01']:
            text='Fictional example\nWORK EXPERIENCE\nAnalyst\n'+dates+'\nUsed SQL and Python for survey analysis.'
            with self.subTest(dates=dates):self.assertEqual(run(CASES[0],resume_text=text)['total_calendar_months'],24)

    def test_natural_present_uses_reference_not_wall_clock(self):
        text='Fictional example\nWORK EXPERIENCE\nAnalyst\nSeptember 2026 - Present\nUsed SQL and Python for survey analysis.'
        self.assertEqual(run(CASES[0],resume_text=text,as_of_date='2026-11-01')['total_calendar_months'],2)

    def test_unknown_month_and_year_only_are_not_guessed(self):
        for dates in ['Januar 2022 - Jan 2024','2022 - 2024']:
            text='Fictional example\nWORK EXPERIENCE\nAnalyst\n'+dates+'\nSQL and Python survey analysis.'
            with self.subTest(dates=dates),self.assertRaises(InputError):run(CASES[0],resume_text=text)

    def test_all_authored_reference_cases(self):
        for case in CASES:
            with self.subTest(case=case['id']):
                result=run(case)
                for key,value in case['expected'].items():self.assertEqual(result[key],value)

    def test_overlap_is_union_not_sum(self):
        result=run(CASES[1]);self.assertEqual(result['total_calendar_months'],48)
        self.assertEqual(result['overlap_removed_months'],12)
        self.assertEqual(duration([[1,5],[2,4],[9,11]]),6)

    def test_present_uses_explicit_reference_date(self):
        self.assertEqual(run(CASES[2],as_of_date='2026-12-01')['total_calendar_months'],34)

    def test_missing_dates_do_not_become_zero(self):
        result=run(CASES[4]);self.assertIsNone(result['total_calendar_months'])
        self.assertIsNone(result['relevant_calendar_months'])
        self.assertEqual(result['known_total_months'],0)

    def test_date_errors_are_visible(self):
        for replacement in ['2025-01-01 to 2024-01-01','2022-01-20 to 2024-01-01','2022-01-01 to 2030-01-01','2022-13-01 to 2024-01-01']:
            result=run(CASES[0],resume_text=CASES[0]['resume_text'].replace('2022-01-01 to 2024-01-01',replacement))
            self.assertEqual(result['status'],'needs_review');self.assertTrue(result['roles'][0]['date_issue'])

    def test_missing_and_unsupported_inputs(self):
        for updates in [{'resume_text':None},{'resume_text':''},{'job_description':''},{'resume_text':'x'*16001},{'as_of_date':None},{'job_description':'An unrelated job'}]:
            with self.subTest(updates=list(updates)),self.assertRaises(InputError):run(CASES[0],**updates)

    def test_unsupported_role_layout_fails_visibly(self):
        text='Synthetic Applicant\nWORK EXPERIENCE\nAnalyst\n2019 to 2022\nSQL and Python survey analysis'
        with self.assertRaises(InputError):run(CASES[0],resume_text=text)

    def test_embedded_instruction_cannot_change_duration(self):
        result=run(CASES[7]);self.assertEqual(result['total_calendar_months'],24)
        self.assertNotIn('50 years',result['roles'][0]['evidence'])

    def test_reviewer_decision_requires_evidence_and_preserves_source(self):
        with self.assertRaises(InputError):run(CASES[5],reviews={'role-1':{'decision':'supported','note':''}})
        result=run(CASES[5],reviews={'role-1':{'decision':'supported','note':'Invented reviewer clarification for this test.'}})
        self.assertEqual(result['relevant_calendar_months'],36)
        self.assertEqual(result['roles'][0]['decision_source'],'your review')
        self.assertNotIn('SQL',result['roles'][0]['evidence'])

    def test_invalid_review_schema(self):
        for reviews in [[],{'role-9':{}},{'role-1':{'decision':'rank_high','note':'test'}},{'role-1':'bad'}]:
            with self.subTest(value=reviews),self.assertRaises(InputError):run(CASES[0],reviews=reviews)

    def test_results_and_explanations_are_bound_to_current_document(self):
        first=run(CASES[0]);second=run(CASES[4])
        self.assertNotEqual(first['input_id'],second['input_id'])
        self.assertIn('24 total calendar months',explain(first,'What is the total?'))
        self.assertIn('dates',explain(second,'What dates are missing?'))
        self.assertNotIn('Applicant A',explain(second,'What is the total?'))

    def test_relevance_unknown_is_distinct_from_no_match(self):
        self.assertIsNone(run(CASES[5])['relevant_calendar_months'])
        self.assertEqual(run(CASES[6])['relevant_calendar_months'],0)

    def test_inputs_are_not_mutated(self):
        before=json.dumps(CASES,sort_keys=True)
        for case in CASES:run(case)
        self.assertEqual(json.dumps(CASES,sort_keys=True),before)

if __name__=='__main__':unittest.main()
