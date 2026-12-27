"""Verify immutable records and control inverses only; no source, compiler or native execution."""
import argparse,ast,hashlib,json,os,sys,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"nonsymlink absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 s=p.lstat();need(p.is_file()and all(getattr(a,k)==getattr(z,k)==getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable file")
 return b
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","socket.__new__","os.fork","os.forkpty"):raise RuntimeError("record-only verifier")
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B")
 here=Path(os.path.abspath(__file__)).parent;out=Path(os.path.abspath(a.output))
 need(not out.exists()and out!=here and here not in out.parents and out not in here.parents,"fresh separate output")
 out.mkdir(parents=True,exist_ok=False);sys.addaudithook(audit)
 R=dict(schema="r47.original318.operator-record-package-check.v2",status="STARTED",source_gate_executed=False,compiler_executed=False,native_executed=False,actual_cold=None,actual318=None)
 try:
  lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest identity");M=json.loads(mb)
  need(set(str(p.relative_to(here))for p in here.rglob("*")if p.is_file())==set(M["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete package membership")
  F={}
  for n,e in M["files"].items():
   need(not Path(n).is_absolute()and ".."not in Path(n).parts,"safe member");b=read(here/n);need(pin(b)==ident(e),"file "+n);F[n]=b
   if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec")
  X=json.loads(F["records/COMPLETE_CONTROL_FORWARD_REVERSE.json"]);Y=json.loads(F["records/INTERFACE_FORWARD_REVERSE.json"])
  mapping={"binding":"SOURCE_COLD_BINDING.py","preparer":"PREPARE_CONTROLS.py","operator_observer":"LOCAL_TASK_STAGE_ENTRY.py","operator_supervisor":"RUN_LOCAL_TASK.py"}
  need(set(X)==set(mapping),"all four whole inverses")
  for name,r in X.items():
   b,a=r["whole_before_utf8"].encode(),r["whole_after_utf8"].encode()
   need(pin(b)==ident(r["before"])and pin(a)==ident(r["after"])and a==F[mapping[name]],"whole before/after")
   need(r["forward"]==dict(remove_complete_utf8=b.decode(),insert_complete_utf8=a.decode())and r["reverse"]==dict(remove_complete_utf8=a.decode(),insert_complete_utf8=b.decode()),"whole forward/reverse")
  need(set(Y["files"])=={"GENERIC_SOURCE_CHAIN.py","SOURCE_COLD_BINDING.py"},"explicit two-file correction")
  for name,r in Y["files"].items():
   b,a=r["whole_before_utf8"].encode(),r["whole_after_utf8"].encode();need(pin(b)==ident(r["before"])and pin(a)==ident(r["after"])and a==F[name],"corrected identities");v=b
   for e in r["changes"]:
    x,y=e["before"].encode(),e["after"].encode();need(v.count(x)==1,"unique forward");v=v.replace(x,y,1)
   need(v==a,"correction forward")
   for e in reversed(r["changes"]):
    x,y=e["before"].encode(),e["after"].encode();need(v.count(y)==1,"unique reverse");v=v.replace(y,x,1)
   need(v==b,"correction reverse")
  S1=json.loads(F["records/ACTUAL_STATIC_V1.json"]);S2=json.loads(F["records/ACTUAL_STATIC_V2.json"])
  need(pin(F["records/ACTUAL_STATIC_V1.json"])==ident(Y["old_static_report"])and pin(F["records/COMPLETE_CONTROL_FORWARD_REVERSE.json"])==ident(S2["complete_inverse"]),"actual record linkage")
  old=json.loads(F["records/COMPLETE_CONTROL_FORWARD_REVERSE.json"]);b=Y["files"]["SOURCE_COLD_BINDING.py"]["whole_before_utf8"]
  old["binding"]["after"]=pin(b.encode());old["binding"]["whole_after_utf8"]=b;old["binding"]["forward"]["insert_complete_utf8"]=b;old["binding"]["reverse"]["remove_complete_utf8"]=b
  need(pin(enc(old))==ident(S1["complete_inverse"]),"exact reconstruction of previous inverse")
  for S in(S1,S2):need(S["status"]=="PASS_PYTHON_INTERFACES_ORIGINAL_RECORD_CHECK_AND_PENDING_REJECTION_ONLY"and S["actual318"]is None and S["actual_new_cold"]is None and S["actual_final_generic_source"]is None,"limited historical scope")
  need(S2["source_runtime_gate_executed"]is False and len(S2["nested_parent_count_selection"]["negative_cases"])==6,"recorded correction scope")
  G=types.ModuleType("generic");exec(compile(F["GENERIC_SOURCE_CHAIN.py"],"GENERIC_SOURCE_CHAIN.py","exec"),G.__dict__)
  need(G.APPLY==pin(F["records/PUBLISHED_GENERIC_APPLY.py"])=={"bytes":14403,"sha256":"d2dc986a480b4ad1c2798fd434b0c1b5fc77ed123a5fb9c9a22a66fe87674bcc"},"published generic identity")
  originals=json.loads(F["records/ORIGINAL_OPERATOR_FILES.json"]);table={}
  for r in originals["files"]:
   b=r["whole_utf8"].encode();need(r["path"]not in table and pin(b)==ident(r),"original record byte identity");table[r["path"]]=b
  def recorded(e):
   need(e["path"]in table,"explicit original-path map");b=table[e["path"]];need(pin(b)==ident(e),"mapped original bytes");return b
  V=types.ModuleType("operator");exec(compile(F["OPERATOR_RECORDS.py"],"OPERATOR_RECORDS.py","exec"),V.__dict__)
  E=json.loads(F["records/ORIGINAL_OPERATOR_EXPECTATION.json"]);fact=V.verify(recorded,E["declaration"],E["expected"])
  need(fact["actual_exit_code"]==1 and fact["original_task_passed"]is False,"old source failure preserved")
  rejected=[]
  for name,key,value in(("timeout","timeout_seconds",600),("memory","memory_max_bytes",4294967296),("env","env",{}),("exit","exit_code",0),("cwd","cwd","/home/qq")):
   expected=dict(E["expected"]);expected[key]=value
   try:V.verify(recorded,E["declaration"],expected)
   except(ValueError,AssertionError):rejected.append(name)
   else:raise ValueError("record rejection missing "+name)
  CI=json.loads(F["records/OLD_NUMERIC_CI_DIAGNOSIS.json"])
  for name,r in CI["selected"].items():need(pin(r["whole_utf8"].encode())==ident(r["pin"]),"old CI bytes "+name)
  CR=json.loads(CI["selected"]["FINAL_REPORT.json"]["whole_utf8"])
  need(CR["identity"]["commit"]=="caef5914632c0fb7a917766946ca822a60d7b7fe"and CR["status"]=="FAIL_NEW_CI_HALF_VIEW_PREPARATION_OR_STATIC","old CI failed at original head")
  need("unit exceeds pinned functions"in CI["selected"]["receipts/halfview-source/stderr.log"]["whole_utf8"],"old capacity failure")
  R.update(status="PASS_PRESERVED_RECORDS_AND_CONTROL_INVERSES_ONLY",package_files=len(F)+2,package_bytes=sum(map(len,F.values()))+len(mb)+len(read(here/"LOCK.json")),
   whole_control_inverses=4,interface_revised_files=2,original_failed_source_record=fact,record_rejections=rejected,
   original_host_paths_accessed=False,historical_qualification_transferred=False,
   old_CI=dict(run_id=CI["run_id"],artifact_id=CI["artifact_id"],status=CR["status"],archive_retained_on_host=CI["archive"],member_index_retained_on_host=CI["all_members"]),
   recorded_count_checks=S2["nested_parent_count_selection"],recorded_complete_envelope_parser_calls=S2["full_envelope_parser_calls"])
 except BaseException as e:R.update(status="FAIL_OPERATOR_RECORD_CHECK",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
 b=enc(R);p=out/"REPORT.json"
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"report readback");print(json.dumps(dict(status=R["status"],report=dict(path=str(p),**pin(b))),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
