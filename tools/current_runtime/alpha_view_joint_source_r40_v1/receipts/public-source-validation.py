import ast,base64,gzip,hashlib,json,os,stat,subprocess,sys,traceback
from pathlib import Path
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):raise SystemExit("isolated unoptimized execution")
q=json.load(sys.stdin);O=Path(q["root"]);P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watched={};outputs={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.stat(),k))for k in P}
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular input")
 before=ph(p);st=p.stat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular input");b=p.read_bytes();need(before==ph(p),"physical stability")
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"full expected pin "+str(p))
 row={**pin(b),"physical":before};need(str(p)not in watched or watched[str(p)]==row,"input stable between reads");watched[str(p)]=row;return b
def put(rel,b):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"full write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output");outputs[str(p)]={**pin(b),"physical":ph(p)};return{"path":str(p),**pin(b)}
need(not O.exists()and not O.is_symlink()and not any(x.is_symlink()for x in O.parents),"absent output")
O.mkdir(mode=0o700);put("run.py",q["script"].encode());put("request.json",js(q))
try:
 mp=json.loads(read(q["map"]["path"],q["map"]));package=Path(q["package"]);files={}
 for row in mp["files"]:
  p=package/row["relative"];need(str(p)==row["path"],"exact package path");files[row["relative"]]=read(p,row)
 need(len(files)==q["package_files"],"exact closed package file count");need({p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==set(files),"exact closed package membership");need(pin(files["apply.py"])==q["entry"],"entry pin")
 contract=json.loads(files["contract.json"]);need(pin(files["contract.json"])==q["contract"],"contract pin")
 client_contract=json.loads(files["CLIENT_INPUTS.json"]);delta_raw=files["frontend-inverse/DELTA.json"];need(pin(delta_raw)==client_contract["delta"],"fixed client delta");client_delta=json.loads(delta_raw)
 need(client_contract["schema"]=="heptatorch.alpha-view-qualified-client-files.r40.v1"and client_delta["schema"]=="heptatorch.alpha-view-fixed-client-source-inverse.r40.v1","fixed client schemas")
 need(client_delta["base"]==client_contract["base_modules"]and client_delta["target"]==client_contract["qualified_modules"],"complete client contract sides")
 names=set(client_contract["qualified_modules"]);need(names==set(client_contract["base_modules"])and len(names)==13,"exact thirteen module population")
 need(set(client_contract["base_changed_file_paths"])=={"_tensor.py","_functional.py"},"two full parent files")
 before={};after={};client_rows=[]
 for name in sorted(names):
  need(name==Path(name).name and name.endswith(".py"),"module names")
  after[name]=files["qualified-client/heptatorch/"+name];need(pin(after[name])==client_contract["qualified_modules"][name],"complete qualified module")
  before[name]=files[client_contract["base_changed_file_paths"][name]]if name in client_contract["base_changed_file_paths"]else after[name]
  need(pin(before[name])==client_contract["base_modules"][name],"complete parent module")
  client_rows.append({"name":name,"before":pin(before[name]),"after":pin(after[name]),"changed":before[name]!=after[name]})
 need(sum(r["changed"]for r in client_rows)==2,"eleven unchanged complete modules")
 def tensor_methods(raw):
  lines=raw.splitlines(keepends=True);tree=ast.parse(raw);cl=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="Tensor")
  return{n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in cl.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 om=tensor_methods(before["_tensor.py"]);nm=tensor_methods(after["_tensor.py"]);need(set(om)==set(nm),"same method set")
 changed={n for n in om if om[n]!=nm[n]};need(changed==set(client_delta["whole_tensor_method_changes"])=={"select","narrow","expand"},"only three whole Tensor methods")
 fwd=before["_tensor.py"];rev=after["_tensor.py"]
 for name,row in client_delta["whole_tensor_method_changes"].items():
  old=row["old"].encode();new=row["new"].encode();need(om[name]==old and nm[name]==new and fwd.count(old)==1 and rev.count(new)==1,"complete unique recorded methods")
  fwd=fwd.replace(old,new);rev=rev.replace(new,old)
 need(fwd==after["_tensor.py"]and rev==before["_tensor.py"],"independent complete Tensor forward and inverse")
 append=client_delta["functional_append"].encode();need(before["_functional.py"]+append==after["_functional.py"]and after["_functional.py"][:-len(append)]==before["_functional.py"],"independent complete functional forward and inverse")
 defs=[n.name for n in ast.parse(append).body if isinstance(n,ast.FunctionDef)];need(defs==["_normalization_f32","softmax","log_softmax","softmin"],"exact four thin appended functions")
 client_receipt={"status":"PASS_THIRTEEN_COMPLETE_MODULES_AND_TWO_FILE_FULL_INVERSE","modules":client_rows,"whole_tensor_methods":sorted(changed),"functional_append":pin(append),"appended_functions":defs,"numerical_qualification_transferred":False}
 entry=package/"apply.py";runs=[]
 def execute(name,args,expected_code=None,fail=False):
  cmd=["/usr/bin/python3",*args];request={"argv":cmd,"timeout_seconds":120,"expected_failure":fail};put(name+"/request.json",js(request))
  cp=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False);so=put(name+"/stdout.bin",cp.stdout);se=put(name+"/stderr.bin",cp.stderr)
  term={"argv":cmd,"returncode":cp.returncode,"stdout":so,"stderr":se,"full_stdout_stderr":True};put(name+"/terminal.json",js(term));runs.append(term)
  if fail:need(cp.returncode!=0,"negative control rejected")
  else:need(cp.returncode==expected_code,"successful entry exit");need(not cp.stderr,"successful entry stderr")
  return cp
 forward=O/"forward";reverse=O/"reverse"
 cp=execute("forward-run",["-I","-S","-B",str(entry),"--basis",q["basis"],"--output",str(forward)],0)
 fr=json.loads(cp.stdout);need(fr["status"]=="PASS_EXACT_SOURCE_REPLAY_AND_FULL_INVERSE"and fr["complete_output_files"]==42 and fr["complete_inverse_files"]==40 and fr["functions"]==3920 and fr["units"]==38 and fr["calls"]==32761,"forward exact result")
 forward_report=read(fr["report"]["path"],fr["report"])
 cp=execute("reverse-run",["-I","-S","-B",str(entry),"--direction","reverse","--basis",str(forward/"candidate/tools/current_runtime/source"),"--output",str(reverse)],0)
 rr=json.loads(cp.stdout);need(rr["status"]=="PASS_EXACT_SOURCE_REPLAY_AND_FULL_INVERSE"and rr["complete_output_files"]==40 and rr["complete_inverse_files"]==42 and rr["functions"]==3905 and rr["units"]==36 and rr["calls"]==32768,"reverse exact result")
 reverse_report=read(rr["report"]["path"],rr["report"]);pair=[]
 for side,root,key in(("forward",forward,"target"),("reverse",reverse,"base")):
  actual={p.relative_to(root/"candidate").as_posix()for p in(root/"candidate").rglob("*")if p.is_file()};need(actual==set(contract[key]),"complete source file set")
  for rel,expected in contract[key].items():pair.append({"side":side,"file":rel,**pin(read(root/"candidate"/rel,expected))})
 guards=[]
 badout=O/"guard-optimized-output";execute("guard-optimized",["-O","-I","-S","-B",str(entry),"--basis",q["basis"],"--output",str(badout)],fail=True);need(not badout.exists(),"optimized no output");guards.append("python-O")
 badout=O/"guard-wrong-parent-output";execute("guard-wrong-parent",["-I","-S","-B",str(entry),"--basis",str(forward/"candidate/tools/current_runtime/source"),"--output",str(badout)],fail=True);need(not badout.exists(),"wrong parent no output");guards.append("wrong-fixed-parent")
 execute("guard-existing-output",["-I","-S","-B",str(entry),"--basis",q["basis"],"--output",str(forward)],fail=True);guards.append("existing-output")
 corrupt=O/"corrupt-package"
 for rel,raw in files.items():put("corrupt-package/"+rel,raw)
 first=contract["parts"][0]["path"];cpth=corrupt/first;old=cpth.read_bytes();new=bytes([65 if old[0]!=65 else 66])+old[1:];cpth.write_bytes(new);need(cpth.read_bytes()==new,"exact one-byte corruption")
 outputs[str(cpth)]={**pin(new),"physical":ph(cpth)}
 badout=O/"guard-corrupt-output";execute("guard-corrupt",["-I","-S","-B",str(corrupt/"apply.py"),"--basis",q["basis"],"--output",str(badout)],fail=True);need(not badout.exists(),"corrupt carrier no output");guards.append("corrupt-carrier")
 for root,key in((forward,"target"),(reverse,"base")):need({p.relative_to(root/"candidate").as_posix()for p in(root/"candidate").rglob("*")if p.is_file()}==set(contract[key]),"final exact output file set")
 need({p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==set(files),"final package membership")
 for path,row in list(watched.items()):read(path,row)
 for path,row in outputs.items():need(ph(Path(path))==row["physical"]and pin(Path(path).read_bytes())=={k:row[k]for k in("bytes","sha256")},"all outputs unchanged")
 report={"schema":"heptatorch.alpha-view-public-source-independent-replay.r40.v1","status":"PASS_FORWARD_REVERSE_AND_FOUR_REJECTIONS","package":q["package"],"entry":q["entry"],"contract":q["contract"],"forward":fr,"reverse":rr,"exact_source_file_comparisons":pair,"qualified_client_inverse":client_receipt,"four_rejections":guards,"runs":runs,"all_full_bytes_and_nine_fields_unchanged":True,"native_or_Torch_executed":False,"all17_full_rewrite_gates":"HOLD","inputs":watched,"outputs":outputs}
 rp=put("report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"forward":fr["report"],"reverse":rr["report"],"complete_file_comparisons":len(pair),"guards":guards},sort_keys=True),flush=True)
except BaseException:put("failure.json",js({"status":"FAIL","traceback":traceback.format_exc()}));raise
