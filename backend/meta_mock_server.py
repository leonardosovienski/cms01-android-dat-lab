"""Local-only web mock for Meta display. Not a Meta DAT implementation."""
import os
from pathlib import Path
from urllib.parse import urlparse
from http.server import ThreadingHTTPServer
from server import Handler, P

MOCK_HTML = Path(__file__).resolve().parent / 'meta_web' / 'index.html'


class MetaMockHandler(Handler):
    def do_GET(self):
        if urlparse(self.path).path not in ('/', '/index.html'):
            return self.reply(404, {'error': 'NOT_FOUND'})
        data = MOCK_HTML.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Security-Policy',
            "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'")
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == '__main__':
    port = int(os.environ.get('CMS_META_MOCK_PORT', '8766'))
    print(f'META MOCK LOCAL http://127.0.0.1:{port}; provider {type(P).__name__}', flush=True)
    ThreadingHTTPServer(('127.0.0.1', port), MetaMockHandler).serve_forever()
