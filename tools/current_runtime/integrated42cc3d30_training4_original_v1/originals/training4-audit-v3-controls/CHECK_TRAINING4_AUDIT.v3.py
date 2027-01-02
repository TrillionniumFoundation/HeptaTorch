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
    C.need(len(requests) == len(responses), 'complete paired frame population')
    calls, backwards, schedulers, audits, refusals, commands = [], [], [], [], [], []
    for index, ((request, request_wire), (response, response_wire)) in enumerate(zip(requests, responses)):
        C.need(len(request) >= 32 and struct.unpack_from('<Q', request, 16)[0] == len(request),
               'complete original request extent')
        count = struct.unpack_from('<Q', request, 8)[0]
        magic, version, result_count, status = struct.unpack_from('<8s3Q', response)
        C.need(magic == b'HTORSP03' and version == 3, 'original response version')
        fields = [struct.unpack_from('<8Q', request, 32 + item * 64) for item in range(count)]
        commands.append(fields)
        if status:
            C.need(result_count == 0 and len(response) == 32, 'complete atomic refusal')
            refusals.append(dict(frame=index + 1, status=status, commands=[list(x) for x in fields],
                                 request=C.pin(request_wire), response=C.pin(response_wire)))
            continue
        C.need(result_count == count, 'all original response records')
        offset = 32
        for command_index, command in enumerate(fields):
            opcode, error, value, size = struct.unpack_from('<4Q', response, offset)
            offset += 32
            C.need(opcode == command[0] and error == 0 and offset + size <= len(response),
                   'complete corresponding result')
            payload = response[offset:offset + size]
            offset += size
            item = dict(frame=index + 1, command_index=command_index,
                        fields=list(command), value=value, payload_hex=payload.hex())
            if opcode == 3 and command[1] == 65560:
                C.need(count == 1 and request[:8] == b'HTORCH03' and command[7] == 0,
                       'original public RReLU command')
                expected = row['rrelu_calls'][len(calls)]
                C.need(command[2] == expected['input_handle'] and
                       value == expected['output_handle'] and not payload,
                       'same input and published output handles')
                C.need(command[3] == row['spec']['lower_word'] and
                       command[4] == row['spec']['upper_word'] and
                       command[5] == int(expected['training']), 'complete scalar arguments')
                item.update(request=C.pin(request_wire), response=C.pin(response_wire))
                calls.append(item)
            if opcode in (57, 58):
                backwards.append(item)
            if opcode == 61131:
                C.need(command[1] == value == 2 and len(payload) >= 32,
                       'actual native scheduler protocol v2')
                result_epoch, result_count, semantic_error, groups = struct.unpack_from('<q3Q', payload)
                C.need(semantic_error == 0 and len(payload) == 32 + 16 * groups,
                       'complete successful typed scheduler response')
                item.update(result_epoch=result_epoch, result_count=result_count, groups=groups)
                schedulers.append(item)
            if opcode == 53:
                C.need(value == 1 and not payload, 'complete successful public object audit')
                audits.append(index + 1)
        C.need(offset == len(response), 'complete response EOF')
    C.need(len(calls) == len(backwards) == len(row['spec']['training']),
           'exact application and backward execution counts')
    C.need(len(schedulers) == 3 * (1 + len(row['spec']['training'])),
           'all original initialization and three native scheduler commands per step')
    for cycle in range(1 + len(row['spec']['training'])):
        triple = schedulers[3 * cycle:3 * cycle + 3]
        C.need([item['fields'][2] for item in triple] == [2, 3, 0],
               'native count, epoch and learning-rate operation order')
        for item, mode in zip(triple, [2, 3, 0]):
            command = item['fields']
            epoch = cycle if mode == 0 else cycle - 1
            count = cycle if mode == 2 else cycle + 1
            C.need(command[3] == (epoch & 0xffffffffffffffff) and command[4] == count,
                   'exact original epoch and step-count request words')
            C.need(item['result_epoch'] == (cycle - 1 if mode == 2 else cycle) and
                   item['result_count'] == cycle + 1 and
                   item['groups'] == (len(row['spec']['lr_words']) if mode == 0 else 0),
                   'exact native count and epoch state transition')
            C.need(command[5] == (row['spec']['step_size'] if mode == 0 else 1) and
                   command[6] == (row['spec']['gamma_word'] if mode == 0 else 4607182418800017408),
                   'exact declared scheduler period and scalar words')
    C.need(len(audits) == len(row['stages']) == len(row['audit_windows']),
           'one actual public audit per observation')
    associated = []
    for window in row['audit_windows']:
        first, last = window['first_frame'], window['last_frame']
        C.need(1 <= first <= last <= len(commands), 'bounded actual audit window')
        selected = [frame for frame in audits if first <= frame <= last]
        C.need(len(selected) == 1, 'exactly one opcode53 in this observation window')
        for frame in range(first, last + 1):
            for command in commands[frame - 1]:
                C.need(command == (53, 0, 0, 0, 0, 0, 0, 0) or (command[0] == 96 and command[2:4] == (7, 2) and command[4:] == (0, 0, 0, 0)),
                       'only public audit and read-only synchronization inside audit window')
        associated.append(dict(label=window['label'], first_frame=first,
                               last_frame=last, actual_public53_frame=selected[0]))
    C.need(len({x['actual_public53_frame'] for x in associated}) == len(audits),
           'unique complete audit association')
    result.update(rrelu_calls=calls, backwards=backwards, scheduler_commands=schedulers,
                  public53_frames=audits, exact_public53_associations=associated,
                  original_refusals=refusals, all_frames_successful=not refusals)
    return result


