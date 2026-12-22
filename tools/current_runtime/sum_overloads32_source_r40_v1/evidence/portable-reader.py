"""Source-only complete source/frontend reader of the sum32 portable layer."""
import hashlib,json,os,stat,sys,types,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);os.umask(0o077);O.mkdir(mode=0o700,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={};outputs={};phases=[]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);st=p.lstat();s={k:str(getattr(st,k))for k in F};need(p.is_absolute()and stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"regular direct")
 raw=p.read_bytes();need(s=={k:str(getattr(p.lstat(),k))for k in F},"stable full file")
 row={**pin(raw),"physical":s}
 if expected:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"complete pinned file")
 return raw,row
def bind(p,expected=None):
 raw,s=read(p,expected);need(str(p)not in watch or watch[str(p)]==s,"stable input");watch[str(p)]=s;return raw
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);raw,s=read(p);need(raw==b,"whole write readback");outputs[str(p)]=s;return{"path":str(p),**pin(b)}
def module(p,b,n):
 m=types.ModuleType(n);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def phase(name,argv,success,reason=None):
 err=None
 try:check.run_phase(O,name,argv,90,supervisor.supervise)
 except Exception as e:err={"type":type(e).__name__,"message":str(e)}
 receipts={}
 for suffix in("-request.json","-terminal.json",".stdout",".stderr"):
  p=O/(name+suffix);raw,s=read(p);outputs[str(p)]=s;receipts[suffix]={"bytes":len(raw),"sha256":pin(raw)["sha256"],"text":raw.decode()}
 req=json.loads(receipts["-request.json"]["text"]);t=json.loads(receipts["-terminal.json"]["text"])
 check.exact(req,{"argv":argv,"timeout_seconds":90,"environment":{"PATH":""},"automatic_retry":False},name+" exact argv")
 need(t["started"]and t["process_exited"]and not t["timed_out"]and not t["interrupted"]and t["stream_files_closed"],"actual terminal complete")
 sv=t["supervision"];need(sv["cleanup_complete"]and sv["all_owned_children_reaped"]and sv["supervisor_reaped"]and not sv["remaining"]and sv["receipt_framed_complete"],"owned process cleanup complete")
 for stream in("stdout","stderr"):need(t[stream]=={k:receipts["."+stream][k]for k in("bytes","sha256")},"full stream binding")
 if success:need(t["exit_code"]==0 and err is None,"source phase succeeds")
 else:
  need(type(t["exit_code"])is int and t["exit_code"]!=0 and err is not None,"actual rejected invocation")
  need(reason in receipts[".stderr"]["text"],"specific rejection reason")
 phases.append({"name":name,"expected_success":success,"request":req,"terminal":t,"caught_run_phase_error":err,"stream_records":receipts})
 return t
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated reader")
 put("reader.py",q["script"].encode());put("request.json",js(q))
 package=Path(q["package"]);ir=bind(package/"INPUTS.json",q["inputs"]);idx=json.loads(ir)
 core={n:bind(package/n,row)for n,row in idx["files"].items()};contract=json.loads(core["CONTRACT.json"])
 need(contract["schema"]=="heptatorch.sum-overloads32-source.r40.v1","exact sum32 contract")
 inputs={}
 for side,key in(("parent","basis"),("target","target")):
  root=Path(q[key]);files={}
  for name,row in contract[side]["files"].items():files[name]=bind(root/name,row)
  inputs[side]=files
 need(len(inputs["parent"])==len(inputs["target"])==45,"exact full source population")
 frontend=json.loads(core["FRONTEND.json"]);frontend_inputs={}
 need(frontend["schema"]=="heptatorch.sum-overloads32-frontend.r40.v1","exact frontend contract")
 for side,key in(("parent","frontend_basis"),("target","frontend_target")):
  root=Path(q[key]);frontend_inputs[side]={n:bind(root/n,row)for n,row in frontend[side]["modules"].items()}
 need(len(frontend_inputs["parent"])==len(frontend_inputs["target"])==13,"complete thirteen modules on each side")
 cr=bind(q["check"]["path"],q["check"]);sr=bind(q["supervisor"]["path"],q["supervisor"])
 check=module(q["check"]["path"],cr,"source_reader_check");supervisor=module(q["supervisor"]["path"],sr,"source_reader_supervisor")
 put("inputs-before.json",js(watch))
 prefix=["/usr/bin/python3","-I","-S","-B",str(package/"apply.py")]
 forward=O/"forward";phase("forward",prefix+["--basis",q["basis"],"--output",str(forward),"--inputs-sha256",q["inputs"]["sha256"]],True)
 frraw,frstate=read(forward/"source-reconstruction-report.json");outputs[str(forward/"source-reconstruction-report.json")]=frstate
 fr=json.loads(frraw);need(fr["status"]=="PASS_EXACT_SOURCE_RECONSTRUCTION"and fr["direction"]=="forward","actual forward report")
 for n,b in inputs["target"].items():
  raw,s=read(forward/n);need(raw==b,"entire target file bytes");outputs[str(forward/n)]=s
 outputs[str(forward/"source-reconstruction-report.json")]=read(forward/"source-reconstruction-report.json")[1]
 reverse=O/"reverse";phase("reverse",prefix+["--basis",str(forward),"--output",str(reverse),"--inputs-sha256",q["inputs"]["sha256"],"--reverse"],True)
 rrraw,rrstate=read(reverse/"source-reconstruction-report.json");outputs[str(reverse/"source-reconstruction-report.json")]=rrstate
 rr=json.loads(rrraw);need(rr["status"]=="PASS_EXACT_SOURCE_RECONSTRUCTION"and rr["direction"]=="reverse","actual reverse report")
 for n,b in inputs["parent"].items():
  raw,s=read(reverse/n);need(raw==b,"entire inverse file bytes");outputs[str(reverse/n)]=s
 outputs[str(reverse/"source-reconstruction-report.json")]=read(reverse/"source-reconstruction-report.json")[1]
 invalid=O/"invalid-payload-package";invalid.mkdir(mode=0o700)
 corrupt_name=contract["changed_functions"]["publicinspect_typed_body_v1"]["new"]
 for n,b in {**core,"INPUTS.json":ir}.items():put("invalid-payload-package/"+n,b+b" "if n==corrupt_name else b)
 badout=O/"rejected-corrupt-output";phase("reject-corrupt",["/usr/bin/python3","-I","-S","-B",str(invalid/"apply.py"),"--basis",q["basis"],"--output",str(badout),"--inputs-sha256",q["inputs"]["sha256"]],False,"exact input bytes");need(not badout.exists(),"corrupt payload rejected before output")
 badparent=O/"rejected-parent-output";phase("reject-parent",prefix+["--basis",q["wrong_parent"],"--output",str(badparent),"--inputs-sha256",q["inputs"]["sha256"]],False,"exact input bytes");need(not badparent.exists(),"wrong parent rejected before output")
 exists=O/"existing-output";exists.mkdir(mode=0o700);marker=put("existing-output/marker.txt",b"existing-output-must-remain\n");before=read(exists/"marker.txt")[1]
 phase("reject-existing",prefix+["--basis",q["basis"],"--output",str(exists),"--inputs-sha256",q["inputs"]["sha256"]],False,"output must be absent")
 need(read(exists/"marker.txt")[1]==before and sorted(p.name for p in exists.iterdir())==["marker.txt"],"existing output complete bytes identity and membership untouched")
 optimized=O/"rejected-optimized-output";phase("reject-optimized",["/usr/bin/python3","-I","-S","-B","-O",str(package/"apply.py"),"--basis",q["basis"],"--output",str(optimized),"--inputs-sha256",q["inputs"]["sha256"]],False,"unoptimized")
 need(not optimized.exists(),"optimized rejected before output")
 fprefix=["/usr/bin/python3","-I","-S","-B",str(package/"apply_frontend.py")]
 fforward=O/"frontend-forward";phase("frontend-forward",fprefix+["--basis",q["frontend_basis"],"--output",str(fforward),"--inputs-sha256",q["inputs"]["sha256"]],True)
 for n,b in frontend_inputs["target"].items():
  raw,state=read(fforward/n);need(raw==b,"entire frontend target bytes");outputs[str(fforward/n)]=state
 ffr=json.loads(phases[-1]["stream_records"][".stdout"]["text"]);need(ffr["status"]=="PASS_EXACT_THIRTEEN_MODULES"and ffr["direction"]=="forward","frontend actual report")
 freverse=O/"frontend-reverse";phase("frontend-reverse",fprefix+["--basis",str(fforward),"--output",str(freverse),"--inputs-sha256",q["inputs"]["sha256"],"--reverse"],True)
 for n,b in frontend_inputs["parent"].items():
  raw,state=read(freverse/n);need(raw==b,"entire frontend inverse bytes");outputs[str(freverse/n)]=state
 frr=json.loads(phases[-1]["stream_records"][".stdout"]["text"]);need(frr["status"]=="PASS_EXACT_THIRTEEN_MODULES"and frr["direction"]=="reverse","frontend actual inverse report")
 fbad=O/"frontend-rejected-corrupt-output";phase("frontend-reject-corrupt",["/usr/bin/python3","-I","-S","-B",str(invalid/"apply_frontend.py"),"--basis",q["frontend_basis"],"--output",str(fbad),"--inputs-sha256",q["inputs"]["sha256"]],False,"exact input pin");need(not fbad.exists(),"frontend corrupt rejected before output")
 fparent=O/"frontend-rejected-parent-output";phase("frontend-reject-parent",fprefix+["--basis",q["frontend_target"],"--output",str(fparent),"--inputs-sha256",q["inputs"]["sha256"]],False,"exact input pin");need(not fparent.exists(),"frontend wrong parent rejected before output")
 fexists=O/"frontend-existing-output";fexists.mkdir(mode=0o700);put("frontend-existing-output/marker.txt",b"existing-output-must-remain\n");fbefore=read(fexists/"marker.txt")[1]
 phase("frontend-reject-existing",fprefix+["--basis",q["frontend_basis"],"--output",str(fexists),"--inputs-sha256",q["inputs"]["sha256"]],False,"new separate output")
 need(read(fexists/"marker.txt")[1]==fbefore and sorted(p.name for p in fexists.iterdir())==["marker.txt"],"frontend existing output untouched")
 foptimized=O/"frontend-rejected-optimized-output";phase("frontend-reject-optimized",["/usr/bin/python3","-I","-S","-B","-O",str(package/"apply_frontend.py"),"--basis",q["frontend_basis"],"--output",str(foptimized),"--inputs-sha256",q["inputs"]["sha256"]],False,"unoptimized")
 need(not foptimized.exists(),"frontend optimized rejected before output")
 need(sorted(p.name for p in fforward.iterdir())==sorted(frontend["target"]["modules"]),"exact frontend forward population")
 need(sorted(p.name for p in freverse.iterdir())==sorted(frontend["parent"]["modules"]),"exact frontend inverse population")
 for path,state in list(watch.items()):need(read(path,state)[1]==state,"all input bytes and nine fields unchanged")
 for path,s in list(outputs.items()):need(read(path,s)[1]==s,"all accepted output bytes and nine fields unchanged")
 need(sorted(str(p.relative_to(forward))for p in forward.rglob("*")if p.is_file())==sorted([*contract["target"]["files"],"source-reconstruction-report.json"]),"exact forward file set")
 need(sorted(str(p.relative_to(reverse))for p in reverse.rglob("*")if p.is_file())==sorted([*contract["parent"]["files"],"source-reconstruction-report.json"]),"exact reverse file set")
 put("inputs-after.json",js(watch));put("accepted-output-states.json",js(outputs));pr=put("phase-records.json",js(phases))
 report={"schema":"heptatorch.sum32.independent-source-frontend-reader.r40.v1","status":"PASS","forward_complete_files":45,"reverse_complete_files":45,"all_target_files_byte_equal":True,"all_parent_inverse_files_byte_equal":True,"frontend_forward_complete_files":13,"frontend_reverse_complete_files":13,"source_rejects":4,"frontend_rejects":4,"rejects":8,"rejection_names":["corrupt_payload","wrong_exact_parent","existing_output","optimized_python"],"all_rejections_before_output_or_preserved_existing_output":True,"parent_runtime":contract["parent"]["files"]["tools/current_runtime/source/runtime.hepta"],"target_runtime":contract["target"]["files"]["tools/current_runtime/source/runtime.hepta"],"source_calls_including_support":contract["target"]["source_calls_including_support"],"all_inputs_and_accepted_outputs_full_bytes_and_nine_fields_unchanged":True,"all_actual_phase_requests_terminal_and_streams_bound":True,"phase_records":pr,"inputs":q["inputs"],"native_compiler_executed":False,"native_runtime_executed":False,"Torch_executed":False,"no_numerical_qualification_transferred":True,"all17_gates":"HOLD"}
 rp=put("report.json",js(report));print(json.dumps({"report":rp,"status":report["status"],"forward_files":45,"reverse_files":45,"frontend_forward_files":13,"frontend_reverse_files":13,"rejects":8},sort_keys=True),flush=True)
except BaseException:
 put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
