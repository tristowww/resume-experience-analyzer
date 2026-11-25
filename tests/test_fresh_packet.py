"""Check test registration/provenance without turning observed failures into passes."""
import hashlib,json,unittest
from pathlib import Path
from analysis import InputError
from synthetic_only import EXAMPLES,evaluation_examples,require_synthetic

ROOT=Path(__file__).resolve().parents[1]

class FreshPacketTests(unittest.TestCase):
 def test_frozen_packet_and_review_code_match(self):
  data=ROOT/'data/fresh_synthetic_tests.json';manifest=json.loads((ROOT/'data/fresh_synthetic_tests.manifest.json').read_text())
  self.assertEqual(hashlib.sha256(data.read_bytes()).hexdigest(),manifest['cases_sha256'])
  self.assertTrue(manifest['expected_before_execution'])
  baseline=ROOT/'baseline/fresh-test-v1'
  self.assertEqual(data.read_bytes(),(baseline/data.name).read_bytes())
  for name,digest in manifest['frozen_review_code'].items():self.assertEqual(hashlib.sha256((baseline/name).read_bytes()).hexdigest(),digest)

 def test_fresh_examples_are_eval_only_and_references_are_not_prompt_inputs(self):
  fresh=evaluation_examples();self.assertEqual(len(fresh),12);self.assertEqual(len(EXAMPLES),10)
  self.assertFalse({x['id'] for x in fresh}&{x['id'] for x in EXAMPLES})
  for case in fresh:
   self.assertTrue(case['synthetic']);self.assertNotIn('expected_ai_labels',case);self.assertNotIn('rationale',case)
   self.assertEqual(require_synthetic(case['resume_text'],case['job_description'])['id'],case['id'])

 def test_unregistered_edits_still_fail_synthetic_guard(self):
  case=evaluation_examples()[0]
  with self.assertRaises(InputError):require_synthetic(case['resume_text']+'\nUnregistered edit',case['job_description'])
