"""Mandatory V2 registry boundary. Verify a private, externally pinned snapshot.

The caller supplies the trusted digest from independent custody, not a digest
computed from a received bundle on the spot. This is integrity, not identity.
"""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

import pandas as pd

MAX_BYTES = 16 * 1024 * 1024
HERE = Path(__file__).resolve().parent
CLI = HERE / 'review_packet/reduced_disclosure_v2/review_gate_cli.mjs'
NAMES = ('roster.csv', 'review_A.csv', 'review_B.csv', 'lock_A.json',
         'lock_B.json', 'resolution.csv')
KEYS = (*NAMES, 'merged.csv', 'candidates.csv')
HEX = re.compile(r'[0-9a-f]{64}\Z')
CONTEXT = ('region', 'states', 'start', 'end', 'family_id')


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read_private(path):
    p = Path(path)
    before = p.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError('review input must be a regular non-symlink file')
    fd = os.open(p, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0))
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or (st.st_dev, st.st_ino) != (before.st_dev, before.st_ino):
            raise ValueError('review input changed during open')
        if st.st_size > MAX_BYTES:
            raise ValueError('review input exceeds size limit')
        b = f.read(MAX_BYTES + 1)
        end = os.fstat(f.fileno())
        if len(b) != st.st_size or (end.st_size, end.st_mtime_ns, end.st_ctime_ns) != (st.st_size, st.st_mtime_ns, st.st_ctime_ns):
            raise ValueError('review input changed during read')
    return b


def no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError('duplicate trust manifest key')
        out[k] = v
    return out


def parse_csv(b):
    # Same bytes passed to Node; no implicit NA conversion in review strings.
    return pd.read_csv(io.BytesIO(b), dtype=str, keep_default_na=False, encoding='utf-8-sig')


def validate_context(roster, candidates):
    cols = ['episode_id', *CONTEXT]
    if not set(cols).issubset(roster) or not set(cols + ['eligible']).issubset(candidates):
        raise ValueError('missing roster/candidate context columns')
    if roster.episode_id.duplicated().any() or candidates.episode_id.duplicated().any():
        raise ValueError('duplicate candidate or roster ID')
    raw = candidates.eligible.str.strip().str.lower()
    if not raw.isin(['true', 'false']).all():
        raise ValueError('candidate eligible must be True/False')
    e = candidates.loc[raw == 'true', cols].set_index('episode_id').sort_index()
    a = roster[cols].set_index('episode_id').sort_index()
    if e.empty or not a.equals(e):
        raise ValueError('roster does not match eligible candidate IDs and context')


def verify_bundle(bundle, trust_sha256, review_path, candidate_path):
    """Return validated byte snapshots and hashes; raise before output creation."""
    if not bundle or not isinstance(trust_sha256, str) or not HEX.fullmatch(trust_sha256):
        raise ValueError('human registry requires --review-bundle and externally held --review-trust-sha256')
    root = Path(bundle)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('review bundle must be a private directory')
    trust_bytes = read_private(root / 'trust.json')
    if digest(trust_bytes) != trust_sha256:
        raise ValueError('trusted manifest digest mismatch')
    trust = json.loads(trust_bytes.decode('utf-8'), object_pairs_hook=no_duplicates)
    if not isinstance(trust, dict) or set(trust) != {'version', 'sha256'} or type(trust['version']) is not int or trust['version'] != 1:
        raise ValueError('invalid trust manifest schema')
    h = trust['sha256']
    if not isinstance(h, dict) or set(h) != set(KEYS) or any(not isinstance(v, str) or not HEX.fullmatch(v) for v in h.values()):
        raise ValueError('invalid trust manifest hashes')
    snapshots = {n: read_private(root / n) for n in NAMES}
    snapshots['merged.csv'] = read_private(review_path)
    snapshots['candidates.csv'] = read_private(candidate_path)
    if any(digest(b) != h[n] for n, b in snapshots.items()):
        raise ValueError('review bundle input hash mismatch')
    roster, candidates = (parse_csv(snapshots[n]) for n in ('roster.csv', 'candidates.csv'))
    validate_context(roster, candidates)
    # Immutable in-memory snapshots are the source of the actual pandas inputs.
    # The Node child validates private copies of these same exact bytes.
    with tempfile.TemporaryDirectory(prefix='tsa-review-gate-') as tmp:
        for n in (*NAMES, 'merged.csv'):
            p = Path(tmp) / n
            with p.open('xb') as f:
                f.write(snapshots[n])
        cmd = ['node', str(CLI), 'final', *[str(Path(tmp) / n) for n in (*NAMES, 'merged.csv')]]
        # NAMES order is roster, A, B, lock A, lock B, resolution.
        # No inherited NODE_OPTIONS (can preload arbitrary JavaScript).
        env = {k: v for k, v in os.environ.items() if k not in {'NODE_OPTIONS', 'NODE_PATH'}}
        try:
            result = subprocess.run(cmd, check=False, capture_output=True, text=True, timeout=30, env=env)
        except (OSError, subprocess.SubprocessError) as exc:
            raise ValueError('Node validation unavailable or timed out') from exc
        if result.returncode != 0:
            # Do not emit private review evidence in CI or public logs.
            raise ValueError('Node final review gate refused bundle; inspect privately')
        marker = 'FINAL STRUCTURAL PASS; merged SHA256 ' + h['merged.csv'] + '; not scientific approval'
        if not result.stdout.splitlines() or result.stdout.splitlines()[-1] != marker:
            raise ValueError('Node final review gate did not attest exact snapshot digest')
        # Check JSON report as well, not a substring or cached status file.
        report = json.loads('\n'.join(result.stdout.splitlines()[:-1]))
        if not isinstance(report, dict) or report.get('errors') != []:
            raise ValueError('invalid final review gate report')
    return snapshots, {'version': 1, 'trust_sha256': trust_sha256, 'sha256': dict(h)}


def authorize_registry(automated, population, bundle, trust_sha256, review_path, candidate_path):
    """Enforce mutually exclusive human and automated entry paths."""
    if automated:
        if bundle is not None or trust_sha256 is not None:
            raise ValueError('automated sizing cannot accept a human review bundle')
        review = pd.read_csv(review_path, dtype=str, keep_default_na=False)
        if 'decision' not in review or review.decision.str.strip().ne('').any():
            raise ValueError('automated sizing requires a blank decision sheet')
        return None, None
    if population != 'primary':
        raise ValueError('reviewed supplement not supported by V2 gate; requires prospective separate implementation')
    return verify_bundle(bundle, trust_sha256, review_path, candidate_path)
