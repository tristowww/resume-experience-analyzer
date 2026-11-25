"""Generate PDFs only from the already authored invented examples."""
from pathlib import Path
import json,hashlib,textwrap
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from pypdf import PdfReader
from portfolio_resumes import build_resume_pdf

ROOT=Path(__file__).resolve().parents[1]

def build(path,text,kind):
 c=Canvas(str(path),pagesize=(595,842),invariant=1)
 c.setTitle('Invented '+kind+' example');c.setAuthor('Resume Experience Analyzer synthetic fixtures')
 c.setStrokeColor(HexColor('#123E35'));c.setLineWidth(2);c.line(48,792,547,792)
 c.setFillColor(HexColor('#245A60'));c.setFont('Helvetica',9)
 c.drawString(48,767,'SYNTHETIC '+kind.upper()+' | All details are invented')
 y=730;pages=1
 for index,line in enumerate(text.splitlines()):
  heading=line.isupper() or (index==0 and kind=='resume')
  size=17 if index==0 and kind=='resume' else 10 if heading else 9.5
  c.setFont('Helvetica-Bold' if heading else 'Helvetica',size);c.setFillColor(HexColor('#123E35') if heading else HexColor('#202C29'))
  font='Helvetica-Bold' if heading else 'Helvetica'
  pieces=[];current=''
  for word in line.split():
   trial=(current+' '+word).strip()
   if stringWidth(trial,font,size)>499 and current:pieces.append(current);current=word
   else:current=trial
  pieces.append(current)
  for piece in pieces:
   if y<65:
    c.showPage();pages+=1;c.setFillColor(HexColor('#245A60'));c.setFont('Helvetica',9)
    c.drawString(48,795,'SYNTHETIC '+kind.upper()+' | All details are invented');y=765
   c.setFont(font,size);c.setFillColor(HexColor('#123E35') if heading else HexColor('#202C29'))
   assert stringWidth(piece,font,size)<=499,'Example text exceeds page width'
   c.drawString(48,y,piece);y-=12.5 if size<17 else 23
  y-=5 if heading else 1.5
 c.save()
 extracted='\n'.join(page.extract_text() for page in PdfReader(path).pages)
 lines=extracted.splitlines();assert lines[0].startswith('SYNTHETIC ')
 actual=' '.join('\n'.join(line for line in lines if not line.startswith('SYNTHETIC ')).split())
 assert actual==' '.join(text.split()),'Generated PDF text differs from invented fixture'
 return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'filename':path.name,'pages':pages,'bytes':path.stat().st_size}

if __name__=='__main__':
 folder=ROOT/'data/pdfs';folder.mkdir(exist_ok=True)
 examples=json.loads((ROOT/'data/synthetic_portfolio_examples.json').read_text())['examples']+json.loads((ROOT/'data/synthetic_cases.json').read_text())['cases']+json.loads((ROOT/'data/wording_demo_examples.json').read_text(encoding='utf-8'))['examples'];rows=[]
 for case in examples:
  path=folder/(case['id']+'.pdf')
  row=build_resume_pdf(path,case['resume_text'],case['display_style']) if case.get('display_style') else build(path,case['resume_text'],'resume')
  row.update(kind='resume',case_id=case['id']);rows.append(row)
 row=build(folder/'survey-analyst-job.pdf',examples[0]['job_description'],'job description');row.update(kind='job',case_id=examples[0]['id']);rows.append(row)
 (folder/'manifest.json').write_text(json.dumps({'synthetic':True,'origin':'Generated from twelve wholly invented JSON examples; original PDFs were not read or copied.','files':rows},indent=2)+'\n')
 print(json.dumps([{'file':r['filename'],'pages':r['pages']} for r in rows]))
