#!/usr/bin/env python3
"""Capture fourteen original unary/factory controls under the original strict custody."""
import argparse
import contextlib
import fcntl
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from numeric_predicates.run import Inputs
from current_runtime_process import execute
import pinned_reference_custody as custody
from current_refusal_successors import reader
from current_refusal_successors.cases import CASE_SHA256, LOCATOR, PACKAGE_FILES
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--torch-python', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--oracle-lock', type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = Inputs()
    for name in PACKAGE_FILES:
        inputs.bind(HERE / name)
    inputs.bind(Path(sys.executable).resolve())
    inputs.bind(ROOT / 'tests/pinned_reference_custody.py')
    directory, execution = output / 'reference', output / 'reference-execution'
    execution.mkdir()
    supervisor = type('OriginalReferenceSupervisor', (), {'execute': staticmethod(execute)})
    lock_context = args.oracle_lock.open('a+b') if args.oracle_lock else contextlib.nullcontext()
    with lock_context as lock:
        if lock is not None:
            fcntl.flock(lock, fcntl.LOCK_EX)
        argv = [str(args.torch_python.absolute()), '-B', str(HERE / 'reference.py'), '--output', str(directory)]
        process = custody.supervise(supervisor, argv, execution, 300, ROOT, inputs.bind)
        dump(execution / 'process.json', process)
        reference = reader.read_reference(directory, execution, inputs)
    inputs.recheck()
    locator = dict(schema='heptatorch.original35.current-refusal-successor-reference-locator.v1',
        status='OBSERVED_STRICT_CURRENT_SUCCESSOR_REFERENCE14_ONLY', cases=14, case_sha256=CASE_SHA256,
        reference_directory=str(directory), reference_execution=str(execution),
        reference_sha256=reference['report_sha256'], process_sha256=sha(inputs.bind(execution / 'process.json')),
        runner_sha256=sha(inputs.bind(Path(__file__).resolve())), native_execution_performed=False,
        original405_and776_references_modified=False, old_unary_refusals_all_passed=False, full_project_status='HOLD')
    dump(ROOT / LOCATOR, locator)
    dump(output / 'admission.json', dict(locator=locator, custody=reference['custody'], inputs=inputs.records,
        all_inputs_unchanged=True, native_execution_performed=False))
    print(json.dumps(locator, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
