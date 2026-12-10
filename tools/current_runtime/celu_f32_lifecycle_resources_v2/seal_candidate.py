#!/usr/bin/env python3
"""Bind the frozen supplement to one actual final HIA source; perform no compilation/native run."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def main(args):
    assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.optimize and 'torch' not in sys.modules and Path.cwd()==ROOT
    spec=importlib.util.spec_from_file_location('celu_supplement_seal_common',HERE/'common.py')
    common=importlib.util.module_from_spec(spec)
    exec(compile((HERE/'common.py').read_bytes(),str(HERE/'common.py'),'exec',dont_inherit=True,optimize=0),common.__dict__)
    assert common.sha((HERE/'input-contract.json').read_bytes())==args.expected_input_contract_sha256
    frozen=common.input_contract()
    relative=Path(args.candidate_directory)
    assert not relative.is_absolute() and '..' not in relative.parts and relative.parts[:2]==('tools','current_runtime')
    assert args.functions>0 and type(args.functions) is int
    directory=ROOT/relative
    assert common.sha((directory/'project.py').read_bytes())==args.expected_project_sha256
    candidate_contract_raw=(directory/'source-contract.json').read_bytes()
    assert common.sha(candidate_contract_raw)==args.expected_candidate_contract_sha256
    candidate_contract=json.loads(candidate_contract_raw)
    source=args.source.resolve(strict=True).read_bytes()
    assert common.sha(source)==args.expected_source_sha256
    assert candidate_contract['source_sha256']==args.expected_source_sha256 and candidate_contract['functions']==args.functions
    local=dict(frozen['local_inputs'])
    local['input-contract.json']=args.expected_input_contract_sha256
    record=dict(schema='heptatorch.celu-lifecycle-resources.final-candidate-admission.v1',
        candidate_directory=str(relative),candidate_project_sha256=args.expected_project_sha256,
        candidate_contract_sha256=args.expected_candidate_contract_sha256,candidate_source_sha256=args.expected_source_sha256,
        candidate_functions=args.functions,local_inputs=local,native_sha256=None,
        external_exact_native_sha256_required=True,native_qualification_transferred=False,
        source_only=True,native_execution_performed=False)
    with (HERE/'source-contract.json').open('x') as stream:stream.write(json.dumps(record,sort_keys=True,indent=2)+'\n')
    args.output.mkdir(parents=True,exist_ok=False)
    bind,sources=common.source_capture(args.output)
    try:
        project=common.load(HERE/'project.py','celu_supplement_sealed_candidate',local['project.py'])
        canonical,proof=project.verify_source(source,bind=bind)
        protocol=project.source_protocol()
        controls=protocol.refusal_controls((canonical,proof),args.expected_source_sha256,args.functions)
        common.dump(args.output/'whole-800-source-proof.json',proof)
        common.dump(args.output/'source-input-manifest.json',sources)
        common.dump(args.output/'source-protocol-controls.json',controls)
        result=dict(status='PASS_FINAL_SOURCE_ADMISSION_ONLY',source_sha256=args.expected_source_sha256,functions=args.functions,
            source_contract_sha256=common.sha((HERE/'source-contract.json').read_bytes()),
            source_proof_sha256=common.sha((args.output/'whole-800-source-proof.json').read_bytes()),
            source_protocol_refusals=len(controls['refusals']),lifecycle_cases=86,resource_roles=4,
            native_execution_performed=False,compiler_executed=False,numerical_qualification_transferred=False)
        common.dump(args.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
    except BaseException:
        common.dump(args.output/'failure.json',dict(status='FAIL_SOURCE_ONLY',traceback=traceback.format_exc(),native_execution_performed=False))
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('candidate-directory','expected-project-sha256','expected-candidate-contract-sha256','expected-source-sha256','expected-input-contract-sha256'):
        parser.add_argument('--'+name,required=True)
    parser.add_argument('--functions',type=int,required=True)
    for name in ('source','output'):parser.add_argument('--'+name,type=Path,required=True)
    main(parser.parse_args())
