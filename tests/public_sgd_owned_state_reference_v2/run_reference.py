#!/usr/bin/env python3
"""Two independent official observations, with no target/native input or run."""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import HERE, ROOT, module, need, pin, write
from record_io import Inputs, census
from admission import contract
from custody_reader import original_custody, read_reference
from observations_v2 import check

PROCESS_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected-contract-sha256',required=True)
    parser.add_argument('--torch-python',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2]==(3,12),'isolated original CPython3.12 supervisor')
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
         and not output.is_relative_to(ROOT),'fresh independent reference output root')
    output.mkdir()
    python=args.torch_python.absolute()
    need(python.parent.resolve(strict=True)==python.parent,'canonical private reference interpreter parent')
    inputs=Inputs()
    result=dict(schema='heptatorch.public-sgd.lifecycle-independent-reference.v2',status='RUNNING',
        actual_reference_groups={},native_executed=False,native_values_compared=0,
        original_explicit_state_283_Version_gap='OPEN_UNCHANGED',default_runtime_changed=False,
        original24_reference_body_changed=False,original_schedule_math_changed=False,
        lifecycle_observation_extension=True,all_partial_outputs_preserved=True)
    failed=None
    try:
        table=contract(args.expected_contract_sha256,inputs)
        inputs.bind(python.resolve(strict=True))
        supervisor=module(ROOT/'tests/current_runtime_process.py','owned_sgd_original_reference_supervisor',PROCESS_SHA)
        custody=original_custody()
        for phase,budget in(('original24',300),('schedule5',730)):
            execution=output/(phase+'-execution')
            execution.mkdir()
            directory=output/phase
            command=[str(python),'-B',str(HERE/'reference_runner.py'),'--phase',phase,
                '--repository',str(ROOT),'--expected-contract-sha256',args.expected_contract_sha256,
                '--output',str(directory)]
            actual=custody.supervise(supervisor,command,execution,budget,ROOT,inputs.bind)
            result['actual_reference_groups'][phase]=dict(command=command,timeout_seconds=budget,runner=actual)
            physical=read_reference(directory,execution,command,budget,table,inputs,
                                    supervisor_path=Path(__file__).resolve())
            result['actual_reference_groups'][phase]['physical']=physical
        original=inputs.json(output/'original24/observations.json')
        schedules=inputs.json(output/'schedule5/observations.json')
        result['complete_observation_census']=check(original,schedules)
        need(contract(args.expected_contract_sha256,inputs)==table,'complete source contract after both actual references')
        need(inputs.recheck()==[],'all original source, interpreter, raw custody and installed files unchanged')
        result['status']='PASS_OFFICIAL_24_PLUS_ORIGINAL_FIVE_OBSERVATIONS_ONLY'
    except BaseException as error:
        failed=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        result.update(status='FAIL_INDEPENDENT_REFERENCE',error=failed)
        traceback.print_exc(file=sys.stderr)
    finally:
        result['changed_inputs']=inputs.recheck()
        if result['changed_inputs']:
            result['status']='FAIL_INDEPENDENT_REFERENCE'
        result['error']=failed
        result['inputs']=inputs.records
        write(output/'reference-results.json',result)
        whole=census(output,Inputs())
        write(output/'records.json',dict(schema='heptatorch.owned-sgd.complete-reference-files.v1',
              status=result['status'],reference_report=pin((output/'reference-results.json').read_bytes()),
              **whole,self_excluded='records.json',native_executed=False))
        print(json.dumps({k:v for k,v in result.items()if k not in('inputs','actual_reference_groups')},sort_keys=True))
    return 0 if result['status']=='PASS_OFFICIAL_24_PLUS_ORIGINAL_FIVE_OBSERVATIONS_ONLY' else 1


if __name__=='__main__':
    raise SystemExit(main())
