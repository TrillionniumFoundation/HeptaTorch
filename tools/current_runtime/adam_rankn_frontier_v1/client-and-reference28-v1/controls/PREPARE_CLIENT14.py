#!/usr/bin/env python3
"""Prepare one isolated F32 rank-0..64 Adam client; no runtime is executed."""
import argparse,ast,hashlib,json,os,resource,signal,time,traceback
from pathlib import Path
PLAN_SHA="76c4b26b4f129de38487524af0ce5eb78c89ad5048c8b9375999cd99315a7933"
EDITS=[
 ("This interface exposes CPU F32 rank-0..4 parameters with scalar","This interface exposes CPU F32 rank-0..64 parameters with scalar"),
 ("        if len(metadata.shape) > 4:\n            raise NotImplementedError(\"native Adam currently exposes rank-0..4 parameters\")","        if len(metadata.shape) > 64:\n            raise NotImplementedError(\"native Adam currently exposes rank-0..64 parameters\")")]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("client","plan","output"):p.add_argument("--"+k,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time()
 report=dict(schema="heptatorch.adam-rankn.client-preparation.v1",status="FAIL",native_execution=False,Torch_executed=False,HIA_VM_executed=False,new_qualification=False,activated=False,whole_client_files=14,changed_files=["optim.py"],unchanged_files=13,rank_limit=64,dtype="F32",source_hia_required_before_native_application=True,input_bindings=[])
 try:
  raw=a.plan.read_bytes();need(pin(raw)["sha256"]==PLAN_SHA,"whole original client14 plan");spec=json.loads(raw);pins=spec["client_pins"]
  need(len(pins)==14 and {str(x.relative_to(a.client))for x in a.client.rglob("*.py")}==set(pins),"complete14 Python source population")
  texts={};original={}
  for name,want in sorted(pins.items()):
   src=a.client/name;need(src.is_file()and not src.is_symlink(),"regular original source");st=physical(src);b=src.read_bytes();need(physical(src)==st and [len(b),pin(b)["sha256"]]==want,"whole stable original source "+name)
   texts[name]=b;original[name]=dict(path=str(src),physical=st,content=pin(b))
  before=texts["optim.py"].decode("utf-8");after=before
  for old,new in EDITS:need(after.count(old)==1,"unique full literal edit");after=after.replace(old,new)
  restored=after
  for old,new in reversed(EDITS):need(restored.count(new)==1,"unique inverse edit");restored=restored.replace(new,old)
  need(restored==before,"whole optim reverse")
  bt,at=ast.parse(before),ast.parse(after)
  bc=next(x for x in bt.body if isinstance(x,ast.ClassDef)and x.name=="Adam");ac=next(x for x in at.body if isinstance(x,ast.ClassDef)and x.name=="Adam")
  bm=next(x for x in bc.body if isinstance(x,ast.FunctionDef)and x.name=="_parameter");am=next(x for x in ac.body if isinstance(x,ast.FunctionDef)and x.name=="_parameter")
  for i,x in enumerate(ac.body):
   if x is am:ac.body[i]=bm
  ac.body[0]=bc.body[0]
  need(ast.dump(bt,include_attributes=False)==ast.dump(at,include_attributes=False),"whole AST outside Adam doc and _parameter identical")
  texts["optim.py"]=after.encode()
  target=a.output/"client"/"heptatorch";target.mkdir(parents=True)
  outputs={}
  for name,b in sorted(texts.items()):
   compile(b,str(target/name),"exec",dont_inherit=True)
   (target/name).write_bytes(b);need((target/name).read_bytes()==b,"complete output readback");outputs[name]=pin(b)
  relation=dict(schema="heptatorch.adam-rankn.complete-client-source-inverse.v1",parent_plan=pin(raw),edits=[dict(before=x,after=y)for x,y in EDITS],whole_optim_before=before,whole_optim_after=after,before=pin(before.encode()),after=pin(after.encode()),complete_parameter_before=ast.get_source_segment(before,bm),complete_parameter_after=ast.get_source_segment(after,am),other13_files_byte_equal=sorted(x for x in texts if x!="optim.py"),whole_ast_except_doc_and_parameter_equal=True,activation=False,required_hia_modes=[5,6],protocol_preserved="HTOPT067 version word 1; opcodes71..79")
  rr=enc(relation);(a.output/"COMPLETE_CLIENT_RELATION.json").write_bytes(rr)
  (a.output/"CLIENT14_MANIFEST.json").write_bytes(enc(outputs))
  for name,entry in original.items():need(physical(Path(entry["path"]))==entry["physical"]and pin(Path(entry["path"]).read_bytes())==entry["content"],"whole original before-after "+name)
  need(a.plan.read_bytes()==raw,"original plan unchanged")
  report.update(status="PASS_ISOLATED_CLIENT14_SOURCE_ONLY",input_bindings=original,output_files=outputs,complete_relation=pin(rr),original_plan=pin(raw))
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,outer=20,AS=268435456,nice=19))
 if report["status"].startswith("PASS_")and(report["CPU_seconds"]>10 or report["wall_seconds"]>15):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
 rr=enc(report);(a.output/"REPORT.json").write_bytes(rr);print(json.dumps(dict(status=report["status"],report=pin(rr),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"))),flush=True)
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
