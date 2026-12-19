#!/usr/bin/env python3
"""Bind the fixed63 public observer to the complete common3700 physical admission."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,stat,subprocess,sys
HERE=Path(__file__).resolve().parent
SOURCE={'bytes':11900763,'sha256':'e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03'}
OLD_LOCK={'bytes':26830,'sha256':'b51b47b4684489981b7573e8c1150cbe78532dd56ac3e78bf9a89fb1380e69b3'}
JOINT_LOCK={'bytes':5881,'sha256':'dac1f8626275f8287c4a3ade170935abf81000115925bc5a07c5a1e865617678'}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete source input')
    raw=p.read_bytes();z=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable complete source input')
    return raw
def files_at(root):
    paths=list(root.rglob('*'));need(all(not p.is_symlink() for p in paths),'no source symlinks')
    return {p.relative_to(root).as_posix():read(p) for p in sorted(paths) if p.is_file()}
def package(root,wanted,count):
    files=files_at(root);need(len(files)==count and pin(files['source-lock.json'])==wanted,'entire exact source population')
    lock=json.loads(files['source-lock.json'])
    need(set(files)==set(lock['files'])|{'source-lock.json'},'whole closed source set')
    for name,w in lock['files'].items():
        need(pin(files[name])==w and stat.S_IMODE((root/name).stat().st_mode)==0o644,'full source bytes and mode '+name)
        if name.endswith('.py'):compile(files[name],name,'exec')
    need(stat.S_IMODE((root/'source-lock.json').stat().st_mode)==0o644,'source lock mode0644')
    return files
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644);need(read(path)==raw,'created complete output readback')
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def child(label,argv,out,timeout):
    out.mkdir(parents=True,exist_ok=False)
    done=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
    write(out/'stdout.bin',done.stdout);write(out/'stderr.bin',done.stderr)
    record=dict(label=label,argv=argv,timeout_seconds=timeout,exit_code=done.returncode,stdout=pin(done.stdout),stderr=pin(done.stderr))
    write(out/'process.json',encoded(record))
    need(done.returncode==0 and not done.stderr,'complete source child '+label)
    return record
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete preparation')
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('original-source','joint-factory','build-output','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--source-lock-sha256',required=True);p.add_argument('--cold-job-id',required=True);a=p.parse_args()
    for path in (a.original_source,a.joint_factory,a.build_output,a.output):need(path.is_absolute(),'explicit absolute physical roots')
    own=files_at(HERE);lockraw=own['source-lock.json'];lock=json.loads(lockraw)
    need(pin(lockraw)['sha256']==a.source_lock_sha256 and set(own)==set(lock['files'])|{'source-lock.json'},'complete preparation source lock')
    for name,want in lock['files'].items():
        need(pin(own[name])==want and stat.S_IMODE((HERE/name).stat().st_mode)==0o644,'whole preparation source '+name)
    old=package(a.original_source,OLD_LOCK,142);joint=package(a.joint_factory,JOINT_LOCK,37)
    a.output.mkdir(parents=True,exist_ok=False);processes=[]
    processes.append(child('all-original142-source',[sys.executable,'-I','-S','-B',str(a.original_source/'verify.py'),
        '--source-lock-sha256',OLD_LOCK['sha256'],'--output',str(a.output/'original142-admission')],a.output/'original142-process',1200))
    processes.append(child('all-current37-factory-source',[sys.executable,'-I','-S','-B',str(a.joint_factory/'verify.py')],
        a.output/'joint37-source-process',1200))
    bound=a.output/'bound-current3700'
    processes.append(child('whole-physical-common3700-binding',[sys.executable,'-I','-S','-B',str(a.joint_factory/'bind.py'),
        '--build-output',str(a.build_output),'--cold-job-id',a.cold_job_id,'--output',str(bound)],a.output/'current-binding-process',1200))
    F=module(bound/'factory-v1/factory.py','whole_original_common3700_factory')
    basis=a.original_source/'basis-original-factory/basis-supplement/basis/native'
    current_root=F.prepare(basis,a.build_output,a.output/'current3700',read(bound/'factory-v1/source_check.py'))
    processes.append(child('whole-current35-source',[sys.executable,'-I','-S','-B',str(current_root/'source_check.py')],
        a.output/'current-source-process',1200))
    current=files_at(current_root);need(len(current)==35,'all actual current35 files')
    D=module(HERE/'derive.py','same_parent3700_full_derivation')
    supplement=D.subset(old,'basis-original-factory/basis-supplement/')
    nf,pf=D.render(supplement,current,old['basis-original-factory/factory.py'],own['derive.py'],own['source_check.py'])
    target=a.output/'source/native';pure=a.output/'source/pure'
    for name,raw in nf.items():write(target/name,raw)
    for name,raw in pf.items():write(pure/name,raw)
    D.check(nf,pf)
    processes.append(child('complete-new63-source',[sys.executable,'-I','-S','-B',str(target/'source_check.py'),
        '--manifest-sha256',pin(nf['native-source-manifest.json'])['sha256'],'--pure-source',str(pure),
        '--output',str(a.output/'source-admission')],a.output/'new63-source-process',1200))
    for root,files in ((HERE,own),(a.original_source,old),(a.joint_factory,joint),(current_root,current),(target,nf),(pure,pf)):
        for name,raw in files.items():need(read(root/name)==raw,'all complete source inputs unchanged')
    cold=json.loads(current['actual-cold-admission.json'])
    for name,want in cold['inputs'].items():need(pin(read(Path(name)))==want,'all physical cold inputs unchanged')
    report=dict(status='PASS_COMPLETE_COMMON3700_SAME_PARENT63_PREPARATION_ONLY',source=SOURCE,native=cold['native'],
        source_proof=cold['source_proof'],paired_report=cold['paired_report'],
        old_source_files=142,joint_factory_files=37,current_factory_files=35,native_source_files=len(nf),pure_source_files=len(pf),
        native_manifest=pin(nf['native-source-manifest.json']),pure_source_lock=pin(pf['source-lock.json']),
        native_source=str(target),pure_source=str(pure),actual_cold_admission=pin(current['actual-cold-admission.json']),
        cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,
        first_gradient_version=1,second_gradient_version=2,processes=processes,all_inputs_unchanged=True,
        original_63_reference_unchanged=True,original_native_and_resource_bodies_whole_inverse=True,
        native_executed=False,Torch_executed=False,numerical_qualification=False)
    write(a.output/'report.json',encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
