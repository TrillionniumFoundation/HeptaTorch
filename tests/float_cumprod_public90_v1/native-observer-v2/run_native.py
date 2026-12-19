#!/usr/bin/env python3
"""Observe frozen cumprod cases using only complete public native requests."""
import argparse
import hashlib
import json
import math
import struct
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = {'dtype', 'element_size', 'shape', 'strides', 'numel', 'storage_bytes',
          'storage_offset', 'version', 'requires_grad', 'is_leaf', 'is_view',
          'retains_grad', 'logical_hex', 'storage_hex'}
CASE_PIN = dict(bytes=48899, sha256='66fce736acce46c5b78d9607300bd93182f65605eaffefb6ac48c5087259328d')

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')

def observe(ht, binary, native, folder, case, parent_refusal):
    row = dict(index=case['index'], name=case['name'], case=case, status='FAIL', observations=[], error=None)
    stage = 'factory'
    handles = {}
    try:
        with ht.TensorSession(binary, expected_sha256=native['sha256'], trace_directory=folder, timeout=120) as session:
            def keep(tensor):
                handles[tensor._handle] = tensor
                return tensor
            def capture(label, role, tensor):
                meta = tensor.metadata()
                handle = session._handle(tensor)
                inspected = session.native.command(96, handle, 2)
                need(len(inspected.payload) == 40 and inspected.value == case['dtype'], 'complete view inspection')
                code, width, generation, leaf, is_view = struct.unpack('<5Q', inspected.payload)
                need((code, width, generation, leaf) == (meta.dtype.value, meta.dtype.itemsize, meta.incarnation, int(meta.is_leaf))
                     and is_view in (0, 1), 'independent complete typed metadata')
                storage = session.native.command(96, handle, 3)
                need(storage.value == meta.storage_bytes == len(storage.payload), 'whole initialized public Storage')
                value = dict(dtype=code, element_size=width, shape=list(meta.shape), strides=list(meta.strides),
                             numel=meta.numel, storage_bytes=meta.storage_bytes,
                             storage_offset=meta.storage_offset_bytes // width, version=meta.version,
                             requires_grad=meta.requires_grad, is_leaf=meta.is_leaf, is_view=bool(is_view),
                             retains_grad=tensor.retains_grad, logical_hex=tensor.to_bytes().hex(),
                             storage_hex=storage.payload.hex())
                need(set(value) == FIELDS, 'all fourteen original fields')
                row['observations'].append(dict(stage=label, role=role, tensor=value))
                return value
            width = 4 if case['dtype'] == 0 else 8
            raw = b''.join(int(word, 16).to_bytes(width, 'little') for word in case['storage_words'])
            base = keep(session.from_bytes(raw, case['base_shape'], dtype=ht.float32 if width == 4 else ht.float64))
            source = base
            for operation in case['operations']:
                if operation['kind'] == 'transpose':
                    source = keep(source.transpose(*operation['axes']))
                else:
                    source = keep(source.as_strided(operation['shape'], operation['strides'], operation['offset']))
            stage = 'before_cumprod'
            capture(stage, 'base', base)
            before = capture(stage, 'input', source)
            if parent_refusal:
                try:
                    source.cumprod(case['dim'])
                except ht.NativeError as error:
                    need(error.status == 7, 'exact original incompatible-dtype refusal')
                    row['refusal_status'] = error.status
                else:
                    raise ValueError('original floating cumprod unexpectedly accepted')
                after = capture('after_refusal', 'input', source)
                need(after == before, 'atomic refusal preserves every original field and byte')
                row['status'] = 'PASS_EXACT_PARENT_REFUSAL'
            else:
                result = keep(source.cumprod(case['dim']))
                stage = 'after_cumprod'
                after = capture(stage, 'input', source)
                need(after == before, 'cumprod preserves complete input Storage and metadata')
                capture(stage, 'result', result)
                for handle, tensor in list(handles.items()):
                    if tensor is not result:
                        tensor.release()
                        del handles[handle]
                stage = 'after_all_source_release'
                capture(stage, 'result', result)
                need(len(row['observations']) == case['expected_snapshot_count'] == 5, 'every declared observation')
                row['status'] = 'PASS_COMPLETE_NATIVE_OBSERVATION'
            for tensor in list(handles.values()):
                tensor.release()
            handles.clear()
            need(session.audit(), 'public audit after complete release')
    except BaseException as error:
        row['status'] = 'FAIL'
        row['error'] = dict(stage=stage, type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    terminal_path = folder / 'transport.json'
    if terminal_path.is_file():
        terminal_raw = terminal_path.read_bytes()
        terminal = json.loads(terminal_raw)
        row.update(transport=pin(terminal_raw), frames=terminal['completed_frames'])
        complete = (terminal['clean_eof'] and terminal['process_stopped'] and terminal['exit_code'] == 0
                    and not terminal['cleanup_errors'] and terminal['binary_before'] == terminal['binary_after'] == native)
        if not complete:
            row['status'] = 'FAIL'
            row['incomplete_native_terminal'] = terminal
    else:
        row['status'] = 'FAIL'
        row['missing_terminal'] = True
    return row

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--bindings', type=Path, required=True)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--binary-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--parent-refusal', action='store_true')
    parser.add_argument('--reference', type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'isolated checked native observer')
    need(args.parent_refusal != bool(args.reference), 'exactly one frozen observation mode')
    sys.path.insert(0, str(args.bindings.resolve(strict=True)))
    import heptatorch as ht
    raw = (HERE / 'cases.json').read_bytes()
    need(pin(raw) == CASE_PIN, 'entire frozen public90 plan')
    cases = json.loads(raw)['cases']
    native = pin(args.binary.read_bytes())
    need(native['sha256'] == args.binary_sha256, 'complete frozen native executable')
    reference_raw = args.reference.read_bytes() if args.reference else None
    reference = json.loads(reference_raw) if reference_raw else None
    if reference:
        need(reference['status'] == 'OBSERVED_FIXED_TORCH_FLOAT_CUMPROD_PUBLIC90'
             and reference['case_source'] == CASE_PIN and reference['cases'] == 90
             and reference['snapshots'] == 450 and reference['rng_unchanged'] and reference['inputs_unchanged'],
             'complete independent fixed-Torch reference')
    args.output.mkdir(parents=True, exist_ok=False)
    rows, differences = [], []
    for case in cases:
        row = observe(ht, args.binary, native, args.output / case['name'], case, args.parent_refusal)
        if reference and row['status'] != 'FAIL':
            expected = reference['rows'][case['index']]
            need(expected['case'] == case and expected['status'] == 'PASS_COMPLETE_REFERENCE_OBSERVATION', 'same complete reference case')
            for index, (left, right) in enumerate(zip(expected['observations'], row['observations'], strict=True)):
                need(left['stage'] == right['stage'] and left['role'] == right['role'], 'same public observation order')
                for field in sorted(FIELDS):
                    if left['tensor'][field] != right['tensor'][field]:
                        differences.append(dict(case=case['index'], observation=index, field=field,
                                                expected=left['tensor'][field], observed=right['tensor'][field]))
        save(args.output / (case['name'] + '.json'), row)
        rows.append(row)
        print(json.dumps(dict(index=case['index'], name=case['name'], status=row['status'], frames=row.get('frames')), sort_keys=True), flush=True)
    need((HERE / 'cases.json').read_bytes() == raw and pin(args.binary.read_bytes()) == native
         and (not reference_raw or args.reference.read_bytes() == reference_raw), 'all complete original inputs unchanged')
    failed = [row['index'] for row in rows if row['status'] == 'FAIL']
    report = dict(status='PASS' if not failed and not differences else 'FAIL', cases=rows, failed_cases=failed,
                  differences=differences, total=90, native=native, case_source=CASE_PIN,
                  parent_refusal=args.parent_refusal, reference=None if reference_raw is None else pin(reference_raw),
                  frames=sum(row.get('frames', 0) for row in rows), actual_processes=len(rows),
                  snapshots=sum(len(row['observations']) for row in rows), fields_per_snapshot=14,
                  all_inputs_unchanged=True, Torch_executed=False, full_autograd_qualified=False,
                  original84_qualified=False, original35_qualified=False, whole_PyTorch_rewrite_complete=False)
    save(args.output / 'report.json', report)
    need(report['status'] == 'PASS', 'all frozen native observations and complete reference fields')

if __name__ == '__main__':
    main()
