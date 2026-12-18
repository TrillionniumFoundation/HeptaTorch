#!/usr/bin/env python3
"""Inspect the already detached trace from the preserved failed first control.

The original control remains failed. This program only reads complete files,
recomputes source/ABI coverage, joins original frames, and archives their bytes.
It never invokes a native runtime or claims the original finish completed.
"""
import base64
import gzip
import hashlib
import json
from pathlib import Path
import stat
import struct
import sys
import types

ROOT = Path('/data/heptatorch-family-a38-lifecycle-r152-v1')
HERE = Path('/data/heptatorch-family-independent-readback-r152-v1')
OUTPUT = HERE / 'failed-control-session-v1'
READER = HERE / 'readback.py'
READER_SHA = '37db0b803ee479d93bf16f9deaffd7bb94905578cbe0566c015e49a64f06d17a'
SERVER_SHA = 'f450fd21777bd4835eb31cdd2d85d83cd0f7df05c31d3df8044fe35bf168aa31'
FAMILY_SHA = 'd96ba2125ae56e585b6da28b8b323a2a579151daf8415728771ec7c8456521dd'
SOURCE = 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
IMAGE = '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'


def need(condition, message):
    if not condition:
        raise ValueError('preserved-failure trace mechanism readback: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, 'complete new result readback')
    return dict(path=str(path), **pin(raw))


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'isolated assertion-enabled data-only verification')
    raw = READER.read_bytes()
    need(pin(raw)['sha256'] == READER_SHA, 'whole fixed independent reader')
    reader = load(READER, raw, 'independent_detached_family_reader')
    bound, fixed, original = {}, {}, {}
    def bind(path):
        path = Path(path)
        raw = reader.whole(path)
        row = dict(**pin(raw), mode=stat.S_IMODE(path.stat().st_mode))
        if str(path) in fixed:
            need(row == fixed[str(path)], 'whole original configured input')
        need(bound.setdefault(str(path), row) == row, 'whole repeated bound input unchanged')
        return raw
    def keep(relative, path):
        raw = bind(path)
        need(relative not in original, 'unique complete original archive path')
        original[relative] = raw
        return raw
    config_raw = keep('config.json', ROOT / 'config.json')
    config = reader.decode(config_raw)
    fixed.update(config['fixed_inputs'])
    repository = ROOT / 'repository'
    build = Path(config['build'])
    observer = ROOT / 'observer-output'
    driver = ROOT / 'driver-output'
    need(config['repository'] == str(repository) and config['output'] == str(observer)
         and config['lifecycle_output'] == str(driver), 'original physical layout')
    for path in fixed:
        bind(Path(path))
    server_path = repository / 'tools/current_runtime/family_watchpoint_r152_v1/server.py'
    server_raw = bind(server_path)
    need(pin(server_raw)['sha256'] == SERVER_SHA, 'whole original frozen server')
    observed_raw = keep('observer-report.json', observer / 'report.json')
    observed = reader.document(observed_raw)
    need(observed['status'] == 'FAIL_PRESERVED' and observed['child_exit_code'] == 1
         and observed['forced_cleanup'] is False and observed['cleanup_errors'] == [],
         'retain the actual failed original control and its nonzero exit')
    need(observed['source_sha256'] == SOURCE and observed['native_sha256'] == IMAGE
         and observed['config'] == pin(config_raw) and observed['source_file'] == pin(server_raw)
         and observed['permission_changes'] is False, 'original configured actual source and image')
    need(type(observed['sessions']) is list and len(observed['sessions']) == 1,
         'one original mechanical-control session')
    session = observer / 'sessions/000001'
    row = observed['sessions'][0]
    need(row['directory'] == str(session), 'exact original detached session')
    session_raw = keep('session/report.json', session / 'report.json')
    need(pin(session_raw) == row['report'], 'original server pins complete detached session')
    trace = reader.document(session_raw)
    need(trace['status'] == 'PASS_OBSERVED_ORIGINAL_FRAME_FAMILY_WRITES'
         and trace['closed'] is True and trace['attached'] is False
         and trace['original_native_exit_verified'] is False
         and trace['detached_before_original_finish'] is True,
         'closed trace only; original native finish remains unverified')
    need(not (driver / 'report.json').exists(), 'original lifecycle success report did not exist')
    rpc_raw = keep('rpc.jsonl', observer / 'rpc.jsonl')
    need(pin(rpc_raw) == observed['rpc'], 'whole original RPC capture')
    rpc = reader.json_lines(rpc_raw)
    need(len(rpc) == observed['rpc_count'] == 10, 'whole register/four frames/unregister RPC population')
    peer, target = trace['parent'], trace['target']
    for index, row in enumerate(rpc, 1):
        reader.keys(row, 'index peer request', 'whole authenticated original RPC row')
        reader.same(row['index'], index, 'contiguous original RPC order')
        reader.same(row['peer'], peer, 'one original authenticated parent')
    reader.same(rpc[0]['request'], dict(op='register', pid=target['pid'],
        start_ticks=target['start_ticks'], binary_sha256=IMAGE, source_sha256=SOURCE,
        case='actual-a38-mechanical-lifecycle', session_index=0), 'exact original registration')
    expected, frame_rows = [], []
    for index in range(1, 5):
        prefix = '%06d' % index
        frame = {}
        for kind in ('request', 'response', 'before', 'after'):
            relative = 'driver-frames/' + prefix + '.' + kind + '.bin'
            frame[kind] = keep(relative, driver / 'frames' / (prefix + '.' + kind + '.bin'))
        before, after = frame['before'], frame['after']
        need((not before or len(before) >= 4096) and (not after or len(after) >= 4096),
             'complete original Owner family byte range')
        pre = 0 if not before else struct.unpack_from('<Q', before, 4088)[0]
        post = 0 if not after else struct.unpack_from('<Q', after, 4088)[0]
        record = dict(index=index, pid=target['pid'], request_bytes=frame['request'],
            response_bytes=frame['response'], pre_family=pre, post_family=post,
            pre_owner_sha256=pin(before)['sha256'], post_owner_sha256=pin(after)['sha256'])
        expected.append(record)
        frame_rows.append(dict(index=index, pid=target['pid'], pre_family=pre, post_family=post,
            complete_files={kind: pin(data) for kind, data in frame.items()}))
        reader.same(rpc[2 * index - 1]['request'], dict(op='begin', pid=target['pid'],
            frame_index=index, request_hex=frame['request'].hex(), pre_family=pre,
            pre_owner_sha256=record['pre_owner_sha256']), 'all original begin bytes and full Owner hash')
        reader.same(rpc[2 * index]['request'], dict(op='end', pid=target['pid'],
            frame_index=index, response_hex=frame['response'].hex(), post_family=post,
            post_owner_sha256=record['post_owner_sha256']), 'all original end bytes and full Owner hash')
    reader.same(rpc[-1]['request'], dict(op='unregister', pid=target['pid']), 'whole original unregister')
    actual_frames = sorted(path.name for path in (driver / 'frames').iterdir())
    expected_names = sorted('%06d.%s.bin' % (index, kind) for index in range(1, 5)
                            for kind in ('request', 'response', 'before', 'after'))
    need(actual_frames == expected_names, 'complete original physical four-frame census')
    source_path = repository / 'tools/current_runtime/resource_frame_domain_r151_v1/family_source.py'
    source_raw = bind(source_path)
    need(pin(source_raw)['sha256'] == FAMILY_SHA, 'whole frozen actual source/ABI verifier')
    producer = load(source_path, source_raw, 'detached_control_actual_source_coverage')
    coverage = producer.verify(repository, build, bind)
    coverage_raw = encoded(coverage)
    need(coverage['status'] == 'PASS_ORIGINAL_RESOURCE_FAMILY_TRACE_SOURCE_COVERAGE'
         and coverage['runtime_family_trace_required'] is True
         and coverage['static_global_indirect_address_proof_complete'] is False
         and coverage['clone_and_resize_preserve_family'] is None,
         'actual conditional source coverage without a global static claim')
    old_coverage = keep('source-coverage.json', observer / 'source-coverage.json')
    need(old_coverage == coverage_raw and observed['source_coverage'] == pin(coverage_raw),
         'fresh whole source/ABI result equals original observer result')
    result = reader.verify_session(session, bind, pin(coverage_raw), expected)
    need(result['status'] == 'PASS_INDEPENDENT_ORIGINAL_FRAME_FAMILY_TRACE_READBACK'
         and result['full_original_frames_joined'] is True
         and result['original_native_exit_verified'] is False,
         'complete detached mechanism only')
    for row in result['complete_files']:
        relative = 'session/' + row['path']
        if relative != 'session/report.json':
            keep(relative, session / row['path'])
    for path in list(bound):
        bind(Path(path))
    need(bind(observer / 'report.json') == observed_raw and bind(session / 'report.json') == session_raw
         and not (driver / 'report.json').exists(), 'original failed control remains intact')
    output = dict(schema='heptatorch.detached-trace-from-failed-control.r152.v1',
        status='PASS_DETACHED_TRACE_MECHANISM_FROM_PRESERVED_FAILED_CONTROL',
        original_control_status='FAIL_PRESERVED', original_control_exit_code=1,
        original_native_exit_verified=False, original_finish_completed=False,
        source_sha256=SOURCE, native_sha256=IMAGE, root=str(ROOT),
        complete_original_frame_files=frame_rows, independent_session=result,
        fresh_source_coverage=pin(coverage_raw), complete_bound_inputs=bound,
        verifier_executed_native=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)
    OUTPUT.mkdir(parents=True, exist_ok=False)
    save(OUTPUT / 'independent-session.json', encoded(result))
    save(OUTPUT / 'report.json', encoded(output))
    capsule = dict(schema='heptatorch.complete-detached-trace-byte-archive.r152.v1',
        original_control_status='FAIL_PRESERVED', original_finish_completed=False,
        original_directory=str(session), files={relative: dict(**pin(data),
            base64=base64.b64encode(data).decode('ascii')) for relative, data in sorted(original.items())})
    capsule_raw = encoded(capsule)
    compressed = gzip.compress(capsule_raw, compresslevel=9, mtime=0)
    receipt = dict(raw=pin(capsule_raw), gzip=save(OUTPUT / 'complete-original-observations.json.gz', compressed),
                   files=len(original), complete_original_bytes=sum(map(len, original.values())),
                   original_control_status='FAIL_PRESERVED', original_finish_completed=False)
    save(OUTPUT / 'archive-receipt.json', encoded(receipt))
    print(json.dumps(dict(status=output['status'], report=pin(encoded(output)),
         frames=len(expected), trials=result['trial_count'], retries=result['retry_count'],
         writes=result['full_family_write_count'], original_finish_completed=False,
         archive=receipt)), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
