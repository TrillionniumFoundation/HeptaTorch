"""Read the unchanged original complete65 verifier and measure all32 getters in all64 existing objects; execute no native code."""
import argparse,ast,hashlib,json,os,resource,stat,struct,sys,time,traceback,types
from pathlib import Path
WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=e;return b

def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
def module(e,name):
 raw=read(e);ast.parse(raw);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 out=Path(a.output);assert out.is_absolute()and not any(p.is_symlink()for p in(out,*out.parents));out.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();R={"schema":"r47.getw32.complete65-machine-readback.v1","status":"CHECKING_COMPLETE_ORIGINAL65_RECORDS","compiler_executed":False,"native_executed":False,"semantic_models_executed":False,"SOURCE_executed_by_readback":False}
 R["observed_process"]={"pid":os.getpid(),"session":os.getsid(0),"rlimit_as":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":os.getpriority(os.PRIO_PROCESS,0),"cwd":os.getcwd(),"env":dict(os.environ)}
 assert R["observed_process"]["rlimit_as"]==[2147483648,2147483648]and R["observed_process"]["pid"]==R["observed_process"]["session"]
 def audit(event,args):
  if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("readonly complete65 verifier forbids child/native/network execution")
 sys.addaudithook(audit)
 try:
  raw=Path(a.request).read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256;q=json.loads(raw)
  R["request"]={"path":a.request,**pin(raw)}
  assert pin(raw)=={"bytes":14714,"sha256":"cacc831eecf1d493d911f5d0cbc9403885e75c1e4c34a259d775fee1dff144d8"}
  B=module(q["binding"],"_getw32_complete_original65_readback")
  M,I,fact=B.verify(read,q)
  assert fact["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY"
  assert fact["source"]["status"]=="PASS_EXACT_COMPLETED_GETW32_SOURCE_BINDING_ONLY"and fact["source"]["semantic_models_reexecuted_by_cold_binding"]is False
  assert fact["source"]["semantic_execution_authority"]["status"]=="PASS_ACTUAL_RECORD_VERIFICATION_ONLY"and fact["source"]["semantic_execution_authority"]["actual_exit_code"]==0
  H=json.loads(read(q["cold_handoff"]));J=json.loads(read(H["original65"]));root=Path(H["original65"]["path"]).parent
  S=json.loads(read(q["machine_readback"]["spec"]));S7=json.loads(read(q["machine_readback"]["spec7"]));old=json.loads(read(q["machine_readback"]["old_census_report"]))
  assert len(S["functions"])==25 and len(S7["functions"])==7 and not(set(S["functions"])&set(S7["functions"]))
  functions={n:{**e,"expected_calls":["getw"]}for n,e in S["functions"].items()}
  for n,e in S7["functions"].items():
   assert e["kind"]in("canonical_getw_forwarder","existing_owner_reader_offset_forwarder")
   functions[n]={"owner":e["owner"],"before":{k:e["before"][k]for k in("bytes","sha256")},"after":{k:e["after"][k]for k in("bytes","sha256")},"before_utf8":e["before"]["whole_utf8"],"after_utf8":e["after"]["whole_utf8"],"expected_calls":["getw"]if e["kind"]=="canonical_getw_forwarder"else["object_address","so_uget"]}
  assert len(functions)==32 and q["machine_readback"]["compare_selected32"]is True
  inspector=module(q["machine_readback"]["inspector"],"_getw32_exact_original_stack_inspector")
  assert pin(read(q["machine_readback"]["inspector"]))=={"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}
  oldrows={(r["unit"],r["name"]):r for r in old["selected_functions"]};assert len(oldrows)==34
  views=[];complete=[];selected=[];by_owner={}
  for row,proc in zip(J["units"],J["processes"][:64]):
   name=row["name"];source=read(I["source82"]["tools/current_runtime/source/units/"+name+".hepta"])
   ob=read({"path":str(root/(name+".o")),"bytes":row["object_bytes"],"sha256":row["object_sha256"]})
   view=inspector.inspect(source,ob);views.append(view);by_owner[name]=(view,ob,source)
   complete.append({"name":name,"source":pin(source),"object":pin(ob),"view":view})
  assert len(views)==64
  stack=inspector.longest(views);assert {k:v for k,v in stack.items()if k!="per_function_path_bytes"}==J["stack"]
  for name,e in sorted(functions.items()):
   owner=e["owner"];view,ob,source=by_owner[owner];hits=[r for r in view["records"]if r["name"]==name and not r["imported"]];assert len(hits)==1
   assert source.count(e["after_utf8"].encode())==1 and e["after_utf8"].startswith("fn "+name+"(")and e["after_utf8"].endswith("\nend\n")
   r=hits[0];code=ob[view["text_at"]+r["offset"]:view["text_at"]+r["offset"]+r["size"]]
   assert len(code)==r["size"]and len(r["calls_from_source"])==len(e["expected_calls"])
   targets=[view["records"][x]for x in r["calls_from_source"]]
   assert sorted(t["name"]for t in targets)==sorted(e["expected_calls"])and all(t["imported"]is True for t in targets)
   prior=oldrows[(owner,name)];assert prior["size"]==prior["complete_machine_code"]["bytes"]==942 and prior["decoded_frame"]==992
   assert pin(e["before_utf8"].encode())==e["before"]and pin(e["after_utf8"].encode())==e["after"]
   selected.append({"owner":owner,"name":name,"before_function":e["before"],"after_function":e["after"],"whole_before_utf8":e["before_utf8"],"whole_after_utf8":e["after_utf8"],"old_machine_record":prior,"new_machine_record":r,"new_complete_machine_code":pin(code),"new_complete_machine_code_hex":code.hex(),"import_records":targets,"expected_call_targets":e["expected_calls"],"text_bytes_removed":prior["size"]-r["size"],"frame_bytes_removed":prior["decoded_frame"]-r["decoded_frame"]})
  assert len(selected)==32 and {r["owner"]for r in selected}==set(q["changed_source_owners"])
  codes=write(out/"COMPLETE_SELECTED32_MACHINE_RECORDS.json",enc({"schema":"r47.getw32.selected32-whole-machine-records.v1","old_census_report":q["machine_readback"]["old_census_report"],"new_build":H["original65"],"spec25":q["machine_readback"]["spec"],"spec7":q["machine_readback"]["spec7"],"selected32":selected,"native_code_executed":False}))
  cp=write(out/"COMPLETE_ORIGINAL64_STACK_RECORDS.json",enc({"schema":"r47.getw32.current64-complete-stack-records.v1","build":H["original65"],"inspector":q["machine_readback"]["inspector"],"units":complete,"complete_longest":stack,"selected32":codes}))
  for e in list(WATCH.values()):read(e)
  R.update(status="PASS_COMPLETE_ORIGINAL65_AND_SELECTED32_MACHINE_READBACK",source_index=q["source_index"],native=q["native"],cold_report=q["cold_report"],original65=H["original65"],cold_receipt=q["cold_authority"]["receipt"],complete_cold_fact=write(out/"COMPLETE_COLD_FACT.json",enc(fact)),complete64=cp,selected32=codes,units=64,processes=65,selected_functions=32,selected_old_text_bytes=sum(r["old_machine_record"]["size"]for r in selected),selected_new_text_bytes=sum(r["new_machine_record"]["size"]for r in selected),selected_text_bytes_removed=sum(r["text_bytes_removed"]for r in selected),selected_old_frame_bytes=sum(r["old_machine_record"]["decoded_frame"]for r in selected),selected_new_frame_bytes=sum(r["new_machine_record"]["decoded_frame"]for r in selected),selected_frame_bytes_removed=sum(r["frame_bytes_removed"]for r in selected),current_stack=J["stack"],image_limit_bytes=M.LIMITS["image_bytes"],current_image_headroom=M.LIMITS["image_bytes"]-q["native"]["bytes"],old_image_comparison={"reference":q["machine_readback"]["old_census_report"],"bytes":old["native"]["bytes"],"current_image_bytes":q["native"]["bytes"],"difference_bytes":old["native"]["bytes"]-q["native"]["bytes"],"qualification_inherited":False},all_original14_limits=M.LIMITS)
 except BaseException as e:R.update(status="FAIL_COMPLETE_ORIGINAL65_AND_SELECTED32_MACHINE_READBACK",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
 R.update(watched_inputs=WATCH,watched_count=len(WATCH),elapsed_seconds=time.monotonic()-started)
 rp=write(out/"REPORT.json",enc(R));hp=write(out/"HANDOFF.json",enc({"schema":"r47.getw32.complete65-machine-readback-handoff.v1","status":R["status"],"report":rp,"complete_cold_fact":R.get("complete_cold_fact"),"complete64":R.get("complete64"),"selected32":R.get("selected32"),"compiler_executed":False,"native_executed":False,"SOURCE_executed_by_readback":False}))
 print(json.dumps({"status":R["status"],"report":rp,"handoff":hp,"error":R.get("error")},sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
