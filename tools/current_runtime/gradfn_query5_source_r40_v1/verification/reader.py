import hashlib,json,os,stat,sys,types,time
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);assert not O.exists();O.mkdir(mode=0o700);os.umask(0o077)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def state(p):
 p=Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symlink");s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular");a={k:str(getattr(s,k))for k in F};b=p.read_bytes();need(a=={k:str(getattr(p.stat(),k))for k in F},"read9");return b,{"bytes":len(b),"sha256":sha(b),"physical":a}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"write");f.flush();os.fsync(f.fileno())
 p.chmod(0o600);need(p.read_bytes()==b,"whole readback");return{"path":str(p),**state(p)[1]}
put(O/"controller.py",q["source"].encode());put(O/"input.json",js(q))
idxraw,idxstate=state(q["index"]["path"]);need({k:idxstate[k]for k in("bytes","sha256")}=={k:q["index"][k]for k in("bytes","sha256")},"whole index")
idx=json.loads(idxraw);need(len(idx["files"])==59,"59 original files");watched={q["index"]["path"]:idxstate};package=Path(q["package"])
for name,pin in idx["files"].items():
 b,s=state(pin["path"]);need({k:s[k]for k in("bytes","sha256","physical")}=={k:pin[k]for k in("bytes","sha256","physical")},"exact original package "+name);need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==pin["git_blob"],"full GitOID")
 watched[pin["path"]]=s
contract=json.loads((package/"CONTRACT.json").read_bytes());basis=Path(q["basis"]);original={}
for rel,pin in contract["parent"]["files"].items():
 b,s=state(basis/rel);need({k:s[k]for k in("bytes","sha256")}==pin,"complete parent "+rel);watched[str(basis/rel)]=s;original[rel]=b
need(len(original)==45 and contract["parent"]["summary"]["functions"]==3941,"whole41-unit parent")
sb,ss=state(q["supervisor"]["path"]);need({k:ss[k]for k in("bytes","sha256")}=={k:q["supervisor"][k]for k in("bytes","sha256")},"fixed supervisor");watched[q["supervisor"]["path"]]=ss
m=types.ModuleType("fixed_q5_portable_supervisor");m.__file__=q["supervisor"]["path"];exec(compile(sb,m.__file__,"exec"),m.__dict__)
base=[sys.executable,"-I","-S","-B",str(package/"apply.py"),"--inputs-sha256",idx["files"]["INPUTS.json"]["sha256"]]
phases=[]
def run(name,argv,expected,marker=None):
 D=O/"phases"/name;D.mkdir(parents=True);put(D/"request.json",js({"argv":argv,"timeout_seconds":120,"automatic_retry":False}))
 with(D/"stdout").open("xb")as out,(D/"stderr").open("xb")as err:receipt=m.supervise(argv,out,err,120)
 put(D/"terminal.json",js(receipt));stdout=(D/"stdout").read_bytes();stderr=(D/"stderr").read_bytes()
 need(receipt["started"]is True and receipt["exit_code"]==expected and receipt["cleanup_complete"]is True and receipt["all_owned_children_reaped"]is True and receipt["supervisor_reaped"]is True and receipt["supervisor_exit_code"]==0 and receipt["remaining"]==[]and not receipt["timed_out"]and not receipt["interrupted"],"complete expected terminal "+name)
 if expected==0:need(receipt["status"]=="PASS"and stderr==b"","positive phase")
 else:need(receipt["status"]=="FAIL"and receipt.get("error")=="program exited nonzero"and marker.encode()in stderr and stdout==b"","exact refusal "+name)
 row={"name":name,"exit_code":expected,"receipt":receipt,"stdout":state(D/"stdout")[1],"stderr":state(D/"stderr")[1]};phases.append(row);return stdout
forward=O/"forward";reverse=O/"reverse"
run("forward",base+["--basis",str(basis),"--output",str(forward)],0)
run("reverse",base+["--basis",str(forward),"--output",str(reverse),"--reverse"],0)
reports={};source_files={}
for label,root,side in(("forward",forward,"target"),("reverse",reverse,"parent")):
 report=json.loads((root/"source-reconstruction-report.json").read_bytes());need(report["status"]=="PASS_EXACT_SOURCE_RECONSTRUCTION"and report["all_bytes_and_nine_physical_fields_unchanged"]is True and report["native_compiler_executed"]is False and report["runtime_executed"]is False and report["Torch_executed"]is False,"exact reader scope")
 need(report["source_external_calls_including_support"]==32768 and report["limits"]==contract["limits"]and len(report["files"])==45,"fixed calls/limits/full files")
 files={}
 for rel,pin in contract[side]["files"].items():
  b,s=state(root/rel);need({k:s[k]for k in("bytes","sha256")}==pin,"complete result "+label+rel)
  if label=="reverse":need(b==original[rel],"every original parent byte recovered")
  files[rel]=s
 source_files[label]=files;reports[label]=state(root/"source-reconstruction-report.json")[1]
(O/"denied").mkdir();existing=O/"existing-output";existing.mkdir();bad=O/"wrong-basis"
for rel,b in original.items():put(bad/rel,b+b" "if rel=="tools/current_runtime/source/manifest.json"else b)
guards=[("optimized","use unoptimized python3 -I -S -B"),("wrong-input-index","fixed INPUTS digest"),("existing-output","output must be absent"),("wrong-parent","exact input bytes")]
for name,marker in guards:
 target=existing if name=="existing-output"else O/"denied"/name
 argv=base+["--basis",str(bad if name=="wrong-parent"else basis),"--output",str(target)]
 if name=="optimized":argv=argv[:4]+["-O"]+argv[4:]
 if name=="wrong-input-index":argv[argv.index("--inputs-sha256")+1]="0"*64
 run(name,argv,1,marker)
 if name=="existing-output":need(list(existing.iterdir())==[],"existing directory preserved")
 else:need(not target.exists(),"refusal did not create output")
for path,pin in watched.items():need(state(path)[1]==pin,"all original inputs unchanged")
for label,rows in source_files.items():
 root=forward if label=="forward"else reverse
 for rel,pin in rows.items():need(state(root/rel)[1]==pin,"all accepted output bytes/9 stable")
report={"schema":"heptatorch.gradfn-query5.independent-public-source-verification.r40.v1","status":"PASS_COMPLETE_FORWARD_REVERSE_AND_FOUR_REFUSALS","namespace":idx["namespace"],"original_package_files":59,"exact_parent_files":45,"exact_target_files":45,"recovered_parent_files":45,"changed_functions":8,"native_compiler_executed":False,"runtime_executed":False,"Torch_executed":False,"numerical_qualification_transferred":False,"forward_report":reports["forward"],"reverse_report":reports["reverse"],"all_whole_parent_bytes_recovered":True,"source_external_calls_including_support":32768,"limits":contract["limits"],"all_input_and_result_bytes_and_nine_fields_unchanged":True,"source_files":source_files,"original_inputs":watched,"phases":phases,"all17_gates":"HOLD","prior_unconfirmed_reader_not_recreated_or_claimed":True}
rp=put(O/"report.json",js(report));print(json.dumps({"status":report["status"],"report":rp,"forward_report":{"path":str(forward/"source-reconstruction-report.json"),**reports["forward"]},"reverse_report":{"path":str(reverse/"source-reconstruction-report.json"),**reports["reverse"]},"phases":len(phases),"runtime_executed":False},sort_keys=True),flush=True)
