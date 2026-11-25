"""Allow only known invented fixtures into PDF/model workflows."""
from pathlib import Path
import json
from analysis import InputError

ROOT=Path(__file__).resolve().parent
full_file=ROOT/'data/synthetic_portfolio_examples.json'
source_examples=(json.loads(full_file.read_text())['examples'] if full_file.exists() else [])+json.loads((ROOT/'data/synthetic_cases.json').read_text())['cases']
EXAMPLES=[{k:c[k] for k in ['id','synthetic','as_of_date','resume_text','job_description']} for c in source_examples]
demo_source=json.loads((ROOT/'data/wording_demo_examples.json').read_text(encoding='utf-8'))['examples']
DEMO_EXAMPLES=[{k:c[k] for k in ['id','synthetic','as_of_date','resume_text','job_description']} for c in demo_source]
# Keep the original ten examples separate from these new, visible demonstrations.
BROWSER_EXAMPLES=[*DEMO_EXAMPLES,*EXAMPLES]
fresh_file=ROOT/'data/fresh_synthetic_tests.json'
fresh_manifest=ROOT/'data/fresh_synthetic_tests.manifest.json'
neighbor_file=ROOT/'data/v2_neighbor_tests.json'
neighbor_manifest=ROOT/'data/v2_neighbor_tests.manifest.json'

def evaluation_examples(packet=None,receipt=None):
 # Separate registration keeps expected labels out of prompts and the web selector.
 packet=packet or fresh_file;receipt=receipt or fresh_manifest
 if not packet.exists() or not receipt.exists():return []
 import hashlib
 manifest=json.loads(receipt.read_text(encoding='utf-8'))
 if hashlib.sha256(packet.read_bytes()).hexdigest()!=manifest['cases_sha256']:
  raise InputError('The frozen synthetic test packet changed. Register a separate version instead.')
 return [{k:c[k] for k in ['id','synthetic','as_of_date','resume_text','job_description']} for c in json.loads(packet.read_text(encoding='utf-8'))['cases'] if c.get('synthetic') is True and c.get('evaluation_only') is True]

def neighbor_examples():
 return evaluation_examples(neighbor_file,neighbor_manifest)

def normalize(text):
 return ' '.join(text.split()) if isinstance(text,str) else ''

def require_synthetic(resume_text,job_description):
 for case in [*BROWSER_EXAMPLES,*evaluation_examples(),*neighbor_examples()]:
  if normalize(resume_text)==normalize(case['resume_text']) and normalize(job_description)==normalize(case['job_description']):return case
 raise InputError('AI analysis accepts the bundled invented examples only. Choose an unchanged example or upload its matching sample PDF. Edited text can still use the local calculation.')
