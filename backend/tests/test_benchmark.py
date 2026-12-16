import json
import tempfile
import unittest
from pathlib import Path
from cms01.benchmark import load_manifest, run_cases, summarize, percentile, ManifestError
from cms01.core import Core, EchoVision

class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'a.jpg').write_bytes(b'\\xff\\xd8' + b'ABCDE' * 12)
        (self.root / 'b.jpg').write_bytes(b'\\xff\\xd8' + b'ZYXWV' * 12)
        self.manifest = self.root / 'manifest.json'

    def make_doc(self, cases=None, authorized=True):
        if cases is None:
            cases = [dict(case_id='q_001', area='matematica', modality='synthetic', source='simulator', image='a.jpg', expected_answer='D'),
                     dict(case_id='q_002', area='linguagens', modality='synthetic', source='simulator', image='b.jpg')]
        self.manifest.write_text(json.dumps({'schema_version': 1, 'authorized_lab': authorized, 'cases': cases}))

    def test_requires_authorization(self):
        self.make_doc(authorized=False)
        with self.assertRaisesRegex(ManifestError, 'AUTHORIZED_LAB_SCHEMA_REQUIRED'): load_manifest(self.manifest, self.root)

    def test_refuses_path_escape(self):
        self.make_doc([dict(case_id='a', area='geral', modality='synthetic', source='simulator', image='../secret.jpg')])
        with self.assertRaisesRegex(ManifestError, 'IMAGE_OUTSIDE_ROOT'): load_manifest(self.manifest, self.root)

    def test_refuses_symlink_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / 'other.jpg'
            target.write_bytes(b'anything')
            (self.root / 'link.jpg').symlink_to(target)
            self.make_doc([dict(case_id='a', area='geral', modality='synthetic', source='simulator', image='link.jpg')])
            with self.assertRaisesRegex(ManifestError, 'IMAGE_OUTSIDE_ROOT'): load_manifest(self.manifest, self.root)

    def test_duplicate_case_id(self):
        case = dict(case_id='dup', area='geral', modality='synthetic', source='simulator', image='a.jpg')
        self.make_doc([case, case])
        with self.assertRaisesRegex(ManifestError, 'DUPLICATE'): load_manifest(self.manifest, self.root)

    def test_synthetic_abstain_has_no_fake_accuracy(self):
        self.make_doc()
        core = Core(EchoVision())
        try: results = run_cases(core, load_manifest(self.manifest, self.root))
        finally: core.close()
        self.assertEqual(results['summary']['cases'], 2)
        self.assertEqual(results['summary']['scored'], 1)
        self.assertEqual(results['summary']['accuracy'], 0.0)
        self.assertEqual(results['summary']['status_counts'], {'ABSTAIN': 2})
        self.assertIsNone(results['summary']['tri_score'])
        self.assertEqual(len(set(x['operation_id'] for x in results['runs'])), 2)
        self.assertTrue(all('answer' not in x and 'image_bytes' not in x for x in results['runs']))

    def test_absent_references_leave_accuracy_unknown(self):
        self.make_doc([dict(case_id='one', area='geral', modality='phone_photo', source='phone', image='a.jpg')])
        core = Core(EchoVision())
        try: out = run_cases(core, load_manifest(self.manifest, self.root))
        finally: core.close()
        self.assertIsNone(out['summary']['accuracy'])

    def test_scoring_answer_and_recapture(self):
        rows = [
            {'has_reference': True, 'correct': True, 'status': 'ANSWER', 'core_wall_ms': 42, 'modality': 'phone_photo'},
            {'has_reference': True, 'correct': False, 'status': 'RECAPTURE', 'core_wall_ms': 70, 'modality': 'phone_photo'},
        ]
        out = summarize(rows)
        self.assertEqual(out['accuracy'], .5)
        self.assertEqual(out['answer_coverage'], .5)
        self.assertEqual(out['p95_core_wall_ms'], 70)

    def test_percentile_empty(self):
        self.assertIsNone(percentile([], .95))
