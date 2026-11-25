"""Actual local comparison against unchanged v1 references and v2 neighbors."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from analysis import analyze,InputError
from local_ai import review_with_model,local_request,ModelError,REVIEW_VERSION
from synthetic_only import EXAMPLES
from check_local_ai import REFERENCES

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def check_packets():
 for name in ['fresh_synthetic_tests','v2_neighbor_tests']:
  packet=ROOT/f'data/{name}.json';manifest=json.loads((ROOT/f'data/{name}.manifest.json').read_text())
  assert digest(packet)==manifest['cases_sha256'],f'Frozen packet changed: {name}'
 baseline=ROOT/'baseline/fresh-test-v1'
 manifest=json.loads((baseline/'fresh_synthetic_tests.manifest.json').read_text())
 for name,expected in manifest['frozen_review_code'].items():assert digest(baseline/name)==expected,f'V1 baseline changed: {name}'
 for name in ['fresh_synthetic_tests.json','fresh_synthetic_tests.manifest.json']:
  assert (baseline/name).read_bytes()==(ROOT/'data'/name).read_bytes(),f'V1 reference changed: {name}'

if __name__=='__main__':
 check_packets()
 folder=ROOT/'qa/v2-comparison';folder.mkdir(parents=True,exist_ok=True)
 target=folder/('run-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
 code={name:digest(ROOT/name) for name in ['analysis.py','ai_evidence.py','local_ai.py','synthetic_only.py']}
 first_run=ROOT/'qa/v1-first-fresh-run.json'
 receipt={'started_at_utc':datetime.now(timezone.utc).isoformat(),'revision':REVIEW_VERSION,
  'code_sha256':code,'actual_local_inference':True,'scope':'Authored development comparison, not independent or blind. Same local model and document calculation.',
  'v1_first_run_sha256':digest(first_run) if first_run.is_file() else None,
  'v1_first_run_provenance':('Local historical receipt retained.' if first_run.is_file()
   else 'Historical receipt is excluded from the source package; see docs/FRESH_TEST_RESULTS.md for the preserved first-run report.'),
  'packet_sha256':{name:digest(ROOT/f'data/{name}.json') for name in ['fresh_synthetic_tests','v2_neighbor_tests']},'cases':[]}
 groups=[('frozen-v1',json.loads((ROOT/'data/fresh_synthetic_tests.json').read_text())['cases']),
         ('v2-neighbors',json.loads((ROOT/'data/v2_neighbor_tests.json').read_text())['cases']),
         ('existing-examples',[{**c,'expected_ai_labels':REFERENCES[c['id']]} for c in EXAMPLES])]
 for group,cases in groups:
  for case in cases:
   payload={k:case[k] for k in ['resume_text','job_description','as_of_date']}
   entry={'group':group,'id':case['id'],'expected_ai_labels':case['expected_ai_labels']}
   calls=[];before=analyze(**payload)
   def recorded(path,body):
    call={'request':body};calls.append(call)
    response=local_request(path,body);call['response']=response;return response
   try:
    if 'expected_calculation' in case:
     entry['calculation_matches']={k:before[k] for k in case['expected_calculation']}==case['expected_calculation']
    value=review_with_model(payload,transport=recorded);labels=[r['relevance'] for r in value['roles']]
    entry.update(actual_ai_labels=labels,ai_labels_match=labels==case['expected_ai_labels'],output=value,totals_unchanged=analyze(**payload)==before)
   except (ModelError,InputError) as error:entry.update(error=str(error),reason=str(error.__cause__),ai_labels_match=False)
   entry['model_calls']=len(calls);entry['calls']=calls;entry['totals_unchanged']=analyze(**payload)==before
   receipt['cases'].append(entry);target.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
   print(json.dumps({k:v for k,v in entry.items() if k not in ['output','calls']}),flush=True)
 receipt['completed_at_utc']=datetime.now(timezone.utc).isoformat()
 receipt['summary']={group:{'cases':len(rows),'label_matches':sum(r['ai_labels_match'] for r in rows),
    'errors':sum('error' in r for r in rows),'model_calls':sum(r['model_calls'] for r in rows),
    'totals_unchanged':all(r.get('totals_unchanged',False) for r in rows)}
   for group in [g for g,_ in groups] for rows in [[r for r in receipt['cases'] if r['group']==group]]}
 assert code=={name:digest(ROOT/name) for name in code},'Review code changed during run.'
 target.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
 print(json.dumps({'receipt':str(target),'summary':receipt['summary']}),flush=True)
