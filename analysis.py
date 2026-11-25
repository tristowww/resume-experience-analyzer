"""Transparent extraction and calendar-month accounting for invented examples."""
import hashlib
import json
import re
from datetime import date

MAX_TEXT = 16000
MONTH_NAMES = ['January','February','March','April','May','June','July','August','September','October','November','December']
MONTH_NUMBER = {label.lower():i for i,name in enumerate(MONTH_NAMES,1) for label in [name,name[:3]]}
MONTH_NUMBER['sept']=9
MONTH_WORD = '(?:'+'|'.join(sorted(MONTH_NUMBER,key=len,reverse=True))+')'
DATE_TOKEN = r'(?:\d{4}-\d{2}(?:-\d{2})?|' + MONTH_WORD + r'\s+\d{4})'
DATE_RANGE = re.compile(r'^('+DATE_TOKEN+r')\s*(?:to|–|—|-)\s*('+DATE_TOKEN+r'|Present)$',re.I)
HEADERS = {'WORK EXPERIENCE', 'WORK', 'EXPERIENCE'}
STOP = {'EDUCATION', 'PROJECTS', 'DOCUMENT NOTE', 'SKILLS', 'REFERENCES'}
STATUS = {'supported', 'unclear', 'no_match'}


class InputError(ValueError):
    pass


def month_index(value):
    if not isinstance(value, str):
        raise InputError('Use a date in YYYY-MM or YYYY-MM-01 format.')
    try:
        parsed = date.fromisoformat(value + '-01' if len(value) == 7 else value)
    except ValueError as error:
        raise InputError('Use a valid date in YYYY-MM or YYYY-MM-01 format.') from error
    if parsed.day != 1:
        raise InputError('This example counts whole calendar months. Use the first day of the month.')
    return parsed.year * 12 + parsed.month - 1


def month_label(index):
    return f'{index // 12:04}-{index % 12 + 1:02}'


def role_month_index(value):
    if value[:1].isalpha():
        name,year=value.split()
        return month_index(f'{int(year):04}-{MONTH_NUMBER[name.lower()]:02}')
    return month_index(value)


def union_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if end < start:
            raise InputError('A role ends before it starts. Check its dates.')
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(end, merged[-1][1])
        else:
            merged.append([start, end])
    return merged


def duration(intervals):
    return sum(end - start for start, end in union_intervals(intervals))


def relevance(duties):
    """Narrow stated task rule, not a learned or general-purpose relevance model."""
    sentences = re.split(r'(?<=[.!?])\s+|\n+', duties)
    positive = [s for s in sentences if not re.search(r'\b(no|not|never|without|ignore)\b', s, re.I)]
    evidence = ' '.join(positive)
    tools = all(re.search(r'\b' + tool + r'\b', evidence, re.I) for tool in ['SQL', 'Python'])
    survey = re.search(r'\bsurveys?\b', evidence, re.I)
    activity = re.search(r'\b(clean\w*|analy[sz]\w*|check\w*|report\w*)\b', evidence, re.I)
    if tools and survey and activity:
        return 'supported', evidence, 'The listed tasks explicitly mention SQL, Python and survey analysis or reporting.'
    if re.search(r'\bno (survey data|.*analysis.*duties)', duties, re.I):
        return 'no_match', duties, 'The listed work explicitly says the defined analysis tasks are absent.'
    return 'unclear', duties, 'The listed tasks do not establish all parts of this example’s analysis requirement.'


def extract_roles(text, as_of):
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    start = next((i + 1 for i, s in enumerate(lines) if s.upper() in HEADERS), None)
    if start is None:
        raise InputError('Add a WORK EXPERIENCE section so I can tell which entries are jobs.')
    section = []
    for line in lines[start:]:
        if line.upper() in STOP:
            break
        section.append(line)
    starts = [i for i in range(len(section) - 1)
              if DATE_RANGE.fullmatch(section[i + 1]) or section[i + 1].lower().startswith('dates not provided')]
    if not starts or starts[0] != 0:
        raise InputError('I couldn’t read the job dates. Put dates below each role, such as Jun 2023 - Present or 2022-01 to 2023-06. Missing dates can say Dates not provided.')
    roles = []
    for n, i in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(section)
        title, date_text = section[i:i + 2]
        duties = ' '.join(section[i + 2:end])
        match = DATE_RANGE.fullmatch(date_text)
        issue = None
        interval = None
        if match:
            try:
                first = role_month_index(match[1])
                last = as_of if match[2].lower() == 'present' else role_month_index(match[2])
                if last < first:
                    raise InputError('The end date is before the start date.')
                if first > as_of or last > as_of:
                    raise InputError('A date is later than the reference month. Check the dates or reference month.')
                interval = [first, last]
            except InputError as error:
                issue = str(error)
        else:
            issue = 'The resume doesn’t provide dates for this role.'
        decision, evidence, explanation = relevance(duties)
        roles.append({'id': f'role-{n + 1}', 'title': title, 'date_text': date_text,
                      'start': month_label(interval[0]) if interval else None,
                      'end': month_label(interval[1]) if interval else None,
                      'months': interval[1] - interval[0] if interval else None,
                      'date_issue': issue, 'relevance': decision, 'rule_relevance': decision, 'evidence': evidence, 'source_evidence': duties,
                      'explanation': explanation, 'review_note': '', 'decision_source': 'document rule',
                      '_interval': interval})
    return roles


