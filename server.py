"""Loopback synthetic demo: local PDF parsing and explicit offline AI review."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from analysis import analyze, explain, InputError
from pdf_io import read_synthetic_pdf,entries
from local_ai import review_with_model,model_status,ModelError
from synthetic_only import BROWSER_EXAMPLES
from preview_io import preview_for_case,preview_image

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / 'data/synthetic_cases.json').read_text())
MAX_BODY = 1048576


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # Do not log request bodies, questions or resume text.

    def reply(self, code, content, kind='application/json'):
        data = json.dumps(content).encode() if kind == 'application/json' else content
        self.send_response(code)
        self.send_header('Content-Type', kind + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def host_ok(self):
        return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'

    def do_GET(self):
        if not self.host_ok():
            return self.reply(403, {'error': 'Use the loopback address printed by the server.'})
        path = urlsplit(self.path).path
        files = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'), '/styles.css': ('styles.css', 'text/css')}
        if path in files:
            name, kind = files[path]
            return self.reply(200, (ROOT / 'web' / name).read_bytes(), kind)
        if path == '/api/examples':
            # Deliberately exclude expected values from the app's input endpoint.
            examples = BROWSER_EXAMPLES
            return self.reply(200, {'examples': examples})
        if path == '/api/pdfs':
            return self.reply(200,{'files':entries()})
        if path == '/api/model-status':
            return self.reply(200,model_status())
        if path.startswith('/api/preview/') or path.startswith('/api/preview-image/'):
            try:
                if path.startswith('/api/preview-image/'):
                    return self.reply(200,preview_image(path.removeprefix('/api/preview-image/')),'image/png')
                return self.reply(200,preview_for_case(path.removeprefix('/api/preview/')))
            except (InputError,OSError) as error:
                return self.reply(404,{'error':str(error)})
        if path.startswith('/api/pdf-file/'):
            filename=path.removeprefix('/api/pdf-file/')
            entry=next((x for x in entries() if x['filename']==filename),None)
            if entry:return self.reply(200,(ROOT/'data/pdfs'/entry['filename']).read_bytes(),'application/pdf')
        return self.reply(404, {'error': 'That file isn’t part of this demo.'})

    def do_POST(self):
        origin = self.headers.get('Origin')
        if not self.host_ok() or (origin and origin != f'http://127.0.0.1:{self.server.server_port}'):
            return self.reply(403, {'error': 'Requests must come from this local demo.'})
        if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
            return self.reply(415, {'error': 'Send a JSON request.'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX_BODY:
                return self.reply(413, {'error': 'The request is too large or empty.'})
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise InputError('Send the selected example as an object.')
            path = urlsplit(self.path).path
            if path == '/api/read-pdf':
                return self.reply(200,read_synthetic_pdf(body.get('pdf_base64'),body.get('kind')))
            if path == '/api/ai-review':
                return self.reply(200,review_with_model(body))
            if path not in {'/api/analyze','/api/explain'}:
                return self.reply(404,{'error':'That action isn’t part of this demo.'})
            result = analyze(body.get('resume_text'), body.get('job_description'), body.get('as_of_date'), body.get('reviews'))
            if path == '/api/analyze':
                return self.reply(200, result)
            if path == '/api/explain':
                return self.reply(200, {'answer': explain(result, body.get('question')), 'input_id': result['input_id']})
            return self.reply(404, {'error': 'That action isn’t part of this demo.'})
        except ModelError as error:
            return self.reply(503,{'error':str(error),'ai_result_applied':False})
        except (InputError, ValueError, TypeError) as error:
            return self.reply(400, {'error': str(error) if isinstance(error, InputError) else 'I couldn’t read that request. Check the example and dates, then try again.'})


def make_server(port=4192):
    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=4195)
    args = parser.parse_args()
    with make_server(args.port) as server:
        print(f'Resume Experience Analyzer: http://127.0.0.1:{server.server_port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
