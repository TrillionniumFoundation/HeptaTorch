"""Read all six actual source-gate records without rerunning source, compiler or native."""
import hashlib,json,os,pathlib,stat,sys,time,traceback,zlib
from pathlib import Path
Q=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1\",\"output\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/source-six-complete-authority-v2\",\"groups\":[{\"revision\":\"v4r2\",\"root\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-v4r2\",\"report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-v4r2/FINAL_REPORT.json\",\"bytes\":6235,\"sha256\":\"5f743446ed28e8e3cdf11e61478ed35b3b370bd5c49ccfbb2d8e4cce54af0330\"},\"status\":\"FAIL_NEW_LOCAL_SOURCE_STAGE\"},{\"revision\":\"v4r3\",\"root\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-v4r3\",\"report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-v4r3/FINAL_REPORT.json\",\"bytes\":13979,\"sha256\":\"3efe2bfee0b12fb1a82e8957406f27ebc0e793dda191fa42ddfae057b7194eec\"},\"status\":\"PASS_NEW_LOCAL_REMAINING_TWO_SOURCE_GATES_ONLY\"},{\"revision\":\"followupv2\",\"root\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-followupv2\",\"report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-followupv2/FINAL_REPORT.json\",\"bytes\":69641,\"sha256\":\"de3b7ac72dafce32a102c05b45b33a1c256854cefd29c81e24ed3afdb5217c20\"},\"status\":\"PASS_NEW_LOCAL_COMPLEX_AND_GENERIC_SOURCE_GATES_ONLY\"}],\"final_index\":{\"bytes\":39952,\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-followupv2/generic/STATIC_SOURCE_INDEX.json\",\"sha256\":\"935d43b658dfb78ca8c16d54c66ad5eba5bbe069a1f562a914885eedfb3b2174\"},\"final_report\":{\"bytes\":29185,\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-followupv2/generic/REPORT.json\",\"sha256\":\"415da8b07593ed68b010d21218600019ea11802ac27ec55001231a0321a53bdd\"},\"git_core\":[{\"name\":\"FINAL_SOURCE_INDEX.json\",\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-followupv2/generic/STATIC_SOURCE_INDEX.json\",\"bytes\":39952,\"sha256\":\"935d43b658dfb78ca8c16d54c66ad5eba5bbe069a1f562a914885eedfb3b2174\",\"git_blob_sha1\":\"14fc6c4f27da0cddba44d4ede91bd87e80233439\",\"whole_Git_readback\":true},{\"name\":\"FINAL_REPORT.json\",\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-followupv2/FINAL_REPORT.json\",\"bytes\":69641,\"sha256\":\"de3b7ac72dafce32a102c05b45b33a1c256854cefd29c81e24ed3afdb5217c20\",\"git_blob_sha1\":\"d15653adff3949b80309491a73cba3452c6c7d4b\",\"whole_Git_readback\":true},{\"name\":\"HANDOFF.json\",\"path\":\"/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1/actual-source-followupv2/HANDOFF.json\",\"bytes\":1238,\"sha256\":\"eaa4459997fd7be2291416734c1eaa2247a4977ab09faec254f730c3f83b9edc\",\"git_blob_sha1\":\"479f22090abcc407fecfc482747dd43de038db30\",\"whole_Git_readback\":true}]}")
G=Path(Q["root"]);O=Path(Q["output"]);O.mkdir(exist_ok=False)
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
RECORDS={};READS={}
def read(path,e=None,record=False):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular input");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete read")
 i=dict(path=str(p),**pin(b))
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole original pin "+str(p))
 READS[str(p)]=i
 if record:
  s=b.decode("utf-8");need(s.encode()==b,"roundtrip UTF8");RECORDS[str(p)]=dict(**i,whole_utf8=s)
 return b
def js(e,record=True):return json.loads(read(e["path"],e,record))
def put(name,v):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True);b=v if isinstance(v,bytes)else enc(v)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"output complete readback")
 return dict(path=str(p),**pin(b))
