"""Restore complete immutable strict reports, preserving every original byte."""
import argparse
import base64
import hashlib
import json
import os
import stat
import sys
import zlib
from pathlib import Path


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def read(p):
    s = p.lstat()
    assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink == 1
    return p.read_bytes()


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    os.umask(0o022)
    a = argparse.ArgumentParser()
    a.add_argument('--package', type=Path, required=True)
    a.add_argument('--output', type=Path, required=True)
    a = a.parse_args()
    chunks = json.loads(read(a.package / 'chunks.json'))
    raw_index = read(a.package / 'complete-index.json')
    assert pin(raw_index) == dict(bytes=1261, sha256='1cf4a3944d3b29a4f5a7b51f401188492c8e3c73c59c7a613f5fc82d671e4ca6')
    index = json.loads(raw_index)
    packed = bytearray()
    names = set()
    for c in chunks['parts']:
        name = Path(c['path'])
        assert not name.is_absolute() and '..' not in name.parts and str(name) not in names
        names.add(str(name))
        text = read(a.package / name)
        assert pin(text) == c['encoded'] and text.endswith(b'\n') and b'\n' not in text[:-1]
        data = base64.b64decode(text[:-1], validate=True)
        assert base64.b64encode(data) + b'\n' == text and pin(data) == c['raw']
        assert c['offset'] == len(packed)
        packed.extend(data)
    assert len(names) == 4 and pin(packed) == chunks['compressed'] == index['compressed'] == dict(
        bytes=256686, sha256='f47d6b303c1e44b39ec7110d8eb772db4eecb23baab760c7d8a8bc3a299188e0')
    d = zlib.decompressobj(16 + zlib.MAX_WBITS)
    payload = d.decompress(packed) + d.flush()
    assert d.eof and not d.unused_data and not d.unconsumed_tail
    assert pin(payload) == index['raw_archive'] == dict(
        bytes=2387359, sha256='006141d3ddf78ab63417df4099bf3345c0eb075c7caf93f0798dc1affd630aff')
    archive = json.loads(payload)
    assert archive['schema'] == 'heptatorch.f64-step16.joint3837.pure-originals.v1'
    assert [{k: v for k, v in row.items() if k != 'base64'} for row in archive['files']] == index['files']
    assert len(archive['files']) == 2
    originals = {}
    for row in archive['files']:
        name = Path(row['path'])
        assert not name.is_absolute() and '..' not in name.parts and str(name) not in originals
        raw = base64.b64decode(row['base64'], validate=True)
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')} and row['mode'] == 0o644
        originals[str(name)] = raw
    pure = json.loads(originals['strict-v1/pure/report.json'])
    comparison = json.loads(originals['strict-v1/pure/comparison/report.json'])
    assert pure['status'] == 'PASS_EXACT_F64_STEP16_JOINT3837'
    assert comparison['status'] == 'PASS_EXACT_FROZEN_PUBLIC12_FIELDS'
    for report in (pure, comparison):
        assert [report[k] for k in ('cases', 'cycles', 'snapshots', 'fields', 'frames', 'difference_count')] == [16, 128, 3168, 38016, 12744, 0]
        assert report['words'] == {'4': 6928}
        assert report['audit'] == {'process_attempts': 0, 'Torch_import_attempts': 0}
    assert comparison['differences'] == [] and len(comparison['negative_controls']) == 5
    assert pure['pure_report'] == pin(originals['strict-v1/pure/comparison/report.json'])
    assert pure['native_report'] == comparison['native'] == dict(
        bytes=4584217, sha256='806bb2055d5396c6bf89a3eb2c88c1b160c0c8a069655e3f97eaa5059b04d290')
    assert pure['reference'] == comparison['reference'] == dict(
        bytes=2431594, sha256='58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc')
    a.output.mkdir(parents=True, exist_ok=False)
    for name, raw in originals.items():
        p = a.output / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open('xb') as f:
            f.write(raw)
        p.chmod(0o644)
        assert read(p) == raw
    with (a.output / 'original-pure-reports.json.gz').open('xb') as f:
        f.write(packed)
    result = dict(schema='heptatorch.f64-step16.joint3837.pure-report-restoration.v1',
                  status='PASS_COMPLETE_ORIGINAL_STRICT_REPORT_RESTORATION',
                  files=2, original_bytes=sum(map(len, originals.values())), compressed=pin(packed),
                  originals={n: pin(b) for n, b in originals.items()}, cases=16, cycles=128,
                  snapshots=3168, fields=38016, frames=12744, words={'4': 6928}, differences=0,
                  negative_controls=comparison['negative_controls'],
                  original_native_reference_report_joins=True, native_executed=False,
                  Torch_executed=False, numeric_comparison_reexecuted=False)
    text = json.dumps(result, sort_keys=True, indent=2) + '\n'
    (a.output / 'restoration-report.json').write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
