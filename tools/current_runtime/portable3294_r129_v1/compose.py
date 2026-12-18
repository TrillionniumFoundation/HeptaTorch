#!/usr/bin/env python3
"""Rebuild the complete joint 3294 HIA source from the pinned checkout."""
import argparse, hashlib, importlib.util, json, os, stat, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
def need(value, message):
    if not value: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path = Path(path); a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink == 1, 'whole ordinary single-link source')
    raw = path.read_bytes(); b = path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')), 'whole stable source')
    return raw
def save(path, value):
    with Path(path).open('x') as stream: stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def module(path, name):
    original=read(path); spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    need(read(path)==original,'complete imported source unchanged'); return result
def replace(source, before, after):
    need(source.count(before)==1,'one complete changed function'); result=source.replace(before,after,1)
    need(result.replace(after,before,1)==source,'whole replacement inverse'); return result
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated actual checkout producer')
    parser=argparse.ArgumentParser(allow_abbrev=False); parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args(); os.umask(0o022); a.output=a.output.absolute(); a.output.mkdir(parents=True,exist_ok=False)
    lock_raw=read(HERE/'inputs-lock.json'); lock=json.loads(lock_raw)
    for rel,expected in lock['files'].items():
        need(not Path(rel).is_absolute() and '..' not in Path(rel).parts,'contained complete source dependency')
        need(pin(read(ROOT/rel))==expected,'entire locked source: '+rel)
    old_lock_path=ROOT/'tools/current_runtime/unified_profiles_r126_v1/inputs-lock.json'
    old_lock_raw=read(old_lock_path); old_lock=json.loads(old_lock_raw)
    need(len(old_lock['files'])==633 and all(lock['files'].get(n)==v for n,v in old_lock['files'].items()),'all original 633 source pins retained')
    policy_raw=read(HERE/'component-lock.json'); policy=json.loads(policy_raw)
    inverse=json.loads(read(HERE/'build-inverse.json')); original_build=read(ROOT/'tools/current_runtime/unified_profiles_r126_v1/build.py')
    derived_build=read(HERE/'build.py')
    need(pin(original_build)==inverse['original'] and pin(derived_build)==inverse['derived'],'whole cold controller identities')
    restored=derived_build.decode()
    for edit in reversed(inverse['edits']):
        at=edit['offset']; need(restored[at:at+len(edit['after'])]==edit['after'],'exact cold controller inverse position')
        restored=restored[:at]+edit['before']+restored[at+len(edit['after']):]
    need(restored.encode()==original_build,'entire original paired controller inverse')
    process=module(ROOT/'tools/current_runtime/unified_profiles_r126_v1/process.py','portable3294_original_process')
    need(pin(read(ROOT/'tools/current_runtime/unified_profiles_r126_v1/process.py'))==policy['supervisor'],'complete original process supervisor')
    stages=[]
    def run(label,script,arguments):
        logs=a.output/'processes'/label; logs.mkdir(parents=True,exist_ok=False)
        argv=[sys.executable,'-I','-S','-B',str(script),*map(str,arguments)]
        save(logs/'request.json',dict(argv=argv,cwd=str(ROOT),timeout_seconds=1800))
        receipt=process.execute(argv,logs,1800,cwd=ROOT,mirror_stderr=True); save(logs/'terminal.json',receipt)
        stages.append(dict(stage=label,terminal=receipt))
        for channel in ('stdout','stderr'):
            need(pin(read(logs/('runner.'+channel)))==dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),'entire child stream')
        need(receipt['started'] and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
             and not any(receipt.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete original source phase: '+label)
        print(json.dumps(dict(phase=label,exit_code=0)),flush=True)
    root=ROOT/'tools/current_runtime'
    common=a.output/'common3227'; formal=a.output/'formal3216'; assign=a.output/'assignment3230'; shared=a.output/'shared3236'
    native=a.output/'native3268'; detach=a.output/'detach3232'; joint=a.output/'joint3293'; final=a.output/'live3294'
    run('original-complete3227',root/'unified_profiles_r126_v1/compose.py',['--math-profile','avx2_ha','--output',common])
    canonical=common/'baseline3211/canonical3128/aggregate.hepta'
    need(pin(read(canonical))==policy['canonical3128'],'complete checkout-produced canonical parent')
    run('original-formal3216',root/'unified_profiles_r124_v1/compose.py',['--parent',canonical,'--math-profile','avx2_ha','--output',formal])
    run('original-assignment3230',root/'rankn_grad_assign_r127_v1/compose.py',['--parent',common/'aggregate.hepta','--output',assign])
    run('original-shared3236',root/'rankn_shared_grad_r128_v2/compose.py',['--parent',assign/'aggregate.hepta','--output',shared])
    original_reports={}
    for label,directory,filename,status in (
        ('common3227',common,'source-admission.json','PASS_COMPLETE_JOINT_SOURCE'),
        ('formal3216',formal,'source-admission.json','PASS_COMPLETE_JOINT_SOURCE'),
        ('assignment3230',assign,'report.json','PASS_COMPLETE_SOURCE_ONLY'),
        ('shared3236',shared,'report.json','PASS_COMPLETE_SOURCE_ONLY')):
        raw=read(directory/'aggregate.hepta'); rr=read(directory/filename); report=json.loads(rr)
        need(pin(raw)==policy['sources'][label] and report['source']==pin(raw) and report['status']==status and report['whole_parent_inverse'],'entire actual original component: '+label)
        original_reports[label]=pin(rr)
    ingredients=root/'integrated3293_r129_v2'
    checker=module(ingredients/'basis-source-checker.py','portable3294_source_checker')
    calls=module(ingredients/'basis-call-checker.py','portable3294_call_checker')
    mapping=json.loads(read(ingredients/'native-map.json')); audit=json.loads(read(ingredients/'component-audit.json'))
    nd_raw=read(ingredients/'native-current-delta.hepta'); old_raw=read(ingredients/'native-originals.hepta'); dd_raw=read(ingredients/'detach-delta.hepta')
    nd=checker.functions(nd_raw); originals=checker.functions(old_raw); dd=checker.functions(dd_raw)
    need(b''.join(nd.values())==nd_raw and b''.join(originals.values())==old_raw and b''.join(dd.values())==dd_raw,'every authored byte belongs to a whole function')
    reconstructed=[]
    for label,directory,parent_raw,delta,changed,added in (
        ('native3268',native,read(formal/'aggregate.hepta'),nd,[r['name'] for r in mapping['functions'] if r['kind']=='changed'],mapping['append_order']),
        ('detach3232',detach,read(common/'aggregate.hepta'),dd,audit['comparisons']['3232_vs3227']['changed'],audit['comparisons']['3232_vs3227']['added'])):
        before=checker.functions(parent_raw)
        need(set(delta)==set(changed)|set(added) and not set(added)&set(before),'complete independent component function inventory')
        source=parent_raw
        for name in changed:
            if label=='native3268': need(before[name]==originals[name],'entire original native function: '+name)
            source=replace(source,before[name],delta[name])
        suffix=b''.join(delta[name] for name in added); source+=suffix; after=checker.functions(source)
        need(pin(source)==policy['sources'][label] and len(after)==int(label[-4:]),'whole frozen reconstructed component')
        need(all(after[n]==b for n,b in before.items() if n not in changed),'every unrelated complete predecessor body unchanged')
        undo=source[:-len(suffix)]
        for name in reversed(changed): undo=replace(undo,delta[name],before[name])
        need(undo==parent_raw,'entire reconstructed component inverse')
        for name in (*changed,*added): checker.check_function(name,after[name])
        need(checker.external(before)==checker.external(after),'unchanged complete external dependency set')
        calls.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
        directory.mkdir(exist_ok=False); (directory/'aggregate.hepta').write_bytes(source)
        report=dict(status='PASS_COMPLETE_RECONSTRUCTED_COMPONENT_SOURCE',source=pin(source),parent=pin(parent_raw),functions=len(after),
                    changed=changed,added=added,whole_parent_inverse=True,unrelated_functions_unchanged=True,native_executed=False)
        save(directory/'reconstruction.json',report); reconstructed.append(dict(component=label,report=pin(read(directory/'reconstruction.json'))))
    run('original-joint3293',ingredients/'compose.py',['--parent',shared/'aggregate.hepta','--common',common/'aggregate.hepta',
        '--native-base',formal/'aggregate.hepta','--native-candidate',native/'aggregate.hepta','--detach-candidate',detach/'aggregate.hepta','--output',joint])
    run('original-live3294',root/'integrated3294_r129_v1/compose.py',['--parent',joint/'aggregate.hepta','--output',final])
    for label,directory in (('joint3293',joint),('live3294',final)):
        rr=read(directory/'report.json'); report=json.loads(rr)
        need(report['status']=='PASS_COMPLETE_SOURCE_ONLY' and report['whole_parent_inverse'] and report['source']==policy['sources'][label]
             and pin(read(directory/'aggregate.hepta'))==policy['sources'][label],'whole original final source gate')
        original_reports[label]=pin(rr)
    source=read(final/'aggregate.hepta'); final_functions=checker.functions(source)
    need(len(final_functions)==3294,'complete final function population')
    for name,body in final_functions.items(): checker.check_function(name,body)
    need(read(HERE/'inputs-lock.json')==lock_raw and read(HERE/'component-lock.json')==policy_raw and read(old_lock_path)==old_lock_raw,'all whole policies unchanged')
    for rel,expected in lock['files'].items(): need(pin(read(ROOT/rel))==expected,'entire final source input: '+rel)
    (a.output/'aggregate.hepta').write_bytes(source)
    report=dict(schema='heptatorch.portable3294.complete-checkout-source.r129.v1',status='PASS_COMPLETE_CHECKOUT_SOURCE',
        source=pin(source),functions=3294,whole_parent_inverse=True,canonical3128=policy['canonical3128'],
        source_from_complete_checkout_only=True,historical_aggregate_input_paths_used=False,
        all_original633_inputs_unchanged=True,all_complete_inputs_unchanged=True,
        original_source_reports=original_reports,complete_reconstructed_components=reconstructed,
        processes=stages,inputs_lock=pin(lock_raw),complete_source_inputs=len(lock['files']),
        all3294_function_SSA_checked=True,whole_paired_controller_inverse=True,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(a.output/'source-admission.json',report); print(json.dumps({k:report[k] for k in ('status','source','functions')}),flush=True)
if __name__=='__main__': main()
