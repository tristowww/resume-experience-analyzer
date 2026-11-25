import json
import threading
import unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from server import make_server,MAX_BODY
from test_analysis import CASES

class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server(0);cls.url=f'http://127.0.0.1:{cls.server.server_port}'
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join()

    def post(self,path,data,headers=None):
        return urlopen(Request(self.url+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json',**(headers or {})}),timeout=5)
    def payload(self,index=0):return {k:CASES[index][k] for k in ['resume_text','job_description','as_of_date']}

    def test_examples_have_no_expected_answers(self):
        with urlopen(self.url+'/api/examples') as r:data=json.load(r)
        self.assertEqual(len(data['examples']),12)
        self.assertTrue(all('expected' not in c and 'reference_intervals' not in c for c in data['examples']))

    def test_analyze_and_stateless_explanation(self):
        with self.post('/api/analyze',self.payload(1)) as r:data=json.load(r)
        self.assertEqual(data['total_calendar_months'],48)
        with self.post('/api/explain',{**self.payload(4),'question':'Are dates missing?'}) as r:answer=json.load(r)['answer']
        self.assertIn('doesn’t provide dates',answer)

    def test_directory_and_secret_paths_are_not_served(self):
        for path in ['/.env','/../analysis.py','/data/synthetic_cases.json','/docs/','/api/results']:
            with self.subTest(path=path),self.assertRaises(HTTPError) as error:urlopen(self.url+path)
            self.assertEqual(error.exception.code,404)

    def test_cross_origin_and_host_checks(self):
        with self.assertRaises(HTTPError) as error:self.post('/api/analyze',self.payload(),{'Origin':'https://example.invalid'})
        self.assertEqual(error.exception.code,403)
        with self.assertRaises(HTTPError) as error:urlopen(Request(self.url,headers={'Host':'example.invalid'}))
        self.assertEqual(error.exception.code,403)

    def test_missing_inputs_return_readable_error(self):
        with self.assertRaises(HTTPError) as error:self.post('/api/analyze',{})
        self.assertEqual(error.exception.code,400)
        self.assertIn('invented resume',json.load(error.exception)['error'])

    def test_invalid_json_and_large_body(self):
        for data,code in [(b'not json',400),(b' '*(MAX_BODY+1),413)]:
            request=Request(self.url+'/api/analyze',data=data,headers={'Content-Type':'application/json'})
            with self.assertRaises(HTTPError) as error:urlopen(request)
            self.assertEqual(error.exception.code,code)

    def test_static_content_and_security_headers(self):
        with urlopen(self.url) as r:
            self.assertEqual(r.headers['Cache-Control'],'no-store')
            self.assertIn("connect-src 'self'",r.headers['Content-Security-Policy'])
            self.assertIn(b'Resume Experience Analyzer',r.read())

    def test_pdf_routes_and_unknown_document(self):
        import base64
        from pathlib import Path
        with urlopen(self.url+'/api/pdfs') as r:files=json.load(r)['files']
        self.assertEqual(len(files),13)
        with urlopen(self.url+'/api/pdf-file/straightforward.pdf') as r:data=r.read()
        with self.post('/api/read-pdf',{'kind':'resume','pdf_base64':base64.b64encode(data).decode()}) as r:value=json.load(r)
        self.assertTrue(value['synthetic_verified'])
        with self.assertRaises(HTTPError) as error:self.post('/api/read-pdf',{'kind':'resume','pdf_base64':base64.b64encode(b'%PDF invented unknown').decode()})
        self.assertEqual(error.exception.code,400)

    def test_preview_routes_return_registered_local_images(self):
        with urlopen(self.url+'/api/preview/full-resume-two-page') as r:preview=json.load(r)
        self.assertEqual(len(preview['pages']),2)
        with urlopen(self.url+preview['pages'][0]['url']) as r:
            self.assertEqual(r.headers['Content-Type'],'image/png; charset=utf-8')
            self.assertTrue(r.read().startswith(b'\x89PNG'))

    def test_preview_routes_do_not_serve_unknown_paths(self):
        for path in ['/api/preview/not-a-case','/api/preview-image/../server.py','/api/preview-image/not-a-page.png']:
            with self.subTest(path=path),self.assertRaises(HTTPError) as error:urlopen(self.url+path)
            self.assertEqual(error.exception.code,404)

    def test_ai_route_rejects_unknown_resume_before_inference(self):
        with self.assertRaises(HTTPError) as error:self.post('/api/ai-review',{**self.payload(),'resume_text':'Not an approved invented example'})
        self.assertEqual(error.exception.code,400)

if __name__=='__main__':unittest.main()
