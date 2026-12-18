#!/usr/bin/env python3
"""Read a completed lifecycle, exact relocation, and corrupted copies.

This verifier never executes the native runtime and never modifies original
evidence. A failed original lifecycle is rejected before any success claim.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import shutil
import stat
import struct
import sys
import types

READER_SHA = '37db0b803ee479d93bf16f9deaffd7bb94905578cbe0566c015e49a64f06d17a'
FAMILY_SHA = 'd96ba2125ae56e585b6da28b8b323a2a579151daf8415728771ec7c8456521dd'
SOURCE = 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
IMAGE = '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'


def need(condition, message):
    if not condition:
        raise ValueError('independent mechanical-control readback: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, 'complete new result readback')
    return dict(path=str(path), **pin(raw))


def module(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    return value


def verify_corruption_controls(reader, source_directory, original_directory, output, bind, expected_frames, coverage_raw):
    actual_session = Path(source_directory)
    expected_reasons = {'transient-family-change': 'every complete stopped family word equals the original frame family', 'narrowed-watchpoint': 'complete ptrace data word', 'omitted-ptrace-arming': 'exact ptrace address', 'misjoined-ptrace-cursor': 'event and full ptrace chronology agree', 'changed-entry-request': 'every actual entry request byte is the original complete frame', 'wrong-return-stack': 'actual entry stack balanced at return', 'missing-original-frame': 'exact independent frame population', 'wrong-original-owner-hash': 'both full Owner hashes and family words join the original capture', 'escaped-original-path': 'only the authenticated exact original prefix is relocated', 'orphan-physical-file': 'complete evidence census has no unconsumed or omitted file', 'truncated-event-stream': 'complete nonempty JSONL through final newline', 'forged-source-coverage': 'fresh caller source/ABI coverage binding', 'claimed-native-exit': 'original_native_exit_verified exact scope', 'duplicate-json-key': 'duplicate JSON key'}
    controls = []
    def rewrite(directory, report, events, calls):
        event_bytes = b''.join(encoded(row) for row in events)
        call_bytes = b''.join(encoded(row) for row in calls)
        (directory / 'events.jsonl').write_bytes(event_bytes)
        (directory / 'ptrace-calls.jsonl').write_bytes(call_bytes)
        report.update(events=len(events), ptrace_calls=len(calls),
                      events_pin=pin(event_bytes), ptrace_calls_pin=pin(call_bytes))
        (directory / 'report.json').write_bytes(encoded(report))
    names = [
        'transient-family-change', 'narrowed-watchpoint', 'omitted-ptrace-arming',
        'misjoined-ptrace-cursor', 'changed-entry-request', 'wrong-return-stack',
        'missing-original-frame', 'wrong-original-owner-hash', 'escaped-original-path',
        'orphan-physical-file', 'truncated-event-stream', 'forged-source-coverage',
        'claimed-native-exit', 'duplicate-json-key',
    ]
    for name in names:
        directory = output / 'negative' / name
        shutil.copytree(actual_session, directory, copy_function=shutil.copyfile)
        report = reader.document((directory / 'report.json').read_bytes())
        events = reader.json_lines((directory / 'events.jsonl').read_bytes())
        calls = reader.json_lines((directory / 'ptrace-calls.jsonl').read_bytes())
        expected = copy.deepcopy(expected_frames)
        if name == 'transient-family-change':
            event = next(row for row in events if row['kind'] == 'family-write')
            event['family'] = 217 if event['family'] == 0 else 0
        elif name == 'narrowed-watchpoint':
            call = next(row for row in calls if row['request'] == 6 and row['address'] == 904
                        and row['data'] == 9437204)
            call['data'] = 20 | (13 << 20)
        elif name == 'omitted-ptrace-arming':
            removed = next(row['index'] for row in calls if row['request'] == 6 and row['address'] == 904
                           and row['data'] == 0)
            calls.pop(removed - 1)
            for index, row in enumerate(calls, 1):
                row['index'] = index
            for event in events:
                if event['ptrace_calls_through'] >= removed:
                    event['ptrace_calls_through'] -= 1
        elif name == 'misjoined-ptrace-cursor':
            event = next(row for row in events if row['kind'] == 'hardware-stop')
            event['ptrace_calls_through'] -= 1
        elif name == 'changed-entry-request':
            event = next(row for row in events if row['kind'] == 'entry')
            trial = report['trials'][event['trial_index'] - 1]
            path = directory / 'trials' / ('%06d.request.bin' % event['trial_index'])
            raw = path.read_bytes()
            changed = raw[:-1] + bytes([raw[-1] ^ 1])
            path.write_bytes(changed)
            event['request_memory'].update(pin(changed))
            trial['actual_request'].update(pin(changed))
        elif name == 'wrong-return-stack':
            event = next(row for row in events if row['kind'] == 'return')
            stopped = events[event['stop_event'] - 1]
            registers = list(struct.unpack('<27Q', bytes.fromhex(stopped['registers_hex'])))
            registers[reader.REG_NAMES.index('rsp')] += 8
            stopped['registers_hex'] = struct.pack('<27Q', *registers).hex()
        elif name == 'missing-original-frame':
            expected.pop()
        elif name == 'wrong-original-owner-hash':
            expected[0]['pre_owner_sha256'] = '0' * 64
        elif name == 'escaped-original-path':
            report['frames'][0]['request']['path'] = str(actual_session / '../000001/frames/000001.request.bin')
        elif name == 'orphan-physical-file':
            (directory / 'unannounced.bin').write_bytes(b'unconsumed material\n')
        elif name == 'forged-source-coverage':
            report['source_coverage']['sha256'] = '0' * 64
        elif name == 'claimed-native-exit':
            report['original_native_exit_verified'] = True
        rewrite(directory, report, events, calls)
        if name == 'truncated-event-stream':
            raw = (directory / 'events.jsonl').read_bytes()[:-1]
            (directory / 'events.jsonl').write_bytes(raw)
            report['events_pin'] = pin(raw)
            (directory / 'report.json').write_bytes(encoded(report))
        elif name == 'duplicate-json-key':
            raw = (directory / 'report.json').read_bytes()
            (directory / 'report.json').write_bytes(
                b'{"status":"PASS_OBSERVED_ORIGINAL_FRAME_FAMILY_WRITES",' + raw[1:])
        error = None
        try:
            reader.verify_session(directory, bind, pin(coverage_raw), expected, original_directory)
        except ValueError as failure:
            error = dict(type=type(failure).__name__, message=str(failure))
        need(error is not None, 'corrupted copy must reject: ' + name)
        need(expected_reasons[name] in error['message'], 'intended semantic rejection: ' + name)
        controls.append(dict(name=name, rejected=True, error=error,
                             mutated_report=pin((directory / 'report.json').read_bytes())))
    return controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--reader', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--server-blob', required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'isolated assertion-enabled verification interpreter')
    need(len(args.server_blob) == 40 and all(c in '0123456789abcdef' for c in args.server_blob),
         'complete server Git object identity from frozen verification request')
    root, output = args.root, args.output
    need(root.is_absolute() and root.resolve(strict=True) == root and output.is_absolute()
         and output.resolve() == output and not output.exists()
         and not output.is_relative_to(root) and not root.is_relative_to(output),
         'existing original and separate fresh output directories')
    raw_reader = args.reader.read_bytes()
    need(pin(raw_reader)['sha256'] == READER_SHA, 'complete frozen independent reader')
    reader = module(args.reader, raw_reader, 'independent_actual_family_reader')
    bound, fixed = {}, {}
    def bind(path):
        path = Path(path)
        raw = reader.whole(path)
        row = dict(**pin(raw), mode=stat.S_IMODE(path.stat().st_mode))
        if str(path) in fixed:
            need(row == fixed[str(path)], 'whole original configured input unchanged')
        need(bound.setdefault(str(path), row) == row, 'complete repeated physical input unchanged')
        return raw
    config_raw = bind(root / 'config.json')
    config = reader.decode(config_raw)
    fixed.update(config['fixed_inputs'])
    repository, build = Path(config['repository']), Path(config['build'])
    observer, driver = root / 'observer-output', root / 'driver-output'
    need(repository == root / 'repository' and Path(config['output']) == observer
         and Path(config['lifecycle_output']) == driver, 'original frozen physical layout')
    for path in fixed:
        bind(Path(path))
    server_path = repository / 'tools/current_runtime/family_watchpoint_r152_v1/server.py'
    server_raw = bind(server_path)
    need(hashlib.sha1(b'blob ' + str(len(server_raw)).encode() + b'\0' + server_raw).hexdigest() == args.server_blob,
         'exact complete original observer source')
    observed_raw = bind(observer / 'report.json')
    observed = reader.document(observed_raw)
    need(observed['status'] == 'PASS_COMPLETE_ORIGINAL_RESOURCE_FAMILY_WRITE_OBSERVATION'
         and observed['child_exit_code'] == 0 and observed['forced_cleanup'] is False
         and observed['cleanup_errors'] == [] and observed['permission_changes'] is False
         and observed['all_bound_inputs_unchanged'] is True,
         'complete successful original observer and original child exit')
    need(observed['source_sha256'] == SOURCE and observed['native_sha256'] == IMAGE
         and observed['config'] == pin(config_raw) and observed['source_file'] == pin(server_raw),
         'original observer pins exact source, native, config and code')
    need(type(observed['sessions']) is list and len(observed['sessions']) == 1,
         'one complete mechanical-control session')
    actual_session = observer / 'sessions/000001'
    session_record = observed['sessions'][0]
    need(session_record['directory'] == str(actual_session), 'original recorded session path')
    actual_session_raw = bind(actual_session / 'report.json')
    need(session_record['report'] == pin(actual_session_raw), 'whole final session in original server report')
    actual_session_report = reader.document(actual_session_raw)
    control_raw = bind(driver / 'report.json')
    control = reader.decode(control_raw)
    need(control['status'] == 'PASS_ACTUAL_A38_FAMILY_ENTRY_RETRY_LIFECYCLE'
         and control['source_sha256'] == SOURCE and control['native_sha256'] == IMAGE
         and control['original_parent_exit_code'] == 0
         and control['original_transport_and_methods_modified'] is False
         and control['all_bound_inputs_unchanged'] is True
         and control['original35_qualified'] is False
         and control['full_pytorch_rewrite_complete'] is False,
         'whole successful original lifecycle and finish')
    need(control['observed_session'] == dict(path=str(actual_session / 'report.json'), **pin(actual_session_raw)),
         'original parent joins final detached session')
    need(type(control['frames']) is list and len(control['frames']) == 4,
         'complete four original mechanical frames')
    expected_frames, original_frames = [], []
    def original_file(row, expected):
        need(row['path'] == str(expected), 'exact original physical frame path')
        raw = bind(expected)
        need({name: row[name] for name in ('bytes', 'sha256')} == pin(raw),
             'whole original frame/Owner file')
        return raw
    for index, row in enumerate(control['frames'], 1):
        need(type(row['index']) is int and row['index'] == index and row['pid'] == session_record['pid'],
             'complete mechanical frame order and native identity')
        stem = driver / 'frames' / ('%06d' % index)
        request = original_file(row['request'], stem.with_suffix('.request.bin'))
        response = original_file(row['response'], stem.with_suffix('.response.bin'))
        before = original_file(row['before'], stem.with_suffix('.before.bin'))
        after = original_file(row['after'], stem.with_suffix('.after.bin'))
        need((not before or len(before) >= 4096) and (not after or len(after) >= 4096), 'full Owner family range')
        pre = 0 if not before else struct.unpack_from('<Q', before, 4088)[0]
        post = 0 if not after else struct.unpack_from('<Q', after, 4088)[0]
        need(pre == row['pre_family'] and post == row['post_family'],
             'actual complete Owner words independently reread')
        expected_frames.append(dict(index=index, pid=row['pid'], request_bytes=request, response_bytes=response,
            pre_family=pre, post_family=post, pre_owner_sha256=pin(before)['sha256'],
            post_owner_sha256=pin(after)['sha256']))
        original_frames.append(dict(index=index, request=pin(request), response=pin(response),
            before=pin(before), after=pin(after), pre_family=pre, post_family=post))
    rpc_raw = bind(observer / 'rpc.jsonl')
    need(pin(rpc_raw) == observed['rpc'], 'whole authenticated original RPC journal')
    rpc = reader.json_lines(rpc_raw)
    need(len(rpc) == observed['rpc_count'] == 10, 'complete register/four exchanges/unregister population')
    peer, target = actual_session_report['parent'], actual_session_report['target']
    for index, row in enumerate(rpc, 1):
        reader.keys(row, 'index peer request', 'complete original RPC row')
        reader.same(row['index'], index, 'complete RPC index')
        reader.same(row['peer'], peer, 'same authenticated original parent on every RPC')
    need(rpc[0]['request'] == dict(op='register', pid=target['pid'], start_ticks=target['start_ticks'],
        binary_sha256=IMAGE, source_sha256=SOURCE, case='actual-a38-mechanical-lifecycle', session_index=0),
        'complete original native registration')
    for frame in expected_frames:
        index = frame['index']
        begin = dict(op='begin', pid=target['pid'], frame_index=index, request_hex=frame['request_bytes'].hex(),
            pre_family=frame['pre_family'], pre_owner_sha256=frame['pre_owner_sha256'])
        end = dict(op='end', pid=target['pid'], frame_index=index, response_hex=frame['response_bytes'].hex(),
            post_family=frame['post_family'], post_owner_sha256=frame['post_owner_sha256'])
        reader.same(rpc[2 * index - 1]['request'], begin, 'whole authenticated original begin')
        reader.same(rpc[2 * index]['request'], end, 'whole authenticated original end')
    reader.same(rpc[-1]['request'], dict(op='unregister', pid=target['pid']),
                'one complete final unregister')
    coverage_path = repository / 'tools/current_runtime/resource_frame_domain_r151_v1/family_source.py'
    coverage_source = bind(coverage_path)
    need(pin(coverage_source)['sha256'] == FAMILY_SHA, 'complete fixed source/ABI verification module')
    producer = module(coverage_path, coverage_source, 'independent_actual_source_coverage')
    coverage = producer.verify(repository, build, bind)
    coverage_raw = encoded(coverage)
    need(coverage['status'] == 'PASS_ORIGINAL_RESOURCE_FAMILY_TRACE_SOURCE_COVERAGE'
         and coverage['runtime_family_trace_required'] is True
         and coverage['static_global_indirect_address_proof_complete'] is False
         and coverage['clone_and_resize_preserve_family'] is None,
         'honest conditional source-coverage boundary')
    need(bind(observer / 'source-coverage.json') == coverage_raw
         and observed['source_coverage'] == pin(coverage_raw),
         'fresh complete actual source/ABI coverage equals original observer coverage')
    original_result = reader.verify_session(actual_session, bind, pin(coverage_raw), expected_frames)
    need(original_result['status'] == 'PASS_INDEPENDENT_ORIGINAL_FRAME_FAMILY_TRACE_READBACK'
         and original_result['full_original_frames_joined'] is True
         and original_result['full_family_write_count'] > 0 and original_result['retry_count'] > 0,
         'actual full writes and discarded retry trials independently read')
    need(original_result['trial_count'] == control['actual_trial_count'],
         'original driver complete trial population')
    output.mkdir(parents=True, exist_ok=False)
    save(output / 'fresh-source-coverage.json', coverage_raw)
    save(output / 'original-session-readback.json', encoded(original_result))
    relocated = output / 'relocated'
    shutil.copytree(actual_session, relocated, copy_function=shutil.copyfile)
    moved_result = reader.verify_session(relocated, bind, pin(coverage_raw), expected_frames, actual_session)
    need(moved_result['status'] == original_result['status'] and moved_result['strict_prefix_relocation'] is True,
         'complete relocation with original absolute report paths')
    comparison_keys = set(original_result) - {'session_directory', 'strict_prefix_relocation'}
    reader.same({key: original_result[key] for key in comparison_keys},
                {key: moved_result[key] for key in comparison_keys},
                'every independent observation survives exact relocation')
    save(output / 'relocated-session-readback.json', encoded(moved_result))
    controls = verify_corruption_controls(reader, actual_session, actual_session, output, bind, expected_frames, coverage_raw)
    for path in list(bound):
        bind(Path(path))
    need(bind(actual_session / 'report.json') == actual_session_raw
         and bind(observer / 'report.json') == observed_raw and bind(driver / 'report.json') == control_raw,
         'complete original results unchanged after all isolated controls')
    result = dict(schema='heptatorch.independent-actual-lifecycle-readback.r152.v1',
        status='PASS_ACTUAL_COMPLETE_TRACE_READBACK_RELOCATION_AND_14_REJECTIONS',
        source_sha256=SOURCE, native_sha256=IMAGE, original_control_root=str(root),
        expected_server_blob=args.server_blob,
        original_server_report=pin(observed_raw), original_lifecycle_report=pin(control_raw),
        fresh_source_coverage=pin(coverage_raw), original_session=pin(actual_session_raw),
        physical_original_frames=original_frames, independent_session=original_result,
        relocation_verified=True, controls=controls, complete_bound_inputs=bound,
        actual_native_executed_by_this_verifier=False, original_parent_exit_code=0,
        original_native_exit_verified_by_original_lifecycle=True,
        original35_qualified=False, full_pytorch_rewrite_complete=False)
    raw_result = encoded(result)
    save(output / 'report.json', raw_result)
    print(json.dumps(dict(status=result['status'], report=pin(raw_result),
         actual_frames=len(expected_frames), actual_trials=original_result['trial_count'],
         actual_writes=original_result['full_family_write_count'], controls=len(controls),
         native_executed=False)), flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
