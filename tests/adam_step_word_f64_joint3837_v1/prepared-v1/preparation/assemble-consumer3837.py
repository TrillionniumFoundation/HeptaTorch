"""Assemble the fixed F64 consumer successor without rewriting any original observer or comparator."""
import argparse,ast,hashlib,importlib.util,json,os,stat
from pathlib import Path
PARENT=dict(bytes=12145,sha256="fb0639e26cd2d3f9ea294dcc9b2536ef57822f2430835631f65112ca5d4e98a2")
REFERENCE=dict(bytes=2431594,sha256="58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc")
SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")
PROJECTED=dict(bytes=11431630,sha256="3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899")
NATIVE=dict(bytes=13361152,sha256="c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25")
PLAN=dict(bytes=59298,sha256="052e9d9cacf2187b60041ed54c56e03ed464a921bd3540c6dfe525dd41a62e1e")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("parent","draft","admission","admission-origin","output"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--admission-lock-sha256",required=True);a=p.parse_args();os.umask(0o022);inputs={}
 def read(q,want=None):
  q=Path(q);s=q.lstat();need(stat.S_ISREG(s.st_mode)and not q.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"whole regular0644 source "+str(q))
  b=q.read_bytes();need(ident(q.lstat())==ident(s),"stable source "+str(q));record=dict(**pin(b),physical=ident(s))
  if want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"whole expected source "+str(q))
  key=str(q.resolve())
  if key in inputs:need(inputs[key]==record,"unchanged source")
  inputs[key]=record;return b
 parent=a.parent.resolve(strict=True);draft=a.draft.resolve(strict=True);admission=a.admission.resolve(strict=True)
 lock=json.loads(read(parent/"source-lock.json",PARENT));parent_rows={r["path"]:{k:r[k]for k in("bytes","sha256")}for r in lock["files"]};parent_rows["source-lock.json"]=PARENT
 need(len(parent_rows)==72 and {q.relative_to(parent).as_posix()for q in parent.rglob("*")if q.is_file()}==set(parent_rows),"complete original72")
 parent_files={n:read(parent/n,w)for n,w in parent_rows.items()}
 B=load(parent/"source_gate.py","unchanged_parent_assembly_gate");parent_gate=B.check(parent,PARENT["sha256"]);need(parent_gate["files"]==72 and parent_gate["reference"]==REFERENCE,"complete parent source gate")
 admission_lock=read(admission/"source-lock.json");need(pin(admission_lock)["sha256"]==a.admission_lock_sha256,"fixed entire new admission index")
 ad=json.loads(admission_lock);ad_rows={r["path"]:{k:r[k]for k in("bytes","sha256")}for r in ad["files"]};ad_rows["source-lock.json"]=pin(admission_lock)
 need(len(ad_rows)==16 and {q.relative_to(admission).as_posix()for q in admission.rglob("*")if q.is_file()}==set(ad_rows),"entire16 admission sources")
 admission_files={n:read(admission/n,w)for n,w in ad_rows.items()}
 A=load(admission/"source_check.py","unchanged_new_admission_source_gate");ad_gate=A.validate(admission);need(ad_gate["files"]==16,"full new admission source gate")
 origin=json.loads(read(a.admission_origin));need(origin["source_lock"]==pin(admission_lock)and origin["admission"]==pin(admission_files["admission.py"]),"immutable source origin")
 files={"basis-consumer/"+n:b for n,b in parent_files.items()};files.update({"admission/"+n:b for n,b in admission_files.items()});edits={}
 for name in("run_native.py","run_pure.py","native_guard.py","pure_guard.py"):
  after=read(draft/"outer-draft"/name);record=read(draft/"inverses"/(name+".json"));edits[name]=B.inverse(parent_files[name],after,json.loads(record));files[name]=after;files["inverses/"+name+".json"]=record
 files["source_gate.py"]=read(draft/"outer-draft/source_gate.py")
 contract=dict(schema="heptatorch.f64-step16.joint3837.complete-consumer-contract.v1",parent_index=PARENT,reference=REFERENCE,source=SOURCE,projected_source=PROJECTED,native=NATIVE,plan=PLAN,units=31,external_call_sites=31560,products_per_side=66,processes=64,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,closed_packages={"basis-consumer":parent_rows,"admission":ad_rows},admission_origin=origin,reference_resampled=False,original_native22_unchanged=True,original_pure25_unchanged=True,original35_qualification_granted=False,full_PyTorch_rewrite_complete=False)
 files["frozen-contract.json"]=(json.dumps(contract,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 rows=[]
 for name,b in sorted(files.items()):
  if name.endswith(".py"):ast.parse(b)
  rows.append(dict(path=name,mode=0o644,**pin(b)))
 index=(json.dumps(dict(schema="heptatorch.f64-step16.joint3837.consumer-source-lock.v1",files=rows,native_execution_pending=True,pure_comparison_pending=True),sort_keys=True,indent=2,allow_nan=False)+"\n").encode();files["source-lock.json"]=index
 out=a.output;out.mkdir(parents=True,exist_ok=False);package=out/"package";package.mkdir()
 for name,b in sorted(files.items()):
  q=package/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open("xb")as f:f.write(b)
  q.chmod(0o644);need(read(q,pin(b))==b,"entire output materialization")
 S=load(package/"source_gate.py","whole_new_consumer_assembly_source_gate");result=S.check(package,pin(index)["sha256"])
 need(result["files"]==99 and result["original_native_files"]==22 and result["original_pure_files"]==25,"all99 closed consumer sources")
 for name,want in list(inputs.items()):read(Path(name),want)
 report=dict(schema="heptatorch.f64-step16.joint3837.consumer-assembly.v1",status="PASS_WHOLE_SOURCE_ASSEMBLY_ONLY",files=len(files),source_index=pin(index),original_parent_index=PARENT,admission_lock=pin(admission_lock),whole_outer_inverse_changes=edits,complete_source_check=result,inputs=inputs,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,pure_comparison_executed=False)
 (out/"assembly-report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n");(out/"assembly-report.json").chmod(0o644)
 print(json.dumps({k:report[k]for k in("status","files","source_index","admission_lock","whole_outer_inverse_changes")},sort_keys=True))
if __name__=="__main__":main()
