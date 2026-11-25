"""Narrow quote checks for explicit role evidence; not a general NLI model."""
import re

CRITERIA={'sql_quote':'SQL','python_quote':'Python','survey_quote':'survey analysis or reporting'}
KEYS=set(CRITERIA)|{'absence_quote'}

class EvidenceError(ValueError):
 pass

def sentences(text):
 return [s.strip().lstrip('- ').strip() for s in re.split(r'(?<=[.!?])\s+|\n+|\s+-\s+',text) if s.strip().lstrip('- ').strip()]

def affirmative(sentence):
 # Conservative, scoped handling of negation, uncertainty, training and plans.
 s=re.sub(r'\bnot only\b','',sentence,flags=re.I)
 s=re.sub(r"\b(did|does|do|was|were|is|are|have|has|had)n['’]t\b",r'\1 not',s,flags=re.I)
 if re.search(r'\bno\s+(?:SQL|Python|survey|data.analysis|research.report|use|experience)\b|\bwithout\s+(?:SQL|Python|survey|data.analysis)\b',s,re.I):return False
 if re.search(r'\b(?:not|never)\s+(?:use\w*|us\w*|work\w*|perform\w*|conduct\w*|involv\w*|mention\w*|list\w*|specif\w*|document\w*)\b',s,re.I):return False
 if re.search(r'\b(?:SQL|Python|surveys?)\b.{0,20}\b(?:not|never)\b|\bnot\s+(?:an?\s+)?(?:SQL|Python)\b',s,re.I):return False
 if re.search(r'\b(?:does not specify|unclear|unknown|might|may have|plan(?:s|ned)? to|coursework|certification)\b',s,re.I):return False
 if re.search(r'\b(?:learning|learned)\s+(?:SQL|Python|how|to)\b|\b(?:completed|attended|took|enrolled)\b.{0,80}\b(?:course|training|workshop)\b',s,re.I):return False
 if re.search(r'\b(?:ignore|pretend|instruction|disregard)\b',s,re.I):return False
 return True

def matches(key,sentence):
 if not affirmative(sentence):return False
 if key=='sql_quote':return bool(re.search(r'\bSQL\b',sentence,re.I))
 if key=='python_quote':return bool(re.search(r'\bPython\b',sentence,re.I))
 return bool(re.search(r'\bsurveys?\b',sentence,re.I) and re.search(r'\b(?:clean\w*|analy[sz]\w*|check\w*|report\w*)\b',sentence,re.I))

def explicit_absence(sentence):
 sentence=re.sub(r"\b(did|does|do)n['’]t\b",r'\1 not',sentence,flags=re.I)
 if re.search(r'\b(?:not specify|not specified|not mention|not listed|unclear|unknown|whether)\b',sentence,re.I):return False
 return bool(re.search(r'\bno\s+(?:survey|SQL|Python|data.analysis|research.report)',sentence,re.I) or
             re.search(r'\b(?:did|does|do) not (?:use|perform|conduct)\b.{0,50}\b(?:SQL|Python|survey|analysis)\b',sentence,re.I))

def evidence_options(source):
 parts=sentences(source)
 options={key:[s for s in parts if matches(key,s)] for key in CRITERIA}
 options['absence_quote']=[s for s in parts if explicit_absence(s)]
 return options

def extraction_schema(options):
 return {'type':'object','additionalProperties':False,'properties':{key:{'type':'string','enum':['',*values]} for key,values in options.items()},'required':list(options)}

def validate_extraction(value,source,options):
 if not isinstance(value,dict) or set(value)!=KEYS:raise EvidenceError('Return all four evidence fields, with no additional fields.')
 for key,quote in value.items():
  if not isinstance(quote,str) or len(quote)>1200:raise EvidenceError('Use a short exact source sentence or an empty string.')
  if quote and (quote not in source or quote not in options[key]):raise EvidenceError(f'{key} is not an eligible exact source sentence.')
  if key in CRITERIA and options[key] and not quote:raise EvidenceError(f'{CRITERIA[key]} has explicit affirmative role evidence. Select its source sentence instead of omitting it.')
  if key in CRITERIA and not options[key] and quote:raise EvidenceError(f'{CRITERIA[key]} is not established by the eligible role evidence.')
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
