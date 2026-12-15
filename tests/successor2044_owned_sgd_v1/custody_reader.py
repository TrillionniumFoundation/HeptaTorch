"""Pure binding of real original reference argv, raw entities and all12567 files.

The original reference custody decoder and its eleven predicates are called
unchanged. Only the explicitly different wrapper/target invocation is admitted
here; it is checked against actual raw supervisor and process records.
"""
import json
from pathlib import Path
import stat

from common import HERE, ROOT, PLAN_SHA, module, need, pin, sha

CUSTODY_SHA='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'
PROCESS_SHA='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'


def original_custody():
    return module(ROOT/'tests/pinned_reference_custody.py','owned_sgd_original_custody_reader',CUSTODY_SHA)


def file_identity(path,inputs):
    path=Path(path).resolve(strict=True)
    raw=inputs.bind(path)
    return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))


def process(directory,command,budget,inputs,expected=None):
    directory=Path(directory)
    value=inputs.json(directory/'runner.json')
    need(expected is None or value==expected,'original unmodified supervisor return')
    need(value['argv']==command and value['timeout_seconds']==budget and value['started']is True
         and value['exit_code']==0 and value['stdout_EOF']is True and value['stderr_EOF']is True
         and value['forced_cleanup']is False and not value.get('timed_out')
         and not value.get('execution_error')and not value.get('error')
         and value['cleanup_errors']==[]and value['running_descendants_after_cleanup']==[]
         and value['terminated_process_groups']==[],'complete actual supervised process and both EOFs')
    for stream in('stdout','stderr'):
        raw=inputs.bind(directory/('runner.'+stream),value[stream+'_sha256'])
        need(len(raw)==value[stream+'_bytes'],'complete original process stream bytes')
        if stream=='stderr':
            need(raw==b'','unchanged strict empty child stderr requirement')
    return value


