#!/usr/bin/env python3
"""Preserve one completed D7 native cohort without executing any application."""
import argparse, base64, hashlib, json, os, zipfile
from pathlib import Path
D = Path(__file__).resolve().parent
T = Path('/tmp/heptatorch-precision-f32-sum-boundary-d7-v1')
O = Path('/tmp/heptatorch-precision-f32-sum-boundary-d7-custody-v1')

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def physical(path):
    st = path.lstat()
    return [str(getattr(st, name)) for name in ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')]

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == raw

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--request-sha256', required=True)
    parser.add_argument('--process', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    a = parser.parse_args()
    request = a.request
    original_request = request.read_bytes()
    assert pin(original_request)['sha256'] == a.request_sha256
    q = json.loads(original_request)
    assert q['kind'] == 'candidate-native' and q['cohort_name'] in ('rank4', 'short', 'layout', 'long')
    dest = a.output
    assert not dest.exists()
    output = Path(q['output'])
    process = a.process
    assert output.is_dir() and process.is_dir()
    assert (process/'REQUEST.json').read_bytes() == original_request
    terminal = json.loads((process/'TERMINAL.json').read_bytes())
    report_path = Path(q['persistent_report'])
    report = json.loads(report_path.read_bytes()) if report_path.is_file() else {}
    if report_path.is_file():
        assert report_path.read_bytes() == (output/'REPORT.json').read_bytes()
    D = Path(q['worker']['path']).parent
    selected = {}
    def add(name, path):
        path = Path(path)
        assert name not in selected and path.is_file() and not path.is_symlink()
        selected[name] = path
    add('execution/original-request.json', request)
    if report_path.is_file():
        add('execution/persistent-REPORT.json', report_path)
    for root, label in ((process, 'process'), (output, 'result')):
        for path in sorted(root.rglob('*')):
            if path.is_file():
                add('execution/'+label+'/'+path.relative_to(root).as_posix(), path)
    for path in sorted(D.iterdir()):
        if path.is_file() and (path.suffix == '.py' or path.name in ('PREDECLARED.json', 'COMPLETE_CONTROL_RELATION.json', 'FIXED_NATIVE_IDENTITY.json')):
            add('controls/'+path.name, path)
    for i, r in enumerate(q['control_inputs']+[q['worker']]):
        path = Path(r['path'])
        assert pin(path.read_bytes()) == r['content']
        add('inputs/request-role-%02d-'%i+path.name, path)
    manifest = json.loads(Path(q['client_manifest']['path']).read_bytes())
    client = Path(q['client'])/'heptatorch'
    assert len(manifest) == 16 and set(manifest) == {x.relative_to(client).as_posix() for x in client.rglob('*.py')}
    for name, wanted in sorted(manifest.items()):
        path = client/name
        assert pin(path.read_bytes()) == wanted
        add('inputs/client/heptatorch/'+name, path)
    rows = []
    for name, path in sorted(selected.items()):
        ph = physical(path)
        raw = path.read_bytes()
        assert physical(path) == ph
        rows.append(dict(member=name, path=str(path), physical_decimal_strings=ph, **pin(raw)))
    total = sum(r['bytes'] for r in rows)
    assert total <= 134217728
    members = dict(schema='heptatorch.D7.sum-boundary.one-cohort.complete-original-census.v1',
        cohort=q['cohort_name'], rows=rows, original_count=len(rows), original_bytes=total,
        observed_worker_status=report.get('status'), observed_terminal_status=terminal.get('status'),
        cases=report.get('completed_cases'), passed_cases=report.get('passed_cases'), stages=report.get('completed_stages'),
        frames=report.get('frames'), actual_public53=report.get('actual_public53'), differences=report.get('differences'),
        exact_original_reference_included=True, complete_client16_included=True,
        external_closures='Complete source113, native65/MACHINE objects and image are separately preserved by root; this capsule includes their complete actual binding and original MACHINE report.',
        no_native_Torch_VM_or_compiler_execution=True)
    mr = enc(members)
    dest.mkdir(parents=True)
    put(dest/'MEMBERS.json', mr)
    archive = dest/'COMPLETE_ORIGINALS.zip'
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for r in rows:
            path = Path(r['path'])
            assert physical(path) == r['physical_decimal_strings']
            raw = path.read_bytes()
            assert pin(raw) == {k:r[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
            z.writestr(r['member'], raw)
        z.writestr('MEMBERS.json', mr)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.infolist()) == len(rows)+1
        assert set(z.namelist()) == set(selected)|{'MEMBERS.json'}
        assert z.read('MEMBERS.json') == mr
        for r in rows:
            path = Path(r['path'])
            raw = path.read_bytes()
            assert physical(path) == r['physical_decimal_strings']
            assert pin(raw) == {k:r[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
            assert z.read(r['member']) == raw
    raw = archive.read_bytes()
    assert len(raw) <= 16777216
    parts = []
    for i, offset in enumerate(range(0, len(raw), 131072)):
        data = raw[offset:offset+131072]
        pr = enc(dict(schema='heptatorch.complete-originals.lossless-transport.v1', offset=offset,
                      base64=base64.b64encode(data).decode(), **pin(data)))
        name = 'parts/part-%04d.json'%i
        put(dest/name, pr)
        parts.append(dict(path=name, offset=offset, decoded_bytes=len(data), decoded_sha256=pin(data)['sha256'], **pin(pr)))
    rebuilt = bytearray()
    for r in parts:
        pr = (dest/r['path']).read_bytes()
        assert pin(pr) == {k:r[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
        part = json.loads(pr)
        data = base64.b64decode(part['base64'], validate=True)
        assert part['offset'] == len(rebuilt)
        assert pin(data) == {k:part[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
        rebuilt.extend(data)
    assert bytes(rebuilt) == raw
    index = dict(schema='heptatorch.D7.sum-boundary.one-cohort.complete-custody-index.v1', cohort=q['cohort_name'],
        members=pin(mr), zip=pin(raw), original_count=len(rows), original_bytes=total,
        ZIP_members=len(rows)+1, parts=parts, all_originals_CRC_byte_exact=True, all_carriers_reconstructed_equal=True)
    put(dest/'INDEX.json', enc(index))
    summary = dict(schema='heptatorch.D7.sum-boundary.one-cohort.actual-custody.v1',
        status='PASS_COMPLETE_ORIGINALS_AND_ALL_BYTE_INVERSES', cohort=q['cohort_name'],
        INDEX=pin(enc(index)), members=pin(mr), zip=pin(raw), original_count=len(rows), original_bytes=total,
        ZIP_members=len(rows)+1, parts=len(parts), observed_worker_status=report.get('status'),
        observed_terminal_status=terminal.get('status'), all_original_physical_entities_stable=True,
        no_native_Torch_VM_or_compiler_execution=True)
    put(dest/'REPORT.json', enc(summary))
    print(json.dumps(summary))

if __name__ == '__main__':
    main()
