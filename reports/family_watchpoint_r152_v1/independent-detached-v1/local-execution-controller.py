#!/usr/bin/env python3
"""Replay complete preserved failed-control bytes; never execute native code."""
import hashlib
import json
from pathlib import Path
import shutil
import struct
import sys
import types

BASE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def module(path, expected, name):
    raw = path.read_bytes()
    need(pin(raw)['sha256'] == expected, 'whole local verifier source')
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
    return result, raw


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         'isolated assertion-enabled reader')
    package = BASE / 'repository/tools/current_runtime/family_watchpoint_r152_v1'
    reader, reader_raw = module(package / 'readback.py',
        '37db0b803ee479d93bf16f9deaffd7bb94905578cbe0566c015e49a64f06d17a', 'local_original_trace_reader')
    controls, controls_raw = module(package / 'verify_lifecycle_readback.py',
        '215b8cfb518de9befa924d4b3564ac1bab070c8db17f8a1a0df141f596d195b3', 'local_corruption_controller')
    root = BASE / 'detached-readback-v1'
    original = root / 'original-byte-copy'
    recovery = reader.decode((root / 'full-archive-recovery.json').read_bytes())
    original_directory = Path(recovery['original_directory'])
    need(recovery['original_control_status'] == 'FAIL_PRESERVED'
         and recovery['original_finish_completed'] is False, 'preserve original failure scope')
    bound = {}
    def bind(path):
        raw = reader.whole(Path(path))
        need(bound.setdefault(str(path), pin(raw)) == pin(raw), 'whole bound local input remains identical')
        return raw
    for row in recovery['files']:
        raw = bind(original / row['path'])
        need(pin(raw) == {key: row[key] for key in ('bytes', 'sha256')}, 'whole recovered original file')
    trace = reader.document(bind(original / 'session/report.json'))
    actual_h = reader.decode(bind(root / 'actual-report.json'))
    coverage_raw = bind(original / 'source-coverage.json')
    need(pin(coverage_raw) == actual_h['fresh_source_coverage'], 'same freshly recomputed original H source coverage')
    coverage = reader.document(coverage_raw)
    need(coverage['runtime_family_trace_required'] is True
         and coverage['static_global_indirect_address_proof_complete'] is False,
         'global static proof remains unclosed')
    expected = []
    for index in range(1, 5):
        values = {kind: bind(original / 'driver-frames' / ('%06d.%s.bin' % (index, kind)))
                  for kind in ('request', 'response', 'before', 'after')}
        pre = 0 if not values['before'] else struct.unpack_from('<Q', values['before'], 4088)[0]
        post = 0 if not values['after'] else struct.unpack_from('<Q', values['after'], 4088)[0]
        expected.append(dict(index=index, pid=trace['target']['pid'], request_bytes=values['request'],
            response_bytes=values['response'], pre_family=pre, post_family=post,
            pre_owner_sha256=pin(values['before'])['sha256'], post_owner_sha256=pin(values['after'])['sha256']))
    direct = reader.verify_session(original / 'session', bind, pin(coverage_raw), expected, original_directory)
    same_keys = set(direct) - {'session_directory', 'strict_prefix_relocation'}
    reader.same({key: direct[key] for key in same_keys},
                {key: actual_h['independent_session'][key] for key in same_keys},
                'every independent local result equals the original complete H readback')
    output = root / 'local-controls-v1'
    output.mkdir(parents=True, exist_ok=False)
    relocated = output / 'relocated'
    shutil.copytree(original / 'session', relocated, copy_function=shutil.copyfile)
    moved = reader.verify_session(relocated, bind, pin(coverage_raw), expected, original_directory)
    reader.same({key: direct[key] for key in same_keys}, {key: moved[key] for key in same_keys},
                'complete physical relocation preserves every independent result')
    negative = controls.verify_corruption_controls(reader, original / 'session', original_directory,
                                                    output, bind, expected, coverage_raw)
    need(len(negative) == 14 and all(row['rejected'] for row in negative),
         'all14 mutated copies reject at their intended semantic predicate')
    for path in list(bound):
        bind(Path(path))
    result = dict(schema='heptatorch.local-original-detached-trace-controls.r152.v1',
        status='PASS_LOCAL_COMPLETE_TRACE_REPLAY_RELOCATION_AND_14_INTENDED_REJECTIONS',
        original_control_status='FAIL_PRESERVED', original_control_exit_code=1,
        original_native_exit_verified=False, original_finish_completed=False,
        source_sha256=direct['source_sha256'], native_sha256=direct['native_sha256'],
        direct=direct, relocated=moved, negative_controls=negative, all_bound_inputs=bound,
        reader=pin(reader_raw), controller=pin(controls_raw),
        actual_runtime_or_Torch_executed=False, source_coverage_recomputed_on_H=True,
        source_coverage_recomputed_in_this_local_step=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False)
    raw_result = encoded(result)
    (output / 'report.json').write_bytes(raw_result)
    need((output / 'report.json').read_bytes() == raw_result, 'whole local result reread')
    print(json.dumps(dict(status=result['status'], report=pin(raw_result), frames=len(expected),
        trials=direct['trial_count'], writes=direct['full_family_write_count'],
        controls=len(negative), original_finish_completed=False)), flush=True)


if __name__ == '__main__':
    main()
