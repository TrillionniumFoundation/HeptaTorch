#!/usr/bin/env python3
"""Actual source and CLI bootstrap preflight, with no Torch or native case execution."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parent
REPO = ROOT / 'repository'
HERE = REPO / 'tests/half47_reference8_ci_v3'
FIXED = REPO / 'tests/fixed_torch_ci_v2'
EXPECTED = 'bf4860694235b8126f844b5f4594b527bbbc4895a03ab5d96993b0cb35dd2cf6'
spec = importlib.util.spec_from_file_location('actual_reference8_preflight_common', FIXED / 'common.py')
common = importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
need = common.need

def main():
    out = ROOT / 'actual-source-preflight-v1'
    out.mkdir(parents=True, exist_ok=False)
    report = dict(status='RUNNING', Torch_executed=False, native_executed=False,
                  actual_reference_cases_executed=0, bootstrap_processes=[])
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             'real isolated source preflight')
        inputs = common.source_manifest(HERE, EXPECTED)
        inputs.update(common.source_manifest(FIXED, '39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46'))
        inputs[str(Path(__file__).resolve())] = common.identity(Path(__file__).resolve())
        for root in (HERE, FIXED):
            for path in sorted(root.glob('*.py')):
                body = common.read(path)
                ast.parse(body)
                compile(body, str(path), 'exec', dont_inherit=True, optimize=0)
        cases = common.module(HERE / 'cases.py', 'actual_reference8_complete_source_mapping')
        def bind(path, digest, size):
            return common.read(path, dict(bytes=size, sha256=digest))
        rows, original = cases.population(bind)
        need(len(rows) == 8 and len({row['label'] for row in rows}) == 8
             and [row['words'] for row in rows if row['same_frame_factory']] == [[1, 2], [1, 2]],
             'all eight distinct actual original source mappings and both FE literals')
        process = common.module(FIXED / 'basis-process.py', 'original_pidfd_for_source_bootstrap',
            dict(bytes=9586, sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
        for name in ('collect.py', 'run.py', 'read.py'):
            directory = out / name.replace('.py', '')
            directory.mkdir()
            command = [sys.executable, '-I', '-S', '-B', str(HERE / name), '--help']
            intent = dict(argv=command, cwd=str(REPO))
            common.save(directory / 'request-intent.json', intent)
            receipt = process.execute(command, directory, 120, cwd=REPO, mirror_stderr=False)
            need(common.complete_receipt(receipt, command)
                 and json.loads(common.read(directory / 'runner.json')) == receipt,
                 'actual isolated CLI bootstrap and complete pidfd terminal')
            for channel in ('stdout', 'stderr'):
                need(common.simple(common.identity(directory / ('runner.' + channel)))
                     == dict(bytes=receipt[channel + '_bytes'], sha256=receipt[channel + '_sha256']),
                     'all actual CLI process stream bytes')
            report['bootstrap_processes'].append(dict(name=name, intent=intent, process=receipt))
        common.unchanged(inputs)
        report.update(status='PASS_COMPLETE_REFERENCE8_SOURCE_AND_ALL_THREE_REAL_ISOLATED_CLI_BOOTSTRAPS',
            original_input_source_proof=original, cases=rows, source_manifest_sha256=EXPECTED,
            fixed_source_manifest_sha256='39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46',
            source_files=7, complete_fixed_source_files=11, input_sources=inputs,
            all_complete_source_inputs_unchanged=True,
            original47_qualified=False, original239_qualified=False,
            actual_Torch_reference_qualified=False)
    except BaseException as error:
        report.update(status='FAIL_REFERENCE8_SOURCE_PREFLIGHT',
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    common.save(out / 'report.json', report)
    print(json.dumps({key: report.get(key) for key in ('status', 'source_files', 'actual_reference_cases_executed', 'error')}), flush=True)
    return 0 if report['status'] == 'PASS_COMPLETE_REFERENCE8_SOURCE_AND_ALL_THREE_REAL_ISOLATED_CLI_BOOTSTRAPS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
