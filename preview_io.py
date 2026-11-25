"""Serve hash-verified page images of the bundled synthetic PDFs only."""
from pathlib import Path
import hashlib,json
from analysis import InputError
from pdf_io import entries

ROOT=Path(__file__).resolve().parent

def preview_for_case(case_id):
 source=next((r for r in entries() if r['kind']=='resume' and r['case_id']==case_id),None)
 if source is None:raise InputError('That resume is not a bundled synthetic example.')
 try:
  manifest=json.loads((ROOT/'data/pdf-previews/manifest.json').read_text())
  row=next((r for r in manifest['resumes'] if r['case_id']==case_id),None)
  digest=hashlib.sha256((ROOT/'data/pdfs'/source['filename']).read_bytes()).hexdigest()
  if not row or row['source_pdf_sha256']!=source['sha256'] or digest!=source['sha256']:
   raise InputError('This PDF preview needs to be rebuilt. The analysis is still available.')
  if len(row['pages'])!=source['pages']:raise InputError('This PDF preview is incomplete. Rebuild the local previews.')
  return {'case_id':case_id,'synthetic':True,'pdf_url':'/api/pdf-file/'+source['filename'],
          'source_pdf_sha256':digest,'pages':[dict(p,url='/api/preview-image/'+p['filename']) for p in row['pages']]}
 except (OSError,ValueError,KeyError,TypeError) as e:
  raise InputError('The local PDF preview is unavailable. Download the synthetic PDF to inspect it.') from e

def preview_image(filename):
 # Exact registered basenames only; never use a user-provided path for file access.
 manifest=json.loads((ROOT/'data/pdf-previews/manifest.json').read_text())
 for source in manifest['resumes']:
  for listed in source['pages']:
   if listed['filename']==filename:
    preview=preview_for_case(source['case_id'])
    page=next(p for p in preview['pages'] if p['filename']==filename)
    path=Path(page['filename'])
    if path.name!=page['filename']:raise InputError('Invalid preview filename.')
    data=(ROOT/'data/pdf-previews'/path.name).read_bytes()
    if hashlib.sha256(data).hexdigest()!=page['sha256']:raise InputError('This page image has changed. Rebuild the local PDF previews.')
    return data
 raise InputError('That page is not part of a bundled synthetic PDF.')
