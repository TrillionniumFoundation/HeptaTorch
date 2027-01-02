#!/usr/bin/env python3
"""Append native LinearLR transport while preserving the complete prior client."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent
PARENT=R.parent/'exponential-lr-v1/client-source-v2'
MANIFEST_PIN=(2891,'aa4fc5560669b99a3d8e852601396be63366edb6f40b6c2a3d3d124a2d36101b')
CLASS=R/'LINEARLR_CLIENT_CLASS.v1.py'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);os.nice(max(0,19-os.nice(0)));cpu,start=time.process_time(),time.monotonic()
 out=R/'client-source-v1';assert not out.exists();out.mkdir();mb=(PARENT/'MANIFEST.json').read_bytes();assert(len(mb),hashlib.sha256(mb).hexdigest())==MANIFEST_PIN;m=json.loads(mb);assert len(m)==15
 old={}
 for n,p in m.items():
  b=(PARENT/'client/heptatorch'/n).read_bytes();assert pin(b)==p;old[n]=b
 assert set(p.relative_to(PARENT/'client/heptatorch').as_posix()for p in(PARENT/'client/heptatorch').rglob('*')if p.is_file())==set(old)
 cb=CLASS.read_bytes();ast.parse(cb);before=old['optim/lr_scheduler.py'];a=b'__all__ = ["LRScheduler", "StepLR", "ExponentialLR"]';b=b'__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR"]';assert before.count(a)==1
 after=before.replace(a,b)+b'\n'+cb;tree=ast.parse(after);oldtree=ast.parse(before);olddefs={n.name:ast.get_source_segment(before.decode(),n)for n in oldtree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))};newdefs={n.name:ast.get_source_segment(after.decode(),n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 assert set(newdefs)==set(olddefs)|{'LinearLR'}
 for name,body in olddefs.items():assert newdefs[name]==body,name
 node=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=='LinearLR')
 for n in node.body:
  if isinstance(n,ast.FunctionDef)and n.name in('get_lr','_get_closed_form_lr','__init__'):assert not any(isinstance(x,ast.BinOp)for x in ast.walk(n)),n.name
 inverse=after[:-(len(cb)+1)].replace(b,a);assert inverse==before
 data=dict(old);data['optim/lr_scheduler.py']=after
 for n,value in data.items():write(out/'client/heptatorch'/n,value)
 manifest={n:pin(v)for n,v in data.items()};write(out/'MANIFEST.json',enc(manifest));assert all((out/'client/heptatorch'/n).read_bytes()==value for n,value in data.items())
 relation=dict(schema='heptatorch.linearlr.complete-client-inverse.v1',old_manifest=json.loads(mb),new_manifest=manifest,old_complete_scheduler=before.decode(),new_complete_scheduler=after.decode(),edits=[dict(before=a.decode(),after=b.decode(),occurrences=1),dict(append='\n'+cb.decode())],whole_inverse_equal=True,all_prior_module_classes_and_functions_byte_identical=True,other14_files_byte_identical=True,shared_LRScheduler_StepLR_ExponentialLR_unchanged=True,all_optimizer_classes_unchanged=True,arithmetic_and_epoch_counter_execution='HIA61131 versions3/2; client only validation/object/transport',existing_initial_lr_order_repair_preserved=True)
 write(out/'COMPLETE_CLIENT_RELATION.json',enc(relation));assert CLASS.read_bytes()==cb and(PARENT/'MANIFEST.json').read_bytes()==mb and all((PARENT/'client/heptatorch'/n).read_bytes()==v for n,v in old.items())
 report=dict(schema='heptatorch.linearlr.client-source.v1',status='PASS_SOURCE_ONLY',parent_manifest=pin(mb),class_source=pin(cb),manifest=pin(enc(manifest)),changed=['optim/lr_scheduler.py'],client_files=15,whole_source_before_after_equal=True,whole_inverse_equal=True,old_definitions=len(olddefs),native_Torch_VM_execution=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=256<<20));assert report['CPU_seconds']<=10 and report['wall_seconds']<=15;write(out/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
