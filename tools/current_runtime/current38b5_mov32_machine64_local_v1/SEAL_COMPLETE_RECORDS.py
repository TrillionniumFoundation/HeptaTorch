#!/usr/bin/env python3
"""Preserve every completed 38b5_mov32 machine-readback record without executing HIA."""
import base64
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import time
import zlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'complete-delivery-v1'
PREFIX = 'tools/current_runtime/current38b5_mov32_machine64_local_v1/'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(body):
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary complete record')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_uid', 'st_gid', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))


def put(relative, body):
    path = OUT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(body) == len(body), 'complete write')
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == body, 'whole output readback')
    return {'name': relative, 'local_path': str(path), 'path': PREFIX + relative, **pin(body)}


def main():
    begin = time.monotonic()
    cpu = time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
    signal.alarm(60)
    need(not OUT.exists(), 'new complete delivery')
    paths = sorted(p for p in ROOT.rglob('*') if p.is_file())
    need(all(not p.is_symlink() for p in ROOT.rglob('*')), 'no symlinks')
    OUT.mkdir()
    members = []
    rows = []
    originals = []
    for path in paths:
        before = physical(path)
        body = path.read_bytes()
        need(physical(path) == before and len(body) == before[6], 'stable complete original')
        relative = path.relative_to(ROOT).as_posix()
        members.append({'name': relative, 'source': str(path), 'physical_before': before, 'physical_after': before, **pin(body)})
        originals.append((path, before, body))
        if relative.endswith('.zlib'):
            need(relative == 'controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib', 'one complete proof')
            need(pin(body)['sha256'] == 'ad2f27d43fd13a7cd1af232f69c1755a0f5e6bf4f045adcf8483c721c4ba1ec7', 'fixed actual compressed proof')
            dec = zlib.decompressobj()
            raw = dec.decompress(body) + dec.flush()
            need(dec.eof and not dec.unused_data and not dec.unconsumed_tail, 'full proof EOF')
            need(pin(raw)['sha256'] == '6f4cc03b6df5719629f9289605fc83130b9ffdb14f50333c6d3bb4768a79b56f', 'fixed complete proof body')
            proof = json.loads(raw)
            need(len(proof['units']) == 64 and len(proof['original_processes']) == 65, 'complete actual machine population')
            parts = []
            for index, offset in enumerate(range(0, len(body), 196608)):
                chunk = body[offset:offset + 196608]
                item = {'schema': 'heptatorch.complete-zlib-transport.v1', 'index': index, 'offset': offset, 'whole_compressed': pin(body), 'decoded': pin(raw), 'chunk': pin(chunk), 'content_base64': base64.b64encode(chunk).decode()}
                row = put('proof-transport/part-%04d.json' % index, encode(item))
                rows.append(row)
                parts.append({**row, 'index': index, 'offset': offset, 'chunk': pin(chunk)})
            recovered = b''.join(base64.b64decode(json.loads(Path(part['local_path']).read_bytes())['content_base64'], validate=True) for part in parts)
            need(recovered == body, 'every complete carrier byte inverted')
            transport = {'schema': 'heptatorch.complete-zlib-transport-index.v1', 'original_path': relative, 'compressed': pin(body), 'decoded': pin(raw), 'parts': parts, 'complete_EOF_CRC_SHA256_and_Git_identity': True, 'complete_original64_units_and65_processes': True, 'original_limits': proof['original_limits'], 'stack': proof['complete_stack'], 'native': proof['native'], 'HIA_executed_by_sealer': False}
            rows.append(put('proof-transport/INDEX.json', encode(transport)))
        else:
            body.decode('utf-8')
            rows.append(put(relative, body))
    for path, before, body in originals:
        need(physical(path) == before and path.read_bytes() == body and physical(path) == before, 'final original unchanged')
    report = {'schema': 'heptatorch.38b5_mov32-complete-machine-records.v1', 'status': 'PASS_COMPLETE_ORIGINAL_CUSTODY', 'member_count': len(members), 'decoded_bytes': sum(x['bytes'] for x in members), 'members': members, 'original_session': 33431, 'original_exit_code': 0, 'all_UTF8_originals_complete': True, 'whole_proof_carriers_inverted': True, 'CPU_seconds': time.process_time() - cpu, 'wall_seconds': time.monotonic() - begin, 'HIA_executed_by_sealer': False}
    rows.append(put('COMPLETE_RECORD_INDEX.json', encode(report)))
    plan = {'schema': 'heptatorch.installable-local-payloads.v1', 'files': rows, 'file_count': len(rows), 'file_bytes': sum(x['bytes'] for x in rows)}
    target = ROOT / 'LOCAL_PAYLOADS.json'
    with target.open('xb') as stream:
        stream.write(encode(plan))
    need(json.loads(target.read_bytes()) == plan, 'local payload plan complete')
    print(json.dumps({'status': report['status'], 'files': len(rows), 'bytes': plan['file_bytes'], 'members': len(members), 'complete_proof': transport['decoded'], 'CPU_seconds': time.process_time() - cpu, 'wall_seconds': time.monotonic() - begin}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
