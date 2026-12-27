import hashlib,io,json,os,pathlib,re,struct,sys,time,traceback,zipfile,zlib
from pathlib import Path
G=Path("/home/qq/HeptaTorch-work/r47-c188-source-validation-precision-v1")
O=G/"old-cast-ci-artifact-v1";D=O/"complete-65-and12-readback-v1";ZIP=O/"retained-cast-r47-52125135830-1.zip"
BASE="/home/runner/work/_temp/retained-cast-r47-52125135830-1/"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(n,b):
 p=D/n;b=b if isinstance(b,bytes)else enc(b);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output");return dict(path=str(p),**pin(b))
def unique(rows):
 r={}
 for k,v in rows:need(k not in r,"duplicate JSON key");r[k]=v
 return r
def parse(b):return json.loads(b,object_pairs_hook=unique)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated readonly audit")
need(not D.exists(),"fresh audit");D.mkdir();put("CONTROLLER.py",Path(__file__).read_bytes())
R={"schema":"r47.old-cast-ci.complete65-and12-archive-audit.v1","started_time_ns":time.time_ns(),"original_CI_run":"52125135830","original_CI_job":"161178820085","original_attempt":1,"original_commit":"81e8933cf32e6bb82f2c93ca699ac084da30ac37","new_native_executed":False,"new_compiler_executed":False,"new_Torch_executed":False,"new_CI_job_started":False,"new_source_candidate_qualification":None,"full_SOURCE_admission":None}
records={};checked={}
try:
 zb=ZIP.read_bytes();need(pin(zb)=={"bytes":121576010,"sha256":"3085fdd25242ff9b3624fc37b79ccef0f0bb2bdfca80d5d4f99612427f1b609f"},"whole original artifact")
 Z=zipfile.ZipFile(io.BytesIO(zb));infos=Z.infolist();need(len(infos)==len({x.filename for x in infos})==9318,"all9318 unique members")
 index_raw=(O/"ZIP_MEMBER_INDEX.json").read_bytes();need(pin(index_raw)=={"bytes":2236752,"sha256":"173dd49e7ef1fe002cc8c9ee359c1fd1140d6dd04db6e8631706062228949ad4"},"original member index")
 old_index=parse(index_raw)
 if "members"in old_index:old_index=old_index["members"]
 if "files"in old_index:old_index=old_index["files"]
 need(isinstance(old_index,dict)and set(old_index)=={x.filename for x in infos},"complete original ZIP membership")
 for inf in infos:
  p=pathlib.PurePosixPath(inf.filename);need(str(p)==inf.filename and not p.is_absolute()and".."not in p.parts and not inf.is_dir(),"ordinary normalized archive member")
  b=Z.read(inf.filename);need(pin(b)=={k:old_index[inf.filename][k]for k in("bytes","sha256")},"whole archive member "+inf.filename)
 R["artifact"]={"path":str(ZIP),**pin(zb)};R["artifact_members"]=len(infos);R["artifact_logical_bytes"]=sum(x.file_size for x in infos)
 def member(name):
  b=Z.read(name);need(pin(b)=={k:old_index[name][k]for k in("bytes","sha256")},"member identity "+name);checked[name]=pin(b);return b
 def read(e):
  need(e["path"].startswith(BASE),"current original path within original CI output")
  n=e["path"][len(BASE):];b=member(n);need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete original reference "+n);return b
 def record(name):
  b=member(name);records[name]={"bytes":len(b),"sha256":pin(b)["sha256"],"whole_utf8":b.decode()};return parse(b)
 F=record("FINAL_REPORT.json");C=record("cold/REPORT.json");B=record("cold/cold/build.json");R12=record("qualification/REPORT.json");CR=record("collection/REPORT.json")
 need(F["identity"]=={"commit":R["original_commit"],"repository":"TrillionniumFoundation/HeptaTorch","run_attempt":"1","run_id":"52125135830","workflow":"Retained cast native R47"},"original run identity")
 need(F["status"]=="PASS_NEW_CI_ORIGINAL64_AND_ALL12"and F["new_CI_execution"]and not F["original_ai395_readback"],"original final status")
 need(F["original822e_build_missing"]and F["original822e_object_comparison"]is None and not F["default_profile_modified"],"preserve historical comparison boundary")
 need(B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["all_inputs_unchanged"]and B["objects_reused"]is False,"original cold")
 need(B["limits"]==F["original14_limits"]==C["all14limits"]and len(B["limits"])==14,"all original14 limits")
 need(len(B["units"])==B["units_planned"]==64 and len(B["processes"])==len(C["children"])==65,"original64 pluslink")
 need(B["link_exit"]==0 and B["stack"]["maximum_path_bytes"]<=B["limits"]["stack_path_bytes"],"link and stack")
 need(all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)and p["stderr_bytes"]==0 for p in B["processes"]),"65 complete successful children")
 I=record("source/STATIC_SOURCE_INDEX.json");need(I["unit_count"]==64 and I["functions"]==4444 and I["limits"]==B["limits"],"same current source")
 for group,count in (("source82",82),("client14",14),("canonical_client14",14)):
  need(len(I[group])==count,"all source/client members")
  for e in I[group].values():read(e)
 objects=[]
 for row,p,child in zip(B["units"],B["processes"][:64],C["children"][:64]):
  n=row["name"];need(n==p["name"]and child["argv"]==[BASE+"cold/cold/toolchain/stack-module-compiler"]and child["env"]=={"PATH":""}and child["cwd"]==BASE+"cold/cold","exact compiler process")
  src=read(I["source82"]["tools/current_runtime/source/units/"+n+".hepta"]);need(member("cold/cold/"+n+".hepta")==src,"compiler input")
  need(pin(src)=={"bytes":p["input_bytes"],"sha256":p["input_sha256"]}and row["source_sha256"]==pin(src)["sha256"],"compiled source")
  ob=member("cold/cold/"+n+".o");err=member("cold/cold/"+n+".stderr")
  need(pin(ob)=={"bytes":row["object_bytes"],"sha256":row["object_sha256"]}=={"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]},"original object")
  need(pin(err)=={"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]}and not err,"compiler stderr")
  need(ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",ob,16)[0]==1 and struct.unpack_from("<H",ob,18)[0]==62,"real object");objects.append(ob)
 link=member("cold/cold/link.request.bin");expected=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
 need(link==expected and pin(link)=={"bytes":B["processes"][-1]["input_bytes"],"sha256":B["processes"][-1]["input_sha256"]},"full64 link payload")
 native=read(F["native"]);need(F["native"]==C["native"]and pin(native)=={"bytes":B["native_bytes"],"sha256":B["native_sha256"]}=={"bytes":B["processes"][-1]["stdout_bytes"],"sha256":B["processes"][-1]["stdout_sha256"]},"native same image")
 need(len(native)<=B["limits"]["image_bytes"]and native[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",native,16)[0]==2 and member("cold/cold/link.stderr")==b"","native ELF and original limit")
 need(C["children"][-1]["argv"]==[BASE+"cold/cold/toolchain/stack-linker-session"]and C["children"][-1]["env"]=={"PATH":""},"exactlink child")
 receipts={}
 for e in F["stages"]:
  A=parse(read(e));name=A["name"];need(name not in receipts,"one actual stage")
  need(A["schema"]=="github-actions.actual-bounded-stage.r47.v1"and A["exit_code"]==0 and A["output_complete"]and not A["supervisor_timeout"]and A["error"]is None and A["identity"]==F["identity"],"actual stage complete")
  need(A["new_CI_execution"]and not A["original_ai395_readback"],"actual CI boundary")
  obs=parse(read(A["observed_cgroup"]));req=record("receipts/"+name+"/REQUEST.json");record("receipts/"+name+"/LAUNCH.json")
  need(obs["unit"]==A["unit"]and obs["actual_command"]==A["command"]and obs["cwd"]==A["cwd"],"observed command")
  need(obs["memory_max"]==str(A["memory_max_bytes"])and obs["runtime_max_seconds"]==A["timeout_seconds"],"observed cgroup limits")
  need(obs["systemd_properties"]["MemoryMax"]==str(A["memory_max_bytes"]),"systemd memory")
  need(obs["request"]==pin(member("receipts/"+name+"/REQUEST.json")),"observed request bytes")
  need(req["command"]==A["command"]and req["memory_max_bytes"]==A["memory_max_bytes"]and req["timeout_seconds"]==A["timeout_seconds"],"request actual resources")
  read(A["launch"]);read(A["stdout"]);read(A["stderr"])
  if A["stdin"]is not None:read(A["stdin"])
  records["receipts/"+name+"/RECEIPT.json"]={"whole_utf8":read(e).decode(),**{k:e[k]for k in("bytes","sha256")}}
  records["receipts/"+name+"/OBSERVED_CGROUP.json"]={"whole_utf8":read(A["observed_cgroup"]).decode(),**{k:A["observed_cgroup"][k]for k in("bytes","sha256")}}
  receipts[name]={"receipt":e,"timeout_seconds":A["timeout_seconds"],"memory_max_bytes":A["memory_max_bytes"],"exit_code":A["exit_code"],"stdout":A["stdout"],"stderr":A["stderr"],"observed_cgroup":A["observed_cgroup"]}
 need(set(receipts)=={"parent","recover","clients","toolchain","source","cold","qualification","collection"},"all8 original stages")
 need((receipts["cold"]["timeout_seconds"],receipts["cold"]["memory_max_bytes"])==(600,4294967296),"original600/4GiB cold")
 need((receipts["qualification"]["timeout_seconds"],receipts["qualification"]["memory_max_bytes"])==(3900,4294967296),"original3900/4GiB qualification")
 Q=record("qualification/REQUEST.raw.json")
 need(R12["status"]=="PASS_ORIGINAL_DEFAULT1208_AND_INT642582_ON_ONE_CANDIDATE"and R12["complete_original_populations"],"all12 completed")
 need(len(R12["stages"])==len(R12["qualifications"])==12,"all12 no skip")
 expected={"cast":272,"rankn":280,"contract":4,"review":48,"int64":1260,"boundaries":31};results={};complete_rows={};failures={}
 for sr,qr in zip(R12["stages"],R12["qualifications"]):
  name=qr["name"]+"-"+qr["role"];need(sr["name"]==name and sr["argv"]==qr["argv"]and sr["exit_code"]==0 and sr["status"]=="PASS","original qualifier successful")
  need(sr["timeout_seconds"]==(120 if qr["name"]=="boundaries"else 300)and sr["address_space_limit_bytes"]==4294967296,"original per group budgets")
  need(record("qualification/logs/"+name+".json")==sr,"originalstage log")
  for stream in("stdout","stderr"):need(pin(member("qualification/"+sr[stream]))==sr[stream+"_identity"],"complete group stream")
  rr=parse(read(qr["result"]));rows=rr.get("rows",rr.get("observations"));need(len(rows)==rr["cases"]==qr["cases"]==expected[qr["name"]],"original complete population")
  need(sum(x["passed"]for x in rows)==rr["passed"]==qr["passed"]==len(rows)and rr["failed"]==qr["failed"]==0,"all original comparison rows")
  record("qualification/"+name+"/RESULT.json");results[name]={"result":qr["result"],"cases":len(rows),"passed":len(rows),"failed":0};complete_rows[name]=rows
 need(results==CR["results"],"original collector agrees every group")
 need(R12["public_cast1208"]==F["public_cast1208"]=={"cases":1208,"passed":1208,"failed":0}and R12["int642582"]==F["int642582"]=={"cases":2582,"passed":2582,"failed":0},"finite original totals")
 artifacts=parse(read(R12["all_qualifier_artifacts"]));need(len(artifacts)==7692==R12["artifact_count"],"complete7692")
 total=0
 for n,e in artifacts.items():need(e["path"]==BASE+"qualification/"+n,"exact artifact path");total+=len(read(e))
 need(total==R12["artifact_bytes"]==108670585,"all raw artifact bytes")
 nested=zipfile.ZipFile(io.BytesIO(read(CR["raw_archive"])));ri=parse(nested.read("INDEX.json"));need(set(ri)==set(artifacts),"inner raw path mapping")
 uniq={}
 for n,e in artifacts.items():
  need(ri[n]=={"original_path":e["path"],**{k:e[k]for k in("bytes","sha256")}},"inner raw mapping identity")
  uniq[e["sha256"]]={"bytes":e["bytes"],"sha256":e["sha256"]}
 need(len(uniq)==4956 and len(nested.namelist())==4957 and set(nested.namelist())=={"INDEX.json"}|{"blobs/"+x for x in uniq},"complete deduplicatedraw")
 for h,e in uniq.items():need(pin(nested.read("blobs/"+h))==e,"inner decoded whole blob")
 original_collector=member("collection/CONTROLLER.py").decode();need(pin(original_collector.encode())=={"bytes":11631,"sha256":"b18fad676899cf92a8fa02b547285648ccf69e1b352fc5afa534d9d4c761bf77"},"whole original collector")
 part=original_collector[original_collector.index("trace_facts=[];diagnosis={};selected={}"):original_collector.index("delta_pin=None;")]
 need(part.startswith("trace_facts=[]")and"for rel,e in artifacts.items()"in part,"exact original trace verifier excerpt")
 put("ORIGINAL_FRAME_VERIFIER.py",part.encode());exec(compile(part,"ORIGINAL_FRAME_VERIFIER.py","exec"),globals())
 need(trace_facts==parse(read(CR["frame_checks"]))and failures==parse(read(CR["failures"]))and diagnosis==parse(read(CR["diagnosis"]))and selected==parse(read(CR["selected_complete_cases"])),"all original framefacts/selected cases reproduced")
 need(len(trace_facts)==1280 and sum(x["frames"]for x in trace_facts)==195960 and all(x["clean_eof"]and x["exit_code"]==0 for x in trace_facts),"all1280 transports and195960frames")
 controls=record("CONTROL_INVERSE.json");inverse_facts={}
 for name,section in controls.items():
  if not isinstance(section,dict)or not {"whole_before","whole_after","edits"}<=set(section):continue
  value=section["whole_before"]
  for edit in section["edits"]:
   before,after=(edit["before"],edit["after"])if isinstance(edit,dict)else edit
   need(value.count(before)==1,"whole control forward unique");value=value.replace(before,after,1)
  need(value==section["whole_after"],"whole control forward")
  for edit in reversed(section["edits"]):
   before,after=(edit["before"],edit["after"])if isinstance(edit,dict)else edit
   need(value.count(after)==1,"whole control inverse unique");value=value.replace(after,before,1)
  need(value==section["whole_before"],"whole control inverse")
  inverse_facts[name]={"before":pin(section["whole_before"].encode()),"after":pin(section["whole_after"].encode()),"edits":len(section["edits"])}
 raw_records=enc(records);packed=zlib.compress(raw_records,9);rp=put("COMPLETE_ORIGINAL65_AND12_JSON_RECORDS.json.zlib",packed)
 need(zlib.decompress(packed)==raw_records,"lossless full originals")
 record_index=put("COMPLETE_ORIGINAL_RECORD_INDEX.json",{n:{k:e[k]for k in("bytes","sha256")}for n,e in records.items()})
 cp=put("COMPLETE_CHECKED_ARCHIVE_REFERENCES.json",checked)
 R.update(status="PASS_COMPLETE_OLD_CAST_CI_ARTIFACT_65_AND12_READBACK",native=F["native"],source_index=F["source_index"],original14limits=B["limits"],original65=C["original65"],compiler_processes=64,linker_processes=1,objects_reused=False,all8_actual_cgroups=receipts,all12_results=results,public_cast1208=F["public_cast1208"],int642582=F["int642582"],raw_artifacts=7692,raw_artifact_bytes=total,raw_unique_blobs=4956,raw_archive_full_decode_verified=True,transports=1280,frames=195960,all_frame_bytes_and_recorded_checks_equal=True,complete_record_archive={"encoded":rp,"decoded":pin(raw_records),"records":len(records)},complete_record_index=record_index,checked_references=cp,control_forward_inverse=inverse_facts,old822e_build_missing=True,old822e_object_comparison=None,original3043=None,default_profile_promotion=False,source_or_native_regression_on_new_V4=None,external_original_checkout_inputs_not_reconstructed_by_this_audit=True)
except BaseException as e:R.update(status="FAIL_OLD_CAST_CI_ARCHIVE_AUDIT",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
R["finished_time_ns"]=time.time_ns();rp=put("REPORT.json",R);hp=put("HANDOFF.json",{"status":R["status"],"report":rp,"artifact":R.get("artifact"),"complete_record_archive":R.get("complete_record_archive"),"complete_record_index":R.get("complete_record_index"),"original65":R.get("original65"),"native":R.get("native"),"source_index":R.get("source_index"),"public_cast1208":R.get("public_cast1208"),"int642582":R.get("int642582"),"transports":R.get("transports"),"frames":R.get("frames"),"old822e_build_missing":True,"old822e_object_comparison":None,"new_native_executed":False,"new_source_candidate_qualification":None,"full_SOURCE_admission":None})
print("R47_OLD_CI_AUDIT="+json.dumps({"status":R["status"],"report":rp,"handoff":hp,"error":R.get("error")},sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
