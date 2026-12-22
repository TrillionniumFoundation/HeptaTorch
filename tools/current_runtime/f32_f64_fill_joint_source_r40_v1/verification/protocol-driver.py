import hashlib,json,os,stat,sys,tokenize,io,types,traceback,difflib,struct
from pathlib import Path
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("use -I -S -B without -O")
q=json.load(sys.stdin);O=Path(q["root"]);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={};trees={}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.lstat(),k))for k in P}
def read(path,expected=None):
 p=Path(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"non-symlink input");before=ph(p);st=p.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular input");raw=p.read_bytes();need(ph(p)==before,"physical identity changed")
 if expected is not None:
  need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"whole input pin "+str(p))
  if"physical"in expected:need(before==expected["physical"],"fixed original physical identity")
 state={**pin(raw),"physical":before};need(str(p)not in watched or watched[str(p)]==state,"accepted input changed");watched[str(p)]=state;return raw
def put(rel,raw):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(raw)==len(raw),"full output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"full readback");outputs[str(p)]={**pin(raw),"physical":ph(p)};return{"path":str(p),**pin(raw)}
def accept_tree(root):
 members=[]
 for directory,ds,fs in os.walk(root,followlinks=False):
  for name in ds:need(not(Path(directory)/name).is_symlink(),"output symlink")
  for name in fs:
   p=Path(directory)/name;read(p);members.append(p.relative_to(root).as_posix())
 trees[str(root)]=sorted(members)
def load_module(row,name):
 raw=read(row["path"],row);m=types.ModuleType(name);m.__file__=row["path"];exec(compile(raw,row["path"],"exec"),m.__dict__);return m
