#!/usr/bin/env python3
"""Restore complete D7 training bytes and run only the original pure wire/stage readers."""
import argparse, base64, binascii, hashlib, io, json, os, resource, runpy, signal, stat, struct, time, types, zipfile, zlib
from pathlib import Path, PurePosixPath

def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob_sha=hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest())

def enc(x):
    return (json.dumps(x, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def safe(s):
    p = PurePosixPath(s)
    assert not p.is_absolute() and '..' not in p.parts and '\\' not in s and p.as_posix() == s
    return p

def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        assert f.write(b) == len(b)
    assert p.read_bytes() == b

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--frozen', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    signal.alarm(90)
    os.nice(max(0, 19 - os.nice(0)))
    start, cpu = time.monotonic(), time.process_time()
    assert a.output.is_absolute() and not a.output.exists()
    a.output.mkdir(parents=True)
    raw = (a.frozen / 'INDEX.json').read_bytes()
    assert pin(raw) == dict(bytes=4652, sha256='99204eb0df8cb178443d93ffb99270d7eea91cada497bd7f5e11e8e0f269d15f', git_blob_sha='8237d148848094803b9d8a498ca420d3c2090a31')
    index = json.loads(raw)
    pieces, offset = [], 0
    for row in index['parts']:
        raw = (a.frozen / safe(row['path'])).read_bytes()
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
        part = json.loads(raw)
        assert part['schema'] == 'heptatorch.complete-binary-custody-part.v1'
        assert part['offset'] == row['offset'] == offset
        data = base64.b64decode(part['base64'], validate=True)
        assert pin(data) == {k: part[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
        assert len(data) == row['decoded_bytes'] and pin(data)['sha256'] == row['decoded_sha256']
        pieces.append(data)
        offset += len(data)
    carrier = b''.join(pieces)
    del pieces
    assert pin(carrier) == index['zip'] and len(carrier) == 1196958
    tail = struct.unpack_from('<IHHHHIIH', carrier, len(carrier) - 22)
    assert tail[:5] == (0x06054b50, 0, 0, 85, 85) and tail[-1] == 0 and tail[5] + tail[6] == len(carrier) - 22
    with zipfile.ZipFile(io.BytesIO(carrier)) as z:
        infos = z.infolist()
        assert len(infos) == len(set(z.namelist())) == 85 and z.start_dir == tail[6]
        mb = z.read('MEMBERS.json')
        assert pin(mb) == index['members']
        manifest = json.loads(mb)
        rows = {r['member']: r for r in manifest['rows']}
        assert len(rows) == index['original_count'] == 84 and set(z.namelist()) == set(rows) | {'MEMBERS.json'}
        cursor = total = 0
        for zi in sorted(infos, key=lambda value: value.header_offset):
            safe(zi.filename)
            assert not zi.is_dir() and zi.header_offset == cursor and zi.flag_bits == 0
            h = struct.unpack_from('<IHHHHHIIIHH', carrier, cursor)
            assert h[0] == 0x04034b50 and h[2] == 0 and h[3] == zi.compress_type == 8
            assert (h[6], h[7], h[8]) == (zi.CRC, zi.compress_size, zi.file_size)
            ns = cursor + 30
            assert carrier[ns:ns + h[9]] == zi.filename.encode()
            cs = ns + h[9] + h[10]
            ce = cs + zi.compress_size
            assert ce <= z.start_dir
            dec = zlib.decompressobj(-15)
            body = dec.decompress(carrier[cs:ce], zi.file_size + 1) + dec.flush()
            assert dec.eof and not dec.unused_data and not dec.unconsumed_tail
            assert len(body) == zi.file_size and binascii.crc32(body) & 0xffffffff == zi.CRC and z.read(zi.filename) == body
            assert zi.external_attr >> 16 == stat.S_IFREG | 0o644
            if zi.filename == 'MEMBERS.json':
                assert body == mb
            else:
                row = rows[zi.filename]
                assert pin(body) == {k: row[k] for k in ('bytes', 'sha256', 'git_blob_sha')}
                assert len(row['physical_decimal_strings']) == 7 and all(type(x) is str for x in row['physical_decimal_strings'])
                put(a.output / 'restored' / safe(zi.filename), body)
                total += len(body)
            cursor = ce
        assert cursor == z.start_dir and total == index['original_bytes'] == manifest['original_bytes'] == 16253770
        put(a.output / 'ORIGINAL_MEMBERS.json', mb)
    root = a.output / 'restored'
    controls = root / 'controls-v2'
    def module(name, sha):
        path = controls / name
        assert pin(path.read_bytes())['sha256'] == sha
        return types.SimpleNamespace(**runpy.run_path(str(path), run_name='complete_pure_' + name.replace('.', '_')))
    C = module('JOIN_COMMON.py', 'e2aadb77d56011fa43dd4576b50244df389bebc7daac610d818a11b7e10e6f63')
    P = module('PROC_EXIT_NATIVE_HELPERS.v2.py', '1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13')
    W = module('CHECK_TRAINING4_D7.v1.py', '90acdc86b13753fc4e657d9741a2dff4f4a6a8183e8d354f8ff099e08e67e7b8')
    assert P.children() == []
    paths = sorted(p for p in root.rglob('*') if p.is_file())
    initial = [C.binding(p) for p in paths]
    qraw = (controls / 'NATIVE_REQUEST.json').read_bytes()
    assert pin(qraw)['sha256'] == '454b26f9bb1b1da821a4a3ba2324f92d772f17db113a74fb454eb0d372fbfff3'
    q = json.loads(qraw)
    actual_root = root / 'actual-training-native4-v1'
    nraw = (actual_root / 'result/REPORT.json').read_bytes()
    traw = (actual_root / 'TERMINAL.json').read_bytes()
    rraw = (root / 'fixed-inputs/role-16-REPORT.json').read_bytes()
    assert pin(nraw) == index['original_report'] and pin(traw) == index['original_terminal']
    assert pin(rraw) == q['reference']['content'] and pin(rraw)['sha256'] == 'ef15dd4f7f45f3ecd45a62db22d19ebb92749c4cf0a716cde2e613a285bbedf7'
    native, terminal, reference = json.loads(nraw), json.loads(traw), json.loads(rraw)
    assert native['status'] == 'PASS_ACTUAL_NATIVE_ALL4_TRAINING_CASES' and native['completed_cases'] == native['passed_cases'] == 4 and native['completed_stages'] == 52
    assert reference['status'] == 'PASS_ACTUAL_FIXED_TORCH_ALL4_TRAINING_CASES' and reference['completed_cases'] == reference['passed_cases'] == 4 and reference['completed_stages'] == 52
    assert terminal['status'] == 'PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL' and terminal['exit_code'] == 0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and terminal['cleanup_complete']
    assert terminal['worker_report'] == pin(nraw) and terminal['request'] == pin(qraw)
    assert native['observed_original_resource_bounds'] and native['observed_aggregate_CPU_seconds'] <= 90 and native['wall_seconds'] <= 120
    assert terminal['actual_child_CPU_within_original_bound'] and terminal['final_readback_within_original_outer_bound']
    for name in ('stdout.original.log', 'stderr.original.log'):
        assert pin((actual_root / name).read_bytes()) == terminal[name]
    for role in manifest['request_roles']:
        assert pin((root / safe(role['member'])).read_bytes()) == role['content']
    client = json.loads((root / 'fixed-inputs/role-17-MANIFEST.json').read_bytes())
    assert len(client) == 16
    for name, wanted in client.items():
        assert pin((root / 'fixed-client16/heptatorch' / safe(name)).read_bytes()) == wanted
    frames = schedules = audits = backwards = stages = 0
    proof = []
    for actual, expected in zip(native['cases'], reference['cases'], strict=True):
        assert P.strict_equal(actual['spec'], expected['spec']) and actual['status'] == 'PASS_ACTUAL_NATIVE_TRAINING_CASE' and actual['finished_observation_and_close']
        assert len(actual['stages']) == len(expected['stages']) == 13
        for left, right in zip(actual['stages'], expected['stages'], strict=True):
            assert left['label'] == right['label'] and C.differences(left['observation'], right['observation']) == left['differences'] == []
        assert actual['numeric_differences'] == actual['metadata_differences'] == []
        trace = actual_root / 'result' / ('case-%02d.trace' % actual['case'])
        wire = W.audit_wire(C, P, trace, actual, q['image']['content'])
        assert P.strict_equal(wire, actual['wire']) and wire['all_frames_successful']
        frames += wire['frames']; schedules += len(wire['scheduler_commands']); audits += len(wire['public53_frames']); backwards += len(wire['backwards']); stages += len(actual['stages'])
        proof.append(dict(case=actual['case'], stages=len(actual['stages']), all_type_sensitive_fields_equal=True, wire=wire))
    assert (frames, schedules, audits, backwards, stages) == (22106, 48, 52, 12, 52)
    assert [C.binding(p) for p in paths] == initial and P.children() == []
    pb = enc(dict(schema='heptatorch.D7.training4.complete-original-wire-stage-proof.v1', cases=proof, frames=frames, scheduler_commands=schedules, public53=audits, backwards=backwards, stages=stages, original_session=20901, original_reference_session=19258, native_Torch_VM_execution=False))
    put(a.output / 'COMPLETE_READONLY_PROOF.json', pb)
    elapsed, used = time.monotonic() - start, time.process_time() - cpu
    assert elapsed <= 90 and used <= 60
    report = dict(schema='heptatorch.D7.training4.independent-complete-readback.v1', status='PASS_ALL85_MEMBERS_AND_COMPLETE4_52_WIRE_STAGE_REVIEW',
        archive=index['zip'], members=index['members'], original_files=84, ZIP_members=85, original_bytes=total,
        frames=frames, scheduler_commands=schedules, public53=audits, backwards=backwards, stages=stages,
        all_CRC_SHA_Git_DEFLATE_EOF_readback=True, original_session=20901, original_reference_session=19258,
        all_type_sensitive_fields_equal=True, proof=pin(pb), original_physical_identity_inherited=False,
        archive_modes_normalized_by_original_capture_to_0644=True, historical_modes_recorded_in_manifest=True,
        original_application_repeated=False, native_Torch_VM_executed=False, CPU_seconds=used, wall_seconds=elapsed,
        limits=dict(CPU=60, wall=90, AS=512 << 20))
    put(a.output / 'REPORT.json', enc(report))
    signal.alarm(0)
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
