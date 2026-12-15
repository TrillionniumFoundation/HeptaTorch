#!/usr/bin/env python3
"""Run the complete original72 x two lifetime orders on the own2044 ELF.

This entry invokes only the supplied, exactly bound native executable. It never
imports Torch and reports integer-model/lifetime coverage separately from an
independent upstream comparison. Failed children and every original record stay
in the new exclusive output directory.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE_SHA = '7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a'
BINARY_SHA = None
BINARY_BYTES = None
COMPILER_SHA = 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER_SHA = '8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417'
INSPECTOR_SHA = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
EMPTY_SHA = hashlib.sha256(b'').hexdigest()

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def whole(path):
    path = Path(path)
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), ('regular complete input', str(path)))
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
         and len(raw) == before.st_size, ('input stable across whole read', str(path)))
    return raw, dict(path=str(path.resolve()), **identity(raw), mode=stat.S_IMODE(before.st_mode),
        nlink=before.st_nlink, device=before.st_dev, inode=before.st_ino,
        mtime_ns=before.st_mtime_ns, ctime_ns=before.st_ctime_ns)

def put(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    with Path(path).open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return identity(raw)

def bind_build(directory, binary):
    need(isinstance(BINARY_SHA, str) and len(BINARY_SHA) == 64
         and isinstance(BINARY_BYTES, int) and BINARY_BYTES > 0,
         'new actual cold ELF identity must be frozen before native execution')
    directory = Path(directory).resolve(); binary = Path(binary).resolve()
    need(binary == directory / 'heptatorch', 'own build executable path')
    raw, report_pin = whole(directory / 'build.json'); report = json.loads(raw)
    watched = [report_pin]
    need(report['status'] == 'PASS_NATIVE_BUILD_ONLY' and report['all_inputs_unchanged'] is True
         and report['objects_reused'] is False and report['link_exit'] == 0,
         'fresh complete own build success')
    need(report['functions'] == report['complete_core_bodies_matched'] == 2044
         and report['blocks'] == 22308 and report['instructions'] == 87692
         and report['source_sha256'] == SOURCE_SHA
         and len(report['units']) == report['units_planned'] == 37
         and len(report['processes']) == 38, 'exact own2044 source, 37 objects and one link')
    need(report['compiler_sha256'] == COMPILER_SHA and report['linker_sha256'] == LINKER_SHA
         and report['stack_inspector_sha256'] == INSPECTOR_SHA, 'actual fixed complete tool identities')
    limits = report['limits']
    need(limits['parameters'] == 16 and limits['results'] == 3
         and limits['link_bytes'] == 33554432 and limits['stack_bytes'] == 8388608
         and report['stack']['required_stack_bytes'] <= limits['stack_bytes'],
         'unchanged backend and stack limits')
    runtime, runtime_pin = whole(directory / 'runtime.hepta'); watched.append(runtime_pin)
    need(len(runtime) == 6413558 and identity(runtime)['sha256'] == SOURCE_SHA,
         'entire compiled runtime is the exact new source')
    manifest_raw, manifest_pin = whole(directory / 'manifest.json'); watched.append(manifest_pin)
    need(identity(manifest_raw)['sha256'] == report['manifest_sha256'], 'whole actual partition manifest')
    manifest = json.loads(manifest_raw)
    need(manifest['runtime']['sha256'] == SOURCE_SHA and manifest['runtime']['functions'] == 2044
         and len(manifest['units']) == 37, 'whole manifest binds the own source and all actual units')
    need([x['name'] for x in manifest['units']] == [x['name'] for x in report['units']],
         'exact complete partition order')
    for name, pin in report['inputs'].items():
        body, observed = whole(name); watched.append(observed)
        need(identity(body) == pin, ('whole build input remains exact', name))
    for index, (unit, planned) in enumerate(zip(report['units'], manifest['units'])):
        name = unit['name']
        source, source_pin = whole(directory / (name + '.hepta'))
        obj, object_pin = whole(directory / (name + '.o'))
        stderr, stderr_pin = whole(directory / (name + '.stderr'))
        watched.extend((source_pin, object_pin, stderr_pin))
        need(identity(source)['sha256'] == unit['source_sha256'] == planned['sha256']
             and identity(obj) == dict(bytes=unit['object_bytes'], sha256=unit['object_sha256'])
             and not stderr and unit['compiler_exit'] == unit['compiler_stderr_bytes'] == 0,
             (name, 'full own unit source/object and real empty stderr'))
        process = report['processes'][index]
        need(process['name'] == name and process['started'] is True and process['exit_code'] == 0
             and process['stdout_EOF'] is True and process['stderr_EOF'] is True
             and process['input_bytes'] == len(source) and process['input_sha256'] == identity(source)['sha256']
             and process['stdout_bytes'] == len(obj) and process['stdout_sha256'] == identity(obj)['sha256']
             and process['stderr_bytes'] == 0 and process['stderr_sha256'] == EMPTY_SHA,
             (name, 'full actual compile process and both complete streams'))
    request, request_pin = whole(directory / 'link.request.bin')
    stderr, stderr_pin = whole(directory / 'link.stderr')
    executable, executable_pin = whole(binary)
    watched.extend((request_pin, stderr_pin, executable_pin))
    need(identity(executable) == dict(bytes=BINARY_BYTES, sha256=BINARY_SHA)
         and report['native_bytes'] == BINARY_BYTES and report['native_sha256'] == BINARY_SHA
         and executable.startswith(b'\x7fELF') and executable_pin['mode'] & 0o111,
         'entire own2044 executable bytes and actual executable mode')
    process = report['processes'][-1]
    need(process['name'] == 'link' and process['started'] is True and process['exit_code'] == 0
         and process['stdout_EOF'] is True and process['stderr_EOF'] is True
         and process['input_bytes'] == len(request) and process['input_sha256'] == identity(request)['sha256']
         and process['stdout_bytes'] == len(executable) and process['stdout_sha256'] == BINARY_SHA
         and not stderr and process['stderr_bytes'] == 0 and process['stderr_sha256'] == EMPTY_SHA,
         'real final link request, executable and full two streams')
    return dict(schema='heptatorch.transpose2044.actual-build-binding.v1',
        source_sha256=SOURCE_SHA, native_sha256=BINARY_SHA, functions=2044,
        objects=37, processes=38, complete_inputs=watched,
        historical_qualification_transferred=False)

def sources():
    names = ['gate.py', 'qualify.py', 'support-lineage.json', 'original-validation-plan.json',
             'original-audit-memory.py', 'support/native.py', 'support/observer.py',
             'support/arena.py', 'support/wire/protocol.py', 'support/wire/owner_client.py']
    return {name: whole(HERE / name)[1] for name in names}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', required=True)
    parser.add_argument('--binary', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    directory = Path(args.output).resolve()
    need(not directory.exists(), 'new native record directory must not exist')
    binding = bind_build(args.build, args.binary)
    original_sources = sources()
    spec = importlib.util.spec_from_file_location('transpose2044_gate', HERE / 'gate.py')
    gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)
    rows = gate.recipes()
    native, arena, audit, wire, observe = gate.support()
    directory.mkdir(parents=True, exist_ok=False)
    put(directory / 'build-binding.json', binding)
    put(directory / 'source-inputs.json', original_sources)
    results = []; protocol = None; began = time.monotonic()
    try:
        for row in rows:
            for order in gate.ORDERS:
                label = 'case-%03d-%s' % (row['case_id'], order)
                result = gate.execute_case(native, audit, wire, observe, args.binary,
                                           directory / label, row, order)
                results.append(result)
                put(directory / (label + '.json'), result)
                print(json.dumps(dict(case=row['case_id'], order=order, status=result['status']),
                                 sort_keys=True), flush=True)
        protocol = gate.execute_protocol_controls(native, arena, wire, observe, args.binary,
                                                   directory / 'protocol-controls', rows[0])
        put(directory / 'protocol-controls.json', protocol)
        need(len(results) == 144 and all(row['committed_tensors_created'] == row['committed_tensors_released'] == 6
                                      for row in results), 'whole original 72 x two complete lifetimes')
        need(sources() == original_sources, 'every complete qualification input remains unchanged')
        need(bind_build(args.build, args.binary) == binding, 'all build artifacts remain physically unchanged')
        result = dict(schema='heptatorch.transpose-copy168-common2044.native.v1',
            status='PASS_NATIVE_INTEGER_MODEL_AND_OWNER_ONLY', source_sha256=SOURCE_SHA,
            binary_sha256=BINARY_SHA, cases=72, release_orders_per_case=2, lifecycle_instances=144,
            children=145, successful_copy_calls=144, late_copy_transaction_rollbacks=144,
            real_stale_handle_refusals=144, complete17_snapshots=sum(x['snapshots'] for x in results),
            frames=sum(x['frames'] for x in results) + protocol['frames'],
            owners=sum(x['owners'] for x in results) + protocol['owners'],
            committed_tensors_created=sum(x['committed_tensors_created'] for x in results),
            committed_tensors_released=sum(x['committed_tensors_released'] for x in results),
            readonly_bytes=sum(x['readonly_bytes'] for x in results),
            rollback_bytes=sum(x['rollback_bytes'] for x in results) + protocol['rollback_bytes'],
            protocol=protocol, cases_result=results, elapsed_seconds=time.monotonic() - began,
            upstream_reference_actual=None, upstream_compatibility_claimed=False,
            allocator_capacity_faults_executed=False, private_dtype_and_rank65_operator_fixtures=False,
            autonomous_differentiation_covered=False, historical_results_transferred=False)
        put(directory / 'report.json', result)
        print(json.dumps({k: v for k, v in result.items() if k not in ('cases_result',)}, sort_keys=True), flush=True)
        return 0
    except BaseException as error:
        failure = dict(schema='heptatorch.transpose2044.native-failure.v1',
            error_type=type(error).__name__, message=str(error), traceback=traceback.format_exc(),
            completed=results, protocol=protocol, elapsed_seconds=time.monotonic() - began,
            source_sha256=SOURCE_SHA, binary_sha256=BINARY_SHA,
            old_records_preserved=True, rerun=False)
        put(directory / 'failure.json', failure)
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
