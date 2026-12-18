"""Explicit metadata perturbations; no new production binding or process."""
import copy,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=HERE/'candidate-v2/repository/tools/current_runtime/portable_f64_factory3485_noalias_pair_v2'
OUT=HERE/'stage-controls-v1'
spec=importlib.util.spec_from_file_location('pair_process_metadata_controls',PACKAGE/'isolation.py')
I=importlib.util.module_from_spec(spec);spec.loader.exec_module(I)
report=I.parse((HERE/'controls-v2/report.json').read_bytes())
stage=next(x['result'] for x in report['rows'] if x['name']=='actual benign isolated Python child complete EOF and shared4GiB')
request=I.parse(Path(stage['request']['path']).read_bytes())
terminal=I.parse(Path(stage['terminal']['path']).read_bytes())
need=I.need;need(not OUT.exists(),'fresh finite metadata controls');OUT.mkdir()
changes=[
 ('wrong cwd',lambda r,t:r.__setitem__('cwd','/different')),
 ('extra original argv',lambda r,t:r['argv'].append('--extra')),
 ('wrong original lock',lambda r,t:r.__setitem__('original_source_consumer_lock_sha256','0'*64)),
 ('larger aggregate timeout',lambda r,t:r.__setitem__('aggregate_timeout_seconds',1201)),
 ('different cleanup reserve',lambda r,t:r.__setitem__('cleanup_reserve_seconds',16)),
 ('boolean CPU count',lambda r,t:r.__setitem__('original_total_cpu_count',True)),
 ('different process group policy',lambda r,t:r.__setitem__('child_inherits_parent_process_group',False)),
 ('changed original CLI',lambda r,t:r.__setitem__('original_single_bind_cli_unchanged',False)),
 ('boolean launch time',lambda r,t:r.__setitem__('remaining_seconds_at_launch',True)),
 ('child receives new full deadline',lambda r,t:r.__setitem__('remaining_seconds_at_launch',1200)),
 ('invalid total memory',lambda r,t:r['shared_address_space_partition'].__setitem__('total_address_space_bytes',4294967297)),
 ('parent child memory exceed original total',lambda r,t:r['shared_address_space_partition'].__setitem__('child_address_space_bytes',4294967296)),
 ('parent already exceeds its cap',lambda r,t:r['shared_address_space_partition'].__setitem__('parent_observed_virtual_bytes',4294967297)),
 ('boolean exit0',lambda r,t:t.__setitem__('returncode',False)),
 ('boolean PID',lambda r,t:t.__setitem__('pid',True)),
 ('reported timeout',lambda r,t:t.__setitem__('timed_out',True)),
 ('missing stdout EOF',lambda r,t:t.__setitem__('stdout_eof',False)),
 ('missing stderr EOF',lambda r,t:t.__setitem__('stderr_eof',False)),
 ('unknown output completeness',lambda r,t:t.__setitem__('output_complete',False)),
 ('nonempty cleanup evidence',lambda r,t:t.__setitem__('cleanup_signals',['SIGKILL'])),
 ('limits not restored',lambda r,t:t.__setitem__('parent_limits_restored',False)),
 ('deadline exhausted',lambda r,t:t.__setitem__('remaining_aggregate_seconds',0)),
 ('time outside whole budget',lambda r,t:t.__setitem__('elapsed_seconds',1201.0)),
 ('negative actual time',lambda r,t:t.__setitem__('elapsed_seconds',-1.0)),
 ('failure exception preserved',lambda r,t:t.__setitem__('complete_exception','original traceback')),
 ('partial output cannot claim complete',lambda r,t:t.__setitem__('original_partial_streams_preserved',True)),
]
rows=[]
for index,(name,change) in enumerate([('complete unmodified predicate fixture',None)]+changes):
    root=OUT/('case-%02d'%index);root.mkdir()
    r,t=copy.deepcopy(request),copy.deepcopy(terminal)
    t['stdout']=I.save(root/'stdout',Path(terminal['stdout']['path']).read_bytes())
    t['stderr']=I.save(root/'stderr',Path(terminal['stderr']['path']).read_bytes())
    output=I.save(root/'binding.json',Path(stage['original_binding_result']['path']).read_bytes())
    expected_argv=list(r['argv']);expected_argv[-1]=str(root/'binding.json');r['argv']=list(expected_argv)
    if change:change(r,t)
    rr=I.save(root/'request.json',r);tr=I.save(root/'terminal.json',t)
    candidate=dict(label='actual-success',request=rr,terminal=tr,complete_terminal=t,original_binding_result=output)
    try:observed=I.checked_stage(candidate,'actual-success',expected_argv,Path(request['cwd']),1200)
    except (AssertionError,ValueError,TypeError,OSError) as error:
        need(change is not None,'unmodified finite fixture accepts')
        rows.append(dict(name=name,outcome='PASS_REJECTED',exception=type(error).__name__,message=str(error),complete_fixture=candidate))
    else:
        need(change is None,'perturbed complete metadata must reject')
        rows.append(dict(name=name,outcome='PASS_POSITIVE',observed=observed,complete_fixture=candidate))
budgets={'aggregate_timeout_seconds':1200,'aggregate_address_space_bytes':4*(1<<30),'aggregate_cpu_count':1}
need(I.checked_plan_budgets(budgets)==budgets,'whole exact plan budgets accept')
rows.append(dict(name='whole unchanged plan budgets',outcome='PASS_POSITIVE',budgets=budgets))
for key in budgets:
    for value in (True,budgets[key]+1):
        changed=dict(budgets);changed[key]=value
        try:I.checked_plan_budgets(changed)
        except (AssertionError,ValueError) as error:rows.append(dict(name='plan '+key+' '+repr(value),outcome='PASS_REJECTED',budgets=changed,message=str(error)))
        else:raise AssertionError('mutated complete plan budgets must reject')
result=dict(schema='heptatorch.noalias3485.isolated-pair-process-metadata-controls.v2',
    status='PASS_COMPLETE_FINITE_PROCESS_METADATA_PREDICATES_ONLY',
    positive_count=2,rejected_count=len(changes)+6,rows=rows,
    actual_source=I.read(PACKAGE/'isolation.py')[1],
    original_actual_benign_control_report=I.read(HERE/'controls-v2/report.json')[1],
    fixtures_are_explicit_derivations_not_new_process_execution=True,
    production_original_binding_executed=False,source_qualification_transferred=False,
    subprocess_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False)
I.save(OUT/'report.json',result)
print(json.dumps(dict(status=result['status'],positive_count=2,rejected_count=len(changes)+6)),flush=True)
