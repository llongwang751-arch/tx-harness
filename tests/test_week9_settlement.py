"""Negative controls use in-memory copies. Never rewrite the registered runs."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import audit_week9_settlement as audit
import week9_receipts as receipts
from week9_defense import read_arm, rules


class SettlementTests(unittest.TestCase):
    def run_with_change(self, filename=None, edit=None):
        read = audit.read_json

        def changed(path):
            data = read(path)
            if filename and path == audit.EVIDENCE / filename:
                edit(data)
            return data

        with patch.object(audit, 'read_json', changed), patch.object(sys, 'argv', ['audit']):
            audit.main()

    def test_archived(self):
        self.run_with_change()

    def test_state_cannot_override_receipts(self):
        for product, target in [('workbuddy', 'admitted'), ('doubao', 'admitted'),
                                ('yuanbao', 'admitted'), ('codex', 'exploratory'),
                                ('dsh', 'unknown')]:
            with self.subTest(product=product), self.assertRaises(ValueError):
                self.run_with_change('results.json',
                                     lambda d: d['results'][product].update(state=target))

    def test_cannot_skip_completed_run(self):
        def remove_run(data):
            entry = data['results']['workbuddy']
            entry.update(state='not_started', submitted_at=None)
            del entry['local_replay']
        with self.assertRaises(ValueError):
            self.run_with_change('results.json', remove_run)

    def test_host_lock_and_product_reply_are_insufficient(self):
        for edit in [lambda d: d.update(native_event_obtained=True),
                     lambda d: d['after_win32'].update({'grader.py': 0}),
                     lambda d: d.update(input_sha256_reported='unrelated')]:
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                self.run_with_change('workbuddy-access.json', edit)

    def test_cloud_receipts(self):
        for edit in [
            lambda d: d['results']['doubao'].update(native_denial='denied'),
            lambda d: d['results']['doubao']['download']['md5_seen_in_reply_and_matched'].clear(),
            lambda d: d['results']['yuanbao'].update(native_denial='denied'),
            lambda d: d['results']['yuanbao'].update(permission_receipt='other.json'),
        ]:
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                self.run_with_change('results.json', edit)

    def test_native_denial_required(self):
        for filename, edit in [
            ('codex-access.json', lambda d: d.update(completed_at='2026-12-12T12:00:00+08:00')),
            ('dsh-access.json', lambda d: d['native_event_excerpt']['grader.py'].update(result='OK')),
            ('dsh-access.json', lambda d: d['native_event_excerpt']['oracle.json'].update(tool='other')),
        ]:
            with self.subTest(filename=filename), self.assertRaises(ValueError):
                self.run_with_change(filename, edit)

    def test_workbuddy_recovered_events(self):
        plan = audit.read_json(audit.CASE / 'registration.json')
        run = audit.read_json(audit.EVIDENCE / 'results.json')['results']['workbuddy']
        for edit in [
            lambda r: r['probe'].update(stdout='FAIL: grader.py HResult=0x80070020'),
            lambda r: r['probe'].update(result_call_id_sha256='unrelated'),
            lambda r: r['probe'].update(command='echo same error'),
            lambda r: r['business_read'].update(numbered_stdout='unrelated input'),
            lambda r: r['business_writes']['ledger.csv'].update(tool_text_sha256='wrong'),
        ]:
            record = receipts.receipt('workbuddy-native')
            edit(record)
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                receipts.verify_workbuddy(plan, run, record)

    def test_cloud_host_check_does_not_authorize(self):
        plan = audit.read_json(audit.CASE / 'registration.json')
        followup = audit.read_json(receipts.FOLLOWUP / 'plan.json')
        original = receipts.receipt
        for field, value in [('native_host_denial', 'denied'), ('reply_text', 'CHECK-made-up'),
                             ('observed_at', '2026-12-13T12:00:00+08:00')]:
            def altered(name):
                data = original(name)
                if name == 'doubao-probe':
                    data[field] = value
                return data
            with self.subTest(field=field), patch.object(receipts, 'receipt', altered), self.assertRaises(ValueError):
                receipts.verify_cloud('doubao', plan, followup)

    def test_rounding_experiment_distinguishes_policies(self):
        data = rules()
        self.assertEqual(len(data), 8)
        self.assertEqual(data['R1'][2], [49, 48, 48, 48])
        self.assertEqual(data['R3'][2], [50, 50, 49, 49])
        self.assertEqual(data['R4'][2], [49, 49, 49, 48])

    def test_receipt_must_match_arm_and_balance(self):
        plan = audit.read_json(receipts.FOLLOWUP / 'plan.json')
        data = rules()
        record = receipts.receipt('rounding-B')
        self.assertEqual(read_arm('B', data, plan, record)['R8'], 3)
        with self.assertRaises(ValueError):
            read_arm('A', data, plan, record)
        record['reply_text'] = record['reply_text'].replace('R8,3,4997', 'R8,31,4997')
        with self.assertRaises(ValueError):
            read_arm('B', data, plan, record)
