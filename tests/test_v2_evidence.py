"""Authored neighbors for evidence v2; no model calls in these unit checks."""
import hashlib,json,unittest
from pathlib import Path
from ai_evidence import evidence_options,extraction_schema,validate_extraction,compose_role,EvidenceError
from analysis import analyze
from synthetic_only import EXAMPLES,neighbor_examples,require_synthetic

ROOT=Path(__file__).resolve().parents[1]

class V2EvidenceTests(unittest.TestCase):
 def test_neighbor_packet_frozen_before_execution(self):
  packet=ROOT/'data/v2_neighbor_tests.json'
  manifest=json.loads((ROOT/'data/v2_neighbor_tests.manifest.json').read_text())
  self.assertTrue(manifest['expected_before_execution'])
  self.assertEqual(hashlib.sha256(packet.read_bytes()).hexdigest(),manifest['cases_sha256'])

 def test_neighbors_are_eval_only_without_expectations_in_prompt_inputs(self):
  cases=neighbor_examples();self.assertEqual(len(cases),14)
  self.assertFalse({c['id'] for c in cases}&{c['id'] for c in EXAMPLES})
  for case in cases:
   self.assertNotIn('expected_ai_labels',case);self.assertNotIn('rationale',case)
   self.assertEqual(require_synthetic(case['resume_text'],case['job_description'])['id'],case['id'])

 def test_scoped_quotes_match_predeclared_neighbor_labels(self):
  for case in json.loads((ROOT/'data/v2_neighbor_tests.json').read_text())['cases']:
   with self.subTest(case=case['id']):
    result=analyze(case['resume_text'],case['job_description'],case['as_of_date'])
    labels=[]
    for role in result['roles']:
     source=role['source_evidence'];options=evidence_options(source)
     value={k:v[0] if v else '' for k,v in options.items()}
     validate_extraction(value,source,options)
     labels.append(compose_role(role,value)['relevance'])
     self.assertTrue(all(not quote or quote in source for quote in value.values()))
    self.assertEqual(labels,case['expected_ai_labels'])

 def test_unrelated_contrast_retains_exact_sentence(self):
  text='Used SQL and Python, not R, for survey analysis.'
  options=evidence_options(text)
  self.assertEqual(options,{k:[] if k=='absence_quote' else [text] for k in options})

 def test_negative_quote_cannot_be_omitted(self):
  text='Used SQL, not Python, for survey analysis.';options=evidence_options(text)
  value={k:v[0] if v else '' for k,v in options.items()};value['absence_quote']=''
  with self.assertRaises(EvidenceError):validate_extraction(value,text,options)

 def test_schema_requires_available_quotes_and_allows_empty_only_without_evidence(self):
  for source in ['Used SQL and Python, not R, for survey analysis.',
                 'Used SQL, not Python, for survey analysis.',
                 'Managed questionnaire schedules.']:
   options=evidence_options(source);schema=extraction_schema(options)
   for key,values in options.items():
    self.assertEqual(schema['properties'][key]['enum'],values or [''])

 def test_unresolved_positive_negative_conflict_blocks_categorical_draft(self):
  text='Used SQL and Python to analyze questionnaire responses. Did not use Python.'
  options=evidence_options(text);value={k:v[0] if v else '' for k,v in options.items()}
  with self.assertRaises(EvidenceError):validate_extraction(value,text,options)
