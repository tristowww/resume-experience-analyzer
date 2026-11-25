"""Bounded candidate inspection; no source documents, credentials or model calls."""
import ast
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
files=[p for p in ROOT.rglob('*') if p.is_file() and not any(part in {'.git','__pycache__','qa','local-outputs','.local','.venv','venv'} for part in p.relative_to(ROOT).parts)]
pdf_manifest=json.loads((ROOT/'data/pdfs/manifest.json').read_text())
approved_pdfs={Path('data/pdfs')/row['filename']:row['sha256'] for row in pdf_manifest['files']}
previews=json.loads((ROOT/'data/pdf-previews/manifest.json').read_text())
approved_pngs={Path('data/pdf-previews')/p['filename']:p['sha256'] for row in previews['resumes'] for p in row['pages']}
screens=json.loads((ROOT/'docs/images/manifest.json').read_text())
approved_screens={Path('docs/images')/row['filename']:row['sha256'] for row in screens['screenshots']}
licensing=json.loads((ROOT/'data/licensing.manifest.json').read_text(encoding='utf-8'))
approved_licensing={Path(row['path']):row['sha256'] for row in licensing['files']}
licensing_encodings={Path(row['path']):row['encoding'] for row in licensing['files']}
assert len(approved_licensing)==len(licensing['files'])
assert all(value in {'utf-8','iso-8859-1'} for value in licensing_encodings.values())
release_metadata={Path('LICENSE'),Path('CITATION.cff'),Path('THIRD_PARTY_NOTICES.md')}
assert licensing['project_license']=='MIT' and licensing['copyright_holder']=='Teresa Ristow'
assert release_metadata<=set(approved_licensing)
for path in approved_licensing:
    assert not path.is_absolute() and '..' not in path.parts
    assert path in release_metadata or (path.parts[0]=='third_party_licenses' and path.suffix.lower() in {'.txt','.md','.ijg'})
    assert (ROOT/path).is_file() and hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==approved_licensing[path],f'Licensing file changed or missing: {path}'
license_guides = {Path('third_party_licenses') / folder / name
                  for folder in ('', 'pypdfium2') for name in ('AGENTS.md', 'CLAUDE.md')}
license_tree = {p.relative_to(ROOT) for p in (ROOT/'third_party_licenses').rglob('*') if p.is_file()}
assert license_tree - license_guides == set(approved_licensing) - release_metadata
for row in previews['resumes']:
    source=next(x for x in pdf_manifest['files'] if x['kind']=='resume' and x['case_id']==row['case_id'])
    assert row['source_pdf_sha256']==source['sha256'] and len(row['pages'])==source['pages']
issues=[]
for file in files:
    rel=file.relative_to(ROOT)
    if file.suffix.lower() in {'.jpg','.jpeg'}:
        if rel not in approved_screens or hashlib.sha256(file.read_bytes()).hexdigest()!=approved_screens[rel]:issues.append(f'Unapproved screenshot: {rel}')
        continue
    if file.suffix.lower()=='.png':
        if rel not in approved_pngs or hashlib.sha256(file.read_bytes()).hexdigest()!=approved_pngs[rel]:issues.append(f'Unapproved page image: {rel}')
        continue
    if file.suffix.lower()=='.pdf':
        if rel not in approved_pdfs or hashlib.sha256(file.read_bytes()).hexdigest()!=approved_pdfs[rel]:issues.append(f'Unapproved PDF: {rel}')
        continue
    if file.suffix.lower() in {'.docx','.db','.sqlite','.gguf','.exe','.dll','.zip'} or file.name in {'.env','secrets.toml'}:
        issues.append(f'Unexpected source document or credential file: {rel}')
    if file.suffix.lower() not in {'.py','.md','.json','.txt','.html','.css','.js','.ps1'} and file.name not in {'.gitignore','.gitattributes'} and rel not in approved_licensing:
        issues.append(f'Unexpected candidate file: {rel}')
    text=file.read_text(encoding=licensing_encodings.get(rel,'utf-8'))
    if re.search(r'\b(?:sk-[A-Za-z0-9_-]{24,}|hf_[A-Za-z0-9]{24,})\b',text):
        issues.append(f'Credential-like literal: {rel}')
    if file.suffix=='.py':ast.parse(text)
