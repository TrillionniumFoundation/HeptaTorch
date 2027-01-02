#!/usr/bin/env python3
"""Audit the already completed eight sessions; never execute Torch, HIA or native."""
import hashlib, importlib.util, json, os, resource, signal, sys, time, traceback
from pathlib import Path
sys.dont_write_bytecode = True
R = Path(__file__).resolve().parent
INPUTS = (1950, 'bcc12945c3be9d13c221cfeb899514c5c9593c3dc4e9a4c2a3ba41c3352a39dc')
def need(v, message):
    if not v:
        raise AssertionError(message)
def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):
    return (json.dumps(v, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
def put(p, b):
    with p.open('xb') as f:
        need(f.write(b) == len(b), 'whole create-only write')
    need(p.read_bytes() == b, 'whole written evidence reread')
def module(path):
    spec = importlib.util.spec_from_file_location('read_only_'+path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
def main():
    resource.setrlimit(resource.RLIMIT_CPU, (10,10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456,268435456))
    signal.alarm(15)
    start, cpu = time.monotonic(), time.process_time()
    out = R/'readonly-audit-v2'
    out.mkdir(exist_ok=False)
    report = dict(schema='heptatorch.steplr.actual-eight-readonly-recovery.v1', status='FAIL', new_native_Torch_VM_execution=False, original_native_worker_status='FAIL_ACTUAL_NATIVE_STEPLR8', original_native_worker_exit_code=1, original_failure_not_rewritten=True, aggregate_cgroup_qualification=False, whole_Owner_qualification=False)
    proof = dict(cases=[], inputs=[])
    bound = []
    try:
        raw = (R/'READONLY_REAUDIT_INPUTS.json').read_bytes()
        need((len(raw),pin(raw)['sha256']) == INPUTS, 'fixed whole original-input manifest')
        declared = json.loads(raw)
        def read(p, want=None):
            need(p.is_file() and not p.is_symlink(), 'regular original input')
            a = p.stat(); b = p.read_bytes(); z = p.stat()
            identity = lambda x: tuple(getattr(x,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
            need(identity(a) == identity(z), 'stable complete original input')
            if want is not None:
                need(pin(b) == want, 'complete declared input identity')
            bound.append((p,identity(a),pin(b)))
            return b
        bodies = {n:read(R/n,v) for n,v in declared.items()}
        P = module(R/'native-controls-v1/PROC_EXIT_NATIVE_HELPERS.v2.py')
        M = module(R/'native-controls-v1/CHECK_NATIVE_STEPLR8.v2.py')
        plan = json.loads(bodies['PLAN8.json'])
        reference = json.loads(bodies['actual-reference-v1/result/REPORT.json'])
        rt = json.loads(bodies['actual-reference-v1/TERMINAL.json'])
        original = json.loads(bodies['actual-native-v1/result/REPORT.json'])
        terminal = json.loads(bodies['actual-native-v1/TERMINAL.json'])
        need(reference['status']=='PASS_ACTUAL_FIXED_TORCH_STEPLR_REFERENCE' and reference['completed_cases']==reference['passed_cases']==8 and reference['completed_stages']==81, 'complete fixed actual reference8/81')
        need(rt['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL' and rt['exit_code']==0 and rt['stdout_EOF'] and rt['stderr_EOF'] and rt['cleanup_complete'], 'actual reference original terminal')
        need(original['status']=='FAIL_ACTUAL_NATIVE_STEPLR8' and original['completed_cases']==8 and original['passed_cases']==4 and original['completed_stages']==81, 'preserve exact original four postprocessing failures')
        need(terminal['status']=='FAIL' and terminal['exit_code']==1 and terminal['worker_status']==original['status'], 'preserve exact original nonzero worker terminal')
        need(all(terminal[k] is True for k in ('child_reaped','cleanup_complete','all_owned_process_identities_gone','process_group_gone','stdout_EOF','stderr_EOF','actual_child_CPU_within_original_bound','whole_controls_after_equal','whole_worker_after_equal','whole_request_after_equal','whole_supervisor_after_equal','final_readback_within_original_outer_bound')), 'actual original process and stream completion')
        need(terminal['retry_count']==0 and terminal['timed_out'] is False and terminal['remaining_owned_descendants']=={} and terminal['supervisor_errors']==[], 'no original retry, timeout or unexplained cleanup failure')
        need(original['observed_original_resource_bounds'] and original['final_direct_children']==[] and original['whole_inputs_before']==original['whole_inputs_after'], 'original complete resource/input/child facts')
        for item in original['whole_inputs_before']:
            current = P.binding(Path(item['path']), (item['content']['bytes'],item['content']['sha256']))
            current['physical'] = list(current['physical'])
            need(P.strict_equal(current,item), 'complete original source/client/image/control identity remains exact')
        need(len(original['cases'])==len(reference['cases'])==len(plan['cases'])==8, 'all original cases')
        total_stages = total_frames = total_updates = total_scheduler = total_public53 = 0
        for i,(row,want,spec) in enumerate(zip(original['cases'],reference['cases'],plan['cases'])):
            need(row['case']==want['case']==spec['case']==i and P.strict_equal(row['spec'],spec) and P.strict_equal(want['spec'],spec), 'complete exact predeclared case')
            need(P.strict_equal(row['stages'],want['stages']), 'all original typed numeric/metadata/state/warning/error values exactly match actual Torch')
            need(len(row['stage_checks'])==len(row['stages'])==len(want['stages']) and all(x['differences']==[] for x in row['stage_checks']), 'all actual recorded comparisons completed')
            need([x['label'] for x in row['stage_checks']]==[x['label'] for x in row['stages']], 'all observed stage labels joined')
            need(all(a['frame']<b['frame'] for a,b in zip(row['stage_checks'],row['stage_checks'][1:])), 'ordered actual stage frames')
            if i in (2,5,6,7):
                need(row['status']=='FAIL' and row['failure']['type']=='AssertionError' and row['failure']['message']=='all numerical commands joined' and row['native_exit_after_cleanup']==0 and row['native_pid_after_cleanup'] is None and row['remaining_direct_children']==[], 'exact original observer-only failure with exited native process')
            else:
                need(row['status']=='PASS_ACTUAL_NATIVE_STEPLR_AND_SGD_FIXED_CASE' and row['finish_ok'] is True, 'original single-group success retained')
            directory=R/'actual-native-v1/result'/('case-%02d'%i)
            need(set(row['complete_saved_files'])=={p.name for p in directory.iterdir() if p.is_file()}, 'exact complete saved native file population')
            for name,expected in row['complete_saved_files'].items():
                read(directory/name,expected)
            case_raw=read(R/'actual-native-v1/result'/('case-%02d.RESULT.json'%i))
            need(P.strict_equal(json.loads(case_raw),row), 'complete original per-case report equals aggregate original')
            wire=M.audit_trace(P,directory,row)
            transport=json.loads((directory/'transport.json').read_bytes())
            need(transport['exit_code']==0 and transport['clean_eof'] is True and transport['process_stopped'] is True and transport['error'] is None and transport['cleanup_errors']==[], 'all original native exit0 and true EOF facts')
            expected_occurrences=sum(len(x['expected']) for x in row['optimizer_actions'])
            need(len(wire['SGD_updates'])==expected_occurrences and len(wire['public53_frames'])==len(row['stages']), 'every batched command and observed Owner endpoint joined')
            total_stages+=len(row['stages']);total_frames+=wire['frames'];total_updates+=len(wire['SGD_updates']);total_scheduler+=len(wire['scheduler_commands']);total_public53+=len(wire['public53_frames'])
            proof['cases'].append(dict(case=i,original_status=row['status'],stages=len(row['stages']),all_complete_typed_stages_equal=True,original_case_report=pin(case_raw),complete_wire=wire,original_transport=transport))
        need(total_stages==total_public53==81 and total_updates==12, 'complete fixed eight-case populations')
        for path,identity,want in bound:
            a=path.stat(); now=tuple(getattr(a,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))
            need(now==identity and pin(path.read_bytes())==want, 'all original evidence unchanged after complete read')
            proof['inputs'].append(dict(path=str(path),content=want,physical_decimal=[str(x) for x in identity]))
        used,elapsed=time.process_time()-cpu,time.monotonic()-start
        need(used<=10 and elapsed<=15, 'original pure readback resource envelope')
        pb=enc(proof);put(out/'COMPLETE_READONLY_PROOF.json',pb)
        report.update(status='PASS_COMPLETE_ORIGINAL81_VALUES_AND_ALL_COMMAND_EOF_READBACK',cases=8,stages=81,frames=total_frames,SGD_updates=total_updates,scheduler_commands=total_scheduler,public53_successes=total_public53,complete_proof=pin(pb),all_original_inputs_unchanged=True,all_eight_native_sessions_original_exit0=True,original_parent_worker_exit1_preserved=True)
    except BaseException as e:
        report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456),configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)))
    put(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':
    raise SystemExit(main())
