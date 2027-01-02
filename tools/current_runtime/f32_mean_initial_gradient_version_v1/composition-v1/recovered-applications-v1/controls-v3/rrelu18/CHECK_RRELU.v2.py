#!/usr/bin/env python3
"""Observe public RReLU using fixed Torch or actual native HIA execution."""
import argparse
import gc
import hashlib
import importlib.util
import json
import math
import os
import resource
import struct
import sys
import time
import traceback
import warnings
from pathlib import Path


def module(request, name):
    path = Path(__file__).with_name(name)
    data = path.read_bytes()
    expected = next(row['content'] for row in request['control_inputs']
                    if row['path'] == str(path))
    assert len(data) == expected['bytes']
    assert hashlib.sha256(data).hexdigest() == expected['sha256']
    spec = importlib.util.spec_from_file_location(name.replace('.', '_'), path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def apply_views(tensor, views):
    for view in views:
        if view[0] == 'transpose':
            tensor = tensor.transpose(view[1], view[2])
        elif view[0] == 'as_strided':
            tensor = tensor.as_strided(view[1], view[2], storage_offset=view[3])
        else:
            raise AssertionError('undeclared public view')
    return tensor


def graph_observation(tensor):
    try:
        node = tensor.grad_fn
        if node is None:
            return None
        return dict(name=type(node).__name__,
                    next_functions=[[None if child is None else type(child).__name__, slot]
                                    for child, slot in node.next_functions])
    except Exception as error:
        return dict(error=dict(type=type(error).__name__, message=str(error),
                               native_status=getattr(error, 'status', None)))


def audit_wire(C, P, directory, row, image):
    result = P.audit_trace(directory)
    requests = P.frames((directory / 'requests.frames.bin').read_bytes(), b'HTOWNR01')
    responses = P.frames((directory / 'responses.frames.bin').read_bytes(), b'HTOWNS01')
    transport = json.loads((directory / 'transport.json').read_bytes())
    C.need(transport['binary_before'] == transport['binary_after'] ==
           {key: image[key] for key in ('bytes', 'sha256')}, 'whole executed image unchanged')
    calls, backwards, audits, refusals = [], [], [], []
    for index, ((request, request_wire), (response, response_wire)) in enumerate(zip(requests, responses)):
        C.need(len(request) >= 32 and struct.unpack_from('<Q', request, 16)[0] == len(request),
               'complete original request extent')
        count = struct.unpack_from('<Q', request, 8)[0]
        magic, version, result_count, status = struct.unpack_from('<8s3Q', response)
        C.need(magic == b'HTORSP03' and version == 3, 'original response version')
        fields = [struct.unpack_from('<8Q', request, 32 + item * 64) for item in range(count)]
        if status:
            C.need(result_count == 0 and len(response) == 32, 'complete atomic refusal')
            refusals.append(dict(frame=index + 1, status=status, commands=[list(x) for x in fields],
                                 request=C.pin(request_wire), response=C.pin(response_wire)))
            continue
        C.need(result_count == count, 'all original response records')
        offset = 32
        for command in fields:
            opcode, error, value, size = struct.unpack_from('<4Q', response, offset)
            offset += 32
            C.need(opcode == command[0] and error == 0 and offset + size <= len(response),
                   'complete corresponding result')
            payload = response[offset:offset + size]
            offset += size
            if opcode == 3 and command[1] == 65560:
                C.need(count == 1 and request[:8] == b'HTORCH03' and command[7] == 0,
                       'original public RReLU command')
                C.need(command[2] == row['input_handle'] and value == row['output_handle'] and
                       not payload, 'same input and published output handles')
                C.need(command[3] == row['spec']['lower_word'] and
                       command[4] == row['spec']['upper_word'] and
                       command[5] == int(row['spec']['training']), 'complete scalar arguments')
                calls.append(dict(frame=index + 1, fields=list(command), value=value,
                                  request=C.pin(request_wire), response=C.pin(response_wire)))
            if opcode in (57, 58):
                backwards.append(dict(frame=index + 1, fields=list(command), value=value,
                                      payload_hex=payload.hex()))
            if opcode == 53:
                C.need(value == 1 and not payload, 'complete successful public object audit')
                audits.append(index + 1)
        C.need(offset == len(response), 'complete response EOF')
    C.need(len(calls) == 1 and len(backwards) == int(row['spec']['backward']),
           'exact application and backward execution counts')
    C.need(len(audits) == len(row['stages']), 'one actual public audit per observation')
    result.update(rrelu_calls=calls, backwards=backwards, public53_frames=audits,
                  original_refusals=refusals, all_frames_successful=not refusals)
    return result


def run_case(C, P, h, request, spec, expected, deadline, report):
    native = request['kind'] == 'candidate-native'
    out = Path(request['output'])
    trace = out / ('case-%02d.trace' % spec['case'])
    row = dict(case=spec['case'], spec=spec, status='FAIL', stages=[], public53=[],
               numeric_differences=[], metadata_differences=[])
    report['cases'].append(row)
    session, error, finished = None, None, False
    retained = []
    initial_children = P.children() if native else []
    try:
        P.guard(deadline)
        if native:
            row['session_constructor_entered'] = True
            session = h.TensorSession(Path(request['image']['path']),
                                      expected_sha256=request['image']['content']['sha256'],
                                      timeout=min(15, deadline - time.monotonic()), trace_directory=trace)
            row['session_constructor_returned'] = True
            report['native_HIA_executed'] = True
            identity = P.process_identity(session.native.pid)
            C.need(identity is not None and identity['ppid'] == os.getpid() and
                   identity['pgrp'] == identity['session'] == identity['pid'], 'owned native child')
            row['native_process'] = identity
            with (out / 'NATIVE_CHILDREN.jsonl').open('a') as stream:
                stream.write(json.dumps(identity, sort_keys=True) + '\n')
            raw = struct.pack('<' + 'I' * len(spec['input_bits']), *spec['input_bits'])
            root = session.from_bytes(raw, spec['shape'], dtype=h.float32,
                                      requires_grad=spec['requires_grad'])
            h.manual_seed(spec['seed'], session=session)
            snapshot = C.native_snapshot
            def rng():
                state = h.get_rng_state(session=session)
                retained.append(state)
                data = state.to_bytes()
                C.need(len(data) == 5056, 'complete native CPU RNG state')
                return data.hex()
        else:
            values = [struct.unpack('<f', struct.pack('<I', value))[0] for value in spec['input_bits']]
            root = h.tensor(values, dtype=h.float32).reshape(spec['shape'])
            root.requires_grad_(spec['requires_grad'])
            h.manual_seed(spec['seed'])
            snapshot = C.reference_snapshot
            def rng():
                data = bytes(h.get_rng_state().tolist())
                C.need(len(data) == 5056, 'complete fixed Torch CPU RNG state')
                return data.hex()
        x = apply_views(root, spec['views'])
        retained.extend([root, x])
        if native:
            row['input_handle'] = x._handle
        def observe(label, observation):
            differences = []
            if expected is not None:
                stage = expected['stages'][len(row['stages'])]
                C.need(stage['label'] == label, 'fixed observation order')
                differences = C.differences(observation, stage['observation'])
            row['stages'].append(dict(label=label, observation=observation, differences=differences))
            for difference in differences:
                target = row['numeric_differences'] if any(
                    part in difference['path'] for part in ('/logical_bits', '/rng_state')) else row['metadata_differences']
                target.append(dict(stage=label, **difference))
            if native:
                P.owner_audit(session, row, label, deadline)
        observe('before', dict(root=snapshot(root), input=snapshot(x), rng_state=rng()))
        lower = struct.unpack('<d', struct.pack('<Q', spec['lower_word']))[0]
        upper = struct.unpack('<d', struct.pack('<Q', spec['upper_word']))[0]
        with warnings.catch_warnings(record=True) as notices:
            warnings.simplefilter('always')
            with h.no_grad() if spec['no_grad'] else h.enable_grad():
                if spec['module']:
                    activation = h.nn.RReLU(lower, upper)
                    activation.train(spec['training'])
                    row['module'] = dict(repr=repr(activation), training=activation.training,
                                         lower_word=spec['lower_word'], upper_word=spec['upper_word'])
                    y = activation(x)
                else:
                    y = h.nn.functional.rrelu(x, lower, upper, training=spec['training'], inplace=False)
                    row['module'] = None
            row['warnings'] = [dict(category=n.category.__name__, message=str(n.message)) for n in notices]
        retained.append(y)
        if native:
            row['output_handle'] = y._handle
        observe('forward', dict(root=snapshot(root), input=snapshot(x), output=snapshot(y),
                                rng_state=rng(), grad_fn=graph_observation(y)))
        if spec['backward']:
            shape = list(y.shape)
            words = C.seed_bits(shape)
            if native:
                seed = session.from_bytes(struct.pack('<' + 'I' * len(words), *words), shape, dtype=h.float32)
            else:
                seed = h.tensor([struct.unpack('<f', struct.pack('<I', value))[0] for value in words],
                                dtype=h.float32).reshape(shape)
            retained.append(seed)
            y.backward(seed)
            gradient = root.grad
            retained.append(gradient)
            observe('backward', dict(root=snapshot(root), input=snapshot(x), output=snapshot(y),
                                     gradient=snapshot(gradient), seed=snapshot(seed), rng_state=rng()))
        if expected is not None:
            row['metadata_differences'].extend(C.differences(row['module'], expected['module'], '/module'))
            row['metadata_differences'].extend(C.differences(row['warnings'], expected['warnings'], '/warnings'))
        if native:
            session.close()
            row['wire'] = audit_wire(C, P, trace, row, request['image']['content'])
            row['terminal'] = P.ensure_session_gone(session, initial_children)
        P.guard(deadline)
        finished = True
        passed = not row['numeric_differences'] and not row['metadata_differences']
        if native:
            passed = passed and row['wire']['all_frames_successful']
        row['status'] = ('PASS_ACTUAL_NATIVE_RRELU_CASE' if native else 'PASS_ACTUAL_FIXED_TORCH_RRELU_CASE') if passed else 'FAIL_COMPLETE_RRELU_OBSERVATION'
    except BaseException as caught:
        error = caught
        row['failure'] = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
    finally:
        if native and not finished and session is not None and not session.native.closed:
            try:
                session.native.__exit__(type(error) if error else RuntimeError, error, None)
            except BaseException as caught:
                row['cleanup_failure'] = dict(type=type(caught).__name__, message=str(caught))
        if native:
            row['remaining_children'] = P.children()
            if trace.exists():
                row['complete_trace_files'] = {p.name: C.pin(p.read_bytes()) for p in sorted(trace.iterdir()) if p.is_file()}
        row['finished_observation_and_close'] = finished
        C.put(out / ('case-%02d.RESULT.json' % spec['case']), C.enc(row))
        print(json.dumps(dict(case=spec['case'], status=row['status'], stages=len(row['stages']),
                              numeric_differences=len(row['numeric_differences']),
                              metadata_differences=len(row['metadata_differences']),
                              failure=row.get('failure'))), flush=True)
    if isinstance(error, (P.CohortDeadline, TimeoutError, MemoryError)):
        raise error
    C.need(not row.get('remaining_children'), 'no native descendants remain')
    return row


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--request-sha256', required=True)
    args = parser.parse_args()
    raw = args.request.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == args.request_sha256
    request = json.loads(raw)
    C = module(request, 'JOIN_COMMON.py')
    P = module(request, 'PROC_EXIT_NATIVE_HELPERS.v2.py')
    start = C.configure()
    deadline = start[0] + 120
    out = Path(request['output'])
    out.mkdir(parents=True, exist_ok=False)
    native = request['kind'] == 'candidate-native'
    report = dict(schema='heptatorch.public-rrelu.actual-cohort.v1', status='FAIL', cases=[],
                  Torch_executed=False, native_HIA_executed=False, ordinary_public_API_only=True,
                  aggregate_cgroup_qualification=False, full_dtype_rank_qualification=False,
                  source_VM_executed=False, limits=C.LIMITS)
    initial = []
    try:
        C.need(request['kind'] in ('reference', 'candidate-native') and request['limits'] == C.LIMITS,
               'fixed distinct execution kind and original bounds')
        for binding in request['control_inputs'] + [request['plan']]:
            initial.append(C.binding(Path(binding['path']), binding['content']))
        plan = json.loads(Path(request['plan']['path']).read_bytes())
        C.need(len(plan['cases']) == 18 and sum(2 + int(c['backward']) for c in plan['cases']) == 52,
               'all18 predeclared cases and52 observations')
        if native:
            for key in ('reference', 'client_manifest', 'image_binding', 'image'):
                initial.append(C.binding(Path(request[key]['path']), request[key]['content']))
            reference = json.loads(Path(request['reference']['path']).read_bytes())
            C.need(reference['status'] == 'PASS_ACTUAL_FIXED_TORCH_ALL18_RRELU_CASES' and
                   reference['completed_cases'] == reference['passed_cases'] == 18 and
                   reference['completed_stages'] == 52 and reference['Torch_executed'] is True,
                   'complete actual fixed Torch reference')
            source = json.loads(Path(request['image_binding']['path']).read_bytes())
            C.need(source['status'] == 'PASS_COMPLETE_NEW_SOURCE_RELEASE_AND_ORIGINAL_NATIVE_ARCHIVE_READBACK' and
                   source['image']['content'] == request['image']['content'] and
                   source['image']['path'] == request['image']['path'] and
                   source['original14_limits'] == P.ORIGINAL14 and
                   source['runtime']['content']['sha256'] == '240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7',
                   'complete fixed source and image binding')
            C.need(source['schema'] == 'heptatorch.integrated240d4341.restored-native-image-binding.v1' and
                   source['source_units'] == 64 and source['installed_source_members'] == 113 and
                   source['installed_client_members'] == 16 and source['restored_original_native_members'] == 204 and
                   source['completed_native_processes_this_recovery'] == 0 and source['machine_execution_this_recovery'] is False and
                   source['original_physical_identity_inherited'] is False and source['native_application_execution_inherited'] is False and
                   source['historical_native_build']['completed_native_processes'] == 65 and source['historical_native_build']['objects_reused'] is False and
                   source['source_counts'] == dict(functions=4671, blocks=45335, instructions=215204, units_planned=64) and
                   len(source['checked_inputs']) == 348 and len(source['whole64_objects']) == 64,
                   'new recovered physical identity; historical compile and MACHINE only')
            for item in source['checked_inputs']:
                observed = P.binding(Path(item['path']), (item['content']['bytes'], item['content']['sha256']))
                C.need(observed['content'] == item['content'] and list(observed['physical']) == item['physical'], 'same recovered full bytes and physical identity')
                initial.append(C.binding(Path(item['path']), item['content']))
            manifest = json.loads(Path(request['client_manifest']['path']).read_bytes())
            client = Path(request['client'])
            C.need(len(manifest) == 16 and set(manifest) == {p.relative_to(client / 'heptatorch').as_posix() for p in (client / 'heptatorch').rglob('*.py')},
                   'complete recovered D7 client16')
            for name, wanted in manifest.items():
                initial.append(C.binding(client / 'heptatorch' / name, wanted))
            sys.path.insert(0, str(client))
            import heptatorch as h
            expected_cases = reference['cases']
            report['source_binding'] = request['image_binding']
        else:
            manifest_path = Path(request['site_manifest']['path'])
            initial.append(C.binding(manifest_path, request['site_manifest']['content']))
            C.need(request['site_manifest']['content']['sha256'] == '87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352',
                   'original installed Torch manifest')
            manifest = json.loads(manifest_path.read_bytes())
            site = Path(request['site'])
            def check_site():
                C.need({str(p.relative_to(site)) for p in site.rglob('*') if p.is_file()} == set(manifest),
                       'complete installed Torch population')
                for name, wanted in manifest.items():
                    path = site / name
                    before = path.stat()
                    C.need(not path.is_symlink() and before.st_size == wanted['bytes'], 'regular installed site file')
                    with path.open('rb') as stream:
                        sha = hashlib.file_digest(stream, 'sha256').hexdigest()
                    C.need(sha == wanted['sha256'] and path.stat() == before, 'whole stable installed site bytes')
                return dict(files=len(manifest), bytes=sum(x['bytes'] for x in manifest.values()),
                            manifest=request['site_manifest']['content'])
            report['site_before'] = check_site()
            for name in ('torch/nn/functional.py', 'torch/nn/modules/activation.py'):
                data = (site / name).read_bytes()
                C.need(C.pin(data)['sha256'] == manifest[name]['sha256'], 'complete reference source')
                target = out / 'fixed-source' / name
                target.parent.mkdir(parents=True, exist_ok=True)
                C.put(target, data)
            for name in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
                os.environ[name] = '1'
            os.environ['ATEN_CPU_CAPABILITY'] = 'avx2'
            sys.path.insert(0, str(site))
            import torch as h
            C.need(h.__version__ == '2.15.0+cpu' and h.version.git_version == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e',
                   'actual fixed Torch build')
            h.set_num_threads(1)
            h.set_num_interop_threads(1)
            C.need(h._C._get_cpu_capability() == 'AVX2', 'actual fixed AVX2')
            report['Torch_executed'] = True
            report['reference_identity'] = dict(version=h.__version__, git=h.version.git_version,
                                                capability=h._C._get_cpu_capability(), python=sys.version)
            expected_cases = [None] * 18
        report['whole_inputs_before'] = initial
        C.need(P.children() == [], 'worker starts without descendants')
        for case, expected in zip(plan['cases'], expected_cases):
            if expected is not None:
                C.need(P.strict_equal(case, expected['spec']), 'complete reference case association')
            run_case(C, P, h, request, case, expected, deadline, report)
        if not native:
            report['site_after'] = check_site()
            C.need(report['site_before'] == report['site_after'], 'complete installed site unchanged')
        final = [C.binding(Path(item['path'])) for item in initial]
        C.need(initial == final, 'all whole input identities unchanged')
        report['whole_inputs_after'] = final
        report['completed_cases'] = len(report['cases'])
        report['passed_cases'] = sum(row['status'].startswith('PASS_') for row in report['cases'])
        report['completed_stages'] = sum(len(row['stages']) for row in report['cases'])
        report['frames'] = sum(row.get('wire', {}).get('frames', 0) for row in report['cases'])
        report['public53_successes'] = sum(len(row.get('wire', {}).get('public53_frames', [])) for row in report['cases'])
        if report['completed_cases'] == report['passed_cases'] == 18 and report['completed_stages'] == 52:
            report['status'] = 'PASS_ACTUAL_NATIVE_ALL18_RRELU_CASES' if native else 'PASS_ACTUAL_FIXED_TORCH_ALL18_RRELU_CASES'
        else:
            report['status'] = 'FAIL_ACTUAL_RRELU_COHORT'
    except BaseException as error:
        report['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        C.finish_report(report, start)
        if native and not report['native_HIA_executed'] and any(
                row.get('session_constructor_entered') and not row.get('session_constructor_returned')
                for row in report['cases']):
            report['native_HIA_executed'] = None
        report['final_children'] = P.children()
        if report['final_children']:
            report['status'] = 'FAIL_CHILDREN_REMAIN'
        C.put(out / 'REPORT.json', C.enc(report))
        print(json.dumps({key: report.get(key) for key in ('status', 'completed_cases', 'passed_cases',
              'completed_stages', 'frames', 'public53_successes', 'observed_aggregate_CPU_seconds',
              'wall_seconds', 'failure')}), flush=True)
    return 0 if report['status'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
