#!/usr/bin/env python3
"""Append MultiStepLR while preserving every existing module and class body."""
import ast, hashlib, json, os, resource, signal, time
from pathlib import Path
R = Path(__file__).resolve().parent
P = R.parent/'linear-lr-v1/client-source-v1'
O = R/'client-source-v1'
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    start,cpu=time.monotonic(),time.process_time();assert not O.exists();O.mkdir()
    mraw=(P/'MANIFEST.json').read_bytes();assert pin(mraw)['sha256']=='8175316a3171a1eb49f51ef3a4e9acb8ad09e5b360c30fa3b067437aef0e6916'
    manifest=json.loads(mraw);assert len(manifest)==15
    cls=(R/'MULTISTEPLR_CLIENT_CLASS.v1.py').read_text();assert len(ast.parse(cls).body)==1 and ast.parse(cls).body[0].name=='MultiStepLR'
    new={};old_module=None;new_module=None;relations=[]
    for name,want in manifest.items():
        b=(P/'client/heptatorch'/name).read_bytes();assert pin(b)==want
        t=b.decode();ast.parse(t)
        if name=='optim/lr_scheduler.py':
            assert pin(b)['sha256']=='3e4dba3f4f4feb6c35a580891264c2b9ae95abc32458a6477afc4b8daee2b155';old_module=t
            edits=[('from functools import wraps\n','from functools import wraps\nfrom bisect import bisect_right\nfrom collections import Counter\n',1),
                   ('__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR"]','__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR"]',1)]
            for a,z,n in edits:assert t.count(a)==n;t=t.replace(a,z)
            t=t+'\n'+cls;candidate=t
            assert t.endswith('\n'+cls);rev=t[:-len('\n'+cls)]
            for a,z,n in reversed(edits):assert rev.count(z)==n;rev=rev.replace(z,a)
            assert rev.encode()==b
            before={x.name:ast.get_source_segment(old_module,x)for x in ast.parse(old_module).body if isinstance(x,(ast.ClassDef,ast.FunctionDef))}
            after={x.name:ast.get_source_segment(candidate,x)for x in ast.parse(candidate).body if isinstance(x,(ast.ClassDef,ast.FunctionDef))}
            assert all(after[k]==v for k,v in before.items()) and set(after)-set(before)=={'MultiStepLR'}
            relations.append(dict(path=name,original=pin(b),candidate=pin(t.encode()),complete_before=old_module,complete_after=candidate,edits=[dict(before=a,after=z,occurrences=n)for a,z,n in edits],exact_appended_body=cls,whole_forward_inverse_equal=True,all_existing_function_and_class_bodies_equal=sorted(before)))
            new_module=t
        out=t.encode();ast.parse(t);put(O/'client/heptatorch'/name,out);new[name]=pin(out)
    assert sum(new[k]!=manifest[k]for k in manifest)==1
    put(O/'MANIFEST.json',enc(new));put(O/'COMPLETE_CLIENT_RELATION.json',enc(dict(schema='heptatorch.multisteplr.client.source-relation.v1',parent_manifest=pin(mraw),relations=relations,all14_other_modules_equal=True,no_HIA_source_or_binary_changes=True,Counter_and_bisect_are_compatibility_container_operations=True,epoch_count_power_and_rate_multiply_are_native_HIA=True)))
    report=dict(schema='heptatorch.multisteplr.client.source-report.v1',status='PASS_SOURCE_ONLY',files=15,changed_files=['optim/lr_scheduler.py'],all_existing_bodies_equal=True,manifest=pin(enc(new)),scheduler=new['optim/lr_scheduler.py'],no_numeric_execution=True,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    assert report['CPU_seconds']<=10 and report['wall_seconds']<=15
    put(O/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
