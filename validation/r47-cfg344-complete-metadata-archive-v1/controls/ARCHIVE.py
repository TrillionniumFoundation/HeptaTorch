import base64,hashlib,json,os,pathlib,resource,signal,stat,sys,time,traceback,zlib
P=pathlib.Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
started=time.monotonic();ib=P(sys.argv[1]).read_bytes();assert hashlib.sha256(ib).hexdigest()==sys.argv[2];q=json.loads(ib);out=P(q["output"]);out.mkdir(parents=True,exist_ok=False)
files={};objects={};states={}
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents))
 with p.open("rb")as f:
  a=physical(os.fstat(f.fileno()));assert stat.S_ISREG(a["st_mode"])and a["st_nlink"]==1;b=f.read();assert a==physical(os.fstat(f.fileno()))==physical(p.stat())
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 states[str(p)]=a;return b
def locate(path):
 b=P(path).read_bytes();return {"path":str(path),**pin(b)}
def add(name,e):
 assert name not in files
 b=read(e);h=hashlib.sha256(b).hexdigest()
 text=b.decode("utf-8");assert text.encode()==b
 if h in objects:assert objects[h]["whole_utf8"].encode()==b
 else:objects[h]={"pin":pin(b),"whole_utf8":text}
 files[name]={"original":{k:e[k]for k in("path","bytes","sha256")},"object":h}
 return b
def put(name,b):
 p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
