"""Run the frozen fresh packet locally; preserve mismatches without tuning."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from analysis import analyze,InputError
from local_ai import review_with_model,ModelError

if __name__=='__main__':
 packet=ROOT/'data/fresh_synthetic_tests.json';manifest=json.loads((ROOT/'data/fresh_synthetic_tests.manifest.json').read_text())
 assert hashlib.sha256(packet.read_bytes()).hexdigest()==manifest['cases_sha256'],'Frozen test packet changed.'
 for name,digest in manifest['frozen_review_code'].items():assert hashlib.sha256((ROOT/'baseline/fresh-test-v1'/name).read_bytes()).hexdigest()==digest,f'Frozen v1 baseline changed: {name}'
 folder=ROOT/'qa/fresh-synthetic-tests';folder.mkdir(exist_ok=True)
 target=folder/('run-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
 receipt={'started_at_utc':datetime.now(timezone.utc).isoformat(),'manifest':manifest,'revision':'evidence-v2','actual_local_inference':True,'cases':[]}
 for case in json.loads(packet.read_text())['cases']:
  payload={k:case[k] for k in ['resume_text','job_description','as_of_date']}
  entry={'id':case['id'],'expected_ai_labels':case['expected_ai_labels'],'expected_calculation':case['expected_calculation'],'rationale':case['rationale']}
  try:
   before=analyze(**payload);entry['actual_calculation']={k:before[k] for k in case['expected_calculation']}
   entry['calculation_matches']=entry['actual_calculation']==case['expected_calculation']
   value=review_with_model(payload);labels=[r['relevance'] for r in value['roles']]
   entry.update(actual_ai_labels=labels,ai_labels_match=labels==case['expected_ai_labels'],output=value,totals_unchanged=analyze(**payload)==before)
  except (ModelError,InputError) as error:entry.update(error=str(error),ai_labels_match=False)
  receipt['cases'].append(entry);target.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
  print(json.dumps({k:v for k,v in entry.items() if k not in ['output','rationale','expected_calculation','actual_calculation']}),flush=True)
 receipt['completed_at_utc']=datetime.now(timezone.utc).isoformat();receipt['summary']={
  'cases':len(receipt['cases']),'ai_labels_match':sum(r['ai_labels_match'] for r in receipt['cases']),
  'calculation_matches':sum(r.get('calculation_matches',False) for r in receipt['cases']),
  'errors':sum('error' in r for r in receipt['cases']),'all_completed_totals_unchanged':all(r.get('totals_unchanged',False) for r in receipt['cases'])}
 target.write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps({'receipt':str(target),**receipt['summary']}),flush=True)
