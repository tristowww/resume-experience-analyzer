import json,unittest
from ai_evidence import evidence_options,validate_extraction,compose_role,EvidenceError
from local_ai import review_with_model,ModelError
from analysis import analyze
from synthetic_only import EXAMPLES

class EvidenceTests(unittest.TestCase):
 def chosen(self,source):
  options=evidence_options(source)
  return options,{key:values[0] if values else '' for key,values in options.items()}
 def test_explicit_tools_in_later_bullet_are_not_missing(self):
  source='Led study planning. Used SQL and Python to clean survey records and prepare reports.'
  options,value=self.chosen(source);validate_extraction(value,source,options)
  row=compose_role({'id':'r'},value);self.assertEqual(row['relevance'],'supported')
  self.assertIn('SQL',value['sql_quote']);self.assertIn('Python',value['python_quote'])

 def test_negative_training_future_and_uncertain_mentions_do_not_establish_use(self):
  for source in ['Did not use SQL or Python for survey analysis.',"Didn't use SQL or Python for survey analysis.",'Completed SQL and Python training for survey analysis.','Plans to use SQL and Python to clean survey records.','The resume does not specify SQL or Python.']:
   with self.subTest(source=source):
    options,value=self.chosen(source)
    self.assertFalse(options['sql_quote']);self.assertFalse(options['python_quote'])
    self.assertNotEqual(compose_role({'id':'r'},value)['relevance'],'supported')

 def test_missing_detail_stays_unclear_and_explicit_negative_is_distinct(self):
  for source,expected in [('Coordinated study appointments and prepared project reports.','unclear'),('No survey data, SQL, Python or research-report duties are listed.','no_match')]:
   options,value=self.chosen(source);validate_extraction(value,source,options)
   self.assertEqual(compose_role({'id':'r'},value)['relevance'],expected)

 def test_without_manual_steps_and_not_only_do_not_negate_tools(self):
  for source in ['Used SQL and Python to clean survey data without manual spreadsheet steps.','Used not only SQL but also Python for survey analysis.']:
   options,value=self.chosen(source);validate_extraction(value,source,options)
   self.assertEqual(compose_role({'id':'r'},value)['relevance'],'supported')

 def test_learning_studies_and_training_survey_are_work_context_not_course_claims(self):
  for source in ['Used SQL and Python to clean survey data and prepare reports for workplace and learning studies.','Used SQL and Python to analyze a training survey.']:
   options,value=self.chosen(source);validate_extraction(value,source,options)
   self.assertEqual(compose_role({'id':'r'},value)['relevance'],'supported')

 def test_no_errors_does_not_negate_listed_tools(self):
  source='Used SQL and Python to clean survey records with no errors.'
  options,value=self.chosen(source);validate_extraction(value,source,options)
  self.assertEqual(compose_role({'id':'r'},value)['relevance'],'supported')

 def test_final_labels_do_not_depend_on_the_document_rule(self):
  source='Used SQL and Python to clean survey records without manual spreadsheet steps.'
  options,value=self.chosen(source);validate_extraction(value,source,options)
  self.assertEqual(compose_role({'id':'r','rule_relevance':'unclear'},value)['relevance'],'supported')

 def test_global_skills_do_not_become_role_evidence(self):
  text='Fictional Applicant\nSKILLS\nSQL and Python survey analysis\nWORK EXPERIENCE\nCoordinator\n2022-01 to 2024-01\nCoordinated appointments.\nEDUCATION\nSQL and Python course.'
  role=analyze(text,EXAMPLES[0]['job_description'],'2026-11-01')['roles'][0]
  self.assertFalse(evidence_options(role['source_evidence'])['sql_quote'])

 def test_omitted_or_fabricated_positive_quote_is_rejected(self):
  source='Used SQL and Python to clean survey data.';options,value=self.chosen(source)
  for updates in [{'sql_quote':''},{'sql_quote':'Used SQL to build an unrelated system.'},{'absence_quote':source}]:
   with self.subTest(updates=updates),self.assertRaises(EvidenceError):validate_extraction({**value,**updates},source,options)

 def test_one_focused_retry_repairs_omitted_quote(self):
  c=next(x for x in EXAMPLES if x['id']=='straightforward');payload={k:c[k] for k in ['resume_text','job_description','as_of_date']};source=analyze(**payload)['roles'][0]['source_evidence'];_,valid=self.chosen(source);calls=[]
  def provider(path,body):
   calls.append(body);value={**valid,'sql_quote':''} if len(calls)==1 else valid
   return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps(value)}}]}
  result=review_with_model(payload,transport=provider)
  self.assertEqual(len(calls),2);self.assertEqual(len(calls[0]['messages']),2);self.assertEqual(len(calls[1]['messages']),4)
  self.assertEqual(result['roles'][0]['relevance'],'supported');self.assertEqual(result['model_calls'],2)

 def test_persistent_missing_claim_blocks_draft_after_one_retry(self):
  c=next(x for x in EXAMPLES if x['id']=='straightforward');payload={k:c[k] for k in ['resume_text','job_description','as_of_date']};calls=[]
  def provider(path,body):
   calls.append(body);return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps({k:'' for k in ['sql_quote','python_quote','survey_quote','absence_quote']})}}]}
  with self.assertRaises(ModelError):review_with_model(payload,transport=provider)
  self.assertEqual(len(calls),2)

 def test_later_role_failure_returns_no_partial_draft_or_reviewer_notes(self):
  case=next(x for x in EXAMPLES if x['id']=='full-resume-two-page');payload={k:case[k] for k in ['resume_text','job_description','as_of_date']}
  payload['reviews']={'role-1':{'decision':'no_match','note':'SYNTHETIC PRIVATE REVIEW NOTE'}};before=analyze(**payload);calls=[]
  def provider(path,body):
   calls.append(body);content=json.loads(body['messages'][1]['content']);self.assertNotIn('SYNTHETIC PRIVATE REVIEW NOTE',json.dumps(body))
   self.assertNotIn('rule_relevance',content);self.assertNotIn('expected',content)
   value={key:values[0] if values else '' for key,values in content['eligible_source_sentences'].items()} if len(calls)==1 else {key:'' for key in content['eligible_source_sentences']}
   return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps(value)}}]}
  with self.assertRaises(ModelError):review_with_model(payload,transport=provider)
  self.assertEqual(len(calls),3);self.assertEqual(before,analyze(**payload))
