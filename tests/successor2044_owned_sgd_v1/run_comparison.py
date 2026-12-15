#!/usr/bin/env python3
"""Supervise only the original Torch numeric predicate over captured records.

The native process group and the five optimizer schedules are not executed by
this entry. Native16 and five long trajectories must already have complete
physical replay and independent official observations.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import HERE, ROOT, module, need, pin, write
from admission import contract
from record_io import Inputs, census
from custody_reader import original_custody, read_reference as read_comparison_custody
from native_input import read as read_native
from pure_input import read as read_pure
from reference_input import read as read_reference

PROCESS_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in('torch-python','native-directory','pure-directory','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    for name in('expected-contract-sha256','expected-native-report-sha256','expected-pure-report-sha256'):
        parser.add_argument('--'+name,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2]==(3,12),'fixed isolated CPython3.12 comparison supervisor')
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
         and not output.is_relative_to(ROOT),'fresh independent comparison output')
    output.mkdir()
    python=args.torch_python.absolute()
    need(python.parent.resolve(strict=True)==python.parent,'canonical original private Python parent')
    inputs=Inputs()
    result=dict(schema='heptatorch.successor2044.owned-sgd-independent-final-comparison.v1',status='RUNNING',
        source_contract_sha256=args.expected_contract_sha256,
        native_report_sha256=args.expected_native_report_sha256,pure_report_sha256=args.expected_pure_report_sha256,
        native_executed=False,optimizer_algorithm_executed=False,reference_schedules_reexecuted=False,
        original_explicit_state_283_gap='OPEN_UNCHANGED',Version_exceptions_allowed=0,
        default_migration=False,full_original35_acceptance=False,all_partial_outputs_preserved=True)
    failure=None
    try:
        table=contract(args.expected_contract_sha256,inputs)
        native,cases,native_proof=read_native(args.native_directory,args.expected_native_report_sha256,inputs)
        need(native['source_contract_sha256']==args.expected_contract_sha256,'one whole native source contract')
        pure,pure_proof=read_pure(args.pure_directory,args.expected_pure_report_sha256,native,native_proof,inputs)
        original,schedules,reference_proof=read_reference(native['reference_directory'],
            native['independent_reference_report_sha256'],inputs)
        inputs.bind(python.resolve(strict=True))
        supervisor=module(ROOT/'tests/current_runtime_process.py','owned_sgd_final_original_supervisor',PROCESS_SHA)
        custody=original_custody()
        execution=output/'comparison-execution'
        execution.mkdir()
        child=output/'comparison'
        command=[str(python),'-B',str(HERE/'reference_runner.py'),'--phase','compare5',
            '--repository',str(ROOT),'--expected-contract-sha256',args.expected_contract_sha256,
            '--output',str(child),
            '--schedule-reference',str(Path(native['reference_directory'])/'schedule5/observations.json'),
            '--native-directory',str(args.native_directory.absolute()),
            '--pure-directory',str(args.pure_directory.absolute()),
            '--expected-native-report-sha256',args.expected_native_report_sha256,
            '--expected-pure-report-sha256',args.expected_pure_report_sha256]
        runner=custody.supervise(supervisor,command,execution,730,ROOT,inputs.bind)
        result['actual_comparison_process']=dict(command=command,timeout_seconds=730,runner=runner)
        physical=read_comparison_custody(child,execution,command,730,table,inputs,
                                        supervisor_path=Path(__file__).resolve())
        compared=inputs.json(child/'comparison.json',physical['report'])
        need(compared['schema']=='heptatorch.owned-sgd.original-five-strict-numeric-comparison.v1'
             and compared['status']=='PASS_OWNED_SGD_ORIGINAL_FIVE_NUMERIC_WITH_EXACT_PURE_METADATA'
             and compared['changed_inputs']==[]and compared['error']is None
             and compared['cases']==5 and compared['steps']==288 and compared['failed_numeric_queries']==0
             and compared['compared_values_passed']==compared['numeric_elements_requested']
             and compared['native_executed']is False and compared['optimizer_algorithm_executed']is False
             and compared['reference_schedules_reexecuted']is False
             and compared['Version_exceptions_allowed']==0 and compared['default_migration']is False
             and compared['original_explicit_state_283_gap']=='OPEN_UNCHANGED',
             'actual original Torch isclose predicate on all five complete captured trajectories')
        need(compared['original_complete_native']==native_proof
             and compared['original_complete_pure']==pure_proof
             and compared['independent_reference']==reference_proof
             and compared['preserved_original16_scope']==pure['groups']['original16'],
             'same whole original native16, all five raw schedules and complete independent replay')
        result.update(complete_native=native_proof,complete_pure=pure_proof,
            independent_original_reference=reference_proof,complete_comparison=physical,
            original16_cases=16,original_long_schedules=5,original_long_steps=288,
            official_original24_retained=True,
            original_native_counts=native['counts'],
            numeric_queries=compared['numeric_queries_attempted'],numeric_values=compared['numeric_elements_requested'],
            max_absolute_error=compared['max_absolute_error'],failed_numeric_queries=0)
        need(contract(args.expected_contract_sha256,inputs)==table and inputs.recheck()==[],
             'all complete current sources, actual native records, original reference and custody unchanged')
        result['status']='PASS_OWNED_SGD16_AND_ORIGINAL_LONG5_OFFICIAL_COMPARISON'
    except BaseException as error:
        failure=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        result.update(status='FAIL',error=failure)
        traceback.print_exc(file=sys.stderr)
    finally:
        result['changed_inputs']=inputs.recheck()
        if result['changed_inputs']:
            result['status']='FAIL'
        result['error']=failure
        result['inputs']=inputs.records
        write(output/'report.json',result)
        whole=census(output,Inputs())
        write(output/'records.json',dict(schema='heptatorch.owned-sgd.complete-final-comparison-files.v1',
            status=result['status'],report=pin((output/'report.json').read_bytes()),
            **whole,self_excluded='records.json',native_executed=False))
        print(json.dumps({key:result.get(key)for key in('status','original16_cases','original_long_schedules',
            'original_long_steps','original_native_counts','numeric_queries','numeric_values','max_absolute_error',
            'failed_numeric_queries','original_explicit_state_283_gap','error')},sort_keys=True))
    return 0 if result['status']=='PASS_OWNED_SGD16_AND_ORIGINAL_LONG5_OFFICIAL_COMPARISON'else 1


if __name__=='__main__':
    raise SystemExit(main())
