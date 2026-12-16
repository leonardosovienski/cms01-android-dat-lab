"""CMS-01 Core adapter: explicit-consent lab-only HTTP service.

By default binds only 127.0.0.1; a real phone must use a trusted HTTPS
endpoint (TLS termination or CMS_TLS_CERT/CMS_TLS_KEY). Do not expose the
loopback smoke server to the public internet. No image persistence/logging.
"""
from __future__ import annotations

from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from cms01.core import Core, EchoVision, OpenAIVision, InputError, BusyError
import hmac
import json
import os
import ssl

MAX_IMAGE = 8 * 1024 * 1024


def make_handler(core: Core, lab_token: str):
    class LabHandler(BaseHTTPRequestHandler):
        server_version = 'CMS01Lab/0.2'

        def reply(self, code, payload):
            raw = json.dumps(payload, ensure_ascii=False).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            if urlparse(self.path).path == '/health':
                return self.reply(200, {'ok': True, 'mode': 'AUTHORIZED_LAB', 'provider': type(core.provider).__name__})
            return self.reply(404, {'error': 'NOT_FOUND'})

        def do_POST(self):
            if urlparse(self.path).path != '/api/analyze':
                return self.reply(404, {'error': 'NOT_FOUND'})
            supplied_token = self.headers.get('X-CMS-Lab-Token', '')
            if not hmac.compare_digest(supplied_token, lab_token):
                return self.reply(401, {'error': 'UNAUTHORIZED'})
            if self.headers.get('X-CMS-Lab-Consent') != 'yes':
                return self.reply(403, {'error': 'LAB_CONSENT_REQUIRED'})
            try:
                size = int(self.headers.get('Content-Length', '0'))
            except ValueError:
                return self.reply(400, {'error': 'CONTENT_LENGTH_INVALID'})
            if size <= 0 or size > MAX_IMAGE:
                return self.reply(413, {'error': 'IMAGE_SIZE_INVALID'})
            raw_image = self.rfile.read(size)
            if len(raw_image) != size:
                return self.reply(400, {'error': 'INCOMPLETE_IMAGE'})
            try:
                result = core.analyze(
                    session=self.headers.get('X-CMS-Session', ''),
                    image=raw_image,
                    mime=self.headers.get('Content-Type', '').split(';')[0].lower().strip(),
                    source=self.headers.get('X-CMS-Source', 'simulator'),
                    timeout=25,
                )
                result['lab_mode'] = True
                return self.reply(200, result)
            except InputError as exc:
                return self.reply(400, {'error': str(exc)})
            except BusyError as exc:
                return self.reply(409, {'error': str(exc)})
            except Exception:
                return self.reply(500, {'error': 'INTERNAL_ERROR'})

        def log_message(self, _fmt, *_args):
            pass  # No image data, authorization tokens or URL parameters in logs.

    return LabHandler


def make_core():
    provider = os.environ.get('CMS_PROVIDER', 'echo')
    if provider == 'openai':
        return Core(OpenAIVision(os.environ.get('OPENAI_API_KEY'), os.environ.get('OPENAI_MODEL', 'gpt-4.1-mini')))
    if provider != 'echo':
        raise ValueError('CMS_PROVIDER must be echo or openai')
    return Core(EchoVision())


def main():
    token = os.environ.get('CMS_LAB_TOKEN', '')
    if len(token) < 20:
        raise SystemExit('Set CMS_LAB_TOKEN to a unique random value of at least 20 characters')
    tls_cert, tls_key = os.environ.get('CMS_TLS_CERT'), os.environ.get('CMS_TLS_KEY')
    if bool(tls_cert) != bool(tls_key):
        raise SystemExit('TLS requires both CMS_TLS_CERT and CMS_TLS_KEY')
    host = os.environ.get('CMS_BIND', '127.0.0.1')
    if host not in ('127.0.0.1', 'localhost') and not tls_cert:
        raise SystemExit('Refusing to bind to non-loopback without TLS')
    core = make_core()
    server = ThreadingHTTPServer((host, int(os.environ.get('CMS_PORT', '8765'))), make_handler(core, token))
    if tls_cert:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(tls_cert, tls_key)
        server.socket = ctx.wrap_socket(server.socket, server_side=True)
    print(f'CMS-01 authorized lab: {host}:{server.server_port}, provider={type(core.provider).__name__}', flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        core.close()


if __name__ == '__main__':
    main()
