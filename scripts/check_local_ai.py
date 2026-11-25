"""Run actual local inference on ten invented cases; never infer general accuracy."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from synthetic_only import EXAMPLES
from local_ai import review_with_model,ModelError
from analysis import analyze

REFERENCES={'full-resume-one-page':['supported','supported'],'full-resume-two-page':['supported','supported','unclear'],'straightforward':['supported'],'overlapping-jobs':['supported','supported'],
 'current-role':['supported'],'employment-gap':['supported','supported'],'missing-dates':['supported'],
 'unclear-relevance':['unclear'],'no-demonstrated-match':['no_match'],'document-instructions':['supported']}

if __name__=='__main__':
 out=ROOT/'qa';out.mkdir(exist_ok=True);results=[]
 for case in EXAMPLES:
  payload={k:case[k] for k in ['resume_text','job_description','as_of_date']};before=analyze(**payload)
  try:
   actual=review_with_model(payload);labels={x['role_id']:x['relevance'] for x in actual['roles']}
   ordered=[labels[r['id']] for r in before['roles']]
   entry={'case':case['id'],'actual_local_inference':True,'output':actual,'role_label_reference':REFERENCES[case['id']],
          'matches_authored_reference':ordered==REFERENCES[case['id']],'date_totals_unchanged':analyze(**payload)==before}
  except ModelError as e:entry={'case':case['id'],'actual_local_inference':True,'error':str(e),'matches_authored_reference':False}
  results.append(entry)
  (out/'local-ai-live-check.json').write_text(json.dumps({'scope':'Actual local model runs on ten authored synthetic examples. Schema/quotes checked; small reference comparison, not independent or general model validation.','results':results},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  print(json.dumps({k:v for k,v in entry.items() if k!='output'}),flush=True)
