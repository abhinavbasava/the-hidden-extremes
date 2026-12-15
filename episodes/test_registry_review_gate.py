"""Real Python -> Node integration using synthetic records only."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
import registry_review_gate as gate

sys.path.insert(0, str(gate.CLI.parent))
import test_cli as fixture


class RegistryGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='tsa-registry-synthetic-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.paths = fixture.fixture(self.root)
        fixture.locks(self.paths)
        self.bundle = self.root / 'bundle'
        self.bundle.mkdir()
        for name, key in zip(gate.NAMES, ('R', 'A', 'B', 'LA', 'LB', 'F')):
            shutil.copyfile(self.paths[key], self.bundle / name)
        self.candidate = self.root / 'candidates.csv'
        r = pd.read_csv(self.paths['R'], dtype=str)
        r['eligible'] = True
        r.to_csv(self.candidate, index=False)
        self.merged = self.paths['M']
        self.pin = self.repin()

    def repin(self):
        files = {n: self.bundle / n for n in gate.NAMES}
        files.update({'merged.csv': self.merged, 'candidates.csv': self.candidate})
        manifest = {'version': 1, 'sha256': {n: gate.digest(p.read_bytes()) for n, p in files.items()}}
        b = (json.dumps(manifest, indent=2) + '\n').encode()
        (self.bundle / 'trust.json').write_bytes(b)
        return gate.digest(b)

    def authorize(self, **kwargs):
        args = dict(automated=False, population='primary', bundle=self.bundle, trust_sha256=self.pin, review_path=self.merged, candidate_path=self.candidate)
        args.update(kwargs)
        return gate.authorize_registry(**args)

    def edit(self, p, column, value, row=0):
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        df.loc[row, column] = value
        df.to_csv(p, index=False)

    def relock(self, role):
        # Test only: deliberate regeneration with a new external pin.
        lock = self.bundle / f'lock_{role}.json'
        lock.unlink()
        import subprocess
        subprocess.run(['node', str(gate.CLI), 'lock', str(self.bundle/'roster.csv'), str(self.bundle/f'review_{role}.csv'), role, str(lock)], check=True, capture_output=True)

    def test_valid_snapshot(self):
        snap, meta = self.authorize()
        self.assertEqual(meta['trust_sha256'], self.pin)
        self.assertEqual(snap['merged.csv'], self.merged.read_bytes())
        self.assertEqual(meta['sha256']['merged.csv'], hashlib.sha256(snap['merged.csv']).hexdigest())
        self.assertEqual(len(gate.parse_csv(snap['merged.csv'])), 56)
        self.merged.write_bytes(b'changed after validation')
        self.assertEqual(len(gate.parse_csv(snap['merged.csv'])), 56)

    def test_missing_bundle(self):
        with self.assertRaises(ValueError): self.authorize(bundle=None)

    def test_missing_pin(self):
        with self.assertRaises(ValueError): self.authorize(trust_sha256=None)

    def test_wrong_pin(self):
        with self.assertRaises(ValueError): self.authorize(trust_sha256='0'*64)

    def test_invalid_pin(self):
        with self.assertRaises(ValueError): self.authorize(trust_sha256='not a digest')

    def test_each_input_tamper(self):
        for n in gate.KEYS:
            with self.subTest(n=n):
                p = self.bundle/n if n in gate.NAMES else self.merged if n=='merged.csv' else self.candidate
                before = p.read_bytes()
                p.write_bytes(before+b' ')
                with self.assertRaises(ValueError): self.authorize()
                p.write_bytes(before)

    def test_recreated_lock_and_manifest_refused_by_old_pin(self):
        self.edit(self.bundle/'review_A.csv', 'reason', 'tampered')
        self.relock('A')
        self.repin()
        with self.assertRaisesRegex(ValueError, 'trusted manifest digest mismatch'): self.authorize()

    def test_context_changed_even_with_repin(self):
        self.edit(self.candidate, 'states', 'Wrong')
        self.pin = self.repin()
        with self.assertRaisesRegex(ValueError, 'roster does not match'): self.authorize()

    def test_candidate_eligibility_changed(self):
        self.edit(self.candidate, 'eligible', 'False')
        self.pin = self.repin()
        with self.assertRaisesRegex(ValueError, 'roster does not match'): self.authorize()

    def test_candidate_family_changed(self):
        self.edit(self.candidate, 'family_id', 'Wrong')
        self.pin = self.repin()
        with self.assertRaisesRegex(ValueError, 'roster does not match'): self.authorize()

    def test_duplicate_candidate(self):
        df = pd.read_csv(self.candidate)
        pd.concat([df, df.iloc[:1]]).to_csv(self.candidate, index=False)
        self.pin = self.repin()
        with self.assertRaisesRegex(ValueError, 'duplicate'): self.authorize()

    def test_invalid_eligible(self):
        self.edit(self.candidate, 'eligible', 'maybe')
        self.pin = self.repin()
        with self.assertRaisesRegex(ValueError, 'eligible must'): self.authorize()

    def test_repin_does_not_override_node(self):
        self.edit(self.merged, 'decision', 'exclude')
        self.pin = self.repin()
        with self.assertRaisesRegex(ValueError, 'Node final review gate refused'): self.authorize()

    def test_boundary_dismissal_cannot_override_insufficient_ground(self):
        p = self.bundle/'review_A.csv'
        for c,v in [('ground_end_support','insufficient'), ('boundary_request','trim'), ('boundary_request_details','fixture')]: self.edit(p,c,v)
        self.relock('A')
        self.edit(self.bundle/'resolution.csv','boundary_resolution','dismissed')
        self.pin = self.repin()
        with self.assertRaisesRegex(ValueError, 'Node final review gate refused'): self.authorize()

    def test_failed_node(self):
        with patch.object(gate.subprocess, 'run', side_effect=FileNotFoundError):
            with self.assertRaisesRegex(ValueError, 'unavailable'): self.authorize()

    def test_fake_success_no_digest(self):
        from types import SimpleNamespace
        with patch.object(gate.subprocess, 'run', return_value=SimpleNamespace(returncode=0, stdout='success')):
            with self.assertRaisesRegex(ValueError, 'did not attest'): self.authorize()

    def test_duplicate_trust_json(self):
        p = self.bundle/'trust.json'
        b = p.read_bytes().replace(b'"version": 1', b'"version": 2, "version": 1')
        p.write_bytes(b)
        with self.assertRaisesRegex(ValueError,'duplicate trust'): self.authorize(trust_sha256=gate.digest(b))

    def test_symlink_input(self):
        p = self.bundle/'review_A.csv'
        backup = self.root/'backup.csv'; p.rename(backup); p.symlink_to(backup)
        with self.assertRaisesRegex(ValueError,'regular non-symlink'): self.authorize()

    def test_automated_cannot_accept_human_bundle(self):
        with self.assertRaisesRegex(ValueError,'automated sizing cannot'): self.authorize(automated=True)

    def test_automated_cannot_accept_decisions(self):
        with self.assertRaisesRegex(ValueError,'blank decision sheet'): self.authorize(automated=True,bundle=None,trust_sha256=None)

    def test_automated_blank_sheet(self):
        df=pd.read_csv(self.merged); df['decision']=''; df.to_csv(self.merged,index=False)
        self.assertEqual(self.authorize(automated=True,bundle=None,trust_sha256=None),(None,None))

    def test_supplement_refused(self):
        with self.assertRaisesRegex(ValueError,'supplement'): self.authorize(population='supplement')

if __name__=='__main__': unittest.main(verbosity=2)