report={"schema":"r47.original344-metadata-archive-actual.v1","status":"RUNNING","native_executed":False,"Torch_executed":False,"wall_alarm_seconds":60,"address_space_limit_bytes":2147483648,"cgroup_limit_claimed":False,"input":{"path":sys.argv[1],**pin(ib)},"scope":q["scope"]}
try:
 R=json.loads(add("collector/REPORT.json",q["collector_report"]));assert R["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and R["both344_observations_and_differences_byte_equal"]is True
 add("collector/HANDOFF.json",q["collector_handoff"])
 A=json.loads(add("collector/ACTUAL.json",q["collector_actual"]));assert A["exit_code"]==0 and not A["timed_out"]and A["error"]is None and A["output_complete"]is True
 for name,key in(("REQUEST.json","collector_request"),("stdout.log","collector_stdout"),("stderr.log","collector_stderr")):add("collector/"+name,q[key])
 Q=json.loads(add("collector/INPUTS.json",q["collector_config"]))
 index=json.loads(add("collector/COMPLETE_ACTUAL_READ_INDEX.json",R["physical_file_index"]))
 decoded=json.loads(add("collector/COMPLETE_DECODED_OWNER_INDEX.json",R["decoded_owner_index"]))
 for role in("canonical","matching"):
  job=next(j for j in Q["jobs"]if j["client_kind"]==role)
  rr=json.loads(add(role+"/REPORT.json",job["actual"]["report"]))
  assert rr["counts"]==job["actual"]["counts"]and rr["counts"]["matched"]==344 and rr.get("failure")is None
  for member in q["native_artifact_members"]:add(role+"/"+member,rr["artifacts"][member])
  oi=json.loads(add(role+"/operator/ALL_ARTIFACTS.json",job["operator_index"]));add(role+"/operator/HANDOFF.json",job["operator_handoff"])
  for name,e in oi["files"].items():add(role+"/operator/"+name,e)
  for name,key in(("EXECUTION_REQUEST.json","request"),("DECLARED_LAUNCH.json","launch"),("NATIVE_ORIGINAL344.py","controller")):add(role+"/"+name,job[key])
  for k in("observations","differences","evidence","autograd_owner_checkpoints"):assert rr[k]in rr["artifacts"].values()
  for e in rr["artifacts"].values():assert index["files"][e["path"]]==e
  eq=json.loads(read(job["request"]))
  if role=="canonical":
   selection=json.loads(add("population/ORIGINAL344_SELECTION.json",eq["original344_selection"]))
   add("population/ORIGINAL344_CASES.json",selection["original_population"])
   add("population/ORIGINAL344_CENSUS.json",selection["original_failure_census"])
   add("population/COMPLETE_ORIGINAL344.json",selection["complete_reference_projection"])
   add("population/ORIGINAL_REQUEST.json",eq["original_request"])
   for name,key in(("SOURCE_COLD_CLIENT_BINDING.py","current_binding"),("ENDPOINT.json","endpoint")):add("endpoint/"+name,eq[key])
   endpoint=json.loads(read(eq["endpoint"]));add("endpoint/STATIC_SOURCE_INDEX.json",endpoint["source_index"])
  for rel,e in rr["artifacts"].items():
   if rel.startswith("batches/")and(rel.endswith("/transport.json")or rel.endswith("/owners/index.json")or rel.endswith("/owners/SUMMARY.json")or rel.endswith("/full-owner-replay.json")):add(role+"/"+rel,e)
 cold=json.loads(add("cold/REPORT.json",q["cold_report"]))
 for name,key in(("build.json","original65"),("ORIGINAL65_PRODUCT_READBACK.json","product_readback")):add("cold/"+name,cold[key])
 for key in("source_binding","source_fact"):
  if isinstance(cold.get(key),dict)and set(("path","bytes","sha256")).issubset(cold[key]):add("cold/"+key+".json",cold[key])
 for name,key in(("OPERATOR_RECORDS.py","operator_verifier"),("LOCAL_TASK_STAGE_ENTRY.py","native_observer")):add("operator/"+name,Q[key])
 payload={"schema":"r47.original344-complete-record-metadata-lossless.v1","scope":q["scope"],"native_executed":False,"Torch_executed":False,"all_original_json_kept_as_whole_utf8":True,"files":files,"objects":objects,"collector":{"report":q["collector_report"],"physical_index":R["physical_file_index"],"decoded_owner_index":R["decoded_owner_index"]}}
 raw=enc(payload);packed=zlib.compress(raw,6);dec=zlib.decompressobj();assert dec.decompress(packed)+dec.flush()==raw and dec.eof and not dec.unused_data and not dec.unconsumed_tail
 pe=put("ALL_ORIGINALS.json.zlib",packed);transport=base64.b64encode(packed);parts=[]
 for i,start in enumerate(range(0,len(transport),400000)):parts.append(put("parts/%03d.zlib.b64"%i,transport[start:start+400000]+b"\n"))
 manifest={"schema":"r47.original344-complete-record-metadata-manifest.v1","scope":q["scope"],"archive":pe,"decoded":pin(raw),"codec":"zlib","base64_transport":{"bytes":len(transport),"sha256":hashlib.sha256(transport).hexdigest(),"parts":parts,"join_rule":"remove exactly one LF from each part, concatenate in listed order, strict canonical base64"},"files":files,"files_count":len(files),"unique_objects":len(objects),"logical_bytes":sum(v["original"]["bytes"]for v in files.values()),"unique_bytes":sum(v["pin"]["bytes"]for v in objects.values()),"full_owner_wire_offline_replay_included":False,"all_current_native_artifact_pins_in_original_reports":True,"live_collector_status":R["status"],"live_collector_raw_input_files":index["files_count"],"live_collector_raw_input_bytes":index["total_bytes"],"decoded_owners":decoded["count"],"decoded_owner_bytes":decoded["bytes"]}
 me=put("MANIFEST.json",enc(manifest))
 for path,a in states.items():assert physical(P(path).stat())==a,("source changed",path)
 report.update(status="PASS_LOSSLESS_ORIGINAL_METADATA_ARCHIVE",manifest=me,archive=pe,decoded=pin(raw),parts=parts,files_count=len(files),unique_objects=len(objects),logical_bytes=manifest["logical_bytes"],unique_bytes=manifest["unique_bytes"],full_input_physical_identity_unchanged=True,original_owner_wire_retained_in_place=True)
except BaseException as e:report.update(status="FAIL_ORIGINAL_METADATA_ARCHIVE",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
report["elapsed_seconds"]=time.monotonic()-started
re=put("REPORT.json",enc(report));he=put("HANDOFF.json",enc({"status":report["status"],"report":re,"manifest":report.get("manifest"),"archive":report.get("archive"),"decoded":report.get("decoded"),"parts":report.get("parts"),"scope":q["scope"],"native_executed":False,"Torch_executed":False}))
print(json.dumps({"status":report["status"],"report":re,"handoff":he,"error":report.get("error")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
