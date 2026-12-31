#!/usr/bin/env python3
"""Reuse one complete R53 cold build for the strict named-SGD comparison."""
import argparse
from pathlib import Path
import shutil
import sys
import traceback

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
INDEX_SHA = '6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5'
IMAGE_SHA = 'b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6'


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('restored', 'composition-index', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(REPO / 'tests/integrated_compat_r53_v1'))
    import common as C
    import verify as V
    C.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
           'use unoptimized Python -I -S -B')
    parent, index, output = (path.resolve() for path in (args.restored, args.composition_index, args.output))
    C.need(not output.exists() and not output.is_relative_to(parent), 'fresh separate comparison output')
    frozen, _ = C.frozen_inputs()
    custody = V.build(parent / 'candidate', index, INDEX_SHA, parent / 'native/heptatorch',
                      IMAGE_SHA, parent / 'native/build.json', frozen)
    bound = {**custody['bound_inputs'], **custody['build_artifacts'],
             str(Path(__file__)): C.file_pin(Path(__file__)),
             str(HERE / 'compose.py'): C.file_pin(HERE / 'compose.py')}
    receipts = {}
    for name in ('REPORT.json', 'SOURCE_INDEX.json'):
        if (parent / name).is_file():
            receipts[str(parent / name)] = C.file_pin(parent / name)
    bound.update(receipts)
    output.mkdir(parents=True)
    C.write(output / 'CUSTODY.json', custody)
    (output / 'CONTROLLER-ci.py').write_bytes(Path(__file__).read_bytes())
    report = {'schema': 'heptatorch.sgd-names.ci.r54.v1', 'status': 'RUNNING',
              'native': custody['native'], 'base_source_index': custody['source_index'],
              'new_cold_build_performed': False, 'complete_original_cold_build_verified': True,
              'original_package_receipts': receipts,
              'full_pytorch_rewrite_complete': False}
    C.write(output / 'REPORT.json', report)
    try:
        base = output / 'base'
        shutil.copytree(parent / 'candidate', base / 'candidate')
        (base / 'SOURCE_INDEX.json').write_bytes(index.read_bytes())
        C.source_tree(base / 'candidate', custody['files'])
        compose = [sys.executable, '-I', '-S', '-B', str(HERE / 'compose.py'),
                   '--base', str(base), '--output', str(output / 'source')]
        report['composition_process'] = C.child(compose, output, 'compose', 120)
        C.need(report['composition_process']['status'] == 'PASS', 'complete reversible SGD source composition')
        qualify = [sys.executable, '-I', '-S', '-B', str(REPO / 'tests/integrated_sgd_names_r54_v1/qualify.py'),
                   '--base', str(base), '--candidate', str(output / 'source'),
                   '--native-build', str(parent / 'native'), '--output', str(output / 'qualification')]
        report['qualification_process'] = C.child(qualify, output, 'qualify', 900)
        checked = C.read(output / 'qualification/REPORT.json')
        C.need(report['qualification_process']['status'] == 'PASS'
               and checked['status'] == 'PASS_FINITE_COMPARISON'
               and checked['candidate_passed'] == 112 and checked['regression_passed'] == 52
               and checked['native_processes'] == 276 and checked['all_inputs_unchanged']
               and checked['native'] == custody['native'], 'entire strict native comparison')
        report.update(status='PASS_FINITE_SGD_COMPARISON', baseline_passed=checked['baseline_passed'],
                      candidate_passed=112, regression_passed=52, native_processes=276,
                      native_frame_pairs=checked['native_frame_pairs'],
                      qualification_report=C.file_pin(output / 'qualification/REPORT.json'))
    except BaseException:
        report.update(status='FAIL', error=traceback.format_exc())
    changed = C.unchanged(bound)
    report.update(all_original_inputs_unchanged=not changed, changed_inputs=changed)
    if changed:
        report['status'] = 'FAIL'
    C.write(output / 'REPORT.json', report)
    print(C.json_bytes({k: report.get(k) for k in ('status', 'candidate_passed', 'regression_passed',
                      'native_processes', 'native_frame_pairs')}).decode(), flush=True)
    return 0 if report['status'] == 'PASS_FINITE_SGD_COMPARISON' else 1


if __name__ == '__main__':
    raise SystemExit(main())