def run_case(C, P, h, request, spec, expected, deadline, report):
    native = request['kind'] == 'candidate-native'
    out = Path(request['output'])
    trace = out / ('case-%02d.trace' % spec['case'])
    row = dict(case=spec['case'], spec=spec, status='FAIL', stages=[], public53=[],
               audit_windows=[], rrelu_calls=[], numeric_differences=[], metadata_differences=[])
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
            def make(bits, shape, requires_grad):
                value = session.from_bytes(struct.pack('<' + 'I' * len(bits), *bits), shape,
                                           dtype=h.float32, requires_grad=requires_grad)
                retained.append(value)
                return value
            h.manual_seed(spec['seed'], session=session)
            snapshot = C.native_snapshot
            def rng():
                state = h.get_rng_state(session=session)
                retained.append(state)
                data = state.to_bytes()
                C.need(len(data) == 5056, 'complete native CPU RNG state')
                return data.hex()
        else:
            def make(bits, shape, requires_grad):
                values = [struct.unpack('<f', struct.pack('<I', word))[0] for word in bits]
                value = h.tensor(values, dtype=h.float32).reshape(shape)
                value.requires_grad_(requires_grad)
                retained.append(value)
                return value
            h.manual_seed(spec['seed'])
            snapshot = C.reference_snapshot
            def rng():
                data = bytes(h.get_rng_state().tolist())
                C.need(len(data) == 5056, 'complete fixed Torch CPU RNG state')
                return data.hex()
        parameters = [make(bits, spec['shape'], True) for bits in spec['parameter_bits']]
        def f64(word):
            return struct.unpack('<d', struct.pack('<Q', word))[0]
        groups = [dict(params=[p], lr=f64(word)) for p, word in zip(parameters, spec['lr_words'])]
        optimizer = h.optim.SGD(groups, lr=f64(spec['lr_words'][0]),
                                momentum=f64(spec['momentum_word']),
                                weight_decay=f64(spec['weight_decay_word']))
        scheduler = h.optim.lr_scheduler.StepLR(optimizer, step_size=spec['step_size'],
                                                gamma=f64(spec['gamma_word']))
        activation = h.nn.RReLU(f64(spec['lower_word']), f64(spec['upper_word']))
        def canonical(value):
            if isinstance(value, h.Tensor):
                retained.append(value)
                return dict(tensor=snapshot(value))
            if type(value) is float:
                return dict(float64_word=struct.unpack('<Q', struct.pack('<d', value))[0])
            if type(value) is dict:
                return dict(ordered_items=[[canonical(key), canonical(item)] for key, item in value.items()])
            if type(value) in (list, tuple):
                return dict(sequence_type=type(value).__name__, values=[canonical(item) for item in value])
            C.need(value is None or type(value) in (bool, int, str), 'complete supported public state type')
            return value
        def observe(label, tensors=None):
            gradients = [parameter.grad for parameter in parameters]
            retained.extend(value for value in gradients if value is not None)
            observation = dict(parameters=[snapshot(value) for value in parameters],
                               gradients=[None if value is None else snapshot(value) for value in gradients],
                               optimizer=canonical(optimizer.state_dict()),
                               scheduler=canonical(scheduler.state_dict()), rng_state=rng())
            if tensors is not None:
                observation['tensors'] = {name: snapshot(value) for name, value in tensors.items()}
                observation['graphs'] = {name: graph_observation(value) for name, value in tensors.items()}
            differences = []
            if expected is not None:
                stage = expected['stages'][len(row['stages'])]
                C.need(stage['label'] == label, 'fixed observation order')
                differences = C.differences(observation, stage['observation'])
            row['stages'].append(dict(label=label, observation=observation, differences=differences))
            for difference in differences:
                target = row['numeric_differences'] if any(part in difference['path'] for part in
                         ('/logical_bits', '/rng_state', '/float64_word')) else row['metadata_differences']
                target.append(dict(stage=label, **difference))
            if native:
                first = session.native._completed + 1
                P.owner_audit(session, row, label, deadline)
                row['audit_windows'].append(dict(label=label, first_frame=first,
                                                 last_frame=session.native._completed))
        observe('initial')
        for iteration, training in enumerate(spec['training']):
            P.guard(deadline)
            optimizer.zero_grad(set_to_none=True)
            activation.train(training)
            if spec['join'] == 'cat':
                joined = h.cat([parameters[0], parameters[1], parameters[0]], dim=0)
                x = joined
            elif spec['join'] == 'stack':
                joined = h.stack([parameters[0], parameters[1], parameters[0]], dim=0)
                x = joined
            elif spec['join'] == 'views':
                views = [value.transpose(0, 1) for value in parameters]
                constant = make(spec['constant_bits'], spec['shape'], False)
                retained.extend(views)
                joined = h.cat([views[0], constant, views[1]], dim=0)
                x = h.stack([joined, joined], dim=1)
            elif spec['join'] == 'empty':
                joined = h.cat(parameters, dim=0)
                x = h.stack([joined, joined, joined], dim=0)
            else:
                raise AssertionError('fixed declared join')
            y = activation(x)
            loss = y.sum()
            retained.extend([joined, x, y, loss])
            if native:
                row['rrelu_calls'].append(dict(iteration=iteration, training=training,
                                                input_handle=x._handle, output_handle=y._handle))
            observe('iteration-%d-forward' % iteration,
                    dict(joined=joined, input=x, output=y, loss=loss))
            loss.backward()
            observe('iteration-%d-backward' % iteration)
            optimizer.step()
            observe('iteration-%d-optimizer' % iteration)
            scheduler.step()
            observe('iteration-%d-scheduler' % iteration)
        C.need(len(row['stages']) == 1 + 4 * len(spec['training']), 'every declared training stage')
        if native:
            session.close()
            row['wire'] = audit_wire(C, P, trace, row, request['image']['content'])
            row['terminal'] = P.ensure_session_gone(session, initial_children)
        P.guard(deadline)
        finished = True
        passed = not row['numeric_differences'] and not row['metadata_differences']
        if native:
            passed = passed and row['wire']['all_frames_successful']
        row['status'] = ('PASS_ACTUAL_NATIVE_TRAINING_CASE' if native else
                         'PASS_ACTUAL_FIXED_TORCH_TRAINING_CASE') if passed else 'FAIL_COMPLETE_TRAINING_OBSERVATION'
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
    report = dict(schema='heptatorch.integrated-training4.actual-cohort.v1', status='FAIL', cases=[],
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
        C.need(len(plan['cases']) == 4 and sum(1 + 4 * len(c['training']) for c in plan['cases']) == 52,
               'all4 predeclared training cases and52 observations')
        if native:
            for key in ('reference', 'client_manifest', 'image_binding', 'image'):
                initial.append(C.binding(Path(request[key]['path']), request[key]['content']))
            reference = json.loads(Path(request['reference']['path']).read_bytes())
            C.need(reference['status'] == 'PASS_ACTUAL_FIXED_TORCH_ALL4_TRAINING_CASES' and
                   reference['completed_cases'] == reference['passed_cases'] == 4 and
                   reference['completed_stages'] == 52 and reference['Torch_executed'] is True,
                   'complete actual fixed Torch reference')
            source = json.loads(Path(request['image_binding']['path']).read_bytes())
            C.need(source['status'] == 'PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING' and
                   source['image']['content'] == request['image']['content'] and
                   source['image']['path'] == request['image']['path'] and
                   source['original14_limits'] == P.ORIGINAL14 and
                   source['runtime']['content']['sha256'] == '42cc3d308d1929ec7b1a9b643e76a59debbd65969423e5021d4312e943e80feb',
                   'complete fixed source and image binding')
            for item in source['checked_inputs']:
                initial.append(C.binding(Path(item['path']), item['content']))
            manifest = json.loads(Path(request['client_manifest']['path']).read_bytes())
            client = Path(request['client'])
            C.need(len(manifest) == 16 and set(manifest) == {p.relative_to(client / 'heptatorch').as_posix() for p in (client / 'heptatorch').rglob('*.py')},
                   'complete integrated16 client')
            for name, wanted in manifest.items():
                initial.append(C.binding(client / 'heptatorch' / name, wanted))
            sys.path.insert(0, str(client))
            import heptatorch as h
            expected_cases = reference['cases']
            report['source_binding'] = request['image_binding']
        else:
            manifest_path = Path(request['site_manifest']['path'])
            initial.append(C.binding(manifest_path, request['site_manifest']['content']))
            C.need(request['site_manifest']['content']['sha256'] == 'd420dc19cb825ec7ee674bdfa4a3968e68ff968bfcef21776675b1a0a0d632f8',
                   'complete new localized fixed Torch manifest')
            manifest = json.loads(manifest_path.read_bytes())
            site = Path(request['site'])
            def check_site():
                C.need({str(p.relative_to(site)) for p in site.rglob('*') if p.is_file()} == set(manifest),
                       'complete installed Torch population')
                for name, wanted in manifest.items():
                    path = site / name
                    before = path.stat()
                    C.need(C.physical(path) == wanted['physical_decimal_strings'],
                           'exact new localized site physical identity')
                    C.need(not path.is_symlink() and before.st_size == wanted['bytes'], 'regular installed site file')
                    with path.open('rb') as stream:
                        sha = hashlib.file_digest(stream, 'sha256').hexdigest()
                    C.need(sha == wanted['sha256'] and path.stat() == before and
                           C.physical(path) == wanted['physical_decimal_strings'],
                           'whole stable installed site bytes and new physical identity')
                return dict(files=len(manifest), bytes=sum(x['bytes'] for x in manifest.values()),
                            manifest=request['site_manifest']['content'])
            report['site_before'] = check_site()
            for name in ('torch/nn/functional.py', 'torch/nn/modules/activation.py',
                         'torch/optim/sgd.py', 'torch/optim/lr_scheduler.py'):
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
            expected_cases = [None] * 4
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
        if report['completed_cases'] == report['passed_cases'] == 4 and report['completed_stages'] == 52:
            report['status'] = 'PASS_ACTUAL_NATIVE_ALL4_TRAINING_CASES' if native else 'PASS_ACTUAL_FIXED_TORCH_ALL4_TRAINING_CASES'
        else:
            report['status'] = 'FAIL_ACTUAL_TRAINING_COHORT'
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
