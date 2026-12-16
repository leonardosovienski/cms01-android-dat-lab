import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from cms01.core import Core, EchoVision
from secure_lab_server import make_handler


class SecureLabTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = Core(EchoVision())
        cls.http = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(cls.core, 'secure-test-token-123456789'))
        cls.worker = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.core.close()

    def post(self, headers=None, body=None):
        cn = http.client.HTTPConnection('127.0.0.1', self.http.server_port, timeout=2)
        cn.request('POST', '/api/analyze', body=body if body is not None else b'\xff\xd8'+b'abc'*60, headers=headers or {})
        response = cn.getresponse()
        code, result = response.status, json.loads(response.read())
        cn.close()
        return code, result

    def auth_headers(self):
        return {
            'X-CMS-Lab-Token': 'secure-test-token-123456789',
            'X-CMS-Lab-Consent': 'yes',
            'X-CMS-Session': 'authorized_test',
            'X-CMS-Source': 'simulator',
            'Content-Type': 'image/jpeg',
        }

    def test_denies_missing_auth(self):
        code, result = self.post()
        self.assertEqual((code, result['error']), (401, 'UNAUTHORIZED'))

    def test_denies_missing_consent(self):
        h = self.auth_headers()
        h.pop('X-CMS-Lab-Consent')
        self.assertEqual(self.post(h)[0], 403)

    def test_accepts_authorized_synthetic_transport(self):
        code, result = self.post(self.auth_headers())
        self.assertEqual(code, 200)
        self.assertEqual(result['status'], 'ABSTAIN')
        self.assertTrue(result['lab_mode'])
        self.assertEqual(result['source'], 'simulator')
        self.assertTrue(result['operation_id'])

    def test_invalid_mime(self):
        h = self.auth_headers()
        h['Content-Type'] = 'text/plain'
        self.assertEqual(self.post(h)[0], 400)

    def test_rejects_empty_body(self):
        self.assertEqual(self.post(self.auth_headers(), b'')[0], 413)

    def test_correlation_independent(self):
        h = self.auth_headers()
        first = self.post(h)[1]
        second = self.post(h)[1]
        self.assertNotEqual(first['operation_id'], second['operation_id'])


if __name__ == '__main__':
    unittest.main()
