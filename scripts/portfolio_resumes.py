"""Wholly fictional resume content and presentation, independent of original files."""
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

ONE='''Avery Lane
Research & Data Analyst
Madison, WI | avery.lane@example.invalid

SUMMARY
Research analyst with four years of experience supporting survey studies, cleaning data and building recurring reports. Uses SQL and Python to turn inconsistent exports into reliable tables. Works closely with researchers to explain findings and resolve data questions before delivery.

SKILLS
SQL | Python (pandas, matplotlib) | Excel | Survey data cleaning | Descriptive statistics | Data visualization | Research reporting | Git

WORK EXPERIENCE
Survey Data Analyst, Cedarbridge Research Studio
Jun 2023 - Present
- Build SQL queries and Python workflows to clean survey data and prepare reports for quarterly research studies.
- Replaced a manual spreadsheet process with reusable validation scripts, reducing routine report preparation from two days to one.
- Check response IDs, missing values and survey routing before each reporting cycle; maintain a log of decisions for the project researcher.
- Prepare response summaries and charts for project meetings, with clear notes on sample size and changes in question wording.

Research Data Assistant, Fieldstone Insights Group
Jan 2022 - Jun 2023
- Used SQL and Python to clean survey records and prepare weekly research reports for a three-person study team.
- Reconciled exports from multiple study waves, resolved duplicate IDs and standardized response labels across files.
- Created a reporting template used across six projects and checked draft tables against the cleaned analysis dataset.
- Helped researchers prepare presentations and respond to questions about survey response patterns.

EDUCATION
BS, Psychology | Bellweather College
Graduated May 2021 | Coursework: research methods, statistics, psychological measurement

PROJECTS
Survey Quality Toolkit | Python, SQL
Built a small library of checks for duplicate records, missing responses and inconsistent coding, with a short guide and example datasets.
Community Survey Explorer | Python, matplotlib
Created a notebook to explore response patterns and compare summaries under different missing-data rules.
'''

TWO='''Morgan Reed
Senior Research & Survey Analyst
Portland, OR | morgan.reed@example.invalid

PROFILE
Research and survey analyst with seven years of experience across study coordination, data preparation and reporting. Builds repeatable workflows in SQL and Python and works with research teams to make results easier to use. Experienced in recurring survey programs, data-quality review and translating research questions into clear analytical plans.

TECHNICAL SKILLS
SQL | Python (pandas, NumPy, matplotlib) | Excel | Power BI | Git | Survey data management | Descriptive statistics | Questionnaire review | Research operations | Stakeholder reporting

WORK EXPERIENCE
Senior Survey Data Analyst, Alderwick Research Partners
Mar 2024 - Present
- Lead data preparation and reporting for a recurring survey program covering six study groups and approximately 12,000 responses per year.
- Use SQL and Python to clean survey data, investigate unexpected results and produce research reports for project leads.
- Rebuilt a set of manually updated tables as a versioned reporting workflow, shortening a typical reporting cycle from five working days to three.
- Work with researchers to define comparison groups, eligibility rules and missing-data treatment before analysis begins.
- Added checks for response routing, repeated IDs and changes to survey structure; document exceptions and discuss exclusions with the study lead.
- Present findings in monthly project reviews, including sample limitations and changes that affect comparisons between waves.
- Review analysis scripts with two colleagues and maintain worked examples for common joins, recodes and reporting calculations.

Survey Data Analyst, Morrowfield Insights
Jan 2021 - Mar 2024
- Used SQL and Python to clean survey data, check descriptive results and prepare research reports for workplace and learning studies.
- Combined survey exports with study reference tables and tracked unmatched records so join errors could be resolved before reporting.
- Developed reusable templates for response distributions, group summaries and year-over-year comparisons across eight projects.
- Built a Power BI report for project leads to review response counts and fieldwork progress without requesting a new spreadsheet each week.
- Helped onboard three analysts through walkthroughs, code reviews and a shared guide to the team's reporting conventions.

Research Coordinator, Brookmere Study Centre
Jun 2019 - Jan 2021
- Coordinated study appointments and maintained project schedules for four concurrent research projects.
- Prepared participant materials, tracked document versions and followed up with study leads on missing project information.
- Maintained recruitment and fieldwork trackers and prepared weekly status updates for the research team.
- Reviewed study instructions for clarity and recorded issues raised during pilot sessions for researchers to resolve.
- Organized meeting notes, tracked open decisions and prepared handoff materials when a project moved between coordinators.

EDUCATION
MS, Applied Psychology | Northmere Graduate College
Completed May 2023 | Part-time study alongside employment
Capstone: Comparing response patterns across repeated survey waves
BA, Psychology | Bellweather College
Completed May 2019 | Research methods, experimental design and statistics

SELECTED PROJECTS
Survey Reporting Pipeline | Python, SQL, Git
Developed an independent workflow for importing survey files, validating fields and producing repeatable summary tables. Included example data, a codebook and checks for common input errors.
Fieldwork Monitoring Dashboard | Power BI
Built a practice dashboard for reviewing response counts, completion patterns and differences across study groups. Documented metric definitions and the limits of each comparison.
Research Handoff Guide | Documentation
Created a worked example linking a research question, codebook, cleaning decisions and output tables so another analyst could reproduce the analysis.

'''

