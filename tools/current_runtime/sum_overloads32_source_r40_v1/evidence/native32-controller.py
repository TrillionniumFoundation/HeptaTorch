"""Run the unchanged frozen sum-overloads32 observer, strict complete comparison and saved wire."""
import hashlib,importlib.util,json,os,stat,struct,sys,traceback,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);os.umask(0o077);O.mkdir(mode=0o700,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={};outputs={};trees={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 p=Path(p);s=p.lstat();a={k:str(getattr(s,k))for k in F};need(p.is_absolute()and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"single regular direct path")
 b=p.read_bytes();need(a=={k:str(getattr(p.lstat(),k))for k in F},"stable full input")
 row={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":a}
 if pin:need(len(b)==pin["bytes"]and sha(b)==pin["sha256"],"full input pin "+str(p))
 return b,row
def bind(p,pin=None):
 b,s=read(p,pin);need(str(p)not in watch or watch[str(p)]==s,"input unchanged");watch[str(p)]=s;return b
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);data,s=read(p);need(data==b,"whole write readback");outputs[str(p)]=s;return{k:s[k]for k in("path","bytes","sha256")}
def loadmod(p,b,name):
 m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def accept_tree(p):
 p=Path(p);need(str(p)not in trees,"tree accepted once");members=[]
 for d,dirs,files in os.walk(p,followlinks=False):
  for n in dirs:need(not(Path(d)/n).is_symlink(),"no output directory symlink")
  for n in files:
   f=Path(d)/n;_,s=read(f);need(str(f)not in outputs or outputs[str(f)]==s,"completed output stable");outputs[str(f)]=s;members.append(str(f.relative_to(p)))
 trees[str(p)]=sorted(members)
def checked(p):
 b,s=read(p);need(str(p)in outputs and outputs[str(p)]==s,"accepted complete output");return b
def watch_phase(label,terminal,argv,timeout):
 for suffix in("-request.json","-terminal.json",".stdout",".stderr"):
  p=O/(label+suffix);_,s=read(p);outputs[str(p)]=s
 check.exact({"argv":argv,"timeout_seconds":timeout,"environment":{"PATH":""},"automatic_retry":False},json.loads(checked(O/(label+"-request.json"))),label+" actual request")
 check.exact(terminal,json.loads(checked(O/(label+"-terminal.json"))),label+" actual terminal")
 for stream in("stdout","stderr"):need({k:outputs[str(O/(label+"."+stream))][k]for k in("bytes","sha256")}==terminal[stream],"whole completed streams")
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated controller")
 put("controller.py",q["script"].encode());put("input.json",js(q))
 idx=bind(q["fixture"]["index"]["path"],q["fixture"]["index"]);fixture=json.loads(idx);need(fixture["schema"]=="heptatorch.sum-overloads32.fixture-inputs.r40.v1","fixed 32-case fixture")
 for row in fixture["files"]:bind(Path(q["fixture"]["root"])/row["path"],row)
 ref=bind(q["reference"]["path"],q["reference"]);ref2=bind(q["reference2"]["path"],q["reference2"]);need(ref==ref2,"actual independent references byte-identical")
 reference=[json.loads(line)for line in ref.splitlines()];need(len(reference)==32,"complete reference")
 modules=json.loads(bind(q["client_index"]["path"],q["client_index"]));need(len(modules)==13,"all13")
 for name,pin in modules.items():bind(Path(q["bindings"])/name,pin)
 for pin in q["products"].values():bind(pin["path"],pin)
 cold=json.loads(bind(q["cold_report"]["path"],q["cold_report"]));need(cold["status"]=="PASS_ONE_COLD_BUILD"and cold["actual_elf_external_calls"]==32768,"qualified cold bound")
 source={}
 for name,pin in q["source_files"].items():
  raw=bind(pin["path"],pin);source[name]=put("source/"+name,raw)
 need(set(source)=={"observer.py","common.py","runner.py","transport.py"},"complete source closure")
 for name in("observer.py","common.py"):
  fp=next(x for x in fixture["files"]if x["path"]=="source/"+name);need(source[name]["bytes"]==fp["bytes"]and source[name]["sha256"]==fp["sha256"],"original observer and common exact")
 cr=bind(q["check"]["path"],q["check"]);sr=bind(q["supervisor"]["path"],q["supervisor"]);check=loadmod(q["check"]["path"],cr,"fixed_native12_check");supervisor=loadmod(q["supervisor"]["path"],sr,"fixed_native12_supervisor")
 profile={"schema":"heptatorch.gradfn.native-observation.r40.v1","cases":32,"groups":{"float32":16,"float64":16},"fixture":q["fixture"],"bindings":q["bindings"],"modules":modules,"products":q["products"],"source":source,"reference":q["reference"],"reference2":q["reference2"],"scope":{"frozen_observer_modified":False,"events_normalized":False,"native_graph_identity_inferred":False,"missing_fields_substituted":False,"full_pytorch_rewrite_complete":False}}
 pp=put("profile.json",js(profile));put("inputs-before.json",js(watch));phases=[]
 for mode in("native","replay"):
  argv=["/usr/bin/python3","-I","-S","-B",source["runner.py"]["path"],"--profile",pp["path"],"--profile-sha256",pp["sha256"],"--mode",mode,"--output",str(O/mode)]
  if mode=="replay":argv+=["--replay",str(O/"native")]
  terminal=check.run_phase(O,mode+"-phase",argv,180,supervisor.supervise);watch_phase(mode+"-phase",terminal,argv,180);phases.append(terminal);accept_tree(O/mode)
 nr=json.loads(checked(O/"native/report.json"));rr=json.loads(checked(O/"replay/report.json"));native_raw=checked(O/"native/case-results.jsonl");replay_raw=checked(O/"replay/case-results.jsonl")
 need(native_raw==replay_raw,"entire native/replay observations including all lifetime checks");rows=[json.loads(line)for line in native_raw.splitlines()]
 need(len(rows)==len(reference)==32 and nr["cases"]==rr["cases"]==32,"exact full population")
 differences=[];fields_count=[0]
 def walk(x,y,path):
  fields_count[0]+=1
  if type(x)is not type(y):return[{"field":path,"reference":x,"candidate":y,"reason":"type"}]
  if isinstance(x,dict):
   if set(x)!=set(y):return[{"field":path,"reference_keys":sorted(x),"candidate_keys":sorted(y)}]
   result=[]
   for k in sorted(x):result.extend(walk(x[k],y[k],path+"."+k))
   return result
  if isinstance(x,list):
   if len(x)!=len(y):return[{"field":path,"reference_length":len(x),"candidate_length":len(y)}]
   result=[]
   for i,(u,v)in enumerate(zip(x,y)):result.extend(walk(u,v,path+"["+str(i)+"]"))
   return result
  same=struct.pack("<d",x)==struct.pack("<d",y)if isinstance(x,float)else x==y
  return[]if same else[{"field":path,"reference":x,"candidate":y}]
 passed=0
 for r,a in zip(reference,rows):
  need(r["case_id"]==a["case_id"]==a["semantic"]["case_id"],"original order")
  delta=walk(r,a["semantic"],"semantic")
  if delta:differences.append({"case_id":r["case_id"],"differences":delta})
  else:passed+=1
 dp=put("differences.json",js(differences))
 for path,members in trees.items():
  observed=[]
  for d,dirs,files in os.walk(path,followlinks=False):
   for n in dirs:need(not(Path(d)/n).is_symlink(),"no final directory symlink")
   for n in files:observed.append(str((Path(d)/n).relative_to(path)))
  need(sorted(observed)==members,"accepted tree membership unchanged")
 for p,s in list(outputs.items()):need(read(p,s)[1]==s,"all accepted bytes and nine fields unchanged")
 for p,s in list(watch.items()):need(read(p,s)[1]==s,"all input bytes and nine fields unchanged")
 put("inputs-after.json",js(watch));put("accepted-output-states.json",js(outputs));put("accepted-output-trees.json",js(trees))
 report={"schema":"heptatorch.sum-overloads32.native-strict-qualification.r40.v1","status":"PASS"if passed==32 and nr["lifetime_pass"]and rr["lifetime_pass"]else"FAIL","cases":32,"passed":passed,"failed":32-passed,"compared_fields":fields_count[0],"lifetime_pass":nr["lifetime_pass"]and rr["lifetime_pass"],"complete_saved_wire_replay_equal":True,"native_sessions":nr["sessions"],"native_frames":nr["frames"],"native_commands":nr["commands"],"captured":nr["captured"],"setup_or_observer_raised":nr["setup_or_observer_raised"],"reference":q["reference"],"reference2":q["reference2"],"profile":pp,"products":q["products"],"cold_report":q["cold_report"],"differences":dp,"phases":phases,"accepted_output_files":len(outputs),"accepted_output_trees":len(trees),"all_inputs_and_accepted_outputs_full_bytes_and_nine_fields_unchanged":True,"all_completed_phase_receipts_and_streams_bound":True,"all_completed_tree_memberships_bound":True,"frozen_population_observer_expected_unchanged":True,"expected_fields_dropped":False,"float_tolerance":None,"NaN_or_signed_zero_normalization":False,"Torch_executed":False,"expected_values_or_node_names_computed":False,"production_oracle_qualified":False,"full_pytorch_rewrite_complete":False}
 rp=put("report.json",js(report));print(json.dumps({"report":rp,**{k:report[k]for k in("status","cases","passed","failed","compared_fields","lifetime_pass","complete_saved_wire_replay_equal","native_frames","native_commands")}},sort_keys=True),flush=True)
except BaseException:
 put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
