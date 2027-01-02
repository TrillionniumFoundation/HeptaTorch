#!/usr/bin/env python3
"""Construct the cast-method client without changing existing native dispatch."""
import ast
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import time

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175/root-tensor-casts-v2')
PARENT = Path('/workspace/library-files/heptatorch-execution-cp175/root-240d-recovery-v3/installed/client/heptatorch')
MANIFEST = Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1/MANIFEST.json')
NAMES = ('cpu','byte','char','short','int','long','bool','half','bfloat16','float','double','chalf','cfloat','cdouble')
WATCH = {}

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def physical(p):
    assert not any(q.is_symlink() for q in (p, *p.parents))
    s=p.stat(); assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
    return {k:str(getattr(s,'st_'+k)) for k in ('dev','ino','mode','nlink','size','mtime_ns','ctime_ns')}

def read(p, expected=None):
    before=physical(p); raw=p.read_bytes(); assert physical(p)==before
    if expected is not None:
        actual=pin(raw); assert all(actual[k]==v for k,v in expected.items() if k in actual)
    WATCH[str(p)]=dict(content=pin(raw),physical_decimal=before)
    return raw

def write(p, raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: assert f.write(raw)==len(raw)
    assert p.read_bytes()==raw
    return pin(raw)

def emit(p, obj):
    return write(p,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
    signal.alarm(15); os.nice(max(0,19-os.nice(0)))
    started,cpu=time.monotonic(),time.process_time()
    mraw=read(MANIFEST,dict(bytes=3088,sha256='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d'))
    manifest=json.loads(mraw)
    assert len(manifest)==16
    assert {p.relative_to(PARENT).as_posix() for p in PARENT.rglob('*') if p.is_file()}==set(manifest)
    additions=read(ROOT/'ADDED_METHODS.py.txt',dict(bytes=3965,sha256='d101310619d1bf1c13c1b4957803a369736d1d6f851d3c67e5760b1b41ae9a5a')).decode()
    parent=read(PARENT/'_tensor.py',dict(bytes=200139,sha256='f124ad267b6e31ab697c8c5e8032e382c0f7df254b44dad6d3e3579f90fb45e1')).decode()
    marker='    def clone(self, *args, **kwargs):\n'
    assert parent.count(marker)==1
    candidate=parent.replace(marker,additions+marker)
    assert candidate.count(additions)==1 and candidate.replace(additions,'')==parent
    assert pin(candidate.encode())==dict(bytes=204104,sha256='6e0a84f44c337a1116796acc9592a3701732c2f6e58ebc406d5ad8cd4a149f17',git_blob_sha='fd91cf5b5f8c644e3052d26ac3bbee8e5c0bf705')
    old_ast=ast.parse(parent); new_ast=ast.parse(candidate)
    compile(new_ast,str(ROOT/'client/heptatorch/_tensor.py'),'exec')
    old_tensor=next(n for n in old_ast.body if isinstance(n,ast.ClassDef) and n.name=='Tensor')
    new_tensor=next(n for n in new_ast.body if isinstance(n,ast.ClassDef) and n.name=='Tensor')
    assert not (set(NAMES)&{n.name for n in old_tensor.body if isinstance(n,ast.FunctionDef)})
    added=[n for n in new_tensor.body if isinstance(n,ast.FunctionDef) and n.name in NAMES]
    assert len(added)==14 and tuple(n.name for n in added)==NAMES
    new_tensor.body=[n for n in new_tensor.body if n not in added]
    assert ast.dump(new_ast,include_attributes=False)==ast.dump(old_ast,include_attributes=False)
    target=ROOT/'client/heptatorch'; target.mkdir(parents=True,exist_ok=False)
    new_manifest={}; copies=[]
    for name,expected in sorted(manifest.items()):
        raw=read(PARENT/name,expected)
        chosen=candidate.encode() if name=='_tensor.py' else raw
        final=target/name; descriptor=write(final,chosen)
        new_manifest[name]={k:descriptor[k] for k in ('bytes','sha256')}
        copies.append(dict(path=name,parent=pin(raw),candidate=descriptor,unchanged=name!='_tensor.py'))
    assert sum(not row['unchanged'] for row in copies)==1
    mp=emit(ROOT/'CLIENT16_MANIFEST.json',new_manifest)
    relation=dict(schema='heptatorch.tensor-cast-methods.complete-client-inverse.v1',
                  old_module=parent,new_module=candidate,added_methods=NAMES,
                  whole_module_inverse=True,whole_old_AST_inverse=True,
                  unchanged_other_modules=15,all16_complete_files=copies,
                  native_numeric_dispatch_changed=False,client_manifest=mp)
    inverse=emit(ROOT/'COMPLETE_CLIENT_INVERSE.json',relation)
    for name,row in WATCH.items():
        p=Path(name); assert physical(p)==row['physical_decimal']
        assert pin(p.read_bytes())==row['content'] and physical(p)==row['physical_decimal']
    result=dict(schema='heptatorch.tensor-cast-methods.client-construction.v1',
                status='PASS_COMPLETE_CAST14_CLIENT_AND_OLD16_MODULE_INVERSE',
                client_root=str(target),client_manifest=mp,complete_inverse=inverse,
                complete_files=16,added_methods=list(NAMES),changed_modules=1,
                original_native_image_changed=False,original_to_body_changed=False,
                native_execution=False,Torch_execution=False,
                inputs=WATCH,CPU_seconds=time.process_time()-cpu,
                wall_seconds=time.monotonic()-started)
    emit(ROOT/'PREPARATION_REPORT.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='inputs'},sort_keys=True),flush=True)
    signal.alarm(0)

if __name__=='__main__': main()
