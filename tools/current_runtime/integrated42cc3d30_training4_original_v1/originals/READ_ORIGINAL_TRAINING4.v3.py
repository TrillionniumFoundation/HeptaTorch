#!/usr/bin/env python3
"""Read all original training records and decode scheduler opcodes without executing a model."""
import argparse
import hashlib
import importlib.util
import json
import os
import resource
import signal
import time
import traceback
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'root-integrated-runtime-v4'


def pin(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest())


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.nice(max(0, 19 - os.nice(0)))
    def timeout(signum, frame):
        raise TimeoutError('original90-second read-only review bound')
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(90)
    start, cpu = time.monotonic(), time.process_time()
    report = dict(schema='heptatorch.integrated42cc3d30.training4.original-record-review.v3',
                  status='FAIL', native_execution=False, Torch_execution=False,
                  original_application_repeated=False, original86442_status_unchanged=True,
                  full_training_cohort_qualification=False, cases=[])
    try:
        controls = D / 'training4-controls-v1'
        C = module('training_common', controls / 'JOIN_COMMON.py')
        P = module('training_original_helpers', controls / 'PROC_EXIT_NATIVE_HELPERS.v2.py')
        W = module('training_corrected_observer', D / 'training4-audit-v3-controls/CHECK_TRAINING4_AUDIT.v3.py')
        C.need(P.children() == [], 'no model child process exists')
        roots = [D / 'actual-training-native4-v1', D / 'actual-training-reference4-v1',
                 D / 'training4-controls-v1', D / 'training4-audit-v3-controls']
        paths = [path for root in roots for path in sorted(root.rglob('*')) if path.is_file()]
        initial = [C.binding(path) for path in paths]
        native_raw = (D / 'actual-training-native4-v1/result/REPORT.json').read_bytes()
        reference_raw = (D / 'actual-training-reference4-v1/result/REPORT.json').read_bytes()
        native, reference = json.loads(native_raw), json.loads(reference_raw)
        C.need(native['status'] == 'FAIL_ACTUAL_TRAINING_COHORT' and native['completed_cases'] == 4 and
               native['completed_stages'] == 52 and native['native_HIA_executed'] is True,
               'exact completed original failed training execution')
        C.need(reference['status'] == 'PASS_ACTUAL_FIXED_TORCH_ALL4_TRAINING_CASES' and
               reference['completed_cases'] == reference['passed_cases'] == 4 and
               reference['completed_stages'] == 52, 'complete original fixed Torch reference')
        request = json.loads((controls / 'NATIVE_REQUEST.json').read_bytes())
        total_numeric = total_metadata = total_frames = total_scheduler = total_audits = 0
        for actual, expected in zip(native['cases'], reference['cases']):
            C.need(P.strict_equal(actual['spec'], expected['spec']), 'exact original case association')
            C.need(len(actual['stages']) == len(expected['stages']) == 13,
                   'all original thirteen stages available')
            differences = []
            for a, e in zip(actual['stages'], expected['stages']):
                C.need(a['label'] == e['label'], 'same declared stage order')
                diff = C.differences(a['observation'], e['observation'])
                C.need(P.strict_equal(diff, a['differences']), 'entire original numerical comparison unchanged')
                differences.extend(dict(stage=a['label'], **value) for value in diff)
            original_differences = actual['numeric_differences'] + actual['metadata_differences']
            C.need(sorted(differences, key=lambda x:(x['stage'],x['path'])) ==
                   sorted(original_differences, key=lambda x:(x['stage'],x['path'])),
                   'all original differences retained exactly')
            trace = D / 'actual-training-native4-v1/result' / ('case-%02d.trace' % actual['case'])
            wire = W.audit_wire(C, P, trace, actual, request['image']['content'])
            C.need(wire['all_frames_successful'], 'all original request and response frames succeeded')
            row = dict(case=actual['case'], original_case_status=actual['status'],
                       original_failure=actual.get('failure'), stages=13, wire=wire,
                       numeric_differences=actual['numeric_differences'],
                       metadata_differences=actual['metadata_differences'],
                       numerical_and_metadata_equal=not differences)
            report['cases'].append(row)
            total_numeric += len(row['numeric_differences'])
            total_metadata += len(row['metadata_differences'])
            total_frames += wire['frames']
            total_scheduler += len(wire['scheduler_commands'])
            total_audits += len(wire['public53_frames'])
        final = [C.binding(path) for path in paths]
        C.need(final == initial, 'all complete original content and physical identities unchanged')
        C.need(P.children() == [], 'no model execution during read-only review')
        C.need(total_numeric == 4 and total_metadata == 0, 'four original one-ULP loss differences remain')
        C.need(all(value['path'] == '/tensors/loss/logical_bits/0' and
                   abs(value['actual'] - value['expected']) == 1
                   for row in report['cases'] for value in row['numeric_differences']),
               'each observed discrepancy remains exactly the original F32 loss word')
        C.need(total_audits == 52 and total_scheduler == 48, 'all complete public audits and native schedulers')
        report.update(status='PASS_READONLY_ORIGINAL_WIRE_REVIEW_WITH_NUMERICAL_FAILURES_RETAINED',
                      original_native_report=pin(native_raw), original_reference_report=pin(reference_raw),
                      input_files=len(paths), whole_inputs_before=initial, whole_inputs_after=final,
                      cases_completed=4, stages=52, frames=total_frames,
                      native_scheduler_commands=total_scheduler, public53=total_audits,
                      numeric_differences=total_numeric, metadata_differences=total_metadata,
                      all_model_results_reused_unchanged=True, new_qualified_application=False)
    except BaseException as error:
        report['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        signal.alarm(0)
        report.update(CPU_seconds=time.process_time()-cpu, wall_seconds=time.monotonic()-start,
                      limits=dict(CPU_seconds=60, wall_seconds=90, AS_bytes=536870912))
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
        (args.output / 'REPORT.json').write_bytes(raw)
        print(json.dumps({key:report.get(key) for key in ('status','frames','native_scheduler_commands',
                          'public53','numeric_differences','metadata_differences','CPU_seconds',
                          'wall_seconds','failure')},sort_keys=True),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