fixtures=json.loads((ROOT/'data/synthetic_cases.json').read_text())
assert len(fixtures['cases'])==8 and all(c['synthetic'] for c in fixtures['cases'])
assert all(c['resume_text'].startswith('Synthetic Applicant') for c in fixtures['cases'])
full=json.loads((ROOT/'data/synthetic_portfolio_examples.json').read_text())['examples']
assert len(full)==2 and all(c['synthetic'] and 'All people, employers, schools, projects and accomplishment figures are fictional' in c['authored_from'] and '@example.invalid' in c['resume_text'] for c in full)
demos=json.loads((ROOT/'data/wording_demo_examples.json').read_text(encoding='utf-8'))['examples']
assert len(demos)==2 and all(c['synthetic'] and '@example.invalid' in c['resume_text'] and 'All people, employers, schools, projects and accomplishment figures are fictional' in c['authored_from'] for c in demos)
fresh_path=ROOT/'data/fresh_synthetic_tests.json';frozen=json.loads((ROOT/'data/fresh_synthetic_tests.manifest.json').read_text())
assert hashlib.sha256(fresh_path.read_bytes()).hexdigest()==frozen['cases_sha256']
fresh=json.loads(fresh_path.read_text())['cases']
assert len(fresh)==12 and all(c['synthetic'] and c['evaluation_only'] and '@example.invalid' in c['resume_text'] for c in fresh)
baseline=ROOT/'baseline/fresh-test-v1'
assert fresh_path.read_bytes()==(baseline/fresh_path.name).read_bytes()
assert (ROOT/'data/fresh_synthetic_tests.manifest.json').read_bytes()==(baseline/'fresh_synthetic_tests.manifest.json').read_bytes()
for name,digest in frozen['frozen_review_code'].items():assert hashlib.sha256((baseline/name).read_bytes()).hexdigest()==digest
neighbor_path=ROOT/'data/v2_neighbor_tests.json';neighbor_manifest=json.loads((ROOT/'data/v2_neighbor_tests.manifest.json').read_text())
assert hashlib.sha256(neighbor_path.read_bytes()).hexdigest()==neighbor_manifest['cases_sha256']
neighbors=json.loads(neighbor_path.read_text())['cases']
assert len(neighbors)==14 and all(c['synthetic'] and c['evaluation_only'] and '@example.invalid' in c['resume_text'] for c in neighbors)
engine=(ROOT/'analysis.py').read_text()
assert 'synthetic_cases.json' not in engine and "['expected']" not in engine and 'reference_intervals' not in engine
allowed={'argparse','hashlib','json','re','datetime','http.server','pathlib','urllib.parse','analysis',
         'base64','binascii','io','pypdf','pypdf.errors','pdf_io','preview_io','local_ai','ai_evidence','synthetic_only','threading','time','urllib.request','urllib.error'}
for file in [ROOT/name for name in ['analysis.py','server.py','pdf_io.py','preview_io.py','local_ai.py','ai_evidence.py','synthetic_only.py']]:
    tree=ast.parse(file.read_text())
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):assert all(item.name in allowed for item in node.names)
        if isinstance(node,ast.ImportFrom):assert node.module in allowed
assert "BASE='http://127.0.0.1:4193'" in (ROOT/'local_ai.py').read_text()
assert 'ProxyHandler({})' in (ROOT/'local_ai.py').read_text()
assert (ROOT/'.gitignore').read_text().find('.local/')>=0
git_repository=(ROOT/'.git').exists()
git_remote_configured=False
git_index_paths_checked=0
if git_repository:
    def local_git(*args):
        try:
            result=subprocess.run(['git','-C',str(ROOT),*args],capture_output=True,
                                  text=True,encoding='utf-8',timeout=15)
        except (OSError,subprocess.TimeoutExpired) as error:
            raise AssertionError('Git metadata is present, but its local state could not be inspected.') from error
        assert result.returncode==0,'Could not inspect local Git state. No remote was contacted.'
        return result.stdout
    assert Path(local_git('rev-parse','--show-toplevel').strip()).resolve()==ROOT.resolve(), 'Inspect the owning Git root.'
    git_remote_configured=bool(local_git('remote').strip())
    source_paths={p.relative_to(ROOT).as_posix() for p in files}
    for entry in local_git('ls-files','--stage','-z').split('\0'):
        if not entry:
            continue
        metadata,path=entry.split('\t',1)
        mode,_,stage=metadata.split()
        git_index_paths_checked+=1
        if path not in source_paths or mode not in {'100644','100755'} or stage!='0':
            issues.append(f'Tracked entry is outside the checked regular source files: {path}')
assert not issues,issues
receipt={'candidate_files':len(files),'synthetic_examples':12,'wording_demo_examples':2,'credential_pattern_matches':0,
         'evaluation_only_synthetic_cases':len(fresh),
         'v2_neighbor_cases':len(neighbors),'review_version':'evidence-v2',
         'approved_synthetic_pdfs':len(approved_pdfs),'approved_page_images':len(approved_pngs),'unexpected_document_files':0,
         'approved_synthetic_walkthrough_screenshots':len(approved_screens),
         'project_license':'MIT','citation_metadata':'CITATION.cff','registered_licensing_files':len(approved_licensing),
         'cloud_provider_dependencies':0,'api_keys_required':False,'model_endpoint':'loopback only',
         'git_repository':git_repository,'git_remote_configured':git_remote_configured,
         'git_index_paths_checked':git_index_paths_checked,
         'publication_status':'Not verified by this local file check; no remote is contacted.',
         'scope':'Bounded file/type/token-pattern, PDF hash allowlist, runtime imports and synthetic-label check. Not arbitrary-secret detection or model correctness validation.',
         'files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
(ROOT/'qa').mkdir(exist_ok=True)
(ROOT/'qa/candidate-check.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='files'},indent=2))
