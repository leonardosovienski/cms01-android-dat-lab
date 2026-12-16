import base64, hashlib, http.client, json, threading, time, unittest
from http.server import ThreadingHTTPServer
from cms01.core import Core, EchoVision, InputError, BusyError
from server import Handler
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/pRMAAAAASUVORK5CYII=')
class Tests(unittest.TestCase):
 def test_20_operations(self):
  c=Core(EchoVision()); ids=[]
  for i in range(20):
   img=PNG+str(i).encode(); r=c.analyze('s',img,'image/png')
   self.assertEqual(r['image_sha256'],hashlib.sha256(img).hexdigest())
   self.assertEqual(r['state'],'DISPLAYING');self.assertEqual(r['status'],'ABSTAIN')
   self.assertEqual(c.state('s'),'READY');ids.append(r['operation_id'])
  self.assertEqual(len(set(ids)),20);c.close()
 def test_input_rejected(self):
  c=Core(EchoVision())
  for img,mime in [(PNG,'text/plain'),(b'bad','image/png'),(b'','image/jpeg')]:
   with self.assertRaises(InputError):c.analyze('s',img,mime)
  c.close()
 def test_recapture_clears_answer(self):
  c=Core(lambda *a:{'status':'RECAPTURE','answer':'incorreta','explanation':'Imagem cortada'})
  r=c.analyze('s',PNG,'image/png');self.assertEqual(r['answer'],'');self.assertEqual(r['status'],'RECAPTURE');c.close()
 def test_timeout_discards_late(self):
  def slow(*a):time.sleep(.12);return {'status':'ANSWER','answer':'RESULTADO ATRASADO'}
  c=Core(slow);r=c.analyze('s',PNG,'image/png',timeout=.02)
  self.assertEqual(r['state'],'TIMEOUT');self.assertEqual(r['answer'],'')
  time.sleep(.15);self.assertEqual(c.state('s'),'READY');self.assertEqual(r['answer'],'');c.close()
 def test_same_session_busy(self):
  entered=threading.Event()
  def slow(*a):entered.set();time.sleep(.15);return {'status':'ABSTAIN'}
  c=Core(slow);t=threading.Thread(target=lambda:c.analyze('s',PNG,'image/png'));t.start()
  self.assertTrue(entered.wait(1))
  with self.assertRaises(BusyError):c.analyze('s',PNG,'image/png')
  t.join();c.close()
 def test_provider_failure(self):
  def fail(*a):raise RuntimeError('unexpected secret')
  c=Core(fail);r=c.analyze('s',PNG,'image/png')
  self.assertEqual(r['state'],'ERROR');self.assertNotIn('secret',str(r));c.close()
 def test_http_20_operations(self):
  server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
  thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
  try:
   for i in range(20):
    image=PNG+bytes([i]);conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=2)
    conn.request('POST','/api/analyze',image,{'Content-Type':'image/png','X-CMS-Session':'http','X-CMS-Source':'simulator'})
    response=conn.getresponse();self.assertEqual(response.status,200)
    data=json.loads(response.read());self.assertEqual(data['image_sha256'],hashlib.sha256(image).hexdigest())
    self.assertEqual(data['state'],'DISPLAYING');conn.close()
  finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':unittest.main()
