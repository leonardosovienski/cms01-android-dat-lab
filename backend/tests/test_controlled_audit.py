"""Controlled simulation only. No Meta SDK or real device involved."""
import unittest
from cms01.core import Core, EchoVision
from cms01.controlled_audit import CMS01ControlledAudit, SyntheticMetaGateway

JPEG = b'\xff\xd8\xff' + b'SYNTHETIC_PHOTO_NO_REAL_PERSON'


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.core = Core(EchoVision())
        self.dev = SyntheticMetaGateway(JPEG)
        self.lab = CMS01ControlledAudit(self.core, self.dev, authorized=True)

    def tearDown(self):
        self.core.close()

    def test_capture_requires_explicit_authorization(self):
        other = CMS01ControlledAudit(self.core, self.dev, authorized=False)
        self.assertEqual(other.handle_nonvoice('CAPTURE')['outcome'], 'REJECTED_NOT_AUTHORIZED')
        self.assertEqual(self.dev.capture_count, 0)

    def test_nonvoice_capture_and_next(self):
        res = self.lab.handle_nonvoice('CAPTURE')
        self.assertEqual(res['outcome'], 'DISPLAYED')
        self.assertEqual(self.lab.state, 'DISPLAYING')
        self.assertEqual(self.dev.cards[-1].status, 'ABSTAIN')
        self.assertEqual(self.lab.handle_nonvoice('NEXT')['outcome'], 'READY')
        self.assertFalse(self.dev.cards)

    def test_block_when_camera_indicator_not_observed(self):
        self.dev.permissions.camera_indicator_observed = False
        self.assertEqual(self.lab.handle_nonvoice('CAPTURE')['outcome'], 'BLOCKED_PERMISSIONS_OR_INDICATOR')
        self.assertEqual(self.dev.capture_count, 0)

    def test_block_when_permissions_not_granted(self):
        self.dev.permissions.camera = False
        self.assertEqual(self.lab.handle_nonvoice('CAPTURE')['outcome'], 'BLOCKED_PERMISSIONS_OR_INDICATOR')

    def test_unrecognized_input_does_not_capture(self):
        self.assertEqual(self.lab.handle_nonvoice('VOICE')['outcome'], 'REJECTED_UNSUPPORTED_INPUT')
        self.assertEqual(self.dev.capture_count, 0)

    def test_no_second_capture_before_next(self):
        self.lab.handle_nonvoice('CAPTURE')
        self.assertEqual(self.lab.handle_nonvoice('CAPTURE')['outcome'], 'REJECTED_NOT_READY')
        self.assertEqual(self.dev.capture_count, 1)

    def test_disconnection_and_recovery(self):
        self.dev.connected = False
        self.assertEqual(self.lab.handle_nonvoice('CAPTURE')['outcome'], 'DISCONNECTED')
        self.dev.connected = True
        self.assertEqual(self.lab.reconnect()['outcome'], 'READY')
        self.assertEqual(self.lab.handle_nonvoice('CAPTURE')['outcome'], 'DISPLAYED')

    def test_failed_display_not_reported_as_success(self):
        self.dev.display_fail = True
        self.assertEqual(self.lab.handle_nonvoice('CAPTURE')['outcome'], 'DISPLAY_ERROR')
        self.assertEqual(self.lab.state, 'ERROR')

    def test_recapture_never_displays_stale_answer(self):
        self.core.close()
        self.core = Core(lambda *a: {'status': 'RECAPTURE', 'answer': 'incorrect stale result',
                                      'explanation': 'blurred synthetic image'})
        self.lab.core = self.core
        self.assertEqual(self.lab.handle_nonvoice('CAPTURE')['outcome'], 'DISPLAYED')
        self.assertEqual(self.dev.cards[-1].status, 'RECAPTURE')
        self.assertNotIn('stale', self.dev.cards[-1].headline)

    def test_20_sequential_cycles_unique_identifiers(self):
        ids = set()
        for _ in range(20):
            r = self.lab.handle_nonvoice('CAPTURE')
            self.assertEqual(r['outcome'], 'DISPLAYED')
            self.assertNotIn(r['operation_id'], ids)
            ids.add(r['operation_id'])
            self.lab.handle_nonvoice('NEXT')
        self.assertEqual(len(ids), 20)
        self.assertEqual(self.dev.capture_count, 20)


if __name__ == '__main__':
    unittest.main()