def relative(n):
 p=Path(n);need(n and str(p)==n and not p.is_absolute()and".."not in p.parts,"normalized relative");return p
def members(root):
 out=set()
 for p in root.rglob("*"):
  need(not p.is_symlink(),"symbolic artifact");m=p.lstat().st_mode;need(stat.S_ISREG(m)or stat.S_ISDIR(m),"ordinary artifact")
  if stat.S_ISREG(m):out.add(p.relative_to(root).as_posix())
 return out
def whole(e):read(e["path"],e,True);return RECORDS[e["path"]]
R=dict(schema="r47.c188.six-actual-source-gates-full-readback.v1",status="PREPARING",started_time_ns=time.time_ns(),new_source_execution=False,metadata_readback_only=True,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None,actual_cold=None,actual_native=None)
try:
 rp=put("REQUEST.json",Q);R["request"]=rp
 prior_failure={"path":str(G/"source-six-complete-authority-v1/REPORT.json"),"bytes":1565,"sha256":"305adfd7ad273b4dc3436289a857d133cf4ae4223635e2c81647d8c2dc9b4d68"}
 need(js(prior_failure)["status"]=="FAIL_SOURCE_AUTHORITY_COLLECTION","preserved metadata-only failure");R["preserved_collector_failure"]=prior_failure
 groups=[];stages=[];all_artifacts={};failed=[]
 expected_names=["combined-source","unified-half-clients","bfloat16-fill","half-channels-last","complex-source","generic-fill"]
 for group in Q["groups"]:
  root=Path(group["root"]);report=js(group["report"]);need(report["status"]==group["status"],"original actual report status")
  hpath=root/"HANDOFF.json";handoff=json.loads(read(hpath,record=True));need(handoff["report"]==group["report"],"handoff report pin")
  inventory=js(handoff["artifacts"]);need(inventory["files_count"]==len(inventory["files"]),"artifact population")
  need(sum(e["bytes"]for e in inventory["files"].values())==inventory["bytes"],"artifact byte total")
  need(members(root)==set(inventory["files"])|{"ALL_ARTIFACTS.json","HANDOFF.json"},"whole original output membership")
  for name,e in inventory["files"].items():
   p=root/relative(name);need(str(p)==e["path"],"explicit artifact path")
   take=("candidate/"not in name and"assembly/"not in name and p.suffix in(".json",".log",".py")and e["bytes"]<=200000)
   read(p,e,take);all_artifacts[str(p)]=e
  selected=report["stages"][:2]if group["revision"]=="v4r2"else report["stages"]
  for row in selected:
   need(row["status"]=="PASS","recorded actual source pass")
   ar=js(row["actual_receipt"]);rq=js(ar["request"]);ob=js(ar["observed_cgroup"]);la=js(ar["launch"]);before=js(ar["unit_before"]);after=js(ar["unit_after"])
   need(ar["exit_code"]==0 and ar["output_complete"] and not ar["supervisor_timeout"]and ar["error"]is None and ar["observation_check"]is True,"actual whole exit and streams")
   need(ar["timeout_seconds"]==rq["timeout_seconds"]==ob["runtime_max_seconds"]==180 and ar["memory_max_bytes"]==rq["memory_max_bytes"]==2147483648 and ob["memory_max"]=="2147483648","actual original source resources")
   need(ar["command"]==rq["command"]==ob["actual_command"]and ar["unit"]==rq["unit"]==ob["unit"],"command/unit exact")
   need(ar["command"][:4]==["/usr/bin/python3","-I","-S","-B"]and rq["stdin"]is None,"original isolated interpreter/stdin")
   need(ar["cwd"]==rq["cwd"]==ob["cwd"],"actual cwd")
   need("LoadState=not-found" in before.get("stdout",""),"fresh unit before")
   properties=dict(line.split("=",1)for line in after["stdout"].splitlines()if"="in line)
   need(after["exit_code"]==0 and after["stderr"]=="" and properties["Id"]==ar["unit"]and properties["Result"]=="success"and properties["ExecMainStatus"]=="0"and properties["MainPID"]=="0"and properties["ActiveState"]=="inactive"and properties["SubState"]=="dead","actual terminal unit")
   if properties["LoadState"]=="not-found":
    need(properties["ControlGroup"]=="" and properties["MemoryMax"]=="infinity"and properties["RuntimeMaxUSec"]=="infinity"and properties["ExecMainCode"]=="0","exact unloaded transient unit terminal")
    terminal_state="UNLOADED_AFTER_SUCCESS; original live limits verified in OBSERVED_CGROUP"
   else:
    need(properties["LoadState"]=="loaded"and properties["MemoryMax"]=="2147483648"and properties["RuntimeMaxUSec"]=="3min"and properties["ExecMainCode"]=="1","exact still-loaded completed unit terminal")
    terminal_state="LOADED_INACTIVE_SUCCESS_WITH_ORIGINAL_LIMITS"
   so=read(ar["stdout"]["path"],ar["stdout"],True);se=read(ar["stderr"]["path"],ar["stderr"],True)
   need(not se,"zero source stderr")
   sr=js(row["report"]);ix=js(row["source_index"])
   counts=ix.get("counts",ix);need(counts["unit_count"]==64 and len(ix["limits"])==14,"actual original64/14 index")
   need(sr["compiler_executed"]is False and sr["native_executed"]is False,"source-only report")
   members_checked={}
   for key,count in(("source82",82),("client14",14),("canonical_client14",14)):
    need(len(ix[key])==count,"whole source/client population")
    members_checked[key]={}
    for n,e in ix[key].items():read(e["path"],e);members_checked[key][n]={k:e[k]for k in("bytes","sha256")}
   files={k:whole(ar[k])for k in("request","launch","unit_before","unit_after","observed_cgroup","stdout","stderr")}
   stage=dict(name=row["name"],execution_revision=group["revision"],terminal_manager_state=terminal_state,actual_receipt=whole(row["actual_receipt"]),whole_actual_files=files,
    source_report=whole(row["report"]),source_index=whole(row["source_index"]),command=ar["command"],cwd=ar["cwd"],environment=rq["env"],
    source_controller=dict(path=ar["command"][4],**pin(read(ar["command"][4],rq["source_script"],True))),
    observer=dict(path=la["argv"][-3],**pin(read(la["argv"][-3],record=True))),
    complete110=members_checked,timeout_seconds=180,memory_max_bytes=2147483648,stdout_bytes=len(so),stderr_bytes=len(se),exit_code=0)
   stages.append(stage)
  if group["revision"]=="v4r2":
   need(report["stages"][2]["name"]=="bfloat16-fill"and report["stages"][2]["status"]=="FAIL","preserved whole-owner failure")
   fr=js(report["stages"][2]["actual_receipt"]);need(fr["exit_code"]==1,"preserved actual failed exit")
   for k in("request","launch","unit_before","unit_after","observed_cgroup","stdout","stderr"):whole(fr[k])
   failed.append(dict(group=group["revision"],report=group["report"],failed_stage=report["stages"][2],failed_actual_receipt=whole(report["stages"][2]["actual_receipt"]),format_skipped=report["stages"][3]))
  revision=group["revision"];prefix="SOURCE_"+revision.upper()+"_ORCHESTRATOR"
  current={}
  for name in(prefix+".py",prefix+"_REQUEST.json",prefix+"_LAUNCH.json",prefix+"_ACTUAL.json",prefix+".stdout.log",prefix+".stderr.log","DECLARED_SOURCE_EXECUTION_"+revision.upper()+".json"):
   p=G/name;read(p,record=True);current[name]=READS[str(p)]
  actual=json.loads(RECORDS[str(G/(prefix+"_ACTUAL.json"))]["whole_utf8"])
  need(actual["output_complete"]is True and actual["revision"]==revision,"complete original orchestration")
  need(actual["exit_code"]==(1 if revision=="v4r2"else 0),"actual orchestration terminal")
  for k in("stdout","stderr"):need(read(actual[k]["path"],actual[k],True)==actual[k]["whole_utf8"].encode(),"orchestration whole stream")
  control=G/("controls-"+revision);cm=json.loads(read(control/"CONTROL_MANIFEST.json",record=True))
  need(members(control)==set(cm["files"])|{"CONTROL_MANIFEST.json"},"control whole membership")
  for n,e in cm["files"].items():read(control/relative(n),e,True)
  groups.append(dict(revision=revision,handoff=READS[str(hpath)],report=group["report"],artifact_index=handoff["artifacts"],artifact_count=inventory["files_count"],artifact_bytes=inventory["bytes"],orchestrator=current,controls_manifest=READS[str(control/"CONTROL_MANIFEST.json")]))
 need([s["name"]for s in stages]==expected_names,"all six exact stages")
 final=js(Q["final_index"]);gate=js(Q["final_report"]);need(stages[-1]["source_index"]["path"]==Q["final_index"]["path"],"final cumulative source")
 need(gate["status"]=="PASS_ORIGINAL_SOURCE_CHECKS_ONLY"and gate["all28_unchanged"]is True,"final exact generic source gate")
 counts={k:final[k]for k in("functions","blocks","instructions","external_calls","unit_count")}
 need(gate["source_gate"]["limits"]==final["limits"]and gate["source_gate"]["units_planned"]==64,"full original gate")
 authority=put("ACTUAL_SIX_SOURCE_AUTHORITIES.json",dict(schema="r47.c188.six-original-operator-source-authorities.v1",groups=groups,stages=stages,preserved_actual_failures=failed,final_source_index=Q["final_index"],source_only=True))
 records_raw=enc(dict(schema="r47.c188.complete-original-control-and-output-utf8.v1",records=RECORDS));packed=zlib.compress(records_raw,9)
 d=zlib.decompressobj();need(d.decompress(packed)+d.flush()==records_raw and d.eof and not d.unused_data and not d.unconsumed_tail,"whole metadata archive")
 archive=put("COMPLETE_SOURCE_GATE_RECORDS.json.zlib",packed)
 index=put("COMPLETE_SOURCE_GATE_RECORD_INDEX.json",dict(compressed=archive,decoded=pin(records_raw),records={p:{k:r[k]for k in("bytes","sha256")}for p,r in RECORDS.items()}))
 all_checked=put("ALL_CHECKED_ARTIFACTS_AND_INPUTS.json",dict(files=READS,files_count=len(READS),bytes=sum(e["bytes"]for e in READS.values()),artifact_files=all_artifacts))
 put("FINAL_SOURCE_INDEX.json",read(Q["final_index"]["path"],Q["final_index"]))
 R.update(status="PASS_SIX_ACTUAL_SOURCE_GATES_AND_COMPLETE_ARTIFACT_READBACK",actual_source_stages=6,groups=groups,counts=counts,original14limits=final["limits"],authority=authority,complete_records=archive,complete_record_index=index,checked_inputs=all_checked,final_source_index=Q["final_index"],final_source_report=Q["final_report"],actual_failed_source_attempts_preserved=len(failed),final_assembly=str(Path(Q["final_index"]["path"]).parent/"candidate"),Git_core=Q["git_core"])
except BaseException as e:R.update(status="FAIL_SOURCE_AUTHORITY_COLLECTION",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
R["finished_time_ns"]=time.time_ns();rp=put("REPORT.json",R)
hp=put("HANDOFF.json",dict(schema="r47.c188.final-source-gates-actual-handoff.v1",status=R["status"],report=rp,authority=R.get("authority"),complete_records=R.get("complete_records"),complete_record_index=R.get("complete_record_index"),checked_inputs=R.get("checked_inputs"),final_source_index=Q["final_index"],final_assembly=R.get("final_assembly"),actual_source_stages=R.get("actual_source_stages"),compiler_executed=False,native_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None))
print("R47_SOURCE_SIX_COLLECTED="+json.dumps(dict(status=R["status"],handoff=hp,report=rp,error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_SIX_ACTUAL_SOURCE_GATES_AND_COMPLETE_ARTIFACT_READBACK"else 1)
