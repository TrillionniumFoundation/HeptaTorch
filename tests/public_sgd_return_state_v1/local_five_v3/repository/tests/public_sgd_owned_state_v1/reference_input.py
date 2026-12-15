"""Admit the real independent official24 and original-five physical records."""
from pathlib import Path

from common import ROOT, module, need, pin
from record_io import census
from observations import check

REFERENCE=ROOT/'tests/successor2044_owned_sgd_reference_v1'
REFERENCE_CONTRACT_SHA='9f6967084659edf79318835c7cb736f62a27e0415d4d2a703ef95fb0d143e5f5'
BRIDGE_SHA='7e10b4de72786e3f87b8a59a263af9f7a3872281b45d223ab2e8d9dece2385eb'


def read(directory,expected_report_sha256,inputs):
    directory=Path(directory).absolute()
    need(directory.resolve(strict=True)==directory and directory.is_dir(),
         'actual reference result directory, without namespace substitution')
    table=inputs.json(REFERENCE/'source-contract.json',REFERENCE_CONTRACT_SHA)
    need(table['schema']=='heptatorch.successor2044.owned-sgd-source.v1'
         and table['scope']==dict(original_reference_cases=24,selected_owned_SGD_cases=16,
             original_long_schedules=5,scheduled_steps=288,old_explicit_state_Version_gap='OPEN_UNCHANGED'),
         'the exact independent official unit and both original denominators')
    for name,row in table['runtime_files'].items():
        inputs.bind(REFERENCE/name,row)
    for name,row in table['repository_inputs'].items():
        inputs.bind(ROOT/name,row)
    report=inputs.json(directory/'reference-results.json',expected_report_sha256)
    need(report['schema']=='heptatorch.successor2044.owned-sgd-independent-reference.v1'
         and report['status']=='PASS_OFFICIAL_24_PLUS_ORIGINAL_FIVE_OBSERVATIONS_ONLY'
         and report['changed_inputs']==[]and report['error']is None
         and report['native_executed']is False and report['native_values_compared']==0
         and report['original_explicit_state_283_Version_gap']=='OPEN_UNCHANGED'
         and report['default_runtime_changed']is False and report['original_reference_body_changed']is False
         and set(report['actual_reference_groups'])=={'original24','schedule5'},
         'complete actual independent official result, not native qualification')
    from common import HERE
    bridge=module(HERE/'reference_custody.py','owned_sgd_independent_reference_raw_bridge',BRIDGE_SHA)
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
