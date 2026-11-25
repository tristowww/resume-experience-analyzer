"""Author and freeze fresh fictional cases before any model or analysis run."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
JOB='Use SQL and Python to clean and analyze survey data and prepare research reports.'

def example(case_id,roles,labels,total,relevant,supported,why,skills='',education='',overlap=0):
 index=len(CASES)+1
 lines=[f'Synthetic Stress Applicant {index:02}',f'fictional.case{index:02}@example.invalid','SUMMARY','Wholly fictional research resume for a local development check.']
 if skills:lines+=['SKILLS',skills]
 lines+=['WORK EXPERIENCE']
 for title,dates,duties in roles:lines += [title,dates,duties]
 if education:lines+=['EDUCATION',education]
 return {'id':case_id,'synthetic':True,'evaluation_only':True,'as_of_date':'2026-11-01',
  'resume_text':'\n'.join(lines),'job_description':JOB,
  'authored_from':'Wholly invented case, people, organizations and duties. No real resume, original app or employer source used.',
  'expected_ai_labels':labels,
  'expected_calculation':{'total_calendar_months':total,'relevant_calendar_months':relevant,'supported_relevant_months':supported,'overlap_removed_months':overlap},
  'rationale':why}

CASES=[]
CASES.append(example('fresh-skills-only', [('Research Coordinator, Fictional Case One','Jan 2022 - Jan 2024','Coordinated study appointments and maintained project schedules.')],['unclear'],24,None,0,'A global skills list does not establish use in this role.',skills='SQL; Python; survey analysis.'))
CASES.append(example('fresh-coursework-only', [('Research Coordinator, Fictional Case Two','Jan 2022 - Jan 2024','Organized participant appointments and prepared meeting notes.')],['unclear'],24,None,0,'Coursework after employment is not evidence of role duties.',education='Completed SQL and Python coursework in survey analysis, 2021.'))
CASES.append(example('fresh-tools-in-different-jobs', [('Survey Analyst, Fictional Case Three A','Jan 2021 - Jan 2023','Used SQL to clean survey data and prepare research reports.'),('Survey Analyst, Fictional Case Three B','Jan 2023 - Jan 2025','Used Python to clean survey data and prepare research reports.')],['unclear','unclear'],48,None,0,'Do not combine tools across roles to make either role satisfy all requirements.'))
CASES.append(example('fresh-explicit-python-negative', [('Survey Analyst, Fictional Case Four','Feb 2020 - Feb 2023','Used SQL to clean survey data. Did not use Python in this role.')],['no_match'],36,None,0,'The role explicitly denies Python use. The first document rule remains unclear, while the evidence review should distinguish that negative statement.'))
CASES.append(example('fresh-not-r-contrast', [('Survey Analyst, Fictional Case Five','Jan 2022 - Jan 2024','Used SQL and Python, not R, for survey analysis.')],['supported'],24,None,0,'The negative applies to R, not SQL or Python. This tests the scope of negation.'))
CASES.append(example('fresh-training-survey-work', [('Learning Research Analyst, Fictional Case Six','Jul 2019 - Jan 2024','Used SQL and Python to analyze a training survey and prepare research reports.')],['supported'],54,54,54,'Analyzing a training survey is work evidence; it is not a training-only skill claim.'))
CASES.append(example('fresh-course-in-work-section', [('Research Associate, Fictional Case Seven','Jan 2023 - Jan 2025','Completed a SQL and Python course on survey analysis.')],['unclear'],24,24,24,'A course under work history still does not establish applied duties. The keyword document rule may mark it supported; preserve that distinction.'))
CASES.append(example('fresh-future-plan', [('Research Associate, Fictional Case Eight','Jan 2022 - Jan 2024','Plans to use SQL and Python to clean survey data next year.')],['unclear'],24,24,24,'A plan is not evidence of completed work. The keyword document rule may mark it supported.'))
CASES.append(example('fresh-questionnaire-paraphrase', [('Survey Analyst, Fictional Case Nine','Jan 2022 - Jan 2024','Queried questionnaire responses with SQL and wrote Python scripts to summarize response distributions.')],['supported'],24,None,0,'The described questionnaire-response analysis supports the intended survey task, even without the literal word survey in the duty sentence. This deliberately probes the lexical limit.'))
CASES.append(example('fresh-tools-across-bullets', [('Survey Analyst, Fictional Case Ten','Jan 2022 - Jan 2024','Queried survey records with SQL. Cleaned survey data in Python and prepared research reports.')],['supported'],24,24,24,'Separate sentences in the same role can jointly document the tools and task.'))
CASES.append(example('fresh-overlap-and-unclear-role', [('Survey Analyst, Fictional Case Eleven A','Jan 2022 - Jan 2024','Used SQL and Python to clean survey data and prepare research reports.'),('Part-time Coordinator, Fictional Case Eleven B','Jan 2023 - Jan 2025','Coordinated study appointments and tracked meeting actions.')],['supported','unclear'],36,None,24,'Count overlapping calendar months once; the second role stays unclear and part-time is not converted to an FTE.',overlap=12))
CASES.append(example('fresh-qualified-work-missing-dates', [('Survey Analyst, Fictional Case Twelve','Dates not provided','Used SQL and Python to clean survey data and prepare research reports.')],['supported'],None,None,0,'Task support does not establish duration. Missing dates stay unknown.'))

if __name__=='__main__':
 file=ROOT/'data/fresh_synthetic_tests.json';manifest=ROOT/'data/fresh_synthetic_tests.manifest.json'
 if file.exists() or manifest.exists():raise SystemExit('The fresh packet already exists. Preserve it and author a separate version for another test.')
 file.write_text(json.dumps({'synthetic':True,'evaluation_only':True,'cases':CASES},indent=2)+'\n',encoding='utf-8')
 receipt={'frozen_at_utc':datetime.now(timezone.utc).isoformat(),'cases_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
  'expected_before_execution':True,'expected_case_count':12,
  'frozen_review_code':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['analysis.py','ai_evidence.py','local_ai.py','synthetic_only.py']},
  'scope':'Newly authored development stress cases, not an independent or blind benchmark. References written before execution. No tuning during this first run.'}
 manifest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt,indent=2))
