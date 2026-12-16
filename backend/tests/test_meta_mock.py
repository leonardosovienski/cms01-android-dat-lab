"""Simulated adapter tests, with no Meta hardware or network dependency."""
import hashlib
import unittest
from cms01.core import Core, EchoVision
from meta_mock import MetaMockAdapter

PIXEL = b'\xff\xd8\xff' + b'mockjpegpayload'


class MetaMockTests(unittest.TestCase):
    def setUp(self):
        self.core = Core(EchoVision())
        self.adapter = MetaMockAdapter(self.core, 'meta_mock_case')

    def tearDown(self):
        self.core.close()

    def test_requires_nonvoice_trigger(self):
        with self.assertRaises(RuntimeError):
            self.adapter.submit_image(PIXEL, 'image/jpeg')

    def test_capture_to_display_and_next(self):
        self.assertEqual(self.adapter.press_capture().state, 'CAPTURING')
        frame = self.adapter.submit_image(PIXEL, 'image/jpeg')
        self.assertEqual(frame.state, 'DISPLAYING')
        self.assertEqual(frame.status, 'ABSTAIN')
        self.assertTrue(frame.operation_id)
        self.assertEqual(self.adapter.press_next().state, 'READY')
        self.assertEqual(self.adapter.frame.answer, '')

    def test_invalid_image_requires_new_capture(self):
        self.adapter.press_capture()
        frame = self.adapter.submit_image(b'bad', 'image/jpeg')
        self.assertEqual(frame.state, 'ERROR')
        self.assertEqual(frame.status, 'InputError')
        self.assertEqual(self.adapter.press_next().state, 'READY')

    def test_20_successive_operations(self):
        seen = set()
        for i in range(20):
            image = PIXEL + bytes([i])
            self.adapter.press_capture()
            frame = self.adapter.submit_image(image, 'image/jpeg')
            self.assertEqual(frame.state, 'DISPLAYING')
            self.assertIn(hashlib.sha256(image).hexdigest()[:12], frame.answer)
            self.assertNotIn(frame.operation_id, seen)
            seen.add(frame.operation_id)
            self.adapter.press_next()
        self.assertEqual(len(seen), 20)


if __name__ == '__main__':
    unittest.main()
