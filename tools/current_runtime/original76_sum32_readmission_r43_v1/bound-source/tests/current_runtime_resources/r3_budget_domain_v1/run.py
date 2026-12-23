#!/usr/bin/env python3
"""Execute the fixed R3 source bridge; no HIA image or Torch process is run."""
import argparse,hashlib,importlib.util,json,os,re,stat,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def stable(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary single-link input");ph={k:str(getattr(s,k))for k in FIELDS};raw=f.read()
  need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS},"descriptor unchanged")
 need(ph=={k:str(getattr(p.lstat(),k))for k in FIELDS},"path unchanged")
 return raw,dict(bytes=len(raw),sha256=sha(raw),physical=ph)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--runtime",required=True,type=Path);p.add_argument("--output",required=True,type=Path);p.add_argument("--inputs-sha256",required=True);a=p.parse_args()
 out=a.output;need(out.is_absolute()and not out.exists(),"fresh absolute output");out.mkdir()
 report=dict(status="FAIL_R3_SOURCE_DOMAIN",native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False)
 try:
  need(not sys.flags.optimize,"assertions enabled");ir,ip=stable(ROOT/"INPUTS.json");need(sha(ir)==a.inputs_sha256,"explicit original input index")
  index=json.loads(ir);accepted={};contents={}
  for rel,want in index["files"].items():
   raw,got=stable(ROOT/rel);need({k:got[k]for k in("bytes","sha256")}==want,"entire proof file "+rel);accepted[rel]=got;contents[rel]=raw
  raw,runtime=stable(a.runtime);need(runtime["bytes"]==13055669 and runtime["sha256"]=="891aff8766f2bf9d65f8db2fd2fc09a1013a2b74b34c18cff93b007e8d504782","complete actual runtime")
  pairs=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S));parsed={m[1].decode():m[0]for m in pairs};need(len(pairs)==len(parsed)==3950,"all complete native functions")
  spec=importlib.util.spec_from_file_location("r3_exact_source_domain",ROOT/"domain.py");D=importlib.util.module_from_spec(spec);sys.modules[spec.name]=D
  exec(compile(contents["domain.py"],str(ROOT/"domain.py"),"exec",dont_inherit=True,optimize=0),D.__dict__)
  budget=json.loads(contents["original-budget.json"]);proof=D.source_proof(parsed,budget)
  controls=[]
  for name in("typed_descriptor","storage_capacity","incoming_mark_preserve_targets","native_incoming_mark_merge_preserve_targets","gradient_parent_at","tensor_dtype"):
   mutated=dict(parsed);old=mutated[name];changed=re.sub(rb'\{"value":([0-9]+)\}',lambda m:b'{"value":'+str((int(m[1])+1)&((1<<64)-1)).encode()+b'}',old,count=1)
   need(changed!=old,"actual whole-function negative control changes source");mutated[name]=changed
   try:D.source_proof(mutated,budget)
   except ValueError as e:controls.append(dict(function=name,rejected=True,error=str(e),before_sha256=sha(old),after_sha256=sha(changed)))
   else:raise ValueError("changed complete source accepted "+name)
  for rel,got in accepted.items():need(stable(ROOT/rel)[1]==got,"whole proof input plus nine fields unchanged "+rel)
  need(stable(a.runtime)[1]==runtime and stable(ROOT/"INPUTS.json")[1]==ip,"whole runtime and input index unchanged")
  report.update(status="PASS_R3_ORIGINAL_ALLOCATION_SOURCE_DOMAIN",proof=proof,negative_controls=controls,accepted_inputs=accepted,runtime=runtime,source_count=3950,all_complete_bytes_and_nine_fields_unchanged=True)
 except BaseException as e:report.update(error=repr(e),traceback=traceback.format_exc())
 data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();f=out/"REPORT.json";f.write_bytes(data);need(f.read_bytes()==data,"whole report readback")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(f),bytes=len(data),sha256=sha(data)),error=report.get("error")),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_R3_ORIGINAL_ALLOCATION_SOURCE_DOMAIN"else 1
if __name__=="__main__":raise SystemExit(main())
