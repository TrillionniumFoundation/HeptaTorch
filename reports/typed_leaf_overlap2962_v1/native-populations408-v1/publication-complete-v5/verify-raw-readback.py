#!/usr/bin/env python3
"""Independent full-byte Git publication readback; no native or Torch execution."""
import ast
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

ROOT = Path(__file__).resolve().parent
COMMIT = 'f90f4b2143f8886f8bdb288e398511fa41898036'
rows = []
seen = set()
restored = ROOT / 'repository'
restored.mkdir(exist_ok=False)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


for packet_path in sorted(ROOT.glob('remote-*.json')):
    packet = json.loads(packet_path.read_bytes())
    assert packet['commit'] == COMMIT
    for row in packet['entries']:
        expected, remote = row['expected'], row['remote']
        path = PurePosixPath(expected['path'])
        assert not path.is_absolute() and '..' not in path.parts and str(path) not in seen
        seen.add(str(path))
        assert remote['encoding'] == 'base64' and remote['sha'] == expected['sha']
        encoded = ''.join(remote['content'].split())
        raw = base64.b64decode(encoded, validate=True)
        assert pin(raw) == {k: expected[k] for k in ('bytes', 'sha256')}
        assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == expected['sha']
        assert expected['type'] == 'blob' and expected['mode'] == '100644'
        target = restored / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(raw)
        target.chmod(0o644)
        rows.append({k: expected[k] for k in ('path', 'bytes', 'sha256', 'sha', 'mode', 'type')})
assert len(rows) == 133 and sum(row['bytes'] for row in rows) == 5250764
source = restored / 'reports/typed_leaf_overlap2962_v1/native-populations408-v1/source'
original = (source / 'report.json').read_bytes()
assert pin(original) == {'bytes': 16990, 'sha256': '7136c0e41db0c44b17d416d440bed083a1337ac35596b6fffe2f0cf321f11ac1'}
admission = json.loads(original)
assert admission['total_cases'] == 408 and admission['total_backwards'] == 1224
population_checks = []


def inverse(candidate, edits):
    out = candidate
    for edit in reversed(edits):
        at, before, after = edit['offset'], edit['old'].encode(), edit['new'].encode()
        assert out[at:at + len(after)] == after
        out = out[:at] + before + out[at + len(after):]
    return out


for proof in admission['populations']:
    population = proof['population']
    directory = source / population
    sources = directory / 'source'
    manifest = json.loads((directory / 'source-manifest.json').read_bytes())
    actual_names = {str(path.relative_to(sources)) for path in sources.rglob('*') if path.is_file()}
    assert actual_names == set(manifest)
    for name, expected in manifest.items():
        path = sources / name
        assert pin(path.read_bytes()) == {k: expected[k] for k in ('bytes', 'sha256')}
        assert stat.S_IMODE(path.stat().st_mode) == expected['mode']
    stem = {'full108': 'overlap108', 'full216': 'viewbounds216', 'full84': 'prefix84'}[population]
    fixture = (sources / 'fixture' / (stem + '.py')).read_bytes()
    wrapper = (sources / 'run_bound.py').read_bytes()
    assert pin(fixture) == proof['fixture'] and pin(wrapper) == proof['wrapper']
    assert inverse(fixture, proof['fixture_edits']) == (sources / 'basis-fixture.py').read_bytes()
    assert inverse(wrapper, proof['wrapper_edits']) == (sources / 'basis-run_bound.py').read_bytes()
    compile(fixture, '<whole-published-fixture>', 'exec', dont_inherit=True, optimize=0)
    compile(wrapper, '<whole-published-wrapper>', 'exec', dont_inherit=True, optimize=0)
    packed = (directory / 'source-check.json.gz').read_bytes()
    expanded = gzip.decompress(packed)
    assert pin(packed) == proof['source_check_gzip'] and pin(expanded) == proof['source_check']
    checked = json.loads(expanded)
    count = int(population[4:])
    assert checked['planned_cases'] == len(checked['plan']) == count and checked['backward_calls'] == count * 3
    assert checked['native_executed'] is False and checked['Torch_executed'] is False
    population_checks.append(dict(population=population, source_files=len(manifest), cases=count, full_inverse=True, complete_source_check_gzip_CRC_EOF=True))

failure = source / 'normal-git-v4-failure'
manifest = json.loads((failure / 'complete-process-manifest.json').read_bytes())
packed = (failure / 'complete-process-originals.zip').read_bytes()
assert pin(packed) == manifest['archive']
assert manifest['excluded_subtree'] == 'git' and manifest['original_result'] == 'FAIL' and manifest['original_ref_change_requested'] is False
with zipfile.ZipFile(io.BytesIO(packed)) as archive:
    assert len(archive.infolist()) == len(manifest['files']) == 390
    assert set(archive.namelist()) == set(manifest['files'])
    for info in archive.infolist():
        record = manifest['files'][info.filename]
        assert pin(archive.read(info)) == {k: record[k] for k in ('bytes', 'sha256')}
        assert stat.S_IMODE(info.external_attr >> 16) == record['mode']
    assert archive.testzip() is None
    old = json.loads(archive.read('report.json'))
    terminal = json.loads(archive.read('attempt-00-write-tree.terminal.json'))
    assert old['status'] == 'FAIL' and old['ref_changed'] is False and old['ref_change_status'] == 'not_requested'
    assert terminal['timed_out'] is True and terminal['exit_code'] == -9 and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True
    assert terminal['stdout']['bytes'] == terminal['stderr']['bytes'] == 0
report = dict(status='PASS_ALL133_FINAL_COMMIT_BYTES_FULL_SOURCE_INVERSES_AND_ORIGINAL_V4_LOG_ARCHIVE', commit=COMMIT, files=len(rows), total_bytes=sum(row['bytes'] for row in rows), all_whole_remote_Git_blobs_length_SHA256_Git_SHA_checked=True, populations=population_checks, original_v4_complete_process_archive_files=390, original_v4_failure_retained=True, original_v4_ref_change_requested=False, original2954_archive_parts_in_full_blob_readback=True, original2954_archive_independent_unpack_previously_completed_at='1ba911b76f83b089dee4c1fc21fab22895b2c623', new_native_or_Torch_execution=False, new_numerical_qualification_granted=False, full_pytorch_rewrite_complete=False, entries=rows)
(ROOT / 'verification.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k != 'entries'}, sort_keys=True))
