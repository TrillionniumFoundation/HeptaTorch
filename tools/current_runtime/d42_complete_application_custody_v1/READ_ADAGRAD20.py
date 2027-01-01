#!/usr/bin/env python3
"""Read every restored Adagrad frame and all fixed observations; execute no tensor code."""
import argparse, hashlib, json, os, resource, signal, stat, time, types
from pathlib import Path

PINS = {'d42bfcd2/adagrad/actual-native20-v1/result/REPORT.json': (3062974, '5f03eaf524ccddbf33067a6d85512fe95a2fe15a7a9412331912895bcdd59bcc'), 'd42bfcd2/adagrad/actual-native20-v1/process/TERMINAL.json': (13098, 'bc2d58417fca9902859ce350aa8dcd26e11eaef4d3f28e45a5507d284397103f'), 'basis-v1/basis/adagrad/PLAN.json': (48903, '2309633184a8c78e11fd3bd8465032b00d2eb945367934d681e51f12195a4e9e'), 'basis-v1/basis/adagrad/FIXED_REFERENCE_REPORT.json': (1454466, '4ad4d27e520bfc59ca55dac60c6b67a0dbaaefe51723cd65bd9bc9bb3d50b8dc'), 'd42bfcd2/prepared-v1/controls/CHECK_NATIVE_ADAGRAD20.py': (22326, '664e3aa5ada34b6853f73a00d98b049785517f343adefc7106c3286fda5397f1'), 'd42bfcd2/prepared-v1/controls/PROC_EXIT_NATIVE_HELPERS.v2.py': (43508, '1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13')}
def need(value, message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def equal(a, b):
    return enc(a) == enc(b)
def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode), 'ordinary input')
    return [str(x) for x in (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--originals',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    started,cpu=time.monotonic(),time.process_time()
    need(a.originals.is_dir() and not a.output.exists(),'complete restored originals and new output')
    inputs={}
    def read(rel):
        p=a.originals/rel;v=physical(p);b=p.read_bytes()
        need(physical(p)==v and len(b)==int(v[4]),'stable complete file')
        if rel in PINS:
            need((len(b),pin(b)['sha256'])==PINS[rel],'exact frozen role '+rel)
        inputs[rel]=dict(content=pin(b),physical_decimal_strings=v)
        return b
    raw={rel:read(rel) for rel in PINS}
    report=json.loads(raw['d42bfcd2/adagrad/actual-native20-v1/result/REPORT.json'])
    terminal=json.loads(raw['d42bfcd2/adagrad/actual-native20-v1/process/TERMINAL.json'])
    plan=json.loads(raw['basis-v1/basis/adagrad/PLAN.json'])
    reference=json.loads(raw['basis-v1/basis/adagrad/FIXED_REFERENCE_REPORT.json'])
    need(report['status']=='PASS_ACTUAL_NATIVE_ADAGRAD20_ALL180_FIXED_TORCH_STAGES','actual report status')
    need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL' and terminal['exit_code']==0,'actual terminal')
    for key in ('stdout_EOF','stderr_EOF','cleanup_complete','all_owned_process_identities_gone','final_readback_within_original_outer_bound','actual_child_CPU_within_original_bound','child_reaped','whole_worker_result_pass'):
        need(terminal[key] is True,'actual terminal gate '+key)
    need(terminal['timed_out'] is False and terminal['retry_count']==0 and terminal['actual_child_CPU_seconds']<=90 and terminal['elapsed_seconds']<=150,'original observed resource/retry gates')
    need(report['observed_original_resource_bounds'] is True and report['observed_aggregate_CPU_seconds']<=90 and report['wall_seconds']<=120,'original worker complete budget')
    for key in ('Torch_executed','source_VM_executed','damaged_Owner_tests','malformed_wire_tests','aggregate_cgroup_qualification','full_Owner_qualification','new_global_qualification','inherited_application_qualification'):
        need(report[key] is False,'scope remains false '+key)
    need(report['native_executed'] is True,'actual original native execution')
    helper=types.ModuleType('_frozen_rms_trace_helper');helper.__file__=str(a.originals/'d42bfcd2/prepared-v1/controls/PROC_EXIT_NATIVE_HELPERS.v2.py')
    exec(compile(raw['d42bfcd2/prepared-v1/controls/PROC_EXIT_NATIVE_HELPERS.v2.py'],helper.__file__,'exec'),helper.__dict__)
    worker=types.ModuleType('_frozen_rms_original_reader');worker.__file__=str(a.originals/'d42bfcd2/prepared-v1/controls/CHECK_NATIVE_ADAGRAD20.py')
    exec(compile(raw['d42bfcd2/prepared-v1/controls/CHECK_NATIVE_ADAGRAD20.py'],worker.__file__,'exec'),worker.__dict__)
    worker.single_success_record=helper.single_success_record
    worker.IMAGE_PIN=(16662528,"8c1c32e6c3cd3a398d3b55a96ef0212a8b37c1c0892548e30b7fb230c84db134")
    need(len(report['cases'])==len(plan['cases'])==len(reference['cases'])==20,'complete twenty-case populations')
    cases=[];frames=stages=audits=updates=0
    for index,(row,spec,expected) in enumerate(zip(report['cases'],plan['cases'],reference['cases'])):
        need(row['case']==spec['case']==expected['case']==index,'same exact case index')
        need(row['status']=='PASS_ACTUAL_NATIVE_ADAGRAD_ALL9_FIXED_TORCH_STAGES' and row['finish_ok'] is True and row['phase']=='complete','complete case termination')
        case_rel='d42bfcd2/adagrad/actual-native20-v1/result/case-%02d.RESULT.json'%index
        need(equal(json.loads(read(case_rel)),row),'whole per-case report matches aggregate')
        need(len(row['stages'])==len(expected['stages'])==9,'complete nine stages')
        for j,(stage,want) in enumerate(zip(row['stages'],expected['stages'])):
            need(equal(stage['actual'],want) and stage['differences']==[],'all fixed reference fields and types')
            saved=json.loads(read('d42bfcd2/adagrad/actual-native20-v1/result/case-%02d/stage-%02d.json'%(index,j)))
            need(equal(saved,{k:v for k,v in stage.items() if k!='frame_after'}),'entire original snapshot before recorded public53')
            need(stage['frame_after_snapshot']+1==stage['frame_after']==row['public53'][j]['frame'],'same-stage one actual public53')
            stages+=1
        trace=a.originals/('d42bfcd2/adagrad/actual-native20-v1/result/case-%02d-trace'%index)
        files={}
        for p in sorted(trace.iterdir()):
            need(p.is_file() and not p.is_symlink(),'ordinary complete trace files')
            files[p.name]=pin(read(p.relative_to(a.originals).as_posix()))
        need(equal(files,row['complete_saved_files']),'all actual stream bytes bound to report')
        replay=worker.audit_adagrad_trace(helper,trace,row['stages'],spec,row['public53'])
        need(equal(replay,row['wire']),'full original wire/gates replay from restored bytes')
        for key in ('child_reaped','direct_children_unchanged','pid_absent','process_group_absent'):
            need(row['terminal'][key] is True,'original child termination '+key)
        need(row['terminal']['exit_code']==0,'original actual child zero exit')
        frames+=replay['frames'];audits+=len(replay['public53_frames']);updates+=replay['actual_updates']
        cases.append(dict(case=index,frames=replay['frames'],public53=len(replay['public53_frames']),updates=replay['actual_updates'],all_nine_reference_stages_equal=True,full_original_wire_replay_equal=True,complete_streams=files,whole_case_report=pin(read(case_rel))))
    need(frames==report['frames']==13482 and stages==report['completed_stages']==180 and audits==report['public53_successes']==180,'all actual populations')
    for rel,row in inputs.items():
        p=a.originals/rel;need(physical(p)==row['physical_decimal_strings'] and pin(p.read_bytes())==row['content'],'all audited files final full read')
    out=dict(schema='heptatorch.adagrad.d42.restored-complete-cohort-readback.v1',status='PASS_READONLY_ALL180_OBSERVATIONS_AND13482_FRAMES',inputs=inputs,cases=cases,completed_cases=20,completed_stages=stages,frames=frames,public53=audits,actual_updates=updates,native_executed=False,Torch_executed=False,HIA_VM_executed=False,original_audit_functions_replayed_without_main=True,aggregate_cgroup_qualification=False,full_Owner_qualification=False,new_global_qualification=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
    need(out['CPU_seconds']<=10 and out['wall_seconds']<=15,'read-only limits')
    a.output.mkdir(parents=True)
    b=enc(out)
    with (a.output/'REPORT.json').open('xb') as f:need(f.write(b)==len(b),'whole report')
    need((a.output/'REPORT.json').read_bytes()==b,'report readback')
    print(json.dumps({k:out[k] for k in ('status','completed_cases','completed_stages','frames','public53','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()
