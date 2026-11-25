"""Render only registered synthetic resume PDFs, locally and sequentially."""
from pathlib import Path
import hashlib,json
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]

if __name__=='__main__':
 folder=ROOT/'data/pdf-previews';folder.mkdir(exist_ok=True);rows=[]
 for entry in json.loads((ROOT/'data/pdfs/manifest.json').read_text())['files']:
  if entry['kind']!='resume':continue
  source=ROOT/'data/pdfs'/entry['filename']
  assert hashlib.sha256(source.read_bytes()).hexdigest()==entry['sha256'],'Regenerate the synthetic PDF manifest first.'
  pages=[]
  with pdfium.PdfDocument(source) as doc:
   assert len(doc)==entry['pages']
   for index in range(len(doc)):
    page=doc[index];bitmap=page.render(scale=2);name=f"{entry['case_id']}-{index+1}.png"
    image=bitmap.to_pil();image.save(folder/name)
    pages.append({'filename':name,'page':index+1,'width':image.width,'height':image.height,
                  'sha256':hashlib.sha256((folder/name).read_bytes()).hexdigest()})
    image.close();bitmap.close();page.close()
  rows.append({'case_id':entry['case_id'],'source_pdf_sha256':entry['sha256'],'pages':pages})
 (folder/'manifest.json').write_text(json.dumps({'synthetic':True,'renderer':'pypdfium2 5.13.0, scale 2, local build only','resumes':rows},indent=2)+'\n')
 print(f'Rendered {sum(len(r["pages"]) for r in rows)} pages from {len(rows)} registered synthetic resume PDFs.')
