"""Download pinned official runtime/weights locally; no credentials or resume data."""
from pathlib import Path
from urllib.request import urlopen
import hashlib,json,os,zipfile

ROOT=Path(os.environ['LOCALAPPDATA'])/'ResumeExperienceAnalyzer'/'model'
ASSETS=[
 ('llama-runtime.zip','https://github.com/ggml-org/llama.cpp/releases/download/b12375/llama-b12375-bin-win-cpu-x64.zip','3aa7046f1b310c404418625d4e7e7b057c2d0e0eef5557925561381373d8f026'),
 ('qwen2.5-1.5b-instruct-q4_k_m.gguf','https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf','6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'),
]

def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()

if __name__=='__main__':
 ROOT.mkdir(parents=True,exist_ok=True)
 for name,url,expected in ASSETS:
  path=ROOT/name
  if path.exists():
   assert digest(path)==expected,'Existing asset differs; inspect without overwriting.'
  else:
   partial=path.with_suffix(path.suffix+'.partial');h=hashlib.sha256();total=0;last=-1
   with urlopen(url,timeout=60) as source,partial.open('wb') as out:
    size=int(source.headers.get('Content-Length','0'))
    while True:
     block=source.read(4*1024*1024)
     if not block:break
     out.write(block);h.update(block);total+=len(block)
     mark=total//(128*1024*1024)
     if mark!=last:print(f'{name}: {total//(1024*1024)} MiB downloaded',flush=True);last=mark
   assert h.hexdigest()==expected,'Downloaded asset checksum mismatch.'
   partial.rename(path)
  print(name+': SHA-256 verified',flush=True)
 runtime=ROOT/'runtime';runtime.mkdir(exist_ok=True)
 with zipfile.ZipFile(ROOT/'llama-runtime.zip') as archive:
  for item in archive.infolist():
   target=(runtime/item.filename).resolve()
   assert target.is_relative_to(runtime.resolve()),'Archive path outside runtime folder.'
  archive.extractall(runtime)
 receipt={'runtime_release':'b12375','model':'Qwen/Qwen2.5-1.5B-Instruct-GGUF','model_revision':'91cad51170dc346986eccefdc2dd33a9da36ead9','assets':[{'name':n,'url':u,'sha256':h} for n,u,h in ASSETS],'source':'Official ggml-org release and official Qwen repository. Downloads contain no user documents.'}
 (ROOT/'model-source.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print('Pinned local model and runtime ready; nothing installed globally.',flush=True)
