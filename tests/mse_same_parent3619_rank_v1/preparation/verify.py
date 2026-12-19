#!/usr/bin/env python3
"""Check the whole original117 and rank20 sources without running any native image."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,stat,subprocess,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable complete input')
    return raw
def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    p.chmod(0o644);need(read(p)==b,'complete output')
def encoded(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only check')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-lock-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw={str(p.relative_to(HERE)):read(p) for p in HERE.rglob('*') if p.is_file()}
    lock=json.loads(raw['source-lock.json']);need(pin(raw['source-lock.json'])['sha256']==a.source_lock_sha256,'explicit full preparation lock')
    need(set(raw)==set(lock['files'])|{'source-lock.json'},'entire preparation file census')
    for name,want in lock['files'].items():
        need(pin(raw[name])==want,'whole input '+name)
        if name.endswith('.py'):compile(raw[name],name,'exec')
    ns={'__file__':str(HERE/'rank_chain.py'),'__name__':'same_parent_rank_source'}
    exec(compile(raw['rank_chain.py'],'rank_chain.py','exec'),ns)
    old=ns['subset'](raw,'basis-original-factory/');rank=ns['subset'](raw,'basis-rank-factory/')
    basis=ns['bases'](old,rank)
    controls=[]
    for name,where,path,before,after in [
        ('original63_shared_handle_changed','old','basis-supplement/native/native.py',b'target=x;',b"target=make(spec['target']);"),
        ('old_complete_factory_changed','old','basis-current-factory/factory.py',b'pair["units"]==32',b'pair["units"]==31'),
        ('rank_guard_missing','rank','actual-source-proof.json',b'PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY',b'PASS_INCOMPLETE_SOURCE_ONLY'),
        ('new_root_proof_truncated','rank','templates/native-factory.py',b"rankproof['functions']==3619",b"rankproof['functions']==3618"),
        ('old_rank_source_gate_changed','rank','basis/source-check.py',b'len(files)==31',b'len(files)==30')]:
        oo=dict(old);rr=dict(rank);target=oo if where=='old' else rr
        need(before in target[path],'source control reaches complete input '+name);target[path]=target[path].replace(before,after,1)
        try:ns['bases'](oo,rr)
        except (ValueError,KeyError,AssertionError):controls.append(name)
        else:raise ValueError('accepted source mutation '+name)
    need(len(controls)==5,'all preparation controls reject')
    a.output.mkdir(parents=True,exist_ok=False);processes=[]
    commands=[
        ('whole-original117-source',[sys.executable,'-I','-S','-B',str(HERE/'basis-original-factory/check_source.py'),
            '--source-lock-sha256',ns['OLD_LOCK']['sha256'],'--output',str(a.output/'original117')],1200),
        ('whole-root20-source',[sys.executable,'-I','-S','-B',str(HERE/'basis-rank-factory/verify.py')],1200),
        ('rank-binding-help',[sys.executable,'-I','-S','-B',str(HERE/'bind.py'),'--help'],60)]
    for name,argv,timeout in commands:
        r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        write(a.output/(name+'.stdout'),r.stdout);write(a.output/(name+'.stderr'),r.stderr)
        processes.append(dict(name=name,argv=argv,timeout_seconds=timeout,exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr)))
        need(r.returncode==0 and r.stderr==b'','complete source child '+name)
    for name,b in raw.items():need(read(HERE/name)==b,'all source inputs unchanged')
    report=dict(status='PASS_UNBOUND_RANK_SAME_PARENT63_SOURCE_ONLY',files=len(raw),original_factory_files=117,
        root_rank_factory_files=20,complete_original_source_and_controls_retained=True,basis=basis,
        negative_controls_rejected=controls,processes=processes,source_lock=pin(raw['source-lock.json']),
        native_image_bound=False,physical_cold_admission_executed=False,new_factory_derivation_executed=False,
        native_executed=False,Torch_executed=False,numerical_qualification=False,all_inputs_unchanged=True)
    write(a.output/'report.json',encoded(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
