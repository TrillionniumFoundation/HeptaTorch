#!/usr/bin/env python3
"""Create the complete same-parent63 factory from actual rank-corrected cold records."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,stat,subprocess,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete source')
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable complete source')
    return raw
def files_at(root):
    files={}
    for p in sorted(root.rglob('*')):
        if p.is_dir():continue
        files[str(p.relative_to(root))]=read(p)
    return files
def write(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o644);need(read(p)==raw,'complete output readback')
def save(p,v):write(p,encoded(v))
def child(label,argv,out,timeout):
    out.mkdir(parents=True,exist_ok=False)
    r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
    write(out/'stdout.bin',r.stdout);write(out/'stderr.bin',r.stderr)
    record=dict(label=label,argv=argv,timeout_seconds=timeout,exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr))
    save(out/'process.json',record)
    need(r.returncode==0 and r.stderr==b'','complete source child '+label)
    return record
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated ordinary source binding')
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source-lock-sha256',required=True);p.add_argument('--build-output',type=Path,required=True)
    p.add_argument('--cold-job-id',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();need(a.build_output.is_absolute() and a.output.is_absolute(),'absolute physical roots')
    allfiles=files_at(HERE);lockraw=allfiles['source-lock.json'];lock=json.loads(lockraw)
    need(pin(lockraw)['sha256']==a.source_lock_sha256 and set(allfiles)==set(lock['files'])|{'source-lock.json'},'complete preparation source census')
    for name,want in lock['files'].items():need(pin(allfiles[name])==want,'full preparation source '+name)
    B=module(HERE/'rank_chain.py','complete_same_parent_rank_bridge')
    old=B.subset(allfiles,'basis-original-factory/');rank=B.subset(allfiles,'basis-rank-factory/')
    basis=B.bases(old,rank)
    a.output.mkdir(parents=True,exist_ok=False);processes=[]
    bound=a.output/'root-bound-factories'
    processes.append(child('whole-original-root-rank-binding',[sys.executable,'-I','-S','-B',str(HERE/'basis-rank-factory/bind.py'),
        '--build-output',str(a.build_output),'--cold-job-id',a.cold_job_id,'--output',str(bound)],a.output/'root-binding-process',1200))
    result=B.render(old,rank,files_at(bound),allfiles['rank_chain.py']);generated=a.output/'same-parent-factory'
    for name,raw in result.items():write(generated/name,raw)
    B.check(result)
    processes.append(child('complete-new-factory-source',[sys.executable,'-I','-S','-B',str(generated/'check_source.py'),
        '--source-lock-sha256',pin(result['source-lock.json'])['sha256'],'--output',str(a.output/'factory-source-admission')],a.output/'factory-check-process',1200))
    processes.append(child('whole-physical-current-factory-and-original63-source',[sys.executable,'-I','-S','-B',str(generated/'factory.py'),
        '--build-output',str(a.build_output),'--output',str(a.output/'generated63'),
        '--source-lock-sha256',pin(result['source-lock.json'])['sha256']],a.output/'physical-factory-process',1200))
    for name,raw in allfiles.items():need(read(HERE/name)==raw,'all preparation inputs unchanged')
    for name,raw in result.items():need(read(generated/name)==raw,'all generated factory inputs unchanged')
    report=dict(status='PASS_COMPLETE_RANK_SAME_PARENT63_SOURCE_AND_COLD_BINDING_ONLY',
        source=B.SOURCE,original_source_files=117,root_rank_source_files=20,root_bound_files=11,
        generated_factory_files=len(result),generated_factory_source_lock=pin(result['source-lock.json']),
        cases=63,cycles=126,snapshots=756,frames=2646,fields=9072,
        unchanged_reference_first_gradient_version=1,unchanged_reference_second_gradient_version=2,
        basis=basis,processes=processes,all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,numerical_qualification=False)
    save(a.output/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