def read_reference(output,execution,command,budget,table,inputs,*,supervisor_path):
    output,execution=Path(output),Path(execution)
    custody=original_custody()
    runner=process(execution,command,budget,inputs)
    context=inputs.json(output/'reference-context.json')
    need(context['schema']=='heptatorch.owned-sgd.reference-wrapper.v1'
         and context['status']=='PASS_REFERENCE_WRAPPER_AND_ORIGINAL_CUSTODY'
         and context['target_exit']==0 and context['execute_calls']==1 and context['error']is None
         and context['changed_inputs']==[]and context['original_numeric_function_unchanged']is True
         and context['orig_argv_rewritten']is False and context['native_executed']is False
         and context['whole_original_installed_before_after_complete']is True,
         'complete original numerical body execution and transparent raw capture wrapper')
    phase=context['phase']
    need(command[3:5]==['--phase',phase]and len(command)>=11,'independently requested exact reference phase')
    target=HERE/({'original24':'reference-original.py','schedule5':'reference_schedule5.py','compare5':'compare_schedule5.py'}[phase])
    target_raw=inputs.bind(target,table['runtime_files'][target.name])
    wrapper=HERE/'reference_runner.py'
    need(context['wrapper_source']==pin(inputs.bind(wrapper,table['runtime_files'][wrapper.name]))
         and context['target_source']==pin(target_raw)and context['target_path']==str(target),
         'actual wrapper and unchanged target complete source identities')
    need(command[1:3]==['-B',str(wrapper)]and context['actual_original_argv']==command,
         'original real Python argv, not a rewritten file-entry identity')
    wanted_output=output/('comparison.json'if phase=='compare5'else'observations.json')
    expected_target=[str(target),'--reference',str(ROOT/'tests/pytorch_oracle.py'),
        '--lock',str(ROOT/'compatibility/pytorch-oracle-lock.json'),
        '--repo'if phase=='original24'else'--repository',str(ROOT),'--output',str(wanted_output)]
    if phase in('schedule5','compare5'):
        expected_target+=['--expected-plan-sha256',PLAN_SHA]
    if phase=='compare5':
        options=dict(zip(command[3::2],command[4::2]))
        expected_target+=['--reference-observations',options['--schedule-reference'],
                         '--native-directory',options['--native-directory'],'--pure-directory',options['--pure-directory'],
                         '--expected-contract-sha256',options['--expected-contract-sha256'],
                         '--expected-native-report-sha256',options['--expected-native-report-sha256'],
                         '--expected-pure-report-sha256',options['--expected-pure-report-sha256']]
    need(context['target_main_argv']==expected_target,'complete real target CLI beneath the explicit wrapper')
    actual=context['actual_process']
    expected_environment=dict(custody.BASE_ENVIRONMENT,
        TORCHINDUCTOR_CACHE_DIR=str(output/'reference-custody/torchinductor-cache'))
    need(context['initial_process']==dict(actual,environment=custody.BASE_ENVIRONMENT)
         and context['initialized_process']==actual and context['final_process']==actual
         and context['environment_initialization']==dict(
             schema='heptatorch.owned-sgd.declared-cache-initialization.v1',
             assignments={'TORCHINDUCTOR_CACHE_DIR':expected_environment['TORCHINDUCTOR_CACHE_DIR']}),
         'complete clean initial identity and the one declared cache assignment, with no later process mutation')
    need(actual['schema']=='heptatorch.pinned-reference.actual-process.v1'
         and actual['name']=='fixed_reference'and actual['pid']==runner['pid']
         and actual['argv']==command and actual['cwd']==str(ROOT)
         and actual['environment']==expected_environment
         and actual['flags']==dict(isolated=0,no_site=0,no_user_site=0,ignore_environment=0,dont_write_bytecode=1,optimize=0),
         'actual fixed child PID, original argv, flags, environment and working directory')
    need(actual['python']==file_identity(Path(command[0]),inputs)
         and actual['script']==file_identity(target,inputs),
         'actual interpreter and explicitly loaded reference target')
    intent=inputs.json(execution/'reference-intent.json')
    need(intent['schema']=='heptatorch.pinned-reference.intent.v1'
         and intent['argv']==command and intent['cwd']==str(ROOT)
         and intent['environment']==custody.BASE_ENVIRONMENT and intent['timeout_seconds']==budget
         and intent['python']==actual['python']and intent['started']is False
         and intent['stdout_EOF']is False and intent['stderr_EOF']is False,
         'original pre-spawn intent and actual execution agree')
    parent=intent['supervisor']
    need(parent['schema']=='heptatorch.pinned-reference.actual-process.v1'
         and parent['name']=='supervisor'and parent['environment']is None
         and parent['pid']==actual['ppid']and parent['flags']['optimize']==0,
         'actual original parent/child relationship')
    parent_source=inputs.bind(execution/'supervisor-script.py',parent['script']['sha256'])
    need(parent_source==inputs.bind(supervisor_path)
         and parent['script']==file_identity(supervisor_path,inputs),
         'complete original supervising source, without path projection')
    parent_python=inputs.bind(execution/'supervisor-python.bin',parent['python']['sha256'])
    need(len(parent_python)==parent['python']['bytes']and parent_python[:4]==b'\x7fELF'
         and parent['python']['mode']&0o111,'whole original supervising interpreter entity')
    need(intent['source_supervisor']==file_identity(ROOT/'tests/current_runtime_process.py',inputs)
         and intent['source_supervisor']['sha256']==PROCESS_SHA,'unchanged original strict process-tree supervisor')
    report_path=output/('comparison.json'if phase=='compare5'else'observations.json')
    report=inputs.json(report_path)
    report_provenance=inputs.json(report_path.with_name(report_path.stem+'-provenance.json'))
    need(report['oracle_provenance']==report_provenance,'actual original provenance record and numerical receipt')
    support_path=ROOT/'tests/pytorch_oracle.py'
    provenance_path=report_path.with_name(report_path.stem+'-provenance.json')
    expected_import=dict(schema='heptatorch.owned-sgd.returned-support-provenance.v1',calls=1,returned=True,
        source_path=str(support_path),source=pin(inputs.bind(support_path,table['repository_inputs']['tests/pytorch_oracle.py'])),
        run_name={'original24':'optimizer_object_probe_support',
            'schedule5':'owned_sgd_schedule5_original_support',
            'compare5':'owned_sgd_comparison_original_support'}[phase],
        actual_support_argv=[str(support_path),'/dev/null',str(provenance_path),
            str(ROOT/'compatibility/pytorch-oracle-lock.json')],
        actual_original_argv=command,provenance_path=str(provenance_path),
        provenance_file=pin(inputs.bind(provenance_path)),
        provenance_origin='actual_returned_PROVENANCE_captured_by_wrapper')
    need(context['support_import']==expected_import,
         'one actual original support import and a complete physical copy of its returned provenance')
    capsule=output/'reference-custody'
    receipt=inputs.json(capsule/'reference-inputs.json',context['raw_custody_sha256'])
    need(receipt['actual_process']==actual,'original raw installation receipt real process identity')
    need(inputs.bind(capsule/'reference-inputs/python.bin')==inputs.bind(Path(command[0]).resolve(strict=True)),
         'preserved child interpreter bytes equal independently selected actual interpreter')
    def read_raw(relative,expected=None):
        if relative.startswith('pytorch76/'):
            path=capsule/relative.removeprefix('pytorch76/')
        elif relative=='inputs/runtime/python.bin':
            path=capsule/'reference-inputs/python.bin'
        elif relative.startswith('inputs/repository/'):
            path=ROOT/relative.removeprefix('inputs/repository/')
        else:
            raise ValueError('unknown original raw custody role '+relative)
        if path==ROOT/'build/pytorch-reference-wheel.whl'and expected is None:
            expected=custody.WHEEL_SHA256
        return inputs.bind(path,expected)
    original=custody.read_reference(read_raw,dict(oracle_provenance=report_provenance,allow_unverified_local=False),
        dict(local_observed_oracle=False,paths=dict(repository=str(ROOT))),actual)
    installed=custody.read_wheel_entities(ROOT,capsule,inputs.bind,actual)
    need(installed['installed_wheel_members_verified']==12567
         and installed['installed_wheel_bytes_verified']==751277549
         and receipt['distribution']['root']==inputs.json(capsule/'installed-before.json')['distribution_root'],
         'all official members and mapped CPU code from the same actual installation')
    for path,row in context['bound_sources_and_raw_inputs'].items():
        inputs.bind(Path(path),row)
        need(inputs.records[str(Path(path).absolute())]==row,'full original source/input metadata retained')
    return dict(phase=phase,report=pin(inputs.bind(report_path)),runner=runner,
        original_eleven=original,whole_installed=installed,complete_reference_body_verified=True,
        actual_original_process_identity_verified=True,native_executed_by_reader=False,Torch_executed_by_reader=False)