def analyze(resume_text, job_description, as_of_date, reviews=None):
    if not isinstance(resume_text, str) or not resume_text.strip():
        raise InputError('Choose an example or add an invented resume first.')
    if not isinstance(job_description, str) or not job_description.strip():
        raise InputError('The example needs a job description.')
    if len(resume_text) > MAX_TEXT or len(job_description) > MAX_TEXT:
        raise InputError('Keep each text under 16,000 characters.')
    # This synthetic edition makes no claim to understand arbitrary job descriptions.
    if not all(re.search(r'\b' + term + r'\b', job_description, re.I) for term in ['SQL', 'Python', 'survey']):
        raise InputError('This edition supports the stated SQL/Python survey-analysis requirement. Other requirements need their own evidence rules.')
    as_of = month_index(as_of_date)
    roles = extract_roles(resume_text, as_of)
    reviews = {} if reviews is None else reviews
    if not isinstance(reviews, dict) or set(reviews) - {r['id'] for r in roles}:
        raise InputError('A review refers to a role that isn’t in this resume. Analyze the current inputs again.')
    for role in roles:
        if role['id'] in reviews:
            review = reviews[role['id']]
            if not isinstance(review, dict) or review.get('decision') not in STATUS:
                raise InputError('Choose Supported, Needs a closer look or No documented match.')
            note = review.get('note', '')
            if not isinstance(note, str) or not note.strip() or len(note) > 1000:
                raise InputError('Add a short evidence note for each decision you change (up to 1,000 characters).')
            role.update(relevance=review['decision'], review_note=note.strip(), decision_source='your review')
    known = [r['_interval'] for r in roles if r['_interval'] is not None]
    supported = [r['_interval'] for r in roles if r['relevance'] == 'supported' and r['_interval'] is not None]
    unknown_dates = any(r['date_issue'] for r in roles)
    unknown_relevance = any(r['relevance'] == 'unclear' or
                            (r['date_issue'] and r['relevance'] != 'no_match') for r in roles)
    total = None if unknown_dates else duration(known)
    relevant = None if unknown_relevance else duration(supported)
    status = 'needs_review' if total is None or relevant is None else ('no_demonstrated_match' if relevant == 0 else 'complete')
    naive_sum = sum(r['months'] for r in roles if r['months'] is not None)
    result = {'status': status, 'as_of_date': as_of_date, 'total_calendar_months': total,
              'relevant_calendar_months': relevant, 'known_total_months': duration(known),
              'supported_relevant_months': duration(supported), 'overlap_removed_months': naive_sum - duration(known),
              'counted_intervals': [{'start': month_label(s), 'end': month_label(e), 'months': e - s}
                                    for s, e in union_intervals(known)],
              'roles': [{k: v for k, v in r.items() if k != '_interval'} for r in roles],
              'method': 'Calendar months, inclusive start and exclusive end. Overlapping jobs count once; gaps do not count. This is not an FTE estimate.',
              'relevance_rule': 'Explicit SQL + Python + survey analysis/reporting in listed duties; otherwise review the evidence. This narrow rule has not been validated for hiring.',
              'mode': 'Local rules and date arithmetic. No model or API calls.',
              'synthetic': True}
    result['input_id'] = hashlib.sha256(json.dumps([resume_text, job_description, as_of_date, reviews], sort_keys=True).encode()).hexdigest()[:16]
    return result


def explain(result, question):
    if not isinstance(question, str) or not question.strip() or len(question) > 500:
        raise InputError('Ask a short question about totals, relevance, overlaps or missing dates.')
    query = question.lower()
    if 'overlap' in query or 'counted twice' in query:
        count = result['overlap_removed_months']
        return f'I combined the dated roles before adding them up. That removes {count} overlapping month(s). A month worked in two jobs still counts as one calendar month.'
    if 'missing' in query or 'date' in query or 'present' in query:
        issues = [r for r in result['roles'] if r['date_issue']]
        if issues:
            return 'These roles need date information: ' + '; '.join(f"{r['title']}: {r['date_issue']}" for r in issues) + ' I haven’t treated missing time as zero.'
        return f"All listed job dates were read. Present uses {result['as_of_date']}; starts count and end boundaries do not. The inputs use whole-month boundaries."
    if 'relevan' in query or 'closer' in query or 'review' in query:
        return 'For this example, I look for explicit SQL, Python and survey-analysis tasks. ' + ' '.join(f"{r['title']}: {r['relevance'].replace('_', ' ')} ({r['decision_source']})." for r in result['roles']) + ' You can change a decision with an evidence note. That is your review, not a model judgment.'
    if 'total' in query or 'month' in query or 'experience' in query:
        total = result['total_calendar_months']
        amount = f'{total} total calendar months' if total is not None else f"{result['known_total_months']} months from the dated roles, with more time unresolved"
        return f"The listed jobs support {amount}. I merge overlapping intervals and leave gaps out. Education and projects do not add employment time. Open the role evidence to check what went into the calculation."
    return 'I can explain the total, relevance decisions, overlapping jobs or missing dates. Choose one of those questions below. This local helper doesn’t use a language model.'
