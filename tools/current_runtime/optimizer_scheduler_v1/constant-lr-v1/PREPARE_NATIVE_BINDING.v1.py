#!/usr/bin/env python3
"""Bind the new ConstantLR source113 and completed native65 without executing it."""
import ast,hashlib,json
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
W=B/'owner/optimizer-scheduler-v1'
P=W/'linear-lr-v1/binding-controls-v1'
C=W/'constant-lr-v1'
O=C/'binding-controls-v1'
S=Path('/tmp/heptatorch-owner-constant-source-v1/result/package')
N=Path('/tmp/heptatorch-owner-constant-native-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def main():
    original=(P/'READ_COMPLETE_NATIVE_BINDING.v1.py').read_bytes();t=original.decode();assert(len(original),pin(original)['sha256'])==(12145,'13188edc0ba035098b3b7a1dffc5ada6658b800b7d1428a48f0b7924a398b067')
    edits=[]
    def change(x,y):
        nonlocal t
        assert t.count(x)==1,(x,t.count(x));t=t.replace(x,y);edits.append(dict(before=x,after=y,count=1))
    change('Read completed d4a09509 LinearLR source113/native65 in full; no execution or new qualification.','Read completed f60f7cb6 ConstantLR source113/native65 in full; no execution or new qualification.')
    for name,p in [('PROFILE_PIN',S/'PROFILE.json'),('RUNTIME_PIN',S/'source82/tools/current_runtime/source/runtime.hepta'),('BUILD_PIN',N/'cold/build.json'),('IMAGE_PIN',N/'cold/heptatorch'),('NATIVE_REPORT_PIN',N/'REPORT.json')]:
        old=next(x for x in t.splitlines()if x.startswith(name+'='));b=p.read_bytes();change(old,name+'='+repr((len(b),pin(b)['sha256'])))
    change('COUNTS=dict(functions=4668,blocks=45281,instructions=214915,units_planned=64)','COUNTS=dict(functions=4668,blocks=45295,instructions=214986,units_planned=64)')
    inverse=t
    for e in reversed(edits):assert inverse.count(e['after'])==1;inverse=inverse.replace(e['after'],e['before'])
    assert inverse.encode()==original;ast.parse(t)
    a,b=ast.parse(original.decode()),ast.parse(t)
    old={n.name:ast.get_source_segment(original.decode(),n)for n in a.body if isinstance(n,ast.FunctionDef)}
    new={n.name:ast.get_source_segment(t,n)for n in b.body if isinstance(n,ast.FunctionDef)}
    assert old==new
    O.mkdir(exist_ok=False);put(O/'READ_COMPLETE_NATIVE_BINDING.v1.py',t.encode())
    helper=(P/'PROC_EXIT_NATIVE_HELPERS.v2.py').read_bytes();assert(len(helper),pin(helper)['sha256'])==(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13');put(O/'PROC_EXIT_NATIVE_HELPERS.v2.py',helper)
    r=dict(schema='heptatorch.constantlr.complete-native-binding-control-inverse.v1',status='PASS_PURE_SOURCE_RELATION',before=pin(original),after=pin(t.encode()),complete_original=original.decode(),complete_candidate=t,edits=edits,all_complete_functions_unchanged=sorted(old),whole_inverse_equal=True,no_native_execution=True)
    put(O/'COMPLETE_BINDING_RELATION.json',(json.dumps(r,sort_keys=True,indent=2)+'\n').encode());print(json.dumps(dict(status='PASS_PURE_BINDING_CONTROL_PREPARATION',reader=pin(t.encode()),helper=pin(helper),edits=len(edits))))
if __name__=='__main__':main()
