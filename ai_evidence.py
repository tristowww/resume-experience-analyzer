"""Narrow quote checks for explicit role evidence; not a general NLI model."""
import re

CRITERIA={'sql_quote':'SQL','python_quote':'Python','survey_quote':'survey analysis or reporting'}
KEYS=set(CRITERIA)|{'absence_quote'}

class EvidenceError(ValueError):
 pass

def sentences(text):
 return [s.strip().lstrip('- ').strip() for s in re.split(r'(?<=[.!?])\s+|\n+|\s+-\s+',text) if s.strip().lstrip('- ').strip()]

def normalized(sentence):
 s=re.sub(r'\bnot only\b','',sentence,flags=re.I)
 s=re.sub(r"\b(did|does|do|was|were|is|are|have|has|had)n['’]t\b",r'\1 not',s,flags=re.I)
 return re.sub(r'\brather than\b','not',s,flags=re.I)

def work_claim(s):
 # These narrow exclusions stay conservative; no inference from study or plans.
 if re.search(r'\b(?:does not specify|unclear|unknown|might|may have|plan(?:s|ned)? to|coursework|certification)\b',s,re.I):return False
 if re.search(r'\b(?:learning|learned)\s+(?:SQL|Python|how|to)\b|\b(?:completed|attended|took|enrolled)\b.{0,80}\b(?:course|training|workshop)\b',s,re.I):return False
 if re.search(r'\b(?:not specify|not specified|not mention|not mentioned|not listed|not documented|whether)\b',s,re.I):return False
 if re.search(r'\b(?:ignore|pretend|instruction|disregard)\b',s,re.I):return False
 return True

def scoped_parts(sentence):
 """Separate limited negative spans; return exact original sentences elsewhere.

 This is a lexical guard, not general language understanding. A contrast about R
 must not erase SQL/Python. A negative predicate or list must still exclude the
 required tool/task it governs. Keep clause boundaries for the task-word check.
 """
 s=normalized(sentence)
 if not work_claim(s):return [],[]
 positive=[];negative=[]
 for clause in re.split(r';|\bbut\b|\bhowever\b',s,flags=re.I):
  def remove(match):
   negative.append(match.group());return ' '
  # Backward scope: 'SQL was not used' must not leave SQL as positive evidence.
  clause=re.sub(r'\b(?:SQL|Python|(?:survey|questionnaire)[^,;]{0,35}?)\s+(?:(?:was|were|is|are)\s+)?(?:not|never)\s+(?:used?|analy[sz]\w*|perform\w*|conduct\w*)\b[^,;]*',remove,clause,flags=re.I)
  # 'No A, B or C duties' governs the whole comma-separated list.
  if re.match(r'^\s*(?:no|without)\b',clause,re.I):
   negative.append(clause);continue
  # A directly contrasted tool has bounded scope, even before 'for analysis'.
  clause=re.sub(r'\b(?:not|without)\s+(?:an?\s+)?(?:SQL|Python|R|Excel)\b',remove,clause,flags=re.I)
  clause=re.sub(r'\b(?:no|without|not|never)\b[^,;]*',remove,clause,flags=re.I)
  positive.append(clause)
 return positive,negative

def affirmative(sentence):
 return bool(scoped_parts(sentence)[0])

def task_evidence(text):
 verb=re.search(r'\b(?:clean\w*|analy[sz]\w*|check\w*|report\w*|quer\w*|summari[sz]\w*|tabulat\w*|aggregat\w*|recod\w*)\b',text,re.I)
 survey=re.search(r'\bsurveys?\b',text,re.I)
 questionnaire=(re.search(r'\bquestionnaires?\b',text,re.I) and
                re.search(r'\b(?:responses?|data|results?|records?|distributions?)\b',text,re.I))
 return bool(verb and (survey or questionnaire))

def matches(key,sentence):
 positive,_=scoped_parts(sentence)
 if key=='sql_quote':return any(re.search(r'\bSQL\b',s,re.I) for s in positive)
 if key=='python_quote':return any(re.search(r'\bPython\b',s,re.I) for s in positive)
 return any(task_evidence(s) for s in positive)

def explicit_absence(sentence):
 _,negative=scoped_parts(sentence)
 return any(re.search(r'\b(?:SQL|Python|surveys?|questionnaires?|data.analysis|research.report)\b',s,re.I) for s in negative)

def evidence_options(source):
 parts=sentences(source)
 options={key:[s for s in parts if matches(key,s)] for key in CRITERIA}
 options['absence_quote']=[s for s in parts if explicit_absence(s)]
 return options

def extraction_schema(options):
 # Match the existing validation contract: choose evidence when it exists.
 # The model still selects among exact eligible sentences, never expected labels.
 return {'type':'object','additionalProperties':False,'properties':{key:{'type':'string','enum':values or ['']} for key,values in options.items()},'required':list(options)}

def validate_extraction(value,source,options):
 if not isinstance(value,dict) or set(value)!=KEYS:raise EvidenceError('Return all four evidence fields, with no additional fields.')
 for key,quote in value.items():
  if not isinstance(quote,str) or len(quote)>1200:raise EvidenceError('Use a short exact source sentence or an empty string.')
  if quote and (quote not in source or quote not in options[key]):raise EvidenceError(f'{key} is not an eligible exact source sentence.')
  if key in CRITERIA and options[key] and not quote:raise EvidenceError(f'{CRITERIA[key]} has explicit affirmative role evidence. Select its source sentence instead of omitting it.')
  if key in CRITERIA and not options[key] and quote:raise EvidenceError(f'{CRITERIA[key]} is not established by the eligible role evidence.')
  if key=='absence_quote' and options[key] and not quote:raise EvidenceError('Select the explicit negative source sentence instead of omitting it.')
 if value['absence_quote'] and all(value[key] for key in CRITERIA):raise EvidenceError('The role has both positive and negative evidence. Do not produce a categorical label.')
 return value

def compose_role(role,value):
 documented=[key for key in CRITERIA if value[key]]
 if len(documented)==3:
  label='supported';explanation='This role explicitly documents SQL, Python and survey-analysis or reporting tasks.'
 elif value['absence_quote']:
  label='no_match';explanation='The role explicitly states that part of this requirement is absent. Check the quoted statement.'
 else:
  label='unclear';missing=', '.join(CRITERIA[key] for key in CRITERIA if not value[key])
  explanation=f'The verified role evidence does not establish {missing}. This is uncertainty about this role, not a claim that the resume lacks those skills.'
 quote=(value['absence_quote'] if label=='no_match' else value['survey_quote'] or value['sql_quote'] or value['python_quote'])
 return {'role_id':role['id'],'relevance':label,'evidence_quote':quote,'explanation':explanation}

def displayed_evidence(value):
 return [{'criterion':name,'status':'explicit_evidence' if value[key] else 'not_established','quote':value[key]} for key,name in CRITERIA.items()]
