#!/usr/bin/env python3
"""Run real filesystem identity controls, then one new source-v4 preparation."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
ROOT = Path('/tmp/heptatorch-resource7-image16-c10d-v1')
BOOT = ROOT / 'incoming/bootstrap_source_v4.py'
BOOT_SHA = '22eecd4c056283a32f2136584ffe9cbb18ffe7214443ac87fb0f0b920e7a80a0'
OUT = ROOT / 'source-v4-recovery-controls'
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert sys.version_info[:2] == (3, 12)
assert shutil.disk_usage(ROOT).free >= 22 * (1 << 30)
assert not OUT.exists()
raw = BOOT.read_bytes()
assert hashlib.sha256(raw).hexdigest() == BOOT_SHA
spec = importlib.util.spec_from_file_location('bootstrap_v4_actual_metadata_controls', BOOT)
module = importlib.util.module_from_spec(spec)
exec(compile(raw, str(BOOT), 'exec', dont_inherit=True), module.__dict__)
OUT.mkdir()
controls = []
with tempfile.TemporaryDirectory(prefix='actual-read-', dir=OUT) as name:
    p = Path(name) / 'complete.bin'
    original = b'complete original input\n'
    p.write_bytes(original)
    p.chmod(0o640)
    os.utime(p, ns=(1000000000, 2000000000))
    before = p.stat()
    assert module.read(p, hashlib.sha256(original).hexdigest()) == original
    after = p.stat()
    assert before.st_atime_ns != after.st_atime_ns
    controls.append(dict(name='actual_read_changes_only_atime', passed=True,
                         before_atime_ns=before.st_atime_ns, after_atime_ns=after.st_atime_ns))
    class Changed:
        def __init__(self, path, mutation):
            self.path, self.mutation = path, mutation
        def lstat(self):
            return self.path.lstat()
        def is_symlink(self):
            return self.path.is_symlink()
        def read_bytes(self):
            value = self.path.read_bytes()
            self.mutation(self.path)
            return value
    def reject(name, path, expected=None):
        try:
            module.read(path, expected)
        except AssertionError:
            controls.append(dict(name=name, rejected=True))
        else:
            raise AssertionError('unexpected acceptance: ' + name)
    reject('content_changed_after_full_read', Changed(p, lambda q:q.write_bytes(b'altered complete input\n')),
           hashlib.sha256(original).hexdigest())
    p.write_bytes(original)
    p.chmod(0o640)
    reject('mode_changed_after_full_read', Changed(p, lambda q:q.chmod(0o600)))
    reject('wrong_whole_sha256', p, '0' * 64)
    indirect = Path(name) / 'indirect.bin'
    indirect.symlink_to(p)
    reject('symlink_input', indirect)
    hard = Path(name) / 'hard.bin'
    os.link(p, hard)
    reject('multiply_linked_input', p)
assert BOOT.read_bytes() == raw
report = dict(schema='heptatorch.original7.source-bootstrap-atime-controls.v1',
    status='PASS_ACTUAL_ATIME_READ_AND_ALL_CONTENT_IDENTITY_REFUSALS',
    source_sha256=BOOT_SHA, positive_controls=1, refusal_controls=5, controls=controls,
    HIA_executed=False, Torch_executed=False, original7_executed=False,
    original_assertions_modified=False, prior_failure_job='1a28437159e-774e-21f9',
    recovery_is_after_authoritative_failure=True)
(OUT / 'report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
print(json.dumps(report, sort_keys=True), flush=True)
module.main()
