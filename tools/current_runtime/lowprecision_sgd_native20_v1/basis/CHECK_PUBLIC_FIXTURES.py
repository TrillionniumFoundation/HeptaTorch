#!/usr/bin/env python3
"""Exercise all fixed low-precision input fixtures through the actual native client."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import struct
import sys
import time
import traceback

IMAGE = (16769024, '1741fec39d4ac9152d1028b6b699f7900d1039b2a563a262ac37abb073c1136c')
OPTIM = (42118, 'e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43')
CASES = (60041, '6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d')
REFERENCE = (1396372, '7aa3c2caf8d010e6d2a8288f8f7811cd330cf2c2e78c187d793fd8af7f1b296a')
FIELDS = ('dtype', 'rank', 'shape', 'strides', 'count', 'version', 'logical_bits', 'requires_grad', 'is_leaf', 'storage_nbytes', 'storage_offset')

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary input')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))

def binding(path, wanted=None):
    before = physical(path)
    raw = path.read_bytes()
    need(before == physical(path) and len(raw) == before[3], 'whole stable input')
    if wanted:
        need((len(raw), pin(raw)['sha256']) == wanted, 'fixed whole input ' + str(path))
    return dict(path=str(path), content=pin(raw), physical=before)

def put(path, raw):
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete create-only result')
        stream.flush()
    need(path.read_bytes() == raw, 'whole result readback')

def frames(raw, magic):
    rows = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'complete outer frame header')
        actual, size = struct.unpack_from('<8sQ', raw, at)
        need(actual == magic and at + 16 + size <= len(raw), 'complete outer frame extent')
        rows.append((raw[at + 16:at + 16 + size], raw[at:at + 16 + size]))
        at += 16 + size
    need(at == len(raw), 'complete outer stream EOF')
    return rows

def audit_trace(path):
    requests = frames((path / 'requests.frames.bin').read_bytes(), b'HTOWNR01')
    responses = frames((path / 'responses.frames.bin').read_bytes(), b'HTOWNS01')
    events = [json.loads(line) for line in (path / 'frames.jsonl').read_text().splitlines()]
    need(len(requests) == len(responses) == len(events), 'all actual frame/event associations')
    ops = {}
    statuses = []
    for index, ((q, qw), (r, rw), event) in enumerate(zip(requests, responses, events)):
        need(event['frame'] == index + 1, 'monotone actual frame identity')
        need(event['request'] == {k: pin(qw)[k] for k in ('bytes', 'sha256')} and event['response'] == {k: pin(rw)[k] for k in ('bytes', 'sha256')}, 'whole outer bytes match original transport event')
        count = struct.unpack_from('<Q', q, 8)[0]
        need(len(q) >= 32 + count * 64 and len(r) >= 32, 'complete inner wire')
        for j in range(count):
            op = struct.unpack_from('<Q', q, 32 + 64 * j)[0]
            ops[str(op)] = ops.get(str(op), 0) + 1
        status = struct.unpack_from('<Q', r, 24)[0]
        need(status == event['status'], 'original reply status and transport event')
        statuses.append(status)
    transport = json.loads((path / 'transport.json').read_bytes())
    need(transport['process_stopped'] and transport['clean_eof'] and transport['exit_code'] == 0 and not transport['cleanup_errors'], 'actual native child stopped with both EOF and no cleanup error')
    need(transport['attempted_frames'] == transport['completed_frames'] == len(requests), 'all native frames complete without retry')
    need(transport['stderr']['bytes'] == transport['stdout_after_responses']['bytes'] == 0, 'empty trailing streams')
    return dict(frames=len(requests), opcodes=ops, statuses=statuses, transport=pin((path / 'transport.json').read_bytes()), files={p.name: pin(p.read_bytes()) for p in sorted(path.iterdir()) if p.is_file()})

def snapshot(tensor):
    meta = tensor.metadata()
    raw = tensor.to_bytes()
    need(meta.dtype.value in (5, 6) and len(raw) == meta.numel * 2, 'complete low-precision logical bytes')
    return dict(dtype=meta.dtype.value, rank=len(meta.shape), shape=list(meta.shape), strides=list(meta.strides), count=meta.numel, version=meta.version, logical_bits=list(struct.unpack('<' + 'H' * meta.numel, raw)), requires_grad=meta.requires_grad, is_leaf=meta.is_leaf, storage_nbytes=meta.storage_bytes, storage_offset=meta.storage_offset_bytes // 2)

def compare(actual, expected, label):
    differences = [dict(field=k, actual=actual[k], expected=expected[k]) for k in FIELDS if type(actual[k]) is not type(expected[k]) or actual[k] != expected[k]]
    need(not differences, label + ': ' + str(differences))

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('client', 'image', 'cases', 'reference', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    a = parser.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    os.nice(max(0, 19 - os.nice(0)))
    def expired(*unused):
        raise TimeoutError('original 120-second native fixture cohort bound')
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(120)
    start, cpu = time.monotonic(), time.process_time()
    report = dict(schema='heptatorch.lowprecision-client.public20-native-fixtures.v1', status='FAIL', native_executed=False, Torch_executed=False, source_VM_executed=False, SGD_executed=False, full_PyTorch=False, aggregate_cgroup_qualification=False, source_job11116='UNKNOWN', cases=[], compared_fields=list(FIELDS), limits=dict(CPU_seconds=90, alarm_seconds=120, outer_seconds=150, AS_bytes=2147483648, nice=19))
    try:
        paths = sorted((a.client / 'heptatorch').glob('*.py'))
        need(len(paths) == 14, 'complete current14 client')
        initial = [binding(p) for p in paths]
        initial += [binding(a.image, IMAGE), binding(a.cases, CASES), binding(a.reference, REFERENCE), binding(Path(__file__).resolve())]
        binding(a.client / 'heptatorch/optim.py', OPTIM)
        report['whole_inputs_before'] = initial
        plan = json.loads(a.cases.read_bytes())
        reference = json.loads(a.reference.read_bytes())
        need(len(plan['cases']) == len(reference['cases']) == 20 and reference['status'] == 'PASS_ACTUAL_FIXED_TORCH_ALL20_SGD_FIXTURES_ONLY', 'complete actual fixed20 reference')
        sys.path.insert(0, str(a.client))
        import heptatorch as h
        for spec, expected in zip(plan['cases'], reference['cases']):
            need(spec == expected['spec'] and spec['case'] == expected['case'], 'complete predeclared case identity')
            row = dict(case=spec['case'], spec=spec, status='FAIL', phase='start')
            report['cases'].append(row)
            trace = a.output / ('case-%02d' % spec['case'])
            try:
                with h.TensorSession(a.image, expected_sha256=IMAGE[1], trace_directory=trace, timeout=15) as session:
                    report['native_executed'] = True
                    row['native_pid'] = session.native.pid
                    with (a.output / 'NATIVE_CHILDREN.jsonl').open('a') as log:
                        log.write(json.dumps(dict(pid=session.native.pid, proc_start=Path('/proc', str(session.native.pid), 'stat').read_text())) + '\n')
                        log.flush()
                    dtype = h.float16 if spec['dtype'] == 5 else h.bfloat16
                    tensors = {}
                    retained_bases = []
                    for role in ('parameter', 'gradient'):
                        row['phase'] = role + '-construction'
                        bits = spec[role]['storage_bits']
                        raw = struct.pack('<' + 'H' * len(bits), *bits)
                        base = session.from_bytes(raw, (len(bits),), dtype=dtype)
                        retained_bases.append(base)
                        tensor = base.as_strided(tuple(spec['shape']), tuple(spec[role]['strides'])).detach()
                        if role == 'parameter':
                            row['phase'] = 'parameter-requires-grad'
                            tensor.requires_grad_(True)
                        tensors[role] = tensor
                        row[role + '_initial'] = snapshot(tensor)
                        compare(row[role + '_initial'], expected['initial'][role], role + '/initial')
                        need(base.to_bytes() == raw, 'complete original storage unchanged during public construction')
                    row['phase'] = 'gradient-assignment'
                    tensors['parameter'].grad = tensors['gradient']
                    need(tensors['parameter'].grad is tensors['gradient'], 'actual gradient object binding')
                    row['phase'] = 'public-owner-audit'
                    reply = session.native.command(53)
                    row['public53'] = dict(value=reply.value, payload_hex=reply.payload.hex())
                    row['phase'] = 'post-assignment-snapshots'
                    for role in ('parameter', 'gradient'):
                        row[role + '_assigned'] = snapshot(tensors[role])
                        compare(row[role + '_assigned'], expected['initial'][role], role + '/assigned')
                    row['phase'] = 'completed'
                row['status'] = 'PASS_COMPLETE_NATIVE_FIXTURE_AND_PUBLIC53'
            except Exception as error:
                row['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
            finally:
                if (trace / 'transport.json').exists():
                    try:
                        row['wire'] = audit_trace(trace)
                    except Exception as error:
                        row['wire_failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
                        row['status'] = 'FAIL'
                print(json.dumps(dict(case=row['case'], status=row['status'], phase=row['phase'], failure=row.get('failure'), frames=row.get('wire', {}).get('frames'))), flush=True)
        final = [binding(Path(r['path'])) for r in initial]
        need(final == initial, 'all complete input and physical identities unchanged')
        report['whole_inputs_after'] = final
        report['completed_cases'] = len(report['cases'])
        report['passed_cases'] = sum(r['status'].startswith('PASS_') for r in report['cases'])
        report['frames'] = sum(r.get('wire', {}).get('frames', 0) for r in report['cases'])
        report['status'] = 'PASS_ALL20_REAL_NATIVE_LOWP_PUBLIC_FIXTURES' if report['passed_cases'] == 20 else 'FAIL_ACTUAL_LOWP_PUBLIC_FIXTURES'
    except BaseException as error:
        report['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        signal.alarm(0)
        report.update(CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - start)
        put(a.output / 'REPORT.json', enc(report))
        print(json.dumps({k: report.get(k) for k in ('status', 'completed_cases', 'passed_cases', 'frames', 'CPU_seconds', 'wall_seconds', 'failure')}, sort_keys=True), flush=True)
    return int(report['status'] != 'PASS_ALL20_REAL_NATIVE_LOWP_PUBLIC_FIXTURES')

if __name__ == '__main__':
    raise SystemExit(main())
