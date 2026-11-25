"""Add the two authored demo PDFs/pages without rewriting existing artifacts."""
from pathlib import Path
import hashlib,json
import pypdfium2 as pdfium
from portfolio_resumes import build_resume_pdf

ROOT=Path(__file__).resolve().parents[1]

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

if __name__=='__main__':
 pdf_path=ROOT/'data/pdfs/manifest.json';page_path=ROOT/'data/pdf-previews/manifest.json'
 pdfs=json.loads(pdf_path.read_text(encoding='utf-8'));previews=json.loads(page_path.read_text(encoding='utf-8'))
 original_files={ROOT/'data/pdfs'/r['filename']:r['sha256'] for r in pdfs['files']}
 original_files.update({ROOT/'data/pdf-previews'/p['filename']:p['sha256'] for r in previews['resumes'] for p in r['pages']})
 assert all(digest(p)==h for p,h in original_files.items()),'An existing artifact differs from its manifest.'
 for case in json.loads((ROOT/'data/wording_demo_examples.json').read_text(encoding='utf-8'))['examples']:
  assert case['synthetic'] and '@example.invalid' in case['resume_text']
  old=next((r for r in pdfs['files'] if r['case_id']==case['id']),None)
  if old:
   assert any(r['case_id']==case['id'] for r in previews['resumes']),'Demo PDF has no registered preview.'
   continue
  path=ROOT/'data/pdfs'/(case['id']+'.pdf');assert not path.exists(),'Existing unregistered PDF was left untouched.'
  row=build_resume_pdf(path,case['resume_text'],case['display_style']);row.update(kind='resume',case_id=case['id'])
  assert row['pages']==1,'Keep each new demo resume on one page.'
  pages=[]
  with pdfium.PdfDocument(path) as doc:
   for index in range(len(doc)):
    name=f"{case['id']}-{index+1}.png";target=ROOT/'data/pdf-previews'/name
    assert not target.exists(),'Existing unregistered preview was left untouched.'
    page=doc[index];bitmap=page.render(scale=2);image=bitmap.to_pil();image.save(target)
    pages.append({'filename':name,'page':index+1,'width':image.width,'height':image.height,'sha256':digest(target)})
    image.close();bitmap.close();page.close()
  pdfs['files'].append(row);previews['resumes'].append({'case_id':case['id'],'source_pdf_sha256':row['sha256'],'pages':pages})
  print(json.dumps({'added':row['filename'],'pages':row['pages'],'sha256':row['sha256']}))
 assert all(digest(p)==h for p,h in original_files.items()),'An existing artifact changed.'
 pdfs['origin']='Twelve wholly invented JSON examples. Two new wording demos added separately; earlier PDFs preserved. No original PDFs read or copied.'
 pdf_path.write_text(json.dumps(pdfs,indent=2)+'\n',encoding='utf-8')
 page_path.write_text(json.dumps(previews,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'pdf_files':len(pdfs['files']),'resume_previews':len(previews['resumes']),'existing_artifacts_unchanged':len(original_files)}))
