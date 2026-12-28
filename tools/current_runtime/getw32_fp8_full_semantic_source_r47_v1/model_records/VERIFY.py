"""Read only the complete small original-record archive; never execute a model."""
import hashlib,json,os,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(x):return {k:x[k]for k in("bytes","sha256")}
def main():
 root=Path(__file__).resolve().parent
 def read(name):
  p=root/name;need(not p.is_symlink()and p.is_file(),"ordinary archive member "+name)
  a=p.stat();need(a.st_nlink==1,"single archive member")
  b=p.read_bytes();z=p.stat()
  need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read")
  return b
 lock=json.loads(read("LOCK.json"));need(pin(read("MANIFEST.json"))==lock["manifest"],"manifest identity")
 m=json.loads(read("MANIFEST.json"));need(m["schema"]=="r47.getw32-fp8.original-models-small-archive.v1","archive schema")
 expected=set(m["files"])|{"MANIFEST.json","LOCK.json"}
 actual={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
 need(actual==expected,"closed archive membership")
 raw={}
 for n,p in m["files"].items():
  b=read(n);need(pin(b)==ident(p),"full bytes "+n);raw[n]=b
 def J(n):return json.loads(raw[n])
 h=J("HANDOFF.json")
 need(h["source_gate_qualification"]is None and h["cold_qualification"]is None and h["native_qualification"]is None,"no qualification promotion")
 inv=J("records/model-bindings-v1/COMPLETE_INPUT_DECLARATION_INVERSES.json")
 for key,fields in(("getter7",["root","basis","index"]),("fp8",["output"])):
  x=inv[key];a=x["whole_before_utf8"];b=x["whole_after_utf8"]
  need(pin(a.encode())==x["before"]and pin(b.encode())==x["after"],"whole declaration pins")
  need([e["field"]for e in x["exact_edits"]]==fields,"exact allowed locator fields")
  t=a
  for e in x["exact_edits"]:
   need(t.count(e["before"])==1,"one declaration preimage");t=t.replace(e["before"],e["after"],1)
  need(t==b,"complete forward declaration")
  for e in reversed(x["exact_edits"]):
   need(t.count(e["after"])==1,"one declaration postimage");t=t.replace(e["after"],e["before"],1)
  need(t==a,"complete inverse declaration")
 roles={
 "materialization":("records/actual-model-control-materialization-v1/SOURCE.py","records/actual-model-control-materialization-v1/INPUTS.json"),
 "binding":("records/model-bindings-v1/PREPARE_MODELS.py","records/model-bindings-v1/INPUTS.json"),
 "getter7":("records/actual-model-getter7-v1/OBSERVER.py","records/actual-model-getter7-v1/INPUTS.json"),
 "fp8":("records/actual-model-fp8-v1/OBSERVER.py","records/actual-model-fp8-v1/INPUTS.json"),
 "postcheck":("records/model-validation-v1/CHECK_MODELS.py","records/model-validation-v1/INPUTS.json")}
 for role,(code,q)in roles.items():
  p="original-terminals/"+role+"/";request=J(p+"request.json");start=J(p+"started.json");end=J(p+"exit.json")
  need(request["args"][:4]==["-I","-S","-B","-c"]and len(request["args"])==6,"complete terminal argv")
  need(request["args"][4].encode()==raw[code],"whole terminal executable")
  argument=request["args"][5].encode()
  if role=="materialization":
   need(pin(raw[code])=={"bytes":3084,"sha256":"eb4dc11d4d2e0de883c840dc2e97e07cd3382729d15532cf1ba4ce95c13d3498"},"original canonical materializer")
   recorded=(json.dumps(json.loads(argument),sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  elif role in("getter7","fp8"):
   expected_code={"getter7":{"bytes":4494,"sha256":"91a4c605e97046f3e6d0072fc1d1daa123ec2d83985b1b63c3484b7ebb209b41"},"fp8":{"bytes":4421,"sha256":"34ea15897b15e1de123b255cbd17916368ec61a6a7df222f26fa55047d763898"}}[role]
   need(pin(raw[code])==expected_code,"original observer canonical encoder")
   recorded=(json.dumps(json.loads(argument),sort_keys=True,indent=2)+"\n").encode()
  else:
   need(role in("binding","postcheck"),"only original raw-argument writers")
   expected_code={"binding":{"bytes":16142,"sha256":"313d0d91b3d3d206d94c4aba6d5e678ea3b11d9407296615c4d6d93d17f14505"},"postcheck":{"bytes":11308,"sha256":"013f4378cda9fb2a6b0f763e3b344908fb5a7d79c74a4b756f2c165d102705f5"}}[role]
   need(pin(raw[code])==expected_code,"original raw argument source")
   recorded=argument
  need(recorded==raw[q]and json.loads(argument)==json.loads(raw[q]),"whole declaration exactly follows original per-stage serialization")
  need(request["executable"]=="/usr/bin/python3"and request["env"]=={}and request["cwd"]=="/home/qian-qi/HeptaTorch-work","original terminal environment")
  need(end["state"]=="exited"and end["exit_code"]==0 and end["output_complete"]is True and end["capture_error"]is None,"complete original terminal success")
  need(end["pid"]==start["pid"]and end["owner_pid"]==start["owner_pid"]and end["boot"]==start["boot"],"same original process")
  need(end["bytes_seen"]==end["bytes_stored"]==len(raw[p+"output.log"]),"complete original output stream")
 for key,cpu,mem,alarm in(("getter7",20,536870912,60),("fp8",30,1073741824,90)):
  p="records/actual-model-"+key+"-v1/";w=J(p+"WAIT4.json");s=J(p+"STARTED.json");L=J(p+"LAUNCH.json")
  need(w["child_exit_code"]==0 and w["signal"]is None and w["raw_wait_status"]==0,"actual model complete success")
  limits={"cpu_seconds":cpu,"address_space_limit_bytes":mem,"alarm_seconds":alarm}
  need(w["child_limits"]==s["child_limits"]==L["child_limits"]==limits,"unchanged observed original limits")
  need(w["child_pid"]==s["child_pid"]and w["observer_pid"]==s["observer_pid"],"same child")
  need(type(w["started_ns"])is int and type(w["finished_ns"])is int and w["finished_ns"]>=w["started_ns"],"exact original integer nanoseconds")
  need(ident(w["launch"])==pin(raw[p+"LAUNCH.json"])and s["launch"]==pin(raw[p+"LAUNCH.json"]),"whole launch identity")
  need(raw[p+"LAUNCH.json"]==raw["records/model-bindings-v1/"+("GETTER7"if key=="getter7"else"FP8")+"_LAUNCH.json"],"declared and executed launch bytes")
 g=J("records/model-getter7-v1/REPORT.json");f=J("records/model-fp8-v1/REPORT.json");post=J("records/model-validation-v1/REPORT.json")
 need(g["status"]=="PASS_SEVEN_FULL_BODY_READ_MODELS"and(g["functions"],g["cases_per_function"],g["total_controls"],g["mutation_controls"])==(7,186,1302,8),"original getter population")
 counts={"original_cases":4,"original_repeat_steps":8,"negative_controls":130,"helper_mutations":4,"rollback_states":32,"rollback_mutations":6}
 need(f["counts"]==counts and f["status"]=="PASS_FULL_HELPER_NEGATIVE_AND_BOUNDED_OWNER_ROLLBACK_MODEL_ONLY","original FP8 population")
 need(post["status"]=="PASS_PHYSICAL_SEVEN_AND_EXACT32_PROJECTED_FP8_MODELS","actual post binding")
 for k in("all110_physical_files_unchanged","all32_exact_complete_body_projection","all4428_ordinary_bodies_calls_unchanged","all_current_HIA_model_universe_bound","all_new_functional_results_equal_original","original_P8_full36_table_unchanged","getter7_full1302_and8"):need(post[k]is True,k)
 need(ident(post["physical_index"])==h["physical_index"],"same fixed physical110")
 need(all(post[k]is None for k in("source_gate_qualification","cold_qualification","native_qualification"))and post["prior_model_qualification_transferred"]is False,"scope retained")
 print(json.dumps({"status":"PASS_SMALL_ORIGINAL_RECORD_ARCHIVE_ONLY","files":len(expected),"original_record_files":h["original_record_files"],"model_counts":counts,"getter7_controls":1302,"getter7_mutations":8,"source_gate_executed":False,"model_executed":False,"compiler_executed":False,"native_executed":False,"large_proofs_in_this_archive":False},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
