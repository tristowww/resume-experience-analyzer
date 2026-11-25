"""Actual local runs on ten authored synthetic cases, not a benchmark."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from synthetic_only import EXAMPLES
from local_ai import review_with_model,ModelError
from analysis import analyze
from check_local_ai import REFERENCES

if __name__=='__main__':
 folder=ROOT/'qa/ai-evidence-improvement';folder.mkdir(exist_ok=True);rows=[]
 metadata={'code_sha256':hashlib.sha256((ROOT/'local_ai.py').read_bytes()).hexdigest(),
           'evidence_code_sha256':hashlib.sha256((ROOT/'ai_evidence.py').read_bytes()).hexdigest(),
           'scope':'Actual local runs on ten authored development cases. AI selects evidence; code validates quotes and builds labels/explanations. Not independent model accuracy.'}
 for case in EXAMPLES:
  payload={k:case[k] for k in ['resume_text','job_description','as_of_date']};before=analyze(**payload)
  try:
   actual=review_with_model(payload);labels=[r['relevance'] for r in actual['roles']]
   row={'case':case['id'],'output':actual,'reference_labels':REFERENCES[case['id']],
        'matches_authored_reference':labels==REFERENCES[case['id']],'totals_unchanged':before==analyze(**payload)}
  except ModelError as error:row={'case':case['id'],'error':str(error),'matches_authored_reference':False}
  rows.append(row);(folder/'candidate-final.json').write_text(json.dumps({**metadata,'actual_local_runs':rows},indent=2),encoding='utf-8')
  print(json.dumps({k:v for k,v in row.items() if k!='output'}),flush=True)
