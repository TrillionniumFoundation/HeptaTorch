#!/usr/bin/env python3
"""Capture and verify the additional sixteen strict Torch successor observations."""
import argparse
import contextlib
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from numeric_predicates.run import Inputs
from current_runtime_process import execute


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--torch-python',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--oracle-lock',type=Path)
    args=p.parse_args();args.output=args.output.resolve();args.output.mkdir(parents=True,exist_ok=False)
    inputs=Inputs();inputs.bind(Path(__file__).resolve())
    spec=importlib.util.spec_from_file_location('canonical933_semantic_reference_reader',HERE/'semantic_reference_reader.py')
    reader=importlib.util.module_from_spec(spec);spec.loader.exec_module(reader)
    inputs.bind(HERE/'semantic_reference_reader.py')
    execution=args.output/'reference-execution';execution.mkdir();directory=args.output/'reference'
    custody,proof=reader.custody_reader(ROOT,inputs,execution/'custody-reader.py')
    (execution/'custody-derivation.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
    inputs.bind(execution/'custody-derivation.json')
    supervisor=reader.load(ROOT/'tests/current_runtime_process.py','canonical933_semantic_reference_process',inputs.bind)
    lock_context=args.oracle_lock.open('a+b') if args.oracle_lock else contextlib.nullcontext()
    with lock_context as lock:
        if lock is not None:fcntl.flock(lock,fcntl.LOCK_EX)
        argv=[str(args.torch_python.absolute()),'-B',str(HERE/'semantic_reference.py'),'--output',str(directory)]
        process=custody.supervise(supervisor,argv,execution,300,ROOT,inputs.bind)
        (execution/'process.json').write_text(json.dumps(process,indent=2,sort_keys=True)+'\n')
        observed=reader.read(ROOT,directory,execution,inputs,custody)
    sha=lambda raw:hashlib.sha256(raw).hexdigest()
    inputs.recheck()
    locator=dict(schema='heptatorch.canonical933.semantic-reference-locator.v1',status='OBSERVED_STRICT_TORCH16_ONLY',
        reference_directory=str(directory),reference_execution=str(execution),reference_sha256=observed['report_sha256'],
        process_sha256=sha((execution/'process.json').read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),
        case_sha256=observed['case_sha256'],native_execution_performed=False,full_project_status='HOLD')
    target=ROOT/reader.LOCATOR
    assert not target.exists(),'fresh locator without replacing earlier evidence'
    target.write_text(json.dumps(locator,indent=2,sort_keys=True)+'\n')
    (args.output/'admission.json').write_text(json.dumps(dict(locator=locator,custody=observed['admission'],inputs=inputs.records,
        all_inputs_unchanged=True,native_execution_performed=False),indent=2,sort_keys=True)+'\n')
    print(json.dumps(locator,sort_keys=True),flush=True)


if __name__=='__main__':
    main()
