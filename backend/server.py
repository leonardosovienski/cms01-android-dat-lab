"""Servidor HTTP exclusivamente local para bancada."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from cms01.core import Core, EchoVision, OpenAIVision, InputError, BusyError
import json, os
ROOT=Path(__file__).resolve().parent
P=OpenAIVision(os.environ.get('OPENAI_API_KEY'),os.environ.get('OPENAI_MODEL')) if os.environ.get('CMS_PROVIDER')=='openai' else EchoVision()
CORE=Core(P)
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,obj):
        b=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)))
        self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if urlparse(self.path).path not in ('/','/index.html'):return self.reply(404,{'error':'NOT_FOUND'})
        b=(ROOT/'web'/'index.html').read_bytes();self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'")
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)))
        self.end_headers();self.wfile.write(b)
    def do_POST(self):
        if urlparse(self.path).path!='/api/analyze':return self.reply(404,{'error':'NOT_FOUND'})
        try:n=int(self.headers.get('Content-Length','0'))
        except ValueError:return self.reply(400,{'error':'CONTENT_LENGTH_INVALID'})
        if n<=0 or n>8*1024*1024:return self.reply(413,{'error':'IMAGE_SIZE_INVALID'})
        image=self.rfile.read(n)
        try:
            o=CORE.analyze(self.headers.get('X-CMS-Session','local'),image,
                self.headers.get('Content-Type','').split(';')[0].lower().strip(),
                self.headers.get('X-CMS-Source','simulator'))
            return self.reply(200,o)
        except InputError as e:return self.reply(400,{'error':str(e)})
        except BusyError as e:return self.reply(409,{'error':str(e)})
        except Exception:return self.reply(500,{'error':'INTERNAL_ERROR'})
    def log_message(self,*args):pass
if __name__=='__main__':
    port=int(os.environ.get('CMS_PORT','8765'))
    print(f'CMS-01 local: http://127.0.0.1:{port} | {type(P).__name__}')
    ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
