#!/usr/bin/env python3
"""All156 ABI cases and16 independent Torch leaf graphs, complete paired admission and exact public replay."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common
from engine import Observer, SCOPE

# The ordinary ABI observer is unchanged; independent Torch leaf fields are compared by engine.Observer.


def resources(where, *, initial):
    disk = shutil.disk_usage(where).free
    memory = [int(line.split()[1])*1024 for line in Path('/proc/meminfo').read_text().splitlines()
              if line.startswith('MemAvailable:')]
    common.need(len(memory) == 1, 'actual MemAvailable resource source')
    floor_disk = 22*(1 << 30) if initial else 2*(1 << 30)
    floor_memory = (3 if initial else 2)*(1 << 30)
    common.need(disk >= floor_disk and memory[0] >= floor_memory, 'unchanged original public-gate startup/final resource reserves')
    return dict(disk_free=disk, memory_available=memory[0], disk_floor=floor_disk, memory_floor=floor_memory)


def execute_case(index, row, folder, binary, wire, cases, expected_status, inputs, deadline, replay):
    result = dict(index=index, status='FAIL')
    session = observer = None
    try:
        session = Replay(folder, inputs) if replay else Live(binary, folder, inputs, deadline)
        observer = Observer(session)
        result['observation'] = observer.case(row, cases[index])
        result['status'] = 'PASS'
    except BaseException:
        result['error'] = traceback.format_exc()
    finally:
        if session is not None:
            try:
                result['process'] = session.finish()
            except BaseException:
                result.update(status='FAIL', finish_error=traceback.format_exc())
        elif (folder/'transport.json').is_file():
            result['process'] = json.loads(inputs.bind(folder/'transport.json'))
        result['checks'] = observer.checks if observer else 0
        result['frames'] = session.frames if session else result.get('process', {}).get('frames', 0)
    if not replay and folder.exists():
        common.save(folder / 'result.json', result)
    return result


def main():
    global Live, Replay
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument('--phase', choices=('source', 'native', 'pure'), required=True)
    ap.add_argument('--repository', type=Path, required=True)
    ap.add_argument('--source-lock-sha256', required=True)
    ap.add_argument('--production-package', type=Path, required=True)
    ap.add_argument('--cold-root', type=Path, required=True)
    ap.add_argument('--parent', type=Path, required=True)
    ap.add_argument('--native-sha256', required=True)
    ap.add_argument('--native-bytes', type=int, required=True)
    ap.add_argument('--reference-root', type=Path)
    ap.add_argument('--native-directory', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                and sys.version_info[:3] == (3, 12, 16), 'real isolated original CPython 3.12.16')
    common.need(args.reference_root is not None, 'complete actual independent16 reference root')
    common.need(args.phase != 'pure' or args.native_directory is not None, 'whole native raw directory for pure replay')
    output = args.output.absolute()
    common.need(output.resolve() == output and not output.exists(), 'new independent qualification output')
    initial = resources(output.parent, initial=True)
    output.mkdir(parents=True)
    inputs = common.Inputs()
    report = dict(schema='heptatorch.public-tensor-inspection172.independent.v1', phase=args.phase, status='FAIL',
                  scope=SCOPE, startup_resources=initial, cases=[], source_sha256=common.SOURCE,
                  native_sha256=common.NATIVE, Torch_executed=False, native_executed=False)
    code = 1
    try:
        sources, lock = common.source_admission(inputs, args.source_lock_sha256)
        runtime = common.module(HERE/'runtime_admission.py', sources['runtime_admission.py'], 'public192_complete_cpython')
        runtime_pin = dict(bytes=496942, sha256='800402d71472e7343dcb4c3e0e85e52f26302fb4dc4f34db0cd999b7979b075b', mode=0o644)
        report['runtime_before'] = runtime.admit(sys.executable, runtime_pin, inputs.bind)
        binary, admitted = common.candidate_admission(args, inputs)
        common.NATIVE=args.native_sha256;common.NATIVE_BYTES=args.native_bytes
        from transport import Live, Replay
        report['native_sha256']=common.NATIVE
        report['candidate_before'] = common.save(output/'complete-candidate-before.json', admitted)
        reference_root=args.reference_root.resolve(strict=True)
        reader=common.module(HERE/'reference_admission.py',sources['reference_admission.py'],'public_inspection_existing_reference')
        reference,reference_proof=reader.admit(common.ENVIRONMENT,common.REFERENCE_PACKAGE,reference_root,inputs)
        from engine import population
        leaf_cases=json.loads(inputs.bind(common.REFERENCE_PACKAGE/'cases.json',common.CASE_PIN))['cases']
        cases,rows=population(leaf_cases,reference)
        report.update(reference_root=str(reference_root),reference_admission=reference_proof)
        wire,wire_proof=common.load_wire(sources)
        expected_status=None
        report['complete_original_public_wire_functions']=wire_proof
        if args.phase == 'source':
            common.need(len(cases) == 172 and len(rows) == 172, 'complete source-only population')
            report['status'] = 'PASS_SOURCE_AND_COMPLETE_ARCHIVED_REFERENCE_ONLY'
        else:
            deadline = time.monotonic()+1200
            root = args.native_directory.resolve(strict=True) if args.phase == 'pure' else output
            for index, row in enumerate(rows):
                common.need(time.monotonic() < deadline, 'original 1200-second public group deadline')
                observed = execute_case(index, row, root/('case-%03d'%index), binary, wire, cases,
                                        expected_status, inputs, deadline, args.phase == 'pure')
                if args.phase == 'pure':
                    saved = json.loads(inputs.bind(root/('case-%03d'%index)/'result.json'))
                    common.need(observed == saved, 'whole original case result from exact raw public replay')
                report['cases'].append(observed)
                if args.phase == 'native':
                    report['native_executed'] = report['native_executed'] or bool(observed.get('process', {}).get('started'))
            common.need(len(report['cases']) == 172 and all(row['status'] == 'PASS' for row in report['cases']),
                        'all156 ABI cases and16 independently referenced Tensor graphs')
            report.update(status='PASS_PUBLIC_INSPECTION172_NATIVE' if args.phase == 'native' else 'PASS_PUBLIC_INSPECTION172_PURE',
                          abi_cases=sum(row['observation']['kind']=='abi' for row in report['cases']),
                          leaf_cases=sum(row['observation']['kind']=='leaf' for row in report['cases']),
                          independent_leaf_snapshots=sum(row['observation'].get('snapshot_count',0) for row in report['cases']),
                          frames=sum(row['frames'] for row in report['cases']),
                          checks=sum(row['checks'] for row in report['cases']))
            if args.phase == 'pure':
                native = json.loads(inputs.bind(root/'report.json'))
                common.need(native['status'] == 'PASS_PUBLIC_INSPECTION172_NATIVE'
                            and native['cases'] == report['cases'] and native['scope'] == SCOPE
                            and native['source_sha256'] == common.SOURCE and native['native_sha256'] == common.NATIVE,
                            'whole native population and unchanged exact qualification scope')
        _, after = common.candidate_admission(args, inputs)
        common.need(after == admitted, 'all cold/source admission predicates before and after')
        report['candidate_after'] = common.save(output/'complete-candidate-after.json', after)
        report['runtime_after'] = runtime.admit(sys.executable, runtime_pin, inputs.bind)
        common.need(report['runtime_after'] == report['runtime_before'], 'entire original runtime unchanged')
        report['full_input_recheck'] = inputs.recheck()
        report['final_resources'] = resources(output, initial=False)
        code = 0
    except BaseException:
        report.update(status='FAIL_PUBLIC_INSPECTION172', error=traceback.format_exc())
    finally:
        report['inputs'] = inputs.records
        common.save(output/'report.json', report)
        print(json.dumps(dict(status=report['status'], phase=args.phase, cases=len(report['cases']),
                              frames=report.get('frames'), checks=report.get('checks'),
                              original35_qualification=False, error=report.get('error')), sort_keys=True), flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
