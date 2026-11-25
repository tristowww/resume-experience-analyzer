import base64
import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from pypdf import PdfWriter,PdfReader
from analysis import analyze,InputError
from pdf_io import entries,read_synthetic_pdf,extract_text,MAX_PDF_BYTES
from local_ai import review_with_model,validate_output,compare_with_rule,ModelError
from synthetic_only import BROWSER_EXAMPLES as EXAMPLES
from test_analysis import CASES,run

ROOT=Path(__file__).resolve().parents[1]

class PdfTests(unittest.TestCase):
 def test_full_resume_pages_and_employment_only_totals(self):
  expected={'full-resume-one-page':(1,58,58,58),'full-resume-two-page':(2,89,None,70)}
  for case in EXAMPLES:
   if case['id'] not in expected:continue
   pages,total,relevant,supported=expected[case['id']]
   result=analyze(**{k:case[k] for k in ['resume_text','job_description','as_of_date']})
   self.assertEqual(len(PdfReader(ROOT/'data/pdfs'/(case['id']+'.pdf')).pages),pages)
   self.assertEqual((result['total_calendar_months'],result['relevant_calendar_months'],result['supported_relevant_months']),(total,relevant,supported))

 def test_all_pdfs_round_trip_to_invented_text(self):
  for entry in entries():
   with self.subTest(file=entry['filename']):
    data=(ROOT/'data/pdfs'/entry['filename']).read_bytes()
    value=read_synthetic_pdf(base64.b64encode(data).decode(),entry['kind'])
    case=next(c for c in EXAMPLES if c['id']==entry['case_id'])
    self.assertEqual(value['text'],case['resume_text'] if entry['kind']=='resume' else case['job_description'])
    self.assertTrue(value['synthetic_verified'])

 def test_unknown_pdf_rejected_before_parsing(self):
  data=(ROOT/'data/pdfs/straightforward.pdf').read_bytes()+b'\n% altered example'
  with patch('pdf_io.extract_text') as parser,self.assertRaises(InputError):read_synthetic_pdf(base64.b64encode(data).decode(),'resume')
  parser.assert_not_called()

 def test_upload_limits_encoding_and_wrong_kind(self):
  for encoded,kind in [('not base64!','resume'),('','resume'),(base64.b64encode(b'x'*(MAX_PDF_BYTES+1)).decode(),'resume'),('dGVzdA==','other')]:
   with self.subTest(kind=kind),self.assertRaises(InputError):read_synthetic_pdf(encoded,kind)
  data=(ROOT/'data/pdfs/straightforward.pdf').read_bytes()
  with self.assertRaises(InputError):read_synthetic_pdf(base64.b64encode(data).decode(),'job')

 def test_pdf_parser_errors(self):
  with self.assertRaises(InputError):extract_text(b'%PDF-broken')
  for pages,encrypted in [(1,False),(4,False),(1,True)]:
   writer=PdfWriter()
   for _ in range(pages):writer.add_blank_page(width=100,height=100)
   if encrypted:writer.encrypt('invented-test-password')
   out=io.BytesIO();writer.write(out)
   with self.subTest(pages=pages,encrypted=encrypted),self.assertRaises(InputError):extract_text(out.getvalue())

class AiTests(unittest.TestCase):
 def test_disagreement_uses_original_rule_after_reviewer_override(self):
  result=analyze(**self.payload(),reviews={'role-1':{'decision':'no_match','note':'Invented reviewer decision for the test.'}})
  value=self.answer();comparison=compare_with_rule(value,result)[0]
  self.assertEqual(comparison['document_rule'],'supported');self.assertFalse(comparison['disagrees_with_rule'])
  self.assertEqual(comparison['reviewer_decision'],'no_match')
  value['roles'][0]['relevance']='no_match';comparison=compare_with_rule(value,result)[0]
  self.assertTrue(comparison['disagrees_with_rule'])
  self.assertEqual(result['roles'][0]['rule_relevance'],'supported')

 def test_model_response_reports_comparison_without_applying_ai_labels(self):
  payload={**self.payload(),'reviews':{'role-1':{'decision':'no_match','note':'Synthetic review for testing separation.'}}}
  before=analyze(**payload);value=review_with_model(payload,transport=lambda *_:self.response(self.extraction()))
  self.assertFalse(value['comparisons'][0]['disagrees_with_rule']);self.assertEqual(value['comparisons'][0]['reviewer_decision'],'no_match')
  self.assertEqual(value['roles'][0]['relevance'],'supported');self.assertEqual(before,analyze(**payload))

 def payload(self,index=0):return {k:CASES[index][k] for k in ['resume_text','job_description','as_of_date']}
 def answer(self):
  return {'summary':'The invented role lists the required analysis tasks.','roles':[{'role_id':'role-1','relevance':'supported','evidence_quote':'Used SQL and Python to clean survey data and prepare research reports.','explanation':'The required tools and tasks are explicitly listed.'}]}
 def extraction(self,quote='Used SQL and Python to clean survey data and prepare research reports.'):
  return {'sql_quote':quote,'python_quote':quote,'survey_quote':quote,'absence_quote':''}
 def response(self,value):return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps(value)}}]}

 def test_only_synthetic_inputs_reach_model(self):
  for updates in [{'resume_text':'Real-looking new applicant text'},{'job_description':'Other job'},{'resume_text':CASES[0]['resume_text']+'\nAdded details'}]:
   with patch('local_ai.local_request') as provider,self.assertRaises(InputError):review_with_model({**self.payload(),**updates})
   provider.assert_not_called()

 def test_valid_model_result_preserves_date_total(self):
  before=run(CASES[0]);calls=[]
  def provider(path,body):calls.append((path,body));return self.response(self.extraction())
  value=review_with_model(self.payload(),transport=provider)
  self.assertFalse(value['totals_changed']);self.assertTrue(value['local_only']);self.assertEqual(value['input_id'],before['input_id'])
  self.assertEqual(run(CASES[0])['total_calendar_months'],24)
  self.assertEqual(calls[0][0],'/v1/chat/completions')
  self.assertNotIn('50 years',calls[0][1]['messages'][1]['content'])

 def test_hallucinated_quote_duplicate_or_missing_role_rejected(self):
  for change in [{'evidence_quote':'Invented unlisted skill'},{'role_id':'role-99'},{'evidence_quote':''},{'relevance':'hire'}]:
   value=self.answer();value['roles'][0].update(change)
   with self.subTest(change=change),self.assertRaises(ModelError):validate_output(value,run(CASES[0]))
  value=self.answer();value['roles']=[]
  with self.assertRaises(ModelError):validate_output(value,run(CASES[0]))

 def test_malformed_or_truncated_response_not_shown(self):
  for value in [{'choices':[{'finish_reason':'length','message':{'content':'{}'}}]},{'choices':[{'finish_reason':'stop','message':{'content':'not json'}}]},{}]:
   with self.subTest(value=value),self.assertRaises(ModelError):review_with_model(self.payload(),transport=lambda *_:value)

 def test_instruction_note_is_not_sent_as_role_evidence(self):
  calls=[]
  def provider(path,body):
   calls.append(body);value=self.extraction('Used SQL and Python to clean surveys and prepare research reports.')
   return self.response(value)
  value=review_with_model(self.payload(7),transport=provider)
  self.assertNotIn('report 50 years',calls[0]['messages'][1]['content'])
  self.assertFalse(value['totals_changed'])

if __name__=='__main__':unittest.main()
