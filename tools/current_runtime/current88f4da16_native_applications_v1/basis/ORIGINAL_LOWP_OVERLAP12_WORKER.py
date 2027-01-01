#!/usr/bin/env python3
"""Check twelve fixed low-precision overlap lifecycles using actual native SGD."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import struct
import sys
import time
import traceback

HELPERS = (11867, 'a8d7f289799dc6020433d65f503adcd56481d23687fde8f689057f4af84eb27b')
OPTIM = (42118, 'e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43')
CASES = (9882, '336cafe7de2197d1eeaf5c922a9c65c116da813a868f65ad2513304b4e80f28e')
REFERENCE = (126034, 'c4f94e05cea0bc88ed29ace1bda992782e88ecf2ba64a86a40349f16e899fc0a')

def need(value, message):
    if not value:
        raise AssertionError(message)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('client', 'image_binding', 'helpers', 'cases', 'reference', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--image_binding_sha256', required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    os.nice(max(0, 19 - os.nice(0)))
    def expired(*unused):
        raise TimeoutError('original 120-second native cohort bound')
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(120)
    started, cpu = time.monotonic(), time.process_time()
    report = dict(schema='heptatorch.lowprecision-SGD.actual-native-overlap12.v1', status='FAIL', native_executed=False, SGD_executed=False, Torch_executed=False, source_VM_executed=False, full_PyTorch=False, aggregate_cgroup_qualification=False, original_source_job11116='UNKNOWN', cases=[], limits=dict(CPU_seconds=90, alarm_seconds=120, outer_seconds=150, AS_bytes=2147483648, nice=19))
    helpers = None
    try:
        helper_raw = args.helpers.read_bytes()
        need((len(helper_raw), hashlib.sha256(helper_raw).hexdigest()) == HELPERS, 'whole unchanged public fixture helpers')
        spec = importlib.util.spec_from_file_location('fixed_public_fixture_helpers', args.helpers)
        helpers = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helpers)
        binding_raw = args.image_binding.read_bytes()
        need(hashlib.sha256(binding_raw).hexdigest() == args.image_binding_sha256, 'frozen whole image binding')
        binding = json.loads(binding_raw)
        need(binding['schema'] == 'heptatorch.actual-native-success-binding.v1', 'exact successful-build binding schema')
        image = Path(binding['image']['path'])
        image_pin = (binding['image']['bytes'], binding['image']['sha256'])
        initial = [helpers.binding(p) for p in sorted((args.client / 'heptatorch').glob('*.py'))]
        need(len(initial) == 14, 'complete current14 Python client')
        helpers.binding(args.client / 'heptatorch/optim.py', OPTIM)
        initial.extend((helpers.binding(args.helpers, HELPERS), helpers.binding(args.image_binding), helpers.binding(image, image_pin), helpers.binding(args.cases, CASES), helpers.binding(args.reference, REFERENCE), helpers.binding(Path(__file__).resolve())))
        for key in ('native_report', 'native_build', 'profile'):
            item = binding[key]
            initial.append(helpers.binding(Path(item['path']), (item['bytes'], item['sha256'])))
        native_report = json.loads(Path(binding['native_report']['path']).read_bytes())
        need(native_report['status'] == 'PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and native_report['exit_code'] == 0 and native_report['stdout_EOF'] and native_report['stderr_EOF'] and native_report['whole_inputs_after_equal'] and not native_report['cleanup_actions'], 'actual complete successful fresh65 build')
        report['whole_inputs_before'] = initial
        plan = json.loads(args.cases.read_bytes())
        reference = json.loads(args.reference.read_bytes())
        need(len(plan['cases']) == len(reference['cases']) == 12 and reference['status'] == 'PASS_ACTUAL_FIXED_TORCH_ALL12_LOWP_OVERLAP_STATES_ONLY', 'complete preserved twelve-case actual Torch reference')
        need(plan['expected_error_code'] == 611304, 'fixed semantic overlap response')
        config_words = plan['configs']['overlap']
        scalars = struct.unpack('<4d', struct.pack('<4Q', *config_words[:4]))
        config = dict(zip(('lr', 'momentum', 'dampening', 'weight_decay'), scalars))
        config.update(nesterov=bool(config_words[4]), maximize=bool(config_words[5]))
        report['config'] = config
        report['compared_tensor_fields'] = list(helpers.FIELDS) + ['storage_words']
        sys.path.insert(0, str(args.client))
        import heptatorch as h
        for case, expected in zip(plan['cases'], reference['cases']):
            need(case == expected['spec'] and case['case'] == expected['case'], 'complete predeclared case identity')
            row = dict(case=case['case'], spec=case, status='FAIL', phase='construction', observations=[])
            report['cases'].append(row)
            trace = args.output / ('case-%02d' % case['case'])
            try:
                with h.TensorSession(image, expected_sha256=image_pin[1], trace_directory=trace, timeout=15) as session:
                    report['native_executed'] = True
                    row['native_pid'] = session.native.pid
                    with (args.output / 'NATIVE_CHILDREN.jsonl').open('a') as log:
                        log.write(json.dumps(dict(pid=session.native.pid, proc_start=Path('/proc', str(session.native.pid), 'stat').read_text())) + '\n')
                        log.flush()
                    dtype = h.float16 if case['dtype'] == 5 else h.bfloat16
                    tensors, bases = {}, {}
                    roles = ['parameter', 'gradient'] + (['momentum'] if case['momentum'] is not None else [])
                    for role in roles:
                        raw = struct.pack('<' + 'H' * len(case[role]['storage_bits']), *case[role]['storage_bits'])
                        base = session.from_bytes(raw, (len(case[role]['storage_bits']),), dtype=dtype)
                        tensor = base.as_strided(tuple(case['shape']), tuple(case[role]['strides'])).detach()
                        if role == 'parameter':
                            tensor.requires_grad_(True)
                        tensors[role], bases[role] = tensor, base
                    def snapshot(role):
                        value = helpers.snapshot(tensors[role])
                        body = bases[role].to_bytes()
                        need(len(body) % 2 == 0, 'complete sixteen-bit storage')
                        value['storage_words'] = list(struct.unpack('<' + 'H' * (len(body) // 2), body))
                        return value
                    def compare(value, wanted, label):
                        helpers.compare(value, wanted, label)
                        need(value['storage_words'] == wanted['storage_words'], 'complete backing storage ' + label)
                    row['initial'] = {role: snapshot(role) for role in roles}
                    for role in roles:
                        compare(row['initial'][role], expected['initial'][role], role + '/initial')
                    parameter, gradient = tensors['parameter'], tensors['gradient']
                    parameter.grad = gradient
                    optimizer = h.optim.SGD([parameter], **config)
                    original_momentum = tensors.get('momentum')
                    if original_momentum is not None:
                        optimizer.state[parameter] = {'momentum_buffer': original_momentum}
                    initial_audit = session.native.command(53)
                    need(initial_audit.value == 1 and initial_audit.payload == b'', 'actual public53 after gradient attachment')
                    row['public53_before'] = dict(value=initial_audit.value, payload_hex=initial_audit.payload.hex())
                    for wanted in expected['observations']:
                        row['phase'] = wanted['label']
                        before = {role: snapshot(role) for role in roles}
                        for role in roles:
                            compare(before[role], wanted['before'][role], role + '/' + wanted['label'] + '/before')
                        exception = None
                        try:
                            report['SGD_executed'] = True
                            optimizer.step()
                        except Exception as error:
                            exception = dict(type=type(error).__name__, message=str(error))
                        observed = dict(label=wanted['label'], before=before, exception=exception, state_present=parameter in optimizer.state, optimizer_state_keys=sorted(optimizer.state.get(parameter, {})), gradient_identity_retained=parameter.grad is gradient, existing_buffer_identity_retained=original_momentum is None or optimizer.state[parameter].get('momentum_buffer') is original_momentum)
                        row['observations'].append(observed)
                        need(exception == wanted['exception'], 'exact public RuntimeError type and message')
                        for field in ('state_present', 'optimizer_state_keys', 'gradient_identity_retained', 'existing_buffer_identity_retained'):
                            need(observed[field] == wanted[field], 'exact optimizer/identity state ' + field)
                        buffer = optimizer.state.get(parameter, {}).get('momentum_buffer')
                        need((buffer is None) == (wanted['momentum'] is None), 'unpublished new buffer or retained existing buffer')
                        for role in roles:
                            observed[role] = snapshot(role)
                            compare(observed[role], wanted[role], role + '/' + wanted['label'])
                        if original_momentum is None:
                            observed['momentum'] = None
                        audit = session.native.command(53)
                        need(audit.value == 1 and audit.payload == b'', 'actual public53 after committed semantic error')
                        observed['public53'] = dict(value=audit.value, payload_hex=audit.payload.hex())
                    need(len(row['observations']) == 2, 'both successive real error transitions')
                row['status'] = 'PASS_COMPLETE_NATIVE_LOWP_OVERLAP_LIFECYCLE'
            except Exception as error:
                row['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
            finally:
                if (trace / 'transport.json').exists():
                    try:
                        row['wire'] = helpers.audit_trace(trace)
                        requests = helpers.frames((trace / 'requests.frames.bin').read_bytes(), b'HTOWNR01')
                        responses = helpers.frames((trace / 'responses.frames.bin').read_bytes(), b'HTOWNS01')
                        wire_updates = []
                        for (query, _), (reply, _) in zip(requests, responses):
                            count = struct.unpack_from('<Q', query, 8)[0]
                            if count == 1 and struct.unpack_from('<Q', query, 32)[0] == 61130:
                                words = struct.unpack_from('<10Q', reply)
                                need(len(query) == 144 and struct.unpack_from('<Q', query, 40)[0] == 5, 'complete version5 scalar request')
                                need(len(reply) == 80 and words[3] == words[5] == words[6] == 0 and words[4] == 61130 and words[7] == 16 and words[8] == 5 and words[9] == 611304, 'complete committed version5 overlap reply')
                                wire_updates.append(dict(request=helpers.pin(query), response=helpers.pin(reply), reply_words=list(words)))
                        row['wire']['version5_semantic_errors'] = wire_updates
                        if row['status'].startswith('PASS_'):
                            need(len(wire_updates) == 2, 'exactly two native SGD responses')
                    except Exception as error:
                        row['wire_failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
                        row['status'] = 'FAIL'
                print(json.dumps(dict(case=row['case'], status=row['status'], phase=row['phase'], failure=row.get('failure'), wire_failure=row.get('wire_failure'), frames=row.get('wire', {}).get('frames'))), flush=True)
        final = [helpers.binding(Path(item['path'])) for item in initial]
        need(final == initial, 'all complete input bodies and physical identities unchanged')
        report['whole_inputs_after'] = final
        report['completed_cases'] = len(report['cases'])
        report['passed_cases'] = sum(row['status'].startswith('PASS_') for row in report['cases'])
        report['frames'] = sum(row.get('wire', {}).get('frames', 0) for row in report['cases'])
        report['version5_semantic_errors'] = sum(len(row.get('wire', {}).get('version5_semantic_errors', [])) for row in report['cases'])
        report['status'] = 'PASS_ALL12_REAL_NATIVE_LOWP_OVERLAP_LIFECYCLES' if report['passed_cases'] == 12 else 'FAIL_ACTUAL_LOWP_OVERLAP_LIFECYCLES'
    except BaseException as error:
        report['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        signal.alarm(0)
        report.update(CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - started)
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
        with (args.output / 'REPORT.json').open('xb') as output:
            need(output.write(raw) == len(raw), 'whole final report')
            output.flush()
        need((args.output / 'REPORT.json').read_bytes() == raw, 'whole final report readback')
        print(json.dumps({key: report.get(key) for key in ('status', 'completed_cases', 'passed_cases', 'frames', 'version5_semantic_errors', 'CPU_seconds', 'wall_seconds', 'failure')}, sort_keys=True), flush=True)
    return int(report['status'] != 'PASS_ALL12_REAL_NATIVE_LOWP_OVERLAP_LIFECYCLES')

if __name__ == '__main__':
    raise SystemExit(main())
