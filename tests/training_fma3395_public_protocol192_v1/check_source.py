#!/usr/bin/env python3
"""Check the full public-protocol source closure without executing a service."""
import argparse
import ast
import builtins
import dis
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common

BASIS = {
    'basis/cases.py': 'e689699b519e57eec44edac5d4c319d3ea718a3777056d1514d1f0e43a08bef3',
    'basis/reference.py': '2531920b4b13c991b33a3608ea2c168b184e4e7d6891b870ae874e95b1c9e296',
    'basis/reference_admission.py': 'b3af0484128e6b33e295c414e972236405fc9038c15e6705d377c0f37685fb54',
    'basis/reference_custody.py': 'cc2c2c98aed713a14fd3c0a1b907d94a996475a2ccec49a5bba849f6262e88d6',
    'basis/native_original.py': 'cc48760e9dad13dfdd834dca5086bc5fb96803dc29914d43b20f29cfb239320e',
    'basis/wire_original.py': '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9',
}


def globals_bound(scope):
    functions = [v for v in scope.values() if isinstance(v, types.FunctionType) and v.__globals__ is scope]
    for value in scope.values():
        if isinstance(value, type):
            functions.extend(v for v in vars(value).values()
                             if isinstance(v, types.FunctionType) and v.__globals__ is scope)
    pending = [f.__code__ for f in functions]
    missing = set()
    while pending:
        code = pending.pop()
        for ins in dis.get_instructions(code):
            if ins.opname == 'LOAD_GLOBAL' and ins.argval not in scope and not hasattr(builtins, ins.argval):
                missing.add(ins.argval)
        pending.extend(v for v in code.co_consts if isinstance(v, types.CodeType))
    common.need(not missing, 'complete selected original global closure: ' + repr(sorted(missing)))
    return len(functions)


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument('--source-lock-sha256', required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                'isolated source-only checker')
    out = args.output.absolute()
    common.need(not out.exists(), 'new source-check output')
    out.mkdir(parents=True)
    inputs = common.Inputs()
    sources, lock = common.source_admission(inputs, args.source_lock_sha256)
    for name, digest in BASIS.items():
        common.need(common.sha(sources[name]) == digest, 'entire unmodified original source: ' + name)
    common.need(common.sha(sources['runtime_admission.py']) == 'b1d4446c9d54e6238962f9b050e2596576f24010baf91b51f546e256036baddb',
                'entire original physical CPython reader')
    cases = common.module(HERE/'basis/cases.py', sources['basis/cases.py'], 'source_only_literal192')
    wire, wire_proof = common.load_wire(sources)
    global_functions = globals_bound(vars(wire))
    common.need(len(cases.RECIPES) == 64 and len(cases.CASES) == 192
                and set(cases.OPERATIONS.values()) == {115, 118, 119}, 'complete fixed ordinary ML population')
    for index, case in enumerate(cases.CASES):
        raw = cases.raw_input(case)
        common.need(len(raw) == 8*__import__('math').prod(case['shape']) and case['requires_grad'] is False,
                    'all complete literal inputs')
    import re
    scope, error_proof = common.selected(HERE/'basis/native_original.py', sources['basis/native_original.py'],
                                         {'expected_status'}, dict(re=re))
    global_functions += globals_bound(scope)
    names = {'SOURCE_FILES', 'SUPPORT_FILES', 'PYTHON_SHA', 'require', 'sha', 'pin', 'local_receipt_file', 'admit_reference'}
    scope, reference_proof = common.selected(HERE/'basis/reference_admission.py', sources['basis/reference_admission.py'],
        names, dict(Path=Path, re=re, json=json, hashlib=hashlib, HERE=HERE/'basis', cases=cases,
                    native=types.SimpleNamespace(expected_status=scope['expected_status'])))
    global_functions += globals_bound(scope)
    own = common.module(HERE/'run.py', sources['run.py'], 'public192_source_only_runner')
    common.need(own.SCOPE['numerical_cases'] == 192 and own.SCOPE['original35_qualification'] is False
                and own.SCOPE['original_Owner_qualification'] is False and own.SCOPE['public_stdio_only'] is True
                and own.REFERENCE_FIELDS - own.PUBLIC_FIELDS == {'is_view', 'grad_fn'}, 'exact independent exposed-field scope')
    failures = []
    original_here = common.HERE
    with tempfile.TemporaryDirectory(prefix='public192-source-controls-') as temp:
        root = Path(temp)
        for name, raw in sources.items():
            target = root/name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        (root/'source-lock.json').write_bytes((HERE/'source-lock.json').read_bytes())
        common.HERE = root
        try:
            for name in BASIS:
                target = root/name
                raw = target.read_bytes()
                target.write_bytes(raw+b'# deliberate source-only corruption\n')
                try:
                    common.source_admission(common.Inputs(), args.source_lock_sha256)
                except ValueError as error:
                    failures.append(dict(kind='whole-source-corruption', file=name, rejected=True, error=str(error)))
                else:
                    raise AssertionError('corrupted original source was admitted')
                finally:
                    target.write_bytes(raw)
            extra = root/'unregistered.py'
            extra.write_bytes(b'pass\n')
            try:
                common.source_admission(common.Inputs(), args.source_lock_sha256)
            except ValueError as error:
                failures.append(dict(kind='unregistered-executable-source', rejected=True, error=str(error)))
            else:
                raise AssertionError('extra executable source was admitted')
            finally:
                extra.unlink()
            common.source_admission(common.Inputs(), args.source_lock_sha256)
        finally:
            common.HERE = original_here
    common.need(len(failures) == 7, 'all seven real source corruption refusals')
    cli = subprocess.run([sys.executable, '-I', '-S', '-B', str(HERE/'run.py'), '--help'],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
    common.need(cli.returncode == 0 and not cli.stderr and b'--phase' in cli.stdout, 'real ordinary runner CLI')
    (out/'help.stdout').write_bytes(cli.stdout)
    (out/'help.stderr').write_bytes(cli.stderr)
    report = dict(schema='heptatorch.public-protocol192.source-preflight.v1', status='PASS_SOURCE_ONLY',
                  sources=len(sources), literal_recipes=64, numerical_cases=192, complete_original_sources=BASIS,
                  source_lock_sha256=args.source_lock_sha256, selected_global_functions=global_functions,
                  complete_original_wire_functions=wire_proof, complete_original_error_mapping=error_proof,
                  complete_original_reference_functions=reference_proof, rejected_corruptions=failures,
                  real_cli=dict(exit_code=cli.returncode, stdout_bytes=len(cli.stdout), stdout_sha256=common.sha(cli.stdout),
                                stderr_bytes=len(cli.stderr), stderr_sha256=common.sha(cli.stderr)),
                  native_executed=False, Torch_executed=False, original35_qualification=False,
                  inputs_rechecked=inputs.recheck())
    common.save(out/'report.json', report)
    print(json.dumps({k:report[k] for k in ('status','sources','literal_recipes','numerical_cases')}, sort_keys=True))


if __name__ == '__main__':
    main()
