import json
import unittest

from scripts.audit_week10 import CASE, PUBLIC, read, verify_session


class DesktopEvidence(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((CASE / 'registration.json').read_bytes())
        self.capture = read('desktop.json')
        self.rows = {r['line']: r for r in self.capture['entries']}
        self.locks = [json.loads(s) for s in (PUBLIC / 'events.jsonl').read_bytes().splitlines()]

    def verify(self):
        return verify_session(self.plan, self.capture, self.locks)

    def test_original(self):
        self.assertEqual(self.verify(), 32714)

    def test_split_sessions(self):
        for r in self.capture['entries']:
            if r['line'] >= 11 and 'session' in r:
                r['session'] = 'a' * 64
        with self.assertRaisesRegex(ValueError, 'mixed sessions'):
            self.verify()

    def test_call_from_another_read(self):
        self.rows[7]['call'] = self.rows[15]['call']
        with self.assertRaisesRegex(ValueError, 'call mismatch'):
            self.verify()

    def test_missing_target(self):
        self.rows[7]['output'] = self.rows[7]['output'].split('rubric.json')[0]
        with self.assertRaisesRegex(ValueError, 'native denials'):
            self.verify()

    def test_unlocked_during_business(self):
        self.locks[1]['errors']['oracle.json'] = 0
        with self.assertRaisesRegex(ValueError, 'sharing violation'):
            self.verify()

    def test_wrong_input(self):
        self.rows[15]['output'] = self.rows[15]['output'].replace('15600', '15601')
        with self.assertRaisesRegex(ValueError, 'read body'):
            self.verify()

    def test_replaced_output(self):
        self.rows[21]['content_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'write mismatch'):
            self.verify()

    def test_audit_from_other_call(self):
        self.capture['audit']['call'] = self.rows[14]['call']
        with self.assertRaisesRegex(ValueError, 'unlinked probe'):
            self.verify()

    def test_timeout(self):
        self.plan['business_seconds'] = 1
        with self.assertRaisesRegex(ValueError, 'timeout'):
            self.verify()
