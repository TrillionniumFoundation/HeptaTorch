import base64
import gzip
import hashlib
import json
import os
import stat
import sys
import zlib
from pathlib import Path

ROOT = Path('/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v2')
OUT = Path('/tmp/HeptaTorch-F64-step16-joint3837-pure-math-readback-H-v1')
EXPECTED = {
    'strict-v1/pure/report.json': {'bytes': 429320, 'sha256': '821a05cca64fb7bce9c9b016c5f2ef4a4ba1f528ccb07f065f4d17476b44d7c6'},
    'strict-v1/pure/comparison/report.json': {'bytes': 1360629, 'sha256': '520fc7eff57401f4a77237dbe93296f28d429eb9d5b26cd2d850940cd9db3172'},
}
AUDIT = {'process_attempts': 0, 'Torch_import_attempts': 0}


def audit(event, args):
    if event.startswith('subprocess') or event in ('os.system', 'os.posix_spawn', 'os.fork', 'os.forkpty'):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('pure report transport cannot run a workload')
    if event == 'import' and args and (str(args[0]) == 'torch' or str(args[0]).startswith('torch.')):
        AUDIT['Torch_import_attempts'] += 1
        raise RuntimeError('pure report transport cannot collect Torch')


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def identity(s):
    return [s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_nlink, s.st_mtime_ns, s.st_ctime_ns]


assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
sys.addaudithook(audit)
os.umask(0o022)
rows = []
originals = {}
for name, expected in sorted(EXPECTED.items()):
    path = ROOT / name
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1
    assert stat.S_IMODE(before.st_mode) == 0o644
    data = path.read_bytes()
    assert pin(data) == expected and identity(before) == identity(path.lstat())
    originals[name] = data
    rows.append(dict(path=name, original_path=str(path), mode=0o644,
                     physical=identity(before), **pin(data),
                     base64=base64.b64encode(data).decode('ascii')))
raw = (json.dumps(dict(schema='heptatorch.f64-step16.joint3837.pure-originals.v1', files=rows),
                  sort_keys=True, separators=(',', ':')) + '\n').encode()
packed = gzip.compress(raw, compresslevel=6, mtime=0)
decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
restored = decoder.decompress(packed) + decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored == raw
again = json.loads(restored)
assert len(again['files']) == 2
for row in again['files']:
    data = base64.b64decode(row['base64'], validate=True)
    assert data == originals[row['path']] and pin(data) == EXPECTED[row['path']]
    path = Path(row['original_path'])
    assert identity(path.lstat()) == row['physical'] and path.read_bytes() == data
OUT.mkdir(parents=True, exist_ok=False)
with (OUT / 'original-pure-reports.json.gz').open('xb') as stream:
    stream.write(packed)
(OUT / 'original-pure-reports.json.gz').chmod(0o644)
assert (OUT / 'original-pure-reports.json.gz').read_bytes() == packed
index = dict(schema='heptatorch.f64-step16.joint3837.pure-originals-index.v1',
             files=[{k: v for k, v in row.items() if k != 'base64'} for row in rows],
             raw_archive=pin(raw), compressed=pin(packed))
index_bytes = (json.dumps(index, sort_keys=True, indent=2) + '\n').encode()
with (OUT / 'complete-index.json').open('xb') as stream:
    stream.write(index_bytes)
(OUT / 'complete-index.json').chmod(0o644)
assert AUDIT == {'process_attempts': 0, 'Torch_import_attempts': 0}
report = dict(schema='heptatorch.f64-step16.joint3837.pure-report-transport.v1',
              status='PASS_COMPLETE_ORIGINAL_PURE_REPORT_TRANSPORT_ONLY',
              originals=2, original_bytes=sum(len(v) for v in originals.values()),
              original_files=EXPECTED, compressed=pin(packed), raw_archive=pin(raw),
              index=pin(index_bytes), gzip_crc_eof_verified=True,
              original_bytes_mode_identity_unchanged=True, audit=AUDIT,
              native_executed=False, Torch_executed=False, numerical_comparison_reexecuted=False)
with (OUT / 'report.json').open('x') as stream:
    stream.write(json.dumps(report, sort_keys=True, indent=2) + '\n')
(OUT / 'report.json').chmod(0o644)
print(json.dumps(report, sort_keys=True))
