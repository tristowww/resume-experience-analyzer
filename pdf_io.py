"""Read allowlisted synthetic PDFs in memory; reject other bytes before parsing."""
import base64
import binascii
import hashlib
import io
import json
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from analysis import InputError,MAX_TEXT
from synthetic_only import ROOT,BROWSER_EXAMPLES,normalize

MAX_PDF_BYTES=524288

def entries():
 return json.loads((ROOT/'data/pdfs/manifest.json').read_text())['files']

def extract_text(data):
 if not data.startswith(b'%PDF-'):raise InputError('That file isn’t a readable PDF.')
 try:
  reader=PdfReader(io.BytesIO(data),strict=True)
  if reader.is_encrypted:raise InputError('This demo doesn’t read encrypted PDFs. Use an invented sample PDF instead.')
  if not 1<=len(reader.pages)<=3:raise InputError('Use a PDF with one to three pages.')
  text='\n'.join(p.extract_text() or '' for p in reader.pages)
 except InputError:raise
 except (PdfReadError,ValueError,TypeError,KeyError,IndexError) as e:raise InputError('I couldn’t read that PDF. Try one of the invented sample PDFs.') from e
 if not text.strip():raise InputError('This PDF has no readable text. This demo doesn’t run OCR on scanned pages.')
 if len(text)>MAX_TEXT+500:raise InputError('This PDF contains more text than the example limit.')
 return text

def read_synthetic_pdf(encoded,kind):
 if kind not in {'resume','job'}:raise InputError('Choose a resume PDF or a job-description PDF.')
 if not isinstance(encoded,str) or len(encoded)>4*((MAX_PDF_BYTES+2)//3):raise InputError('Use a sample PDF under 512 KiB.')
 try:data=base64.b64decode(encoded,validate=True)
 except (ValueError,binascii.Error) as e:raise InputError('I couldn’t read that upload. Choose a sample PDF again.') from e
 if not data or len(data)>MAX_PDF_BYTES:raise InputError('Use a sample PDF under 512 KiB.')
 digest=hashlib.sha256(data).hexdigest()
 entry=next((x for x in entries() if x['kind']==kind and x['sha256']==digest),None)
 if entry is None:raise InputError('This upload isn’t one of the bundled invented PDFs. Download a sample below and upload that file. Other resumes stay out of this demo.')
 text=extract_text(data)
 lines=text.splitlines();lines=[line for line in lines if not line.startswith('SYNTHETIC ')]
 case=next(c for c in BROWSER_EXAMPLES if c['id']==entry['case_id'])
 expected=case['resume_text'] if kind=='resume' else case['job_description']
 def without_bullets(value):
  return '\n'.join(line[2:] if line.startswith('- ') else line.lstrip('\u2022\x7f\x01 ') for line in value.splitlines())
 if normalize(without_bullets('\n'.join(lines)))!=normalize(without_bullets(expected)):raise InputError('The PDF text doesn’t match its invented example. It hasn’t been loaded.')
 return {'case_id':case['id'],'kind':kind,'text':expected,'filename':entry['filename'],'pages':entry['pages'],
         'sha256':digest,'synthetic_verified':True,'method':'PDF bytes allowlisted before parsing; extracted text matched to the invented fixture; original line layout restored.'}
