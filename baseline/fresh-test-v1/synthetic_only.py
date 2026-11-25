"""Allow only known invented fixtures into PDF/model workflows."""
from pathlib import Path
import json
from analysis import InputError

ROOT=Path(__file__).resolve().parent
full_file=ROOT/'data/synthetic_portfolio_examples.json'
source_examples=(json.loads(full_file.read_text())['examples'] if full_file.exists() else [])+json.loads((ROOT/'data/synthetic_cases.json').read_text())['cases']
EXAMPLES=[{k:c[k] for k in ['id','synthetic','as_of_date','resume_text','job_description']} for c in source_examples]
fresh_file=ROOT/'data/fresh_synthetic_tests.json'
fresh_manifest=ROOT/'data/fresh_synthetic_tests.manifest.json'

def evaluation_examples():
 # Separate registration keeps expected labels out of prompts and the web selector.
 if not fresh_file.exists() or not fresh_manifest.exists():return []
 import hashlib
 manifest=json.loads(fresh_manifest.read_text(encoding='utf-8'))
 if hashlib.sha256(fresh_file.read_bytes()).hexdigest()!=manifest['cases_sha256']:
  raise InputError('The frozen synthetic test packet changed. Register a separate version instead.')
 return [{k:c[k] for k in ['id','synthetic','as_of_date','resume_text','job_description']} for c in json.loads(fresh_file.read_text(encoding='utf-8'))['cases'] if c.get('synthetic') is True and c.get('evaluation_only') is True]

def normalize(text):
 return ' '.join(text.split()) if isinstance(text,str) else ''

def require_synthetic(resume_text,job_description):
 for case in [*EXAMPLES,*evaluation_examples()]:
  if normalize(resume_text)==normalize(case['resume_text']) and normalize(job_description)==normalize(case['job_description']):return case
 raise InputError('AI analysis accepts the bundled invented examples only. Choose an unchanged example or upload its matching sample PDF. Edited text can still use the local calculation.')
