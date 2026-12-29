"""Materialize exact current3043 controls and historical bytes; no model/native execution."""
import ast,base64,hashlib,json,os,resource,signal,stat,struct,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular singly linked input");b=f.read();c=os.fstat(f.fileno())
 need(fields(a)==fields(c)==fields(p.stat()),"stable complete input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete input pin "+str(p));return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);need(not any(v.is_symlink()for v in(p,*p.parents)),"ordinary new output")
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole durable readback");return dict(path=str(p),**pin(b))
def apply(s,edits,reverse=False):
 for e in reversed(edits)if reverse else edits:
  a,b=(e["after"],e["before"])if reverse else(e["before"],e["after"])
  need(s.count(a)==e["count"],"whole edit occurrence");s=s.replace(a,b,e["count"])
 return s
start=time.monotonic_ns();cpu=time.process_time_ns();Q=json.loads(sys.argv[1]);out=Path(Q["output"]);root=Path(Q["root"])
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated current interpreter")
need(Q["schema"]=="r47.fp8-query8106.original3043.materialize-request.v1","explicit new materialization")
need(Q["limits"]=={"cpu_seconds":30,"address_space_bytes":1073741824,"wall_alarm_seconds":60},"frozen preparation resources")
out.mkdir(parents=True,exist_ok=False);sp=put(out/"SOURCE.py",sys.orig_argv[-2].encode());qp=put(out/"REQUEST.raw.json",sys.argv[1].encode())
R={"schema":"r47.fp8-query8106.original3043.materialization.v1","status":"RUNNING","source":sp,"request":qp,"model_executed":False,"SOURCE_executed":False,"compiler_executed":False,"native_executed":False,"historical_interpreter_executed":False}
rc=1
try:
 materialized={};seen=set()
 for e in Q["bundles"]:
  bundle=json.loads(read(e));need(bundle["schema"]=="r47.exact-text-materialization-bundle.v1","bundle schema")
  for item in bundle["files"]:
   rel=item["relative"];p=Path(rel);need(not p.is_absolute()and ".."not in p.parts and rel not in seen,"unique safe relative member");seen.add(rel)
   raw=item["whole_utf8"].encode();need(pin(raw)==item["pin"],"whole bundled file");materialized[rel]=put(root/rel,raw)
 need(materialized==Q["files"],"closed complete prepared text population")
 pack_report=json.loads(read(Q["pack_report"]));need(pack_report["status"]=="PASS_EXACT_HISTORICAL_INPUT_ARCHIVE_ONLY"and pack_report["all73_complete_inputs_checked"]is True,"original bounded pack result")
 pieces=[];ordinal=0;packet_evidence=[]
 for i,e in enumerate(Q["packets"]):
  raw=read(e);packet=json.loads(raw);need(packet["packet"]==i and packet["original_report"]=={k:Q["pack_report"][k]for k in("bytes","sha256")},"exact packet ordinal/report")
  for item in packet["members"]:
   need(item["ordinal"]==ordinal and item["original"]==pack_report["parts"][ordinal],"exact original part")
   b=item["whole_utf8"].encode();need(pin(b)=={k:item["original"][k]for k in("bytes","sha256")},"complete original base64 part")
   need(b.endswith(b"\n")and b.count(b"\n")==1,"single strict transport line")
   pieces.append(base64.b64decode(b[:-1],validate=True));ordinal+=1
  packet_evidence.append(e)
 need(ordinal==272 and len(Q["packets"])==34,"all frozen transport members")
 packed=b"".join(pieces);need(pin(packed)=={k:pack_report["compressed"][k]for k in("bytes","sha256")},"complete compressed stream")
 d=zlib.decompressobj();decoded=d.decompress(packed,pack_report["complete"]["bytes"]+1)
 need(d.eof and not d.unconsumed_tail and not d.unused_data and pin(decoded)==pack_report["complete"],"bounded complete decoded stream")
 need(decoded[:8]==b"HTDATA01","exact raw container");n=struct.unpack("<Q",decoded[8:16])[0];need(0<n<len(decoded)-16,"complete header size")
 h=json.loads(decoded[16:16+n]);payload=memoryview(decoded)[16+n:]
 need(h["schema"]=="r47.original3043.historical-interpreter-raw-container.v1"and h["files"]==pack_report["files"],"complete original file table including raw ns values")
 need(len(h["files"])==73 and len(payload)==h["data_bytes"]==33021704,"full historical byte population")
 occupied=[];objects={}
 for digest,e in h["objects"].items():
  a=e["offset"];b=a+e["bytes"];need(0<=a<=b<=len(payload),"bounded object")
  raw=bytes(payload[a:b]);need(pin(raw)=={"bytes":e["bytes"],"sha256":digest}and e["sha256"]==digest,"complete original object")
  objects[digest]=put(root/"inputs/historical-interpreter/objects"/digest,raw);occupied.append((a,b))
 need(occupied and sorted(occupied)[0][0]==0,"ordered object coverage")
 end=0
 for a,b in sorted(occupied):need(a==end,"no omitted or overlapping original object");end=b
 need(end==len(payload)and len(objects)==73,"whole73 original objects")
 mapping=json.loads(read(Q["input_map"]));catalog=json.loads(read(Q["input_catalog"]));need(len(mapping["members"])==103 and len(catalog["files"])==102,"complete new input closure")
 for path,row in mapping["members"].items():
  need(path==row["original"]["path"]and {k:row["original"][k]for k in("bytes","sha256")}=={k:row["current"][k]for k in("bytes","sha256")},"complete unchanged historical identity")
  need(row["current"]=={k:catalog["files"][row["current"]["path"]][k]for k in("path","bytes","sha256")},"exact catalog membership")
  read(row["current"])
 historical_binary=objects[Q["historical_python_sha256"]];need(not os.access(historical_binary["path"],os.X_OK),"historical binary remains non-executable data")
 runtime=json.loads(read(Q["current_runtime"]));need(str(Path(sys.executable).resolve())==runtime["python"]["path"]and list(sys.version_info[:3])==runtime["version"],"separate current interpreter")
 need(pin(Path(sys.executable).read_bytes())=={k:runtime["python"][k]for k in("bytes","sha256")},"current interpreter full binary pin")
 ast_rows=[]
 for rel,e in materialized.items():
  if rel.endswith(".py"):
   raw=read(e);ast.parse(raw);compile(raw,e["path"],"exec");ast_rows.append(e)
 controls=root/"controls";w=(controls/"NATIVE_ORIGINAL3043.py").read_bytes();c=json.loads((controls/"COMPLETE_CONTROLLER_FORWARD_INVERSE.json").read_bytes())
 need(c["whole_after_utf8"].encode()==w and apply(c["whole_before_utf8"],c["edits"]).encode()==w and apply(w.decode(),c["edits"],True)==c["whole_before_utf8"],"complete historical controller inverse")
 actual_controller=read(mapping["members"][c["actual_544_execution"]["records"]["controller"]["frozen_copy"]["path"]]["current"])
 need(apply(actual_controller.decode(),c["actual_544_to_current_edits"]).encode()==w and apply(w.decode(),c["actual_544_to_current_edits"],True).encode()==actual_controller,"complete actual544 inverse")
 def defs(raw):
  lines=raw.decode().splitlines(keepends=True)
  return {x.name:"".join(lines[x.lineno-1:x.end_lineno])for x in ast.parse(raw).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
 need(len(defs(w))==13 and defs(w)==defs(c["whole_before_utf8"].encode()),"all13 original definitions")
 anchor=b'\nreference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()\n'
 need(w.count(anchor)==1 and c["whole_before_utf8"].encode().count(anchor)==1,"unique original tail")
 tail=w[w.index(anchor)+1:];old=c["whole_before_utf8"].encode();need(tail==old[old.index(anchor)+1:]and pin(tail)==c["contract"]["unchanged_whole_numerical_owner_tail"],"complete9567 numerical Owner tail")
 D=types.ModuleType("_fixed_parallel3043_layout_only");D.__file__=str(controls/"PARALLEL3043.py");exec(compile((controls/"PARALLEL3043.py").read_bytes(),D.__file__,"exec"),D.__dict__)
 layout=json.loads((controls/"ORIGINAL_LAYOUT.json").read_bytes());D.validate_layout(layout,w)
 request_rows=[]
 for role in("canonical","matching"):
  for mode in("prepare","execute"):
   key=role+"-"+mode;q=json.loads((controls/(key+".INNER_REQUEST.json")).read_bytes());p=json.loads(read(q["current_request_projection"]))
   before=json.loads(p["whole_before_utf8"]);f=dict(before)
   for e in p["field_changes"]:need(f[e["key"]]==e["before"],"request before");f[e["key"]]=e["after"]
   f.update(p["added_fields"]);need(f=={k:v for k,v in q.items()if k!="current_request_projection"}==p["after_without_projection_pin"],"whole request forward")
   for k in p["added_fields"]:f.pop(k)
   for e in reversed(p["field_changes"]):need(f[e["key"]]==e["after"],"request after");f[e["key"]]=e["before"]
   need(f==before,"whole request inverse")
   actual=json.loads(read(mapping["members"][c["actual_544_execution"]["records"]["request"]["frozen_copy"]["path"]]["current"]))
   f=dict(actual);prior=f.pop("current_request_projection")
   for e in p["actual_544_field_changes"]:need(f[e["key"]]==e["before"],"actual544 request before");f[e["key"]]=e["after"]
   need(f==p["after_without_projection_pin"],"whole actual544 forward")
   for e in reversed(p["actual_544_field_changes"]):need(f[e["key"]]==e["after"],"actual544 after");f[e["key"]]=e["before"]
   f["current_request_projection"]=prior;need(f==actual,"whole actual544 inverse")
   parent=json.loads((controls/(key+".PARENT_REQUEST.json")).read_bytes());launch=json.loads((controls/(key+".LAUNCH.json")).read_bytes())
   need(parent["contract"]==D.CONTRACT and parent["inner_request"]==materialized["controls/"+key+".INNER_REQUEST.json"]and parent["mode"]==mode,"parent exact contract and input")
   need(launch["stdin"].encode()==(controls/(key+".PARENT_REQUEST.json")).read_bytes()and launch["executable"]==runtime["invocation_path"]and launch["cwd"]==runtime["cwd"]and launch["env"]==runtime["env"],"complete launch and actual interpreter")
   need(launch["timeout_seconds"]==1200 and launch["memory_max_bytes"]==4294967296,"unchanged original shared1200/4GiB")
   request_rows.append({"role":role,"mode":mode,"request":materialized["controls/"+key+".INNER_REQUEST.json"],"launch":materialized["controls/"+key+".LAUNCH.json"],"whole_original_and_actual544_inverses":True})
 for e in materialized.values():read(e)
 R.update(status="PASS_EXACT3043_CONTROLS_INPUTS_AST_AND_LAYOUT_ONLY",prepared_files=materialized,original_history_logical_inputs=103,physical_inputs=102,transport_packets=packet_evidence,full_packed_identity=pin(packed),full_decoded_identity=pin(decoded),all73_historical_objects=objects,all13_original_definitions=True,original9567_tail=pin(tail),all24_batches_and3043_cases=True,complete_request_inverses=request_rows,AST_files=ast_rows,complete_source_native_binding_executed=False,full_prefix_executed=False,new3043_qualification=None)
 rc=0
except BaseException as e:R.update(status="FAIL_EXACT3043_PREPARATION_ONLY",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
finally:
 R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,pid=os.getpid())
 rp=put(out/"REPORT.json",enc(R));hp=put(out/"HANDOFF.json",enc({"status":R["status"],"report":rp,"source":sp,"request":qp,"native_executed":False,"prefix_executed":False}));print(json.dumps({"status":R["status"],"report":rp,"handoff":hp,"exit_code":rc},sort_keys=True),flush=True)
raise SystemExit(rc)
