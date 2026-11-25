"""New visible synthetic examples remain distinct from frozen evaluations."""
import unittest
from analysis import analyze,InputError
from ai_evidence import evidence_options
from synthetic_only import EXAMPLES,DEMO_EXAMPLES,BROWSER_EXAMPLES,evaluation_examples,neighbor_examples,require_synthetic

class WordingDemoTests(unittest.TestCase):
 def test_new_browser_inputs_do_not_replace_frozen_cases(self):
  self.assertEqual(len(EXAMPLES),10);self.assertEqual(len(DEMO_EXAMPLES),2);self.assertEqual(len(BROWSER_EXAMPLES),12)
  frozen=[*evaluation_examples(),*neighbor_examples()]
  self.assertFalse({x['id'] for x in frozen}&{x['id'] for x in BROWSER_EXAMPLES})
  self.assertFalse({x['resume_text'] for x in frozen}&{x['resume_text'] for x in DEMO_EXAMPLES})
  for case in DEMO_EXAMPLES:
   self.assertEqual(set(case),{'id','synthetic','as_of_date','resume_text','job_description'})
   self.assertEqual(require_synthetic(case['resume_text'],case['job_description'])['id'],case['id'])
   with self.assertRaises(InputError):require_synthetic(case['resume_text']+'\nAn unregistered edit',case['job_description'])

 def test_new_examples_expose_rule_disagreement_without_changing_dates(self):
  for case,months in zip(DEMO_EXAMPLES,[58,45]):
   with self.subTest(case=case['id']):
    result=analyze(case['resume_text'],case['job_description'],case['as_of_date'])
    self.assertEqual(len(result['roles']),1);self.assertEqual(result['total_calendar_months'],months)
    role=result['roles'][0];self.assertEqual(role['rule_relevance'],'unclear')
    options=evidence_options(role['source_evidence'])
    self.assertTrue(all(options[k] for k in ['sql_quote','python_quote','survey_quote']))
    self.assertEqual(options['absence_quote'],[])
