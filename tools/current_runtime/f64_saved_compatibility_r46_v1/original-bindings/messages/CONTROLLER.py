import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in (p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

def bind_current_source6():
 m=types.ModuleType("fixed_source6_saved_binding");m.__file__=q["current_binding"]["path"];exec(compile(read(m.__file__,q["current_binding"]),m.__file__,"exec"),m.__dict__);return m.current(read,q)

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc(q));H=json.loads(read(q["qualification"]["path"],q["qualification"]));A,Sbound=bind_current_source6();S=json.loads(read(q["image"]["source"]["path"],q["image"]["source"]));assert S==Sbound;X=q["image"];sources=tree(S["candidate"],S["after"]);clients=tree(S["client14"],S["client_after"]);assert len(sources)==67 and len(clients)==14 and S["complete67_parent_inverse"]and S["complete14_client_inverse"]and S["functions"]==4195 and S["unit_count"]==49 and S["external_calls_after"]==21866 and S["all_existing_ABIs_preserved"]and S["all_existing_owners_and_imports_preserved"]and S["all_other4194_function_bodies_unchanged"]and S["all14limits_unchanged"]
B=json.loads(read(X["build"]["path"],X["build"]));native=read(X["native"]["path"],X["native"]);D=Path(X["native"]["path"]).parent
assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["functions"]==4195 and B["units_planned"]==49 and len(B["processes"])==50 and B["limits"]==S["limits"]and B["native_sha256"]==pin(native)["sha256"]
for u in B["units"]:read(D/(u["name"]+".o"),dict(bytes=u["object_bytes"],sha256=u["object_sha256"]))
a=q["cold_authority"];assert a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]and not a["cancelled"]and not a["timed_out"];put(O/"COLD_AUTHORITY.json",enc(a));read(q["cold_report"]["path"],q["cold_report"])
old=H["gates"][q["family"]]["controls"];raws={n:read(v["path"],v)for n,v in old["files"].items()};iraw=read(old["inputs"]["path"],old["inputs"]);I=json.loads(iraw);assert I["files"]=={n:pin(b)for n,b in raws.items()}
plan=json.loads(raws["PLAN.json"]);E=json.loads(raws["EXPECTED.json"]);p0=copy.deepcopy(plan);e0=copy.deepcopy(E)
assert plan["native"]==E["native"]=={k:H["native"][k]for k in("bytes","sha256")}and len(plan["cases"])==q["cases"]
plan["native"]=pin(native);E["native"]=pin(native);E["client14"]=S["client_after"];new=dict(raws);new["PLAN.json"]=enc(plan);new["EXPECTED.json"]=enc(E);I["files"]={n:pin(b)for n,b in new.items()}
pi=copy.deepcopy(plan);ei=copy.deepcopy(E);pi["native"]=p0["native"];ei["native"]=e0["native"];ei["client14"]=e0["client14"];assert enc(pi)==raws["PLAN.json"]and enc(ei)==raws["EXPECTED.json"]
for n,b in new.items():put(O/"controls"/n,b)
ip=put(O/"controls"/"INPUTS.json",enc(I))
for n,b in raws.items():put(O/"reverse-controls"/n,b)
put(O/"reverse-controls"/"INPUTS.json",iraw)
for n,v in old["files"].items():read(O/"reverse-controls"/n,v)
der=put(O/"CONTROL_DERIVATION.json",enc(dict(original=old,whole_control_inverse=True,original_workers_and_all_comparison_predicates_byte_identical=True,all_original_case_data_unchanged=True,only_metadata_changed=["PLAN.native","EXPECTED.native","EXPECTED.client14","INPUTS.files"],before=old["files"],after={n:dict(path=str(O/"controls"/n),**pin(b))for n,b in new.items()},inputs=ip)))
read(old["torch_source"]["path"],old["torch_source"]);read(Path(old["torch_python"]).resolve())
argv=["/usr/bin/python3","-I","-B","-S",str(O/"controls/run.py"),"--native",X["native"]["path"],"--client14",S["client14"],"--torch-python",old["torch_python"],"--torch-source",old["torch_source"]["path"],"--inputs-sha256",ip["sha256"],"--output",str(O/"actual")]
bp=put(O/"INPUTS_BEFORE.json",enc(watch));start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=320,env={"PATH":""});proc=put(O/"PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-start)))
rpath=O/"actual/REPORT.json";raw=read(rpath);R=json.loads(raw);ok=p.returncode==0 and not p.stderr and R["status"]=="PASS_ACTUAL_NATIVE_TORCH_POPULATION"and R["cases"]==R["passed"]==R["native_executed_cases"]==R["torch_executed_cases"]==R["fresh_native_wire_replays"]==q["cases"]and not R["errors"]and R["all_bound_bytes_and9_unchanged"]and R["all_public_handles_revoked"]
finish_watch();out=dict(schema="heptatorch.f64-highrank.original-inline-saved.r46.v1",status="PASS_ORIGINAL_INLINE_SAVED_AND_OWNER_REPLAY"if ok else"FAIL_PRESERVED",family=q["family"],cases=q["cases"],passed=R["passed"],source=X["source"],build=X["build"],native=X["native"],client14=S["client14"],client_pins=S["client_after"],controls=der,report=dict(path=str(rpath),**pin(raw)),original_worker_and_all_comparison_predicates_unchanged=True,all_input_bytes_and_nine_fields_unchanged=True,numerical_fields=R["numerical_fields"],maximum_absolute_difference=R["maximum_absolute_difference"],owner_audits=R["owner_audits"],replays=R["fresh_native_wire_replays"],errors=R["errors"],process=proc,inputs_before=bp,inputs_after=put(O/"ALL_INPUTS.json",enc(watch)),full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(out));print(json.dumps(dict(status=out["status"],family=q["family"],report=rp,actual=out["report"],passed=R["passed"],cases=q["cases"],owner_audits=R["owner_audits"],replays=R["fresh_native_wire_replays"],fields=R["numerical_fields"],errors=R["errors"])),flush=True);raise SystemExit(0 if ok else 1)
