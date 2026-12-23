import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);P=O/"package";P.mkdir();F=("st_dev","st_ino","st_nlink","st_mode","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();v={k:str(getattr(s,k))for k in F};assert v=={k:str(getattr(p.lstat(),k))for k in F}
 if expected is not None:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
 if str(p)in watch:assert watch[str(p)]==v
 watch[str(p)]=v;return b
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert path.read_bytes()==b;return{"path":str(path),**pin(b)}
put(O/"CONTROLLER.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));proof=json.loads(read(q["source_proof"]["path"],q["source_proof"]))
assert proof["status"]=="PASS_SOURCE_ONLY"and proof["functions"]==3966 and proof["units"]==42 and proof["external_before"]==32305 and proof["external_after"]==32303 and proof["owner_map_before"]==proof["owner_map_after"]and proof["all_existing_owner_positions_unchanged"]and proof["all_prior_934_capacity_owner_moves_retained"]and proof["prior_scalar_owner_move_retained"]
full=proof["full60_forward_inverse"];assert full["status"]=="PASS_FULL60_FORWARD_AND_REVERSE"and full["files"]==60 and full["before"]==full["reverse"]and full["all_13_client_modules_unchanged"]and full["owner_moves"]==[]
source_root=Path(q["source_root"]);basis=Path(q["basis"]);candidate=Path(q["candidate"]);rows=[];payload={}
payload["apply.py"]=q["apply"].encode();compile(q["apply"],"apply.py","exec")
d=q["apply_derivation"];v=d["before"]
for before,after in d["edits"]:assert v.count(before)==1;v=v.replace(before,after,1)
assert v==q["apply"]==d["after"]
for before,after in reversed(d["edits"]):assert v.count(after)==1;v=v.replace(after,before,1)
assert v==d["before"];payload["APPLY_DERIVATION.json"]=enc(d)
for delta in proof["deltas"]:
 name=delta["function"];row={"function":name,"external_commit":delta["external_commit"],"git_before":delta["git_before"],"git_after":delta["git_after"]}
 for phase in("before","after"):
  raw=read(delta[phase]["path"],delta[phase]);assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==delta["git_"+phase];path="functions/"+name+"."+phase+".hepta";payload[path]=raw;row[phase+"_file"]=path;row[phase]=pin(raw)
 rows.append(row)
assert{r["function"]for r in rows}=={"r41_selfmul_forward","r41_selfmul_fill","r41_selfmul_valid"}
for phase in("before","after"):payload["manifest."+phase+".json"]=read(source_root/"patch"/("manifest."+phase+".json"))
assert pin(payload["manifest.before.json"])==full["before"]["tools/current_runtime/source/manifest.json"]and pin(payload["manifest.after.json"])==full["after"]["tools/current_runtime/source/manifest.json"]
payload["OWNERSHIP.json"]=enc(proof["owner_map_before"]);manifest=json.loads(payload["manifest.before.json"])
contract={"schema":"heptatorch.selfmul-layout.portable-contract.r43.v1","basis_namespace":"tools/current_runtime/nograd_selfmul_joint_r42_v1","basis_commit":"f6e36f63b6984a4c4afa3973db6ab65448b1c241","sources":{"before":full["before"],"after":full["after"]},"functions":rows,"functions_total":3966,"units":42,"runtime_path":manifest["runtime"]["path"],"builder":full["before"]["tools/current_runtime/build.py"],"limits":proof["limits"],"changed_units":proof["changed_units"],"changed_files":full["changed_files"],"added_imports":proof["added_imports"],"owner_moves":[],"all_existing_owner_positions_unchanged":True,"all_prior934_and_scalar_destinations_retained":True,"external_calls":{"before":32305,"after":32303,"headroom":465},"all13_client_modules_unchanged":True,"source_proof":{"bytes":q["source_proof"]["bytes"],"sha256":q["source_proof"]["sha256"]},"qualified_native":q["products"],"scope":q["qualified_scope"]}
payload["CONTRACT.json"]=enc(contract)
payload["README.md"]=q["readme"].encode()
for name,b in payload.items():put(P/name,b)
idx={"schema":"heptatorch.selfmul-layout.component-inputs.r43.v1","files":{n:pin(b)for n,b in sorted(payload.items())},"files_excluding_this_index":len(payload),"contract":pin(payload["CONTRACT.json"])}
ip=put(P/"INPUTS.json",enc(idx))
for phase,root,state in(("forward",basis,"before"),("reverse",O/"forward-source","after")):
 if phase=="forward":
  assert sorted(str(p.relative_to(root))for p in root.rglob("*")if p.is_file())==sorted(full[state])
  for name,p in full[state].items():read(root/name,p)
 out=O/(phase+"-source");report=O/(phase+"-report.json");argv=["/usr/bin/python3","-I","-S","-B",str(P/"apply.py"),"--basis",str(root),"--output",str(out),"--report",str(report),"--inputs-sha256",ip["sha256"],"--direction",phase]
 t=time.monotonic();c=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=900);put(O/(phase+".stdout"),c.stdout);put(O/(phase+".stderr"),c.stderr);put(O/(phase+"-invocation.json"),enc({"argv":argv,"exit_code":c.returncode,"seconds":time.monotonic()-t}))
 print(json.dumps({"phase":phase,"exit_code":c.returncode,"stdout":c.stdout.decode(),"stderr":c.stderr.decode()}),flush=True);assert c.returncode==0
 rr=json.loads(read(report));assert rr["status"]=="PASS_SOURCE60_FORWARD_AND_FULL_INVERSE"
 expected=full["after"if phase=="forward"else"before"];assert sorted(str(p.relative_to(out))for p in out.rglob("*")if p.is_file())==sorted(expected)
 for name,p in expected.items():assert read(out/name,p)==read((candidate if phase=="forward"else basis)/name,p)
for path,physical in watch.items():assert physical=={k:str(getattr(Path(path).lstat(),k))for k in F}
result={"schema":"heptatorch.selfmul-layout.portable-qualification.r43.v1","status":"PASS_PUBLIC_COMPONENT_EXACT60_FORWARD_AND_REVERSE","package":str(P),"inputs":ip,"files":len(payload)+1,"package_bytes":sum(len(b)for b in payload.values())+ip["bytes"],"members":{n:pin(b)for n,b in sorted(payload.items())},"forward_report":{"path":str(O/"forward-report.json"),**pin(read(O/"forward-report.json"))},"reverse_report":{"path":str(O/"reverse-report.json"),**pin(read(O/"reverse-report.json"))},"source_proof":q["source_proof"],"source_forward_byte_identical_to_actual_f64ad_cold_input":True,"reverse_byte_identical_to_published_700e_basis":True,"native_executed":False,"cold_rerun":False,"nine_field_inputs_unchanged":True}
rp=put(O/"QUALIFICATION.json",enc(result));print(json.dumps({"status":result["status"],"report":rp,"inputs":ip,"package":str(P),"files":result["files"],"package_bytes":result["package_bytes"]}),flush=True)
