import hashlib,json,os,stat,sys,tokenize,io,types,traceback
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
 repo=O/"repository";source_rows={}
 for name,row in q["test_sources"].items():
  raw=read(row["path"],row);source_rows[name]=put("repository/tools/current_runtime/view_grad_version_v1/"+name,raw)
 for rel,row in q["git_dependencies"].items():
  raw=row["text"].encode();need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob"],"whole immutable Git blob")
  source_rows[rel]=put("repository/"+rel,raw)
 for name,row in q["guard_provenance"].items():put("originals/"+name,read(row["path"],row))
 guard=put("torch_guard.py",q["guard_script"].encode());compile(q["guard_script"],guard["path"],"exec")
 profile=put("profile.json",js({"schema":"heptatorch.views-40unit-explicit-products-client.r40.v1","products":q["products"],"cold_report":q["cold_report"],"bindings":str(O/"client"),"modules":{n:{k:r[k]for k in("bytes","sha256")}for n,r in q["modules"].items()}}))
 accept_tree(client);accept_tree(repo);phase_root=O/"phases";phase_root.mkdir(mode=0o700)
 report={"schema":"heptatorch.joint3935-original140-softmax12-finite.r40.v1","status":"RUNNING","groups":{},"profile":profile,"products":q["products"],"all17_full_rewrite_gates":"HOLD","defaults_changed":False,"original_comparison_functions_unchanged":True,"production_oracle_qualified":False}
 for label,entry_name,count in (("views140","test_views.py",140),("softmax12","test_softmax.py",12)):
  native_output=O/(label+"-actual");guard_output=O/(label+"-guard")
  closure=[{"path":path,**state}for path,state in{**watched,**outputs}.items()]
  request={"entry":source_rows[entry_name],"argv":["--binary",q["products"]["image"]["path"],"--bindings",str(O/"client"),"--output",str(native_output)],"guard_output":str(guard_output),"inputs":closure}
  request_pin=put(label+"-guard-request.json",js(request))
  argv=[q["python"],"-I","-B",guard["path"],"--request",request_pin["path"],"--request-sha256",request_pin["sha256"]]
  put("phases/"+label+"-request.json",js({"argv":argv,"timeout_seconds":600,"environment":{"PATH":""},"automatic_retry":False}))
  with(phase_root/(label+".stdout")).open("xb")as sout,(phase_root/(label+".stderr")).open("xb")as serr:
   supervision=supervisor.supervise(argv,sout,serr,600)
  stdout=read(phase_root/(label+".stdout"));stderr=read(phase_root/(label+".stderr"))
  terminal={"name":label,"supervision":supervision,"stdout":pin(stdout),"stderr":pin(stderr),"original_entry":source_rows[entry_name]}
  terminal_pin=put("phases/"+label+"-terminal.json",js(terminal))
  for p in (native_output,guard_output):
   if p.is_dir():accept_tree(p)
  actual=json.loads(read(native_output/"report.json"))if(native_output/"report.json").is_file()else None
  observed_guard=json.loads(read(guard_output/"report.json"))if(guard_output/"report.json").is_file()else None
  transports=[]
  if native_output.is_dir():
   for path in sorted(native_output.rglob("transport.json")):
    data=json.loads(read(path));transports.append({"path":str(path),"complete":data["exit_code"]==0 and data["clean_eof"]and data["process_stopped"]and data["cleanup_errors"]==[]and data["automatic_request_retry"]is False and data["binary_before"]==data["binary_after"]=={k:q["products"]["image"][k]for k in("bytes","sha256")},"frames":data["completed_frames"],"report":pin(read(path))})
  expected_schema="heptatorch.view-family-differential.v1"if label=="views140"else"heptatorch.view-family-original-softmax.v1"
  complete=bool(supervision["status"]=="PASS"and supervision["exit_code"]==0 and supervision["started"]and not supervision["timed_out"]and not supervision["interrupted"]and supervision["supervisor_reaped"]and supervision["all_owned_children_reaped"]and supervision["cleanup_complete"]and supervision["remaining"]==[]and actual and actual["schema"]==expected_schema and actual["status"]=="PASS"and actual["passed"]==count and len(actual["cases"])==count and actual["binary_sha256"]==q["products"]["image"]["sha256"]and observed_guard and observed_guard["status"]=="PASS_COMPLETE_INSTALL_AND_ORIGINAL_TEST"and observed_guard["installed_members"]==12567 and observed_guard["installed_bytes"]==751277549 and observed_guard["actual_installed_full_bytes_modes_and_nine_fields_unchanged"]and observed_guard["all_fixed_inputs_full_bytes_nine_fields_unchanged"]and len(transports)==count and all(t["complete"]for t in transports)and sum(t["frames"]for t in transports)==actual["frames"])
  report["groups"][label]={"status":"PASS"if complete else"FAIL","expected_cases":count,"actual_passed":actual.get("passed")if actual else None,"actual_failed":actual.get("failed")if actual else None,"original_report":{"path":str(native_output/"report.json"),**pin(read(native_output/"report.json"))}if actual else None,"guard_report":{"path":str(guard_output/"report.json"),**pin(read(guard_output/"report.json"))}if observed_guard else None,"terminal":terminal_pin,"transports":transports,"phase_supervision":supervision}
  print(json.dumps({"group":label,"status":report["groups"][label]["status"],"passed":report["groups"][label]["actual_passed"],"failed":report["groups"][label]["actual_failed"],"exit_code":supervision["exit_code"]},sort_keys=True),flush=True)
 accept_tree(phase_root)
 for path,row in list(watched.items()):read(path,row)
 for path,row in outputs.items():need(ph(Path(path))==row["physical"]and pin(Path(path).read_bytes())=={k:row[k]for k in("bytes","sha256")},"all output bytes and nine physical fields")
 for root,members in trees.items():need(sorted(p.relative_to(root).as_posix()for p in Path(root).rglob("*")if p.is_file())==members,"accepted tree final membership")
 report.update(status="PASS_ORIGINAL_140_AND_12"if all(g["status"]=="PASS"for g in report["groups"].values())else"FAIL_ORIGINAL_FINITE_MATRIX",inputs=watched,outputs=outputs,accepted_trees=trees,all_full_bytes_nine_fields_and_membership_unchanged=True,original_pip_install_receipt_admitted=False,official_wheel_archive_read_this_run=False)
 rp=put("report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"groups":{k:{n:v[n]for n in("status","actual_passed","actual_failed","original_report","guard_report")}for k,v in report["groups"].items()}},sort_keys=True),flush=True)
 need(report["status"]=="PASS_ORIGINAL_140_AND_12","original finite numerical matrix did not pass")
except BaseException:
 put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc(),"watched_inputs":watched}));raise
