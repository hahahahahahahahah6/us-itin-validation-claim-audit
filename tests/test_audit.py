import importlib.util
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from us_itin_validation_claim_audit.audit import audit, claims, evidence, prose
from us_itin_validation_claim_audit.phrases import ITINVALIDATION, NOITINVALIDATION, GENERIC_NAMES


class AuditTests(unittest.TestCase):
    def test_phrases(self):
        for items, count in ((ITINVALIDATION, 50), (NOITINVALIDATION, 24), (GENERIC_NAMES, 24)):
            self.assertEqual(len(items), count)
            self.assertEqual(len(set(items)), count)
        for phrase in NOITINVALIDATION:
            self.assertTrue(any(p in phrase for p in ITINVALIDATION), phrase)
            self.assertEqual(claims(phrase), (False, True))
        for phrase in ITINVALIDATION:
            self.assertEqual(claims(phrase), (True, False), phrase)
        self.assertEqual(claims('Does not validate ITIN; verify ITIN number.'), (True, True))
        self.assertEqual(claims(prose('```\nvalidate itin\n```')), (False, False))

    def test_evidence(self):
        for source in ('import stdnum.us.itin\nstdnum.us.itin.validate(x)', 'from stdnum.us import itin as card\ncard.is_valid(x)', 'from stdnum.us.itin import validate as check\ncheck(x)', 'from custom import is_valid_itin\nis_valid_itin(x)', 'obj.check_individual_taxpayer_identification_number(x)'):
            self.assertTrue(evidence(source), source)
        for source in ('from stdnum.us.itin import validate\nvalidate = other\nvalidate(x)', 'from stdnum.us import itin\nitin = other\nitin.validate(x)', 'def validate(x): pass\nvalidate(x)', 'broken !'):
            self.assertFalse(evidence(source), source)

    def test_findings_and_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'README.md').write_text('We validate ITIN.\n')
            (root / 'tests').mkdir()
            (root / 'tests/test_sample.py').write_text('from stdnum.us.itin import validate\nvalidate(x)\n')
            self.assertEqual(audit(root)['findings'][0]['severity'], 'MEDIUM')
            cmd = [sys.executable, '-m', 'us_itin_validation_claim_audit', 'audit', temp]
            env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'))
            def run(*args):
                return subprocess.run(cmd + list(args), env=env, text=True, capture_output=True)
            finding = 'documented-us-itin-validation-claim-false'
            self.assertEqual(run().returncode, 2)
            self.assertEqual(run('--fail-on', finding).returncode, 1)
            self.assertEqual(run('--ignore', finding).returncode, 0)
            self.assertEqual(json.loads(run('--json', '--verbose').stdout)['findings'][0]['id'], finding)
            (root / 'app.py').write_text('from stdnum.us.itin import is_valid\nis_valid(x)\n')
            (root / 'README.md').write_text('It does not validate ITIN.\n')
            self.assertEqual(audit(root)['findings'][0]['id'], 'documented-no-us-itin-validation-claim-false')
            self.assertEqual(run().returncode, 2)
            self.assertEqual(run('--bad').returncode, 1)
            self.assertEqual(run(str(root / 'missing')).returncode, 1)

    def test_self_audit_and_text(self):
        self.assertFalse(audit(ROOT)['findings'])
        self.assertEqual(claims(prose((ROOT / 'README.md').read_text())), (False, False))
        for path in ROOT.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc' and 'dist' not in path.parts:
                text = path.read_text(errors='ignore').lower()
                for banned in ('em' + 'ployer', 'e' + 'in', 'cam' + 'pus', 'ando' + 'ver'):
                    self.assertIsNone(re.search(r'(?<![a-z])' + banned + r'(?![a-z])', text), str(path))

    def test_version(self):
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'))
        result = subprocess.run([sys.executable, '-m', 'us_itin_validation_claim_audit', '--version'], env=env, text=True, capture_output=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, '0.1.0'))


@unittest.skipUnless(importlib.util.find_spec('stdnum'), 'python-stdnum not installed')
class LiveFacts(unittest.TestCase):
    def test_itin(self):
        from stdnum.us import itin
        from stdnum.exceptions import InvalidFormat, InvalidComponent
        for name in ('validate', 'is_valid', 'compact', 'clean', 'format'):
            self.assertTrue(callable(getattr(itin, name)))
        for name in ('split', 'mask', 'info', 'calc_check_digit', 'calc_check_digits',
                     'checksum', 'get_area', 'get_group'):
            self.assertFalse(hasattr(itin, name), name)
        for value in ('912-90-3456', '912903456', '91290-3456', '912-903456',
                      ' 912-90-3456 ', '912-70-0000', '912-88-0000', '912-92-0000',
                      '912-94-0000', '912-99-0000', '900-70-0000', '999-99-9999',
                      '\uff19\uff11\uff12\uff19\uff10\uff13\uff14\uff15\uff16'):
            self.assertTrue(itin.is_valid(value), value)
        cases = ((InvalidFormat, ('', '912 90 3456', '912.90.3456', '912-90-345',
                                  '912-90-34567', '91290345a', '912-9-03456')),
                 (InvalidComponent, ('812-90-3456', '123-45-6789', '912-89-0000',
                                     '912-93-0000', '912-69-0000', '912-00-0000')))
        for exception, values in cases:
            for value in values:
                with self.subTest(value=value), self.assertRaises(exception):
                    itin.validate(value)
        # 28 valid groups: 70-99 except 89 and 93
        self.assertEqual([g for g in range(100) if itin.is_valid('912%02d0000' % g)],
                         [g for g in range(70, 100) if g not in (89, 93)])
        self.assertEqual(itin.compact(' 912-90-3456 '), '912903456')
        self.assertEqual(itin.compact('1234-56-789'), '123456789')
        self.assertEqual(itin.validate('912-90-3456'), '912903456')
        self.assertEqual(itin.format('912903456'), '912-90-3456')
        self.assertEqual(itin.format('111223333'), '111-22-3333')
        self.assertEqual(itin.format('123'), '123')

if __name__ == '__main__':
    unittest.main()
