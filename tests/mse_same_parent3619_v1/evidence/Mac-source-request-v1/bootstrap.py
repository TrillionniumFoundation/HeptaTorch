#!/usr/bin/env python3
"""Materialize all119 frozen files and run source-only checks on the approved Mac."""
from pathlib import Path,PurePosixPath
import argparse,ast,base64,hashlib,json,os,stat,subprocess,sys,urllib.request
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete source')
    raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete source');return raw
def write(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o644);need(read(p)==raw,'all staged bytes reread')
def save(p,value):write(p,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only bootstrap')
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--bundle-url',required=True);p.add_argument('--bundle-bytes',type=int,required=True);p.add_argument('--bundle-sha256',required=True)
    a=p.parse_args()
    with urllib.request.urlopen(a.bundle_url,timeout=60) as r:raw=r.read(a.bundle_bytes+1)
    need(pin(raw)==dict(bytes=a.bundle_bytes,sha256=a.bundle_sha256),'whole immutable source bundle')
    bundle=json.loads(raw);need(bundle['original_ref']=='8b4eb18fbd57e33dcc329277dd1239f225af310a' and len(bundle['files'])==119,'all119 original source/evidence files')
    root=Path('/tmp/HeptaTorch-mse-same-parent3619-Mac-source-v1');root.mkdir(exist_ok=False)
    write(root/'source-bundle.json',raw);repo=root/'repository';seen=set();inputs={}
    for row in bundle['files']:
        n=PurePosixPath(row['path']);need(str(n)==row['path'] and not n.is_absolute() and '..' not in n.parts and row['path'] not in seen,'unique complete relative source path');seen.add(row['path'])
        b=base64.b64decode(row['base64'],validate=True);need(pin(b)==dict(bytes=row['bytes'],sha256=row['sha256']) and row['mode']==0o644,'entire frozen source identity and mode')
        target=repo/row['path'];write(target,b);inputs[str(target)]=pin(b)
    pub=repo/'tests/mse_same_parent3619_v1/evidence/factory-source-draft-v1/publication-manifest.json'
    manifest=json.loads(read(pub));need(len(manifest['files'])==118,'complete original publication index')
    for row in manifest['files']:need(pin(read(repo/row['path']))==dict(bytes=row['bytes'],sha256=row['sha256']),'original publication complete file')
    source=repo/'tests/mse_same_parent3619_v1/factory'
    lock=read(source/'source-lock.json');need(pin(lock)==dict(bytes=20145,sha256='0606ee0745ab32ea86405617efbe8e73e2524991efdd6fb3b3189d4ffa0076c5'),'whole frozen factory source lock')
    compiled={}
    for name in ('factory.py','check_source.py','check_generated.py'):
        b=read(source/name);ast.parse(b,filename=name);compile(b,str(source/name),'exec',dont_inherit=True,optimize=0);compiled[name]=pin(b)
    argv=[sys.executable,'-I','-S','-B',str(source/'check_source.py'),'--source-lock-sha256',pin(lock)['sha256'],'--output',str(root/'actual-source')]
    save(root/'request.json',dict(argv=argv,timeout_seconds=1200,source_only=True,native_executed=False,Torch_executed=False))
    p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200)
    write(root/'source.stdout',p.stdout);write(root/'source.stderr',p.stderr)
    process=dict(argv=argv,exit_code=p.returncode,timeout_seconds=1200,stdout=pin(p.stdout),stderr=pin(p.stderr))
    save(root/'process.json',process);need(p.returncode==0 and p.stderr==b'','complete original source/help execution')
    checked_raw=read(root/'actual-source/report.json');checked=json.loads(checked_raw)
    need(checked['status']=='PASS_COMPLETE_SAME_PARENT3619_FACTORY_SOURCE_ONLY' and len(checked['negative_controls_rejected'])==7 and
         checked['basis']['cases']==63 and checked['basis']['frames']==2646 and checked['basis']['fields']==9072 and
         checked['all_inputs_unchanged'] and not checked['complete_cold_admission_executed'] and not checked['native_executed'] and not checked['Torch_executed'],'full original63 and factory source checks only')
    for path,want in inputs.items():need(pin(read(Path(path)))==want and stat.S_IMODE(Path(path).stat().st_mode)==0o644,'all119 full sources and modes unchanged')
    result=dict(status='PASS_MAC_COMPLETE119_SOURCE_ONLY',files=119,compiled=compiled,source_lock=pin(lock),source_report=pin(checked_raw),
        process=process,python=dict(executable=sys.executable,version=sys.version,flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode)),
        cases=63,cycles=126,snapshots=756,fields=9072,frames=2646,inputs=inputs,all_inputs_unchanged=True,
        Linux_supervisor_used=False,complete_cold_admission_executed=False,generated_candidate_source_checked=False,native_executed=False,Torch_executed=False,numerical_qualification=False)
    save(root/'report.json',result)
    print(json.dumps({k:result[k] for k in ('status','files','source_lock','source_report','cases','fields','frames','native_executed','Torch_executed')},sort_keys=True),flush=True)
if __name__=='__main__':main()
