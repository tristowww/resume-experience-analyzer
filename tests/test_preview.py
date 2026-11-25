import hashlib,json,shutil,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from analysis import InputError
from preview_io import preview_for_case,preview_image,ROOT
from pdf_io import entries

class PreviewTests(unittest.TestCase):
 def test_all_registered_resume_pages_match_source_and_image_hashes(self):
  rows=[r for r in entries() if r['kind']=='resume'];self.assertEqual(len(rows),12)
  for row in rows:
   value=preview_for_case(row['case_id']);self.assertEqual(value['source_pdf_sha256'],row['sha256'])
   self.assertEqual(len(value['pages']),row['pages'])
   for page in value['pages']:
    data=preview_image(page['filename']);self.assertTrue(data.startswith(b'\x89PNG\r\n\x1a\n'))
    self.assertEqual(hashlib.sha256(data).hexdigest(),page['sha256'])

 def test_unknown_or_traversal_paths_rejected(self):
  for name in ['../.env','../../web/index.html','not-a-page.png']:
   with self.subTest(name=name),self.assertRaises(InputError):preview_image(name)
  with self.assertRaises(InputError):preview_for_case('survey-analyst-job')

 def test_stale_pdf_and_modified_image_are_rejected(self):
  entry=next(r for r in entries() if r['kind']=='resume');meta=preview_for_case(entry['case_id'])
  with TemporaryDirectory(prefix='synthetic-preview-test-') as folder:
   root=Path(folder);(root/'data/pdfs').mkdir(parents=True);(root/'data/pdf-previews').mkdir()
   pdf=root/'data/pdfs'/entry['filename'];shutil.copyfile(ROOT/'data/pdfs'/entry['filename'],pdf)
   page=meta['pages'][0];image=root/'data/pdf-previews'/page['filename'];image.write_bytes(b'changed synthetic page')
   (root/'data/pdf-previews/manifest.json').write_text(json.dumps({'resumes':[{'case_id':entry['case_id'],'source_pdf_sha256':entry['sha256'],'pages':meta['pages']}]}))
   with patch('preview_io.ROOT',root),patch('preview_io.entries',return_value=[entry]):
    with self.assertRaises(InputError):preview_image(page['filename'])
    pdf.write_bytes(b'changed synthetic PDF')
    with self.assertRaises(InputError):preview_for_case(entry['case_id'])
