"""Negative controls use in-memory copies. Never rewrite the registered runs."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import audit_week9_settlement as audit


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
