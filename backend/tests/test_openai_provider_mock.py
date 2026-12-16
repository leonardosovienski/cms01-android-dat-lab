"""No paid API calls. Verifies the existing Core's optional Responses API adapter."""
import base64
import io
import json
import unittest
from unittest.mock import patch
from cms01.core import OpenAIVision


class OpenAIProviderTransportTests(unittest.TestCase):
    def test_contract_and_data_url(self):
        reply = {"output": [{"content": [{"type": "output_text", "text": json.dumps({
            "status": "RECAPTURE", "answer": "", "explanation": "Foto incompleta", "warning": ""
        })}]}]}
        def fake_http(req, timeout):
            body = json.loads(req.data.decode())
            self.assertEqual(body['model'], 'test-model')
            self.assertFalse(body['store'])
            img = body['input'][0]['content'][1]['image_url']
            self.assertTrue(img.startswith('data:image/jpeg;base64,'))
            self.assertEqual(base64.b64decode(img.split(',', 1)[1]), b'\xff\xd8valid-synthetic-image')
            self.assertEqual(timeout, 5)
            return io.BytesIO(json.dumps(reply).encode())
        with patch('cms01.core.request.urlopen', side_effect=fake_http) as mock_http:
            output = OpenAIVision('dummy-token-for-mock', 'test-model')(
                b'\xff\xd8valid-synthetic-image', 'image/jpeg', 'mock-oid', 5,
            )
        self.assertEqual(output['status'], 'RECAPTURE')
        self.assertEqual(mock_http.call_count, 1)

    def test_malformed_model_reply_abstains(self):
        reply = {"output": [{"content": [{"type": "output_text", "text": "not json"}]}]}
        with patch('cms01.core.request.urlopen', return_value=io.BytesIO(json.dumps(reply).encode())):
            output = OpenAIVision('dummy-token', 'model')(
                b'\xff\xd8valid', 'image/jpeg', 'mock-oid', 5,
            )
        self.assertEqual(output['status'], 'ABSTAIN')
        self.assertEqual(output['warning'], 'MODEL_OUTPUT_INVALID')


if __name__ == '__main__':
    unittest.main()
