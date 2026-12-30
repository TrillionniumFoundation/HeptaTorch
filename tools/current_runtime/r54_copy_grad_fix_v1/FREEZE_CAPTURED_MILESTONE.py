"""Losslessly prepare the first actual-capture repair milestone for Git."""
from pathlib import Path
import base64
import hashlib
import json
import re
import zlib

HERE = Path(__file__).resolve().parent
OUT = HERE / 'milestone-v1'
RUNTIME = HERE.parent / 'precision-logical-not-v1/inputs/current110/source82/tools/current_runtime/source/runtime.hepta'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def put(name, raw):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
    return path


def envelope(name, path):
    raw = path.read_bytes()
    compressed = zlib.compress(raw, 9)
    dec = zlib.decompressobj()
    decoded = dec.decompress(compressed, len(raw) + 1) + dec.flush()
    assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and decoded == raw
    obj = {'schema': 'r54.copy112.lossless-zlib-envelope.v1', 'name': name,
           'original': pin(raw), 'compressed': pin(compressed),
           'encoding': 'base64-of-one-complete-zlib-stream',
           'data_base64': base64.b64encode(compressed).decode()}
    return put('envelopes/' + name + '.zlib-base64.json', enc(obj))


def main():
    OUT.mkdir(exist_ok=False)
    direct = [
        'VERIFY_ACTUAL_SNAPSHOTS.py', 'ACTUAL_SNAPSHOT_CUSTODY.json',
        'SOURCE_VM.py', 'SOURCE_VM.before-range.py', 'DIAGNOSE_ACTUAL_SOURCE.py',
        'PREPARE_RETAIN_GRAD.py', 'retain-candidate-v1/retained_enable.hepta',
        'retain-candidate-v1/COMPLETE_FUNCTION_INVERSE.json',
        'PREPARE_LOW_PARENT_HEADER.py', 'low-parent-header-candidate-v1/r45_leaf_view_route.hepta',
        'low-parent-header-candidate-v1/COMPLETE_FUNCTION_INVERSE.json',
        'CHECK_CAPTURED_RETAIN_AND_MAKE.py', 'CHECK_CAPTURED_RETAIN_AND_MAKE.stdout.jsonl',
        'CHECK_CAPTURED_RETAIN_AND_MAKE.stderr.log', 'CHECK_LOW_PARENT_HEADER.py',
        'CHECK_LOW_PARENT_HEADER.stdout.jsonl', 'CHECK_LOW_PARENT_HEADER.stderr.log',
        'BUILD_CAPTURED_FIXES.py', 'BUILD_CAPTURED_FIXES.stdout.log',
        'BUILD_CAPTURED_FIXES.stderr.log', 'build-v1/COMPLETE_SOURCE_CHECK.json',
        'FREEZE_CAPTURED_MILESTONE.py',
    ]
    for case in ('018', '050', '058'):
        direct += ['actual-snapshots/' + case + '/' + n for n in ('INDEX.raw.json', 'OWNER_XZ_MCP.raw.json', 'CENSUS.raw.json')]
    selected = [(name, HERE / name) for name in direct]
    complete_results = ['ACTUAL_SOURCE_DIAGNOSIS.json', 'ACTUAL_SOURCE_MAKE_DIAGNOSIS.json',
                        'CAPTURED_RETAIN_AND_MAKE_RESULT.json', 'LOW_PARENT_HEADER_RESULT.json']
    for name in complete_results:
        selected.append(('envelopes/' + name + '.zlib-base64.json', envelope(name, HERE / name)))

    runtime = RUNTIME.read_bytes()
    assert pin(runtime) == {'bytes': 15711275, 'sha256': '1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'}
    functions = {m[1].decode(): m[0] for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n', runtime, re.M | re.S)}
    used = set()
    def collect(x):
        if isinstance(x, dict):
            if isinstance(x.get('calls'), dict):
                used.update(x['calls'])
            for child in x.values():
                collect(child)
        elif isinstance(x, list):
            for child in x:
                collect(child)
    for name in complete_results:
        collect(json.loads((HERE / name).read_bytes()))
    assert used <= set(functions)
    source = {'schema': 'r54.copy112.complete-executed-original-bodies.v1', 'runtime': pin(runtime),
              'scope': 'All named original production bodies actually invoked by the four complete local trace files; not a claim of full static reachability.',
              'functions': {n: {**pin(functions[n]), 'whole_utf8': functions[n].decode()} for n in sorted(used)}}
    source_path = put('COMPLETE_EXECUTED_ORIGINAL_BODIES.json', enc(source))
    selected.append(('envelopes/COMPLETE_EXECUTED_ORIGINAL_BODIES.json.zlib-base64.json', envelope('COMPLETE_EXECUTED_ORIGINAL_BODIES.json', source_path)))
    derived = [
        'DERIVED_018_AFTER_CANDIDATE_RETAIN.raw', 'DERIVED_050_AFTER_ORIGINAL_MAKE.raw',
        'DERIVED_058_AFTER_ORIGINAL_MAKE.raw', 'DERIVED_058_AFTER_CANDIDATE_MAKE_R5.raw',
        'DERIVED_058_AFTER_CANDIDATE_MAKE_R64.raw',
    ]
    for name in derived:
        selected.append(('envelopes/' + name + '.zlib-base64.json', envelope(name, HERE / name)))
    summary = {
        'schema': 'r54.copy112.first-captured-source-repair-milestone.v1',
        'runtime': pin(runtime), 'actual_report_git': '7922f5cc684f1e740b2501dbad4358f359016ed0',
        'actual_snapshot_count': 3, 'original_failed_sessions': 32,
        'original_failures': {'retain_grad': 16, 'strided_f32': 8, 'strided_f64': 8},
        'scope': {
            'native_executed': False, 'full_SOURCE_executed': False, 'full_copy112_executed': False,
            'new_native_qualification': False, 'low_f32_strided_fixed': False,
            'interpreter_external_cuts': [], 'unsupported_opcodes_fail_closed': True,
            'derived_geometries_are_not_captured_wire': True,
            'derived_owner_bytes_are_not_native_captures': True,
            'logical_not_included': False,
        },
        'checked_original_population': {'files': 110, 'units': 64, 'functions': 4470, 'limits': 14},
        'two_body_candidate': {'changed_files': 4, 'unchanged_files': 106,
                               'instruction_delta': 91, 'block_delta': 20,
                               'native_image_capacity_unmeasured': True},
        'concrete_results': [
            '018 original retain returns 0/status7; candidate returns 1/status0; only retained flag byte changes.',
            '018 repeated candidate retain and three complete original graph/header validators preserve whole state.',
            '050 original and candidate-derived make remain 0/status7; legacy workspace bridge is unresolved.',
            '058 original complete make returns 0/status9 after allocation; low-parent candidate makes rank5/rank64 view2/status0.',
            '058 candidate complete parent/root/view/readonly-chain validators pass with no writes.',
            'Ten malformed low-parent descriptor cases are refused without writes.',
            'All64 original source gate, whole ABI, imports/exports and dependency DAG are unchanged.',
        ],
        'preserved_failed_partial_diagnostic': 'ACTUAL_SOURCE_MAKE_DIAGNOSIS.json explicitly records the earlier unsupported buffer.fill_range attempt; later full execution is separate.',
        'executed_original_body_count': len(used),
        'complete_trace_decoded_pins': {n: pin((HERE / n).read_bytes()) for n in complete_results},
        'derived_owner_pins': {n: pin((HERE / n).read_bytes()) for n in derived},
        'remaining': ['Strict low-rank F32 leaf admission and complete workspace/384 backward bridge.',
                      'More retained metadata/UID/census/invalid-handle controls.',
                      'Root-controlled native image/stack validation and unchanged complete copy112 rerun.'],
    }
    selected.append(('MILESTONE.json', put('MILESTONE.json', enc(summary))))
    rows = []
    for name, path in selected:
        raw = path.read_bytes()
        rows.append({'name': name, 'path': str(path), **pin(raw),
                     'git_blob_sha1': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()})
    put('REQUEST.json', enc(rows))
    print(json.dumps({'files': len(rows), 'bytes': sum(x['bytes'] for x in rows),
                      'executed_original_bodies': len(used), 'request': str(OUT / 'REQUEST.json')}, sort_keys=True))


if __name__ == '__main__':
    main()