need(not O.exists()and not any(x.is_symlink()for x in(O,*O.parents)),"fresh output")
O.mkdir(mode=0o700,parents=True);put("run.py",q["script"].encode());put("request.json",js(q))
try:
 check=load_module(q["check"],"fixed_finite_check");supervisor=load_module(q["supervisor"],"fixed_finite_supervisor")
 body_report=json.loads(read(q["body_report"]["path"],q["body_report"]));need(body_report["status"]=="PASS_SOURCE_MERGE_INVERSES_ONLY"and body_report["functions"]==3935 and body_report["full_runtime_inverse"]and body_report["full13_client_inverse"],"fixed3935 body/client source carrier")
 cold=json.loads(read(q["cold_report"]["path"],q["cold_report"]));need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32765 and cold["native_compiler_and_linker_processes"]==41 and not cold["objects_reused"]and cold["all_input_and_output_bytes_and_nine_physical_fields_unchanged"]and cold["all_accepted_output_tree_membership_unchanged"],"actual fixed40unit cold qualification")
 need(cold["source"]["functions"]==3935 and cold["source"]["units_planned"]==40 and cold["source"]["source_sha256"]==q["products"]["runtime"]["sha256"],"same native source")
 cold_products=cold["products"]["cold1"]
 for key,name in(("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):need(cold_products["whole_products"][name]=={k:q["products"][key][k]for k in("bytes","sha256")}and str(Path(cold_products["directory"])/name)==q["products"][key]["path"],"same cold product "+key)
 need(cold_products["build"]=={k:q["products"]["build"][k]for k in("bytes","sha256")}and str(Path(cold_products["directory"])/"build.json")==q["products"]["build"]["path"],"same cold build")
 front=json.loads(read(q["frontend_contract"]["path"],q["frontend_contract"]))
 need(front["schema"]=="heptatorch.joint3935-explicit-client.r40.v1"and front["module_count"]==13 and front["modules"]==q["modules"]and front["source_report"]==q["body_report"]and front["fixture_or_comparator_changes"]is False and front["numerical_qualification_transferred"]is False,"explicit new thirteen-module source contract")
 front_report=json.loads(read(q["frontend_report"]["path"],q["frontend_report"]))
 need(front_report==body_report and{n:{k:r[k]for k in("path","bytes","sha256","physical")}for n,r in front_report["client"].items()}==q["modules"],"full new client source inverse report")
 for row in q["products"].values():read(row["path"],row)
 client=O/"client/heptatorch";need(len(q["modules"])==13,"exact thirteen modules")
 for name,row in q["modules"].items():need(name==Path(name).name and name.endswith(".py"),"module member");put("client/heptatorch/"+name,read(row["path"],row))
 need({p.name for p in client.iterdir()}==set(q["modules"]),"closed thirteen-module client")
 raw=read(q["protocol"]["path"],q["protocol"]);old=read(q["original_protocol"]["path"],q["original_protocol"]);new_tokens=list(tokenize.generate_tokens(io.StringIO(raw.decode()).readline));old_tokens=list(tokenize.generate_tokens(io.StringIO(old.decode()).readline));need(len(new_tokens)==len(old_tokens),"same protocol token population")
 differences=[]
 for a,b in zip(old_tokens,new_tokens):
  if(a.type,a.string)!=(b.type,b.string):
   need(a.type==b.type==tokenize.NUMBER and(a.string,b.string)in(("60131","60136"),("60132","60137")),"only two wire IDs rebound");differences.append({"old":a.string,"new":b.string,"line":a.start[0],"column":a.start[1]})
 need(len(differences)==18 and old.replace(b"60131",b"60136").replace(b"60132",b"60137")==raw,"complete protocol inverse")
 old_except=b"except h.NativeError as error:assert error.status==6,error.status"
 new_except=b'except RuntimeError as error:assert type(error) is RuntimeError and str(error)=="HIA request rejected with status 6: stale Saved version or invalid lifetime operation",repr(error)'
 need(raw.count(old_except)==1 and raw.count(new_except)==0,"unique mapped Saved refusal boundary")
 compat=raw.replace(old_except,new_except);need(compat.count(new_except)==1 and compat.replace(new_except,old_except)==raw,"entire protocol byte inverse")
 entry=put("source/test_protocol_status6_compat.py",compat);put("originals/test_protocol.py",old);put("originals/test_protocol_wire_rebound.py",raw);put("protocol-wire-delta.json",js(differences))
 put("protocol-exception-delta.json",js({"old":old_except.decode(),"new":new_except.decode(),"original":pin(raw),"adapted":pin(compat),"complete_inverse":True,"population_unchanged":36,"all_other_source_bytes_unchanged":True}))
 put("protocol-exception.patch","".join(difflib.unified_diff(raw.decode().splitlines(True),compat.decode().splitlines(True),fromfile="test_protocol_wire_rebound.py",tofile="test_protocol_status6_compat.py")).encode())
 profile=put("profile.json",js({"schema":"heptatorch.views-40unit-explicit-products-client.r40.v1","products":q["products"],"cold_report":q["cold_report"],"bindings":str(O/"client"),"modules":{n:{k:r[k]for k in("bytes","sha256")}for n,r in q["modules"].items()}}))
 accept_tree(client);phase_root=O/"phases";phase_root.mkdir(mode=0o700);native_output=O/"native-protocol"
 argv=["/usr/bin/python3","-I","-S","-B",entry["path"],"--binary",q["products"]["image"]["path"],"--bindings",str(O/"client"),"--output",str(native_output)]
 terminal=check.run_phase(phase_root,"protocol36",argv,180,supervisor.supervise)
 accept_tree(phase_root);accept_tree(native_output)
 actual=json.loads(read(native_output/"report.json"));need(actual["status"]=="PASS"and actual["passed"]==36 and actual["clean_eof"]and actual["binary_sha256"]==q["products"]["image"]["sha256"],"all original thirty-six protocol checks")
 trace=json.loads(read(native_output/"session/transport.json"));need(trace["exit_code"]==0 and trace["clean_eof"]and trace["completed_frames"]==actual["frames"],"full native terminal and frame count")
 def frames(blob,magic):
  result=[];offset=0
  while offset<len(blob):
   need(len(blob)-offset>=16,"complete independent frame header");m,n=struct.unpack_from("<8sQ",blob,offset);need(m==magic and 32<=n<=1048576 and offset+16+n<=len(blob),"complete independent frame extent")
   result.append(blob[offset:offset+16+n]);offset+=16+n
  need(offset==len(blob),"entire frame file consumed");return result
 req_frames=frames(read(native_output/"session/requests.frames.bin"),b"HTOWNR01")
 res_frames=frames(read(native_output/"session/responses.frames.bin"),b"HTOWNS01")
 events=[json.loads(line)for line in read(native_output/"session/frames.jsonl").splitlines()]
 need(len(req_frames)==len(res_frames)==len(events)==actual["frames"],"full independent frame population")
 saved=[]
 for index,(req_frame,res_frame,event)in enumerate(zip(req_frames,res_frames,events),1):
  need(event["frame"]==index and event["request"]==pin(req_frame)and event["response"]==pin(res_frame),"complete paired frame integrity")
  response=res_frame[16:];magic,version,count,status=struct.unpack_from("<8s3Q",response)
  need(magic==b"HTORSP03"and version==3 and event["status"]==status,"independent response status header")
  if status:need(count==0 and len(response)==32,"refusal contains no trial records")
  else:
   at=32
   for _ in range(count):
    need(at+32<=len(response),"complete response record");_,error,_,extent=struct.unpack_from("<4Q",response,at);at+=32
    need(error==0 and at+extent<=len(response),"complete successful payload");at+=extent
   need(at==len(response),"entire successful response consumed")
  if status==6:
   request=req_frame[16:];need(request[:8]==b"HTORCH03"and struct.unpack_from("<Q",request,8)[0]==1 and struct.unpack_from("<Q",request,32)[0]in(57,58),"Saved refusal belongs to backward request")
   saved.append({"frame":index,"opcode":struct.unpack_from("<Q",request,32)[0],"status":status,"request":pin(req_frame),"response":pin(res_frame)})
 need(len(saved)==1,"exactly one original Saved-version refusal")
 put("saved-status6-wire-proof.json",js({"saved_refusals":saved,"complete_frames":len(events),"all_complete_request_response_event_bytes_match":True}))
 request=json.loads(read(phase_root/"protocol36-request.json"));need(request=={"argv":argv,"timeout_seconds":180,"environment":{"PATH":""},"automatic_retry":False},"actual phase request")
 need(json.loads(read(phase_root/"protocol36-terminal.json"))==terminal,"exact phase terminal")
 for stream in("stdout","stderr"):need(pin(read(phase_root/("protocol36."+stream)))==terminal[stream],"full phase streams")
 for path,row in list(watched.items()):read(path,row)
 for path,row in outputs.items():need(ph(Path(path))==row["physical"]and pin(Path(path).read_bytes())=={k:row[k]for k in("bytes","sha256")},"all output bytes and nine physical fields")
 for root,members in trees.items():need(sorted(p.relative_to(root).as_posix()for p in Path(root).rglob("*")if p.is_file())==members,"accepted tree final membership")
 report={"schema":"heptatorch.joint3935-protocol36-status6-compat-qualified.r40.v1","status":"PASS_36_PROTOCOL_WITH_EXPLICIT_STATUS6_EXCEPTION_ADAPTER","original_unadapted_protocol_passed":False,"native_status6_independently_verified":True,"passed":36,"frames":actual["frames"],"original_report":pin(read(native_output/"report.json")),"profile":profile,"native_products":q["products"],"protocol_exact_source_inverse":True,"wire_numeric_tokens_changed":18,"phase":terminal,"inputs":watched,"outputs":outputs,"accepted_trees":trees,"all_full_bytes_nine_fields_and_membership_unchanged":True,"Torch_executed":False,"all17_full_rewrite_gates":"HOLD","defaults_changed":False}
 rp=put("report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"passed":36,"frames":actual["frames"],"profile":profile,"original_report":{"path":str(native_output/"report.json"),**report["original_report"]}},sort_keys=True),flush=True)
except BaseException:
 put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc(),"watched_inputs":watched}));raise