def build_examples():
 job=json.loads((ROOT/'data/synthetic_cases.json').read_text(encoding='utf-8'))['cases'][0]['job_description']
 rows=[]
 for name,text,style in [('full-resume-one-page',ONE,'modern'),('full-resume-two-page',TWO,'classic')]:
  rows.append({'id':name,'synthetic':True,'as_of_date':'2026-11-01','resume_text':text.strip(),
   'job_description':job,'display_style':style,
   'authored_from':'Wholly invented. All people, employers, schools, projects and accomplishment figures are fictional; no real resume or employer source used.'})
 (ROOT/'data/synthetic_portfolio_examples.json').write_text(json.dumps({'synthetic':True,'examples':rows},indent=2)+'\n',encoding='utf-8')
 print('Prepared two fictional resumes with natural date ranges and distinct layouts.')

def build_resume_pdf(path,text,style):
 """Use resume typography while retaining exact, inspectable text order."""
 from xml.sax.saxutils import escape
 from reportlab.platypus import SimpleDocTemplate,Paragraph,PageBreak
 from reportlab.lib.styles import ParagraphStyle
 from reportlab.lib.colors import HexColor
 from reportlab.pdfgen.canvas import Canvas
 from pypdf import PdfReader
 classic=style=='classic';bodyfont='Times-Roman' if classic else 'Helvetica'
 bold='Times-Bold' if classic else 'Helvetica-Bold';accent=HexColor('#263c4b') if classic else HexColor('#23584f')
 styles={
  'name':ParagraphStyle('name',fontName=bold,fontSize=25 if classic else 27,leading=30,textColor=accent,spaceAfter=2),
  'tagline':ParagraphStyle('tagline',fontName=bodyfont,fontSize=12,leading=15,textColor=HexColor('#333333'),spaceAfter=5),
  'contact':ParagraphStyle('contact',fontName=bodyfont,fontSize=9.5,leading=12,textColor=HexColor('#555555'),spaceAfter=12),
  'section':ParagraphStyle('section',fontName=bold,fontSize=10.5,leading=13,textColor=accent,spaceBefore=10,spaceAfter=6,keepWithNext=True),
  'body':ParagraphStyle('body',fontName=bodyfont,fontSize=10.3 if classic else 10,leading=13.6 if classic else 13.3,spaceAfter=5),
  'role':ParagraphStyle('role',fontName=bold,fontSize=11 if classic else 10.5,leading=14,spaceBefore=5,spaceAfter=2,keepWithNext=True),
  'date':ParagraphStyle('date',fontName=bodyfont,fontSize=9.5,leading=12,textColor=HexColor('#555555'),spaceAfter=5,keepWithNext=True),
  'bullet':ParagraphStyle('bullet',fontName=bodyfont,fontSize=10.3 if classic else 10,leading=13.6 if classic else 13.3,leftIndent=11,firstLineIndent=0,bulletIndent=0,spaceAfter=4 if classic else 3),
 }
 lines=[line.strip() for line in text.splitlines() if line.strip()];story=[];section=''
 sections={'SUMMARY','PROFILE','SKILLS','TECHNICAL SKILLS','WORK EXPERIENCE','EDUCATION','PROJECTS','SELECTED PROJECTS','PROFESSIONAL DEVELOPMENT'}
 for i,line in enumerate(lines):
  if i<3:key=['name','tagline','contact'][i]
  elif line in sections:key='section';section=line
  elif i+1<len(lines) and re.fullmatch(r'[A-Za-z]+ \d{4} - (?:[A-Za-z]+ \d{4}|Present)',lines[i+1]):key='role'
  elif re.fullmatch(r'[A-Za-z]+ \d{4} - (?:[A-Za-z]+ \d{4}|Present)',line):key='date'
  elif line.startswith('- '):key='bullet'
  elif ' | ' in line and line not in sections and (line.startswith(('BS,','BA,','MS,')) or section in {'PROJECTS','SELECTED PROJECTS'}):key='role'
  else:key='body'
  # Break at a role boundary, rather than stranding part of a role on page two.
  if classic and line=='Research Coordinator, Brookmere Study Centre':story.append(PageBreak())
  story.append(Paragraph(escape(line[2:] if key=='bullet' else line),styles[key],bulletText='\u2022' if key=='bullet' else None))
 def page_chrome(canvas,doc):
  canvas.saveState();canvas.setFont('Helvetica',7.2);canvas.setFillColor(HexColor('#666666'))
  canvas.drawString(46,24,'SYNTHETIC RESUME | All details and accomplishment figures are fictional | Page '+str(doc.page))
  canvas.setStrokeColor(accent);canvas.setLineWidth(.5);canvas.line(46,758,566,758);canvas.restoreState()
 class StableCanvas(Canvas):
  def __init__(self,*args,**kwargs):kwargs['invariant']=1;super().__init__(*args,**kwargs)
 doc=SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=46,rightMargin=46,topMargin=43,bottomMargin=45,
  title='Fictional resume example',author='Synthetic portfolio fixtures')
 doc.build(story,onFirstPage=page_chrome,onLaterPages=page_chrome,canvasmaker=StableCanvas)
 reader=PdfReader(path);extracted='\n'.join(p.extract_text() or '' for p in reader.pages)
 # pypdf represents the standard PDF bullet as a control character with core fonts.
 clean=[]
 for line in extracted.splitlines():
  if line.startswith('SYNTHETIC '):continue
  clean.append(line.lstrip('\u2022\x7f\x01 ').strip())
 expected=' '.join(text.replace('\n- ','\n').split())
 assert ' '.join('\n'.join(clean).split())==expected,'Styled PDF differs from the fictional source'
 return {'filename':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pages':len(reader.pages),'bytes':path.stat().st_size,'display_style':style}
