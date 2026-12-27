"""Recompute the exact leaf source inverse and original receipt; record verification only."""
import argparse,ast,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
CACHE={};INPUTS={}
def read(e):
 path=e["path"];p=Path(path)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary path")
 if path in CACHE:
  b=CACHE[path];need(pin(b)=={k:e[k]for k in("bytes","sha256")},"same path exact identity");return b
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular file");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full bytes")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"full expected bytes "+path)
 CACHE[path]=b;INPUTS[path]=dict(path=path,**pin(b));return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def mod(e,name):
 b=read(e);ast.parse(b,e["path"]);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.","os.exec","os.spawn")):raise PermissionError("record verifier cannot launch subprocess/native/network")
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--controls",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python -I -S -B")
 controls=a.controls.absolute();out=a.output.absolute();need(not out.exists(),"fresh separate output")
 manifest=json.loads((controls/"CONTROL_MANIFEST.json").read_bytes())
 need(manifest["schema"]=="r47.post-generic.leaf-record-controls.v1","complete control manifest")
 for n,e in manifest["files"].items():read(dict(path=str(controls/n),**e))
 q=json.loads(read(dict(path=str(controls/"LEAF_BINDING.json"),**manifest["files"]["LEAF_BINDING.json"])))
 M=mod(dict(path=str(controls/"LEAF_SOURCE_LAYER.py"),**manifest["files"]["LEAF_SOURCE_LAYER.py"]),"_leaf_layer_record_module")
 I=json.loads(read(q["index"]));groups={g:{n:read(e)for n,e in I[g].items()}for g in M.GROUPS}
 B=mod(I["source82"][M.BP],"_original_complete_source_builder")
 sys.addaudithook(audit)
 started=time.time_ns();parent,restored,fact=M.restore(read,q,I,groups,B)
 need({n:pin(b)for n,b in restored["source82"].items()}=={n:{k:e[k]for k in("bytes","sha256")}for n,e in parent["source82"].items()},"final complete generic restore")
 GC=mod(dict(path=str(controls/"RESTORED_GENERIC_CONTRACT.py"),**manifest["files"]["RESTORED_GENERIC_CONTRACT.py"]),"_restored_original_generic_contract")
 gq=json.loads(read(dict(path=str(controls/"RESTORED_GENERIC_BINDING.json"),**manifest["files"]["RESTORED_GENERIC_BINDING.json"])))
 original_contract=GC.verify(read,gq,parent,restored,B)
 tool_rereads={}
 for name,row in gq["original_tool_read_rebindings"].items():
  earlier=read(row["to"]);CACHE.pop(row["to"]["path"]);later=read(row["to"])
  need(earlier==later,"complete relocated original tool read-after equality")
  tool_rereads[name]=dict(original=row["from"],physical=row["to"],whole_read_after_unchanged=True)
 OR=mod(q["operator_verifier"],"_leaf_operator_negative_controls")
 negatives={}
 bad=json.loads(json.dumps(q["expected_source"]));bad["supervisor_environment"]["SHLVL"]="unrecorded"
 bad2=json.loads(json.dumps(q["expected_source"]));bad2["env"]["PYTHONHASHSEED"]="17"
 for name,e in(("different_supervisor_environment",bad),("different_source_child_environment",bad2)):
  try:OR.verify(read,dict(receipt=q["receipt"],observer=q["observer"]),e)
  except ValueError as error:negatives[name]=dict(rejected=True,error=str(error))
  else:raise ValueError("accepted modified actual environment "+name)
 old=mod(dict(path=str(controls/"ORIGINAL_OPERATOR_RECORDS.py"),**manifest["files"]["ORIGINAL_OPERATOR_RECORDS.py"]),"_unchanged_original_operator")
 try:old.verify(read,dict(receipt=q["receipt"],observer=q["observer"]),q["expected_source"])
 except ValueError as error:negatives["original_fixed_four_environment_rejects_new_actual"]=dict(rejected=True,error=str(error))
 else:raise ValueError("original strict four-field branch unexpectedly accepted inherited environment")
 inv=json.loads(read(dict(path=str(controls/"OPERATOR_RECORDS_INVERSE.json"),**manifest["files"]["OPERATOR_RECORDS_INVERSE.json"])))
 before=inv["whole_before_utf8"].encode();after=inv["whole_after_utf8"].encode()
 need(before==read(dict(path=str(controls/"ORIGINAL_OPERATOR_RECORDS.py"),**manifest["files"]["ORIGINAL_OPERATOR_RECORDS.py"]))and after==read(q["operator_verifier"]),"complete original and new verifier bytes")
 forward=before
 for e in inv["exact_edits"]:
  x,y=e["before"].encode(),e["after"].encode();need(forward.count(x)==1,"unique verifier edit");forward=forward.replace(x,y,1)
 need(forward==after,"whole verifier forward")
 for e in reversed(inv["exact_edits"]):
  x,y=e["before"].encode(),e["after"].encode();need(forward.count(y)==1,"unique verifier reverse");forward=forward.replace(y,x,1)
 need(forward==before,"whole verifier reverse")
 out.mkdir(parents=True)
 report=dict(schema="r47.post-generic.leaf-record-cli.v1",status="PASS_COMPLETE_LEAF_AND_ORIGINAL_GENERIC_RECORDS_ONLY",fact=fact,restored_generic_contract=original_contract,original_tools_read_after_unchanged=tool_rereads,negative_controls=negatives,original_verifier_forward_reverse=True,all_read_inputs=list(INPUTS.values()),read_input_count=len(INPUTS),read_input_bytes=sum(e["bytes"]for e in INPUTS.values()),elapsed_seconds=(time.time_ns()-started)/1e9,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_capacity_source=None,actual_cold=None,actual_native=None,original318_started=False)
 p=put(out/"REPORT.json",report);h=put(out/"HANDOFF.json",dict(schema=report["schema"],status=report["status"],report=p,parent_index=q["parent_index"],leaf_index=q["index"],actual_capacity_source=None,actual_cold=None,actual_native=None))
 print(json.dumps(dict(status=report["status"],handoff=h,report=p),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":
 try:raise SystemExit(main())
 except Exception:
  traceback.print_exc();raise
