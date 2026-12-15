"""Admit the real independent official24 and original-five physical records."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))

from common import HERE, ROOT, module, need, pin, write
from record_io import Inputs, census
from observations_v2 import check

REFERENCE=HERE
BRIDGE_SHA='47288843120ee8561930611890159450cb01a56fda20ec7abe7aa9b35327b2c6'


def read(directory,expected_report_sha256,inputs,*,expected_source_contract_sha256):
    need(type(expected_source_contract_sha256)is str and len(expected_source_contract_sha256)==64
         and all(c in '0123456789abcdef'for c in expected_source_contract_sha256),
         'explicit independently frozen v2 source contract identity')
    REFERENCE_CONTRACT_SHA=expected_source_contract_sha256
    directory=Path(directory).absolute()
    need(directory.resolve(strict=True)==directory and directory.is_dir(),
         'actual reference result directory, without namespace substitution')
    table=inputs.json(REFERENCE/'source-contract.json',REFERENCE_CONTRACT_SHA)
    need(table['schema']=='heptatorch.public-sgd.lifecycle-reference-source.v2'
         and table['scope']==dict(original_reference_cases=24,selected_owned_SGD_cases=16,
             original_long_schedules=5,scheduled_steps=288,old_explicit_state_Version_gap='OPEN_UNCHANGED'),
         'the exact independent official unit and both original denominators')
    from admission import contract
    need(contract(REFERENCE_CONTRACT_SHA,inputs)==table,'entire exact v2 source population admitted')
    for name,row in table['runtime_files'].items():
        inputs.bind(REFERENCE/name,row)
    for name,row in table['repository_inputs'].items():
        inputs.bind(ROOT/name,row)
    report=inputs.json(directory/'reference-results.json',expected_report_sha256)
    need(report['schema']=='heptatorch.public-sgd.lifecycle-independent-reference.v2'
         and report['status']=='PASS_OFFICIAL_24_PLUS_ORIGINAL_FIVE_OBSERVATIONS_ONLY'
         and report['changed_inputs']==[]and report['error']is None
         and report['native_executed']is False and report['native_values_compared']==0
         and report['original_explicit_state_283_Version_gap']=='OPEN_UNCHANGED'
         and report['default_runtime_changed']is False and report['original24_reference_body_changed']is False
         and report['original_schedule_math_changed']is False and report['lifecycle_observation_extension']is True
         and set(report['actual_reference_groups'])=={'original24','schedule5'},
         'complete actual independent official result, not native qualification')
    from common import HERE
    bridge=module(HERE/'custody_reader.py','owned_sgd_lifecycle_v2_reference_raw_bridge',BRIDGE_SHA)
    actual={}
    python=directory.parent/'oracle/bin/python'
    for phase,budget in (('original24',300),('schedule5',730)):
        command=[str(python),'-B',str(REFERENCE/'reference_runner.py'),'--phase',phase,
            '--repository',str(ROOT),'--expected-contract-sha256',REFERENCE_CONTRACT_SHA,
            '--output',str(directory/phase)]
        group=report['actual_reference_groups'][phase]
        need(group['command']==command and group['timeout_seconds']==budget,
             'independently reconstructed complete real reference command and original budget')
        physical=bridge.read_reference(directory/phase,directory/(phase+'-execution'),command,budget,
            table,inputs,supervisor_path=REFERENCE/'run_reference.py')
        need(physical==group['physical']and group['runner']==physical['runner'],
             'complete original execution, both streams and raw eleven/full12567 readback')
        actual[phase]=physical
    original=inputs.json(directory/'original24/observations.json')
    schedules=inputs.json(directory/'schedule5/observations.json')
    counts=check(original,schedules)
    need(report['complete_observation_census']==counts,'all24 and full288 original step observations')
    for path,row in report['inputs'].items():
        inputs.bind(Path(path),row)
        need(inputs.records[path]==row,'all original real raw input identities survive until native admission')
    records=inputs.json(directory/'records.json')
    need(records['schema']=='heptatorch.owned-sgd.complete-reference-files.v1'
         and records['status']==report['status']and records['self_excluded']=='records.json'
         and records['reference_report']==pin(inputs.bind(directory/'reference-results.json'))
         and records['native_executed']is False,'original complete reference output manifest')
    observed=census(directory,inputs,exclude=('records.json',))
    need(observed=={k:records[k]for k in ('files','directories')},
         'every original reference file and directory, with exact full bytes and observed identity')
    return original,schedules,dict(reference_report=records['reference_report'],
        reference_directory=str(directory),groups=actual,counts=counts,
        complete_reference_files=len(records['files']),original283gap='OPEN_UNCHANGED',
        Torch_executed_by_reader=False,native_executed_by_reader=False)


def main():
    import argparse
    import sys
    import traceback
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--expected-report-sha256',required=True)
    parser.add_argument('--expected-source-contract-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize,'isolated unoptimized pure reference reader')
    output=args.output.absolute()
    need(output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink()
         and not output.is_relative_to(ROOT)and not output.is_relative_to(args.directory.absolute()),
         'independent new pure output preserves every original source and reference file')
    inputs=Inputs()
    result=dict(schema='heptatorch.public-sgd.lifecycle-reference-pure.v2',status='RUNNING',
        native_executed=False,Torch_executed=False,actual_reference_report=args.expected_report_sha256,
        expected_source_contract=args.expected_source_contract_sha256,Version_exceptions_allowed=0)
    try:
        original,schedules,proof=read(args.directory,args.expected_report_sha256,inputs,
            expected_source_contract_sha256=args.expected_source_contract_sha256)
        need(inputs.recheck()==[],'all complete original observations, custody and inputs unchanged')
        result.update(status='PASS_READ_ONLY_LIFECYCLE_V2_REFERENCE',proof=proof,error=None)
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),
            traceback=traceback.format_exc()))
    finally:
        result['changed_inputs']=inputs.recheck()
        if result['changed_inputs']:
            result['status']='FAIL'
        result['inputs']=inputs.records
        write(output,result)
        print(__import__('json').dumps({k:v for k,v in result.items()if k!='inputs'},sort_keys=True))
    return 0 if result['status']=='PASS_READ_ONLY_LIFECYCLE_V2_REFERENCE'else 1


if __name__=='__main__':
    raise SystemExit(main())
