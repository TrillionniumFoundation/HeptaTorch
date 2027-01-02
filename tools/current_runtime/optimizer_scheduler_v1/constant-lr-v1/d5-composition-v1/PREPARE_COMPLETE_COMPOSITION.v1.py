#!/usr/bin/env python3
"""Prepare exact three-body ConstantLR-on-D5 source and the tested D5 client16."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175');W=B/'owner/optimizer-scheduler-v1';C=W/'constant-lr-v1';D=C/'d5-composition-v1'
P=Path('/tmp/heptatorch-precision-f32-sum-order-v1/complete113-v1')
CP=B/'root-integrated-runtime-v5/multistep-client16-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def fixed(p,n,sha):
    b=p.read_bytes();assert(len(b),pin(b)['sha256'])==(n,sha),(str(p),pin(b));return b
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def derive(p,want,out,edits):
    raw=fixed(p,*want);text=raw.decode()
    for old,new,n in edits:assert text.count(old)==n,(old,text.count(old));text=text.replace(old,new)
    rev=text
    for old,new,n in reversed(edits):assert rev.count(new)==n,(new,rev.count(new));rev=rev.replace(new,old)
    assert rev.encode()==raw;ast.parse(text);put(out,text.encode())
    return dict(before_path=str(p),before=pin(raw),after_path=str(out),after=pin(text.encode()),complete_before=raw.decode(),complete_after=text,edits=[dict(before=x,after=y,occurrences=n)for x,y,n in edits],whole_inverse_equal=True)
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
    profile=fixed(P/'package/PROFILE.json',77803,'11d4ba5de88f55bfb9cb208a2e3c9176a2131bfbd321e116a44765b85312b35e')
    entry=fixed(P/'ENTRY.py',11421,'9854f5444f7fb3a213892d24676b6158e1833f593efef376f834f6c821a9d52e')
    runtime=fixed(P/'package/source82/tools/current_runtime/source/runtime.hepta',16212284,'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2')
    old=(C/'CONSTRUCT_CONSTANT113.v1.py').read_text();edits=[]
    for key,body in [('PARENT_PROFILE',profile),('PARENT_ENTRY',entry),('PARENT_RUNTIME',runtime)]:
        line=next(x for x in old.splitlines()if x.startswith(key+' = '));v=pin(body);edits.append((line,key+' = '+repr({k:v[k]for k in('bytes','sha256')}),1))
    edits.extend([
      ('Apply only three whole ConstantLR bodies to the fixed LinearLR complete113.','Apply only three whole ConstantLR bodies to fixed D5 e5b9115d complete113.',1),
      ("NAME = 'current4668-native-constantlr-v1'","NAME = 'current4668-native-constantlr-on-d5-v1'",1),
      ('heptatorch.constantlr.complete113-source.v1','heptatorch.constantlr.d5-composition.complete113-source.v1',1),
      ('heptatorch.constantlr.three-body-complete113.v1','heptatorch.constantlr.d5-three-body-complete113.v1',1),
      ('heptatorch.constantlr.complete-source-inverses.v1','heptatorch.constantlr.d5-complete-source-inverses.v1',1),
      ('PASS_COMPLETE113_CONSTANTLR_SOURCE_ONLY','PASS_COMPLETE113_CONSTANTLR_ON_D5_SOURCE_ONLY',1)])
    source=derive(C/'CONSTRUCT_CONSTANT113.v1.py',(13698,'d345fe925e1822b9a818fbc6b34c277b5e8e2663bd668426768df59ce3640d2b'),D/'CONSTRUCT_CONSTANT_D5_113.v1.py',edits)
    outer=derive(C/'RUN_SOURCE_ONCE.v1.py',(3057,'4c397c47b134b3238eb06ff83c8a0989cc5de3309d3fe5c09bfadcbaf1a4a54a'),D/'RUN_SOURCE_ONCE.v1.py',[
      ('OUT=ROOT/"constant-lr-v1/source-process-v1"','OUT=ROOT/"constant-lr-v1/d5-composition-v1/source-process-v1"',1),
      ('constant-lr-v1/CONSTRUCT_CONSTANT113.v1.py','constant-lr-v1/d5-composition-v1/CONSTRUCT_CONSTANT_D5_113.v1.py',2),
      ('/tmp/heptatorch-constant-linear-parent-v1/readback/restored/source-recovery-v2/result/package',str(P/'package'),1),
      ('/tmp/heptatorch-constant-linear-parent-v1/readback/restored/source-recovery-v2/result/ENTRY.py',str(P/'ENTRY.py'),1),
      ('/tmp/heptatorch-owner-constant-source-v1/result','/tmp/heptatorch-owner-constant-on-d5-source-v1/result',1)])
    put(D/'COMPLETE_CONTROL_RELATION.json',enc(dict(schema='heptatorch.constantlr.d5-composition.controls.v1',source=source,outer=outer,only_identity_and_schema_changes=True,original_source_algorithm_and_limits_unchanged=True,source_not_executed_yet=True)))
    pmraw=fixed(CP/'MANIFEST.json',3088,'68d76949fc233796ce469681e3a5e05a69d043325872f9a1cba11d8329838ced');pm=json.loads(pmraw)
    assert len(pm)==16 and set(pm)=={p.relative_to(CP/'client/heptatorch').as_posix()for p in(CP/'client/heptatorch').rglob('*.py')}
    old=fixed(CP/'client/heptatorch/optim/lr_scheduler.py',17091,'947c9e0ed84abaadeef3e67768c86f3d4b49c1e7a8891ebd8e369bb96ff6af68')
    new=fixed(C/'client-source-v1/client/heptatorch/optim/lr_scheduler.py',20406,'62180b5640d1b019ff25f629d6e27392afc7a2a984728443dd86932a45441e6a')
    before='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR"]'
    after='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR", "ConstantLR"]'
    text=old.decode();assert text.count(before)==1;prefix=text.replace(before,after);assert new.decode().startswith(prefix)
    tail=new.decode()[len(prefix):];assert tail.startswith('\nclass ConstantLR(')
    assert (new.decode()[:-len(tail)].replace(after,before)).encode()==old
    prior={n.name:ast.get_source_segment(old.decode(),n)for n in ast.parse(old).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
    current={n.name:ast.get_source_segment(new.decode(),n)for n in ast.parse(new).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
    assert set(current)==set(prior)|{'ConstantLR'} and all(current[k]==v for k,v in prior.items())
    output=D/'client16-v1';manifest={}
    for name,want in sorted(pm.items()):
        p=CP/'client/heptatorch'/name;raw=p.read_bytes();assert pin(raw)==want
        candidate=new if name=='optim/lr_scheduler.py'else raw;compile(candidate,str(output/'client/heptatorch'/name),'exec');put(output/'client/heptatorch'/name,candidate);manifest[name]=pin(candidate)
    assert sum(manifest[k]!=pm[k]for k in pm)==1
    put(output/'MANIFEST.json',enc(manifest))
    relation=dict(schema='heptatorch.constantlr.d5-client16-whole-module-inverse.v1',parent_manifest=dict(path=str(CP/'MANIFEST.json'),content=pin(pmraw)),parent_tested_D5_native24_session=66884,old_scheduler=dict(content=pin(old),source=old.decode()),candidate_scheduler=dict(content=pin(new),source=new.decode()),exact_edit=dict(before=before,after=after),whole_added_class=tail,whole_inverse_equal=True,all_original_classes_functions_unchanged=sorted(prior),other15_files_byte_identical={k:v for k,v in pm.items()if k!='optim/lr_scheduler.py'},candidate_manifest=pin(enc(manifest)),new_native_application_executed=False)
    put(output/'COMPLETE_CLIENT_RELATION.json',enc(relation))
    report=dict(schema='heptatorch.constantlr.d5-composition.actual-preparation.v1',status='PASS_COMPLETE_CONTROL_INVERSES_AND_CLIENT16',source_constructor=source['after'],source_outer=outer['after'],parent_profile=pin(profile),parent_runtime=pin(runtime),client_manifest=pin(enc(manifest)),client_files=16,other15_files_byte_identical=True,source_gate_executed=False,native_executed=False,Torch_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456))
    put(D/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
