#!/usr/bin/env python3
import hashlib,json,os,stat,struct,sys,types
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");P=R/"tools/current_runtime/leaf_view_low_high_rebase_joint_r45_v1_r2";D=R/"build/leaf-view-low-high-rebase-joint-r45-v1-r2-build";S=R/"build/source-leaf-view-low-high-joint-r45-v1-r3";G=R/"build/source-leaf-view-low-high-rebase-joint-r45-v1-r2";FWD=R/"build/source-leaf-view-low-high-rebase-joint-r45-v1-r2-restored";REV=R/"build/source-leaf-view-low-high-rebase-joint-r45-v1-r2-reversed";NATIVE=R/"build/native-leaf-view-low-high-rebase-joint-r45-v1-r2"
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={};D.mkdir(mode=0o700)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,expected=None):
 p=Path(p);st=p.lstat();assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;n=[getattr(st,k)for k in F];b=p.read_bytes();assert [getattr(p.lstat(),k)for k in F]==n
 if expected:assert pin(b)==expected,str(p)
 if str(p)in watch:assert watch[str(p)]==(b,n),str(p)
 watch[str(p)]=(b,n);return b
def save(p,v):
 raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw;return pin(raw)
sp=R/"tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py";sb=read(sp,{"bytes":29904,"sha256":"6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"});M=types.ModuleType("leafview_complete_build_supervisor");M.__file__=str(sp);exec(compile(sb,str(sp),"exec"),M.__dict__)
read(Path(__file__))
phases=[]
def phase(name,argv,timeout):
 E=D/name;E.mkdir(mode=0o700);save(E/"invocation.json",{"argv":argv,"timeout_seconds":timeout});os.chdir(E)
 with(E/"stdout").open("xb")as out,(E/"stderr").open("xb")as err:receipt=M.supervise(argv,out,err,timeout)
 save(E/"supervision.json",receipt)
 assert not receipt["timed_out"]and all(receipt.get(k)is True for k in("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof"))
 row={"phase":name,"exit_code":receipt["exit_code"],"stdout":pin((E/"stdout").read_bytes()),"stderr":pin((E/"stderr").read_bytes()),"supervision":pin((E/"supervision.json").read_bytes())};phases.append(row);print(json.dumps(row),flush=True)
 if receipt["exit_code"]!=0:print((E/"stderr").read_text(),file=sys.stderr,flush=True)
 assert receipt["exit_code"]==0,(name,receipt["exit_code"])
py=[sys.executable,"-I","-S","-B"]
contract=json.loads(read(P/"static/CONTRACT.json"));assert contract["before"]["runtime"]["sha256"]=="e87ac9217210d98bc07d036e276d7392036c2fca6595b77588eabc36aea9d367"and contract["after"]["runtime"]["sha256"]=="86b66e84cd00dec8c36a1b3892f3dddf850a58142ab1dc09d32a47347a7b5c42"
for f in(P/"static").iterdir():
 if f.is_file():read(f)
manifest=json.loads(read(G/"tools/current_runtime/source/manifest.json"))
rels=list(contract["tools"])+["tools/current_runtime/source/"+r["path"]for r in manifest["units"]]+["tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json"];assert len(set(rels))==len(rels)==47
for root in(S,G):
 for rel in rels:read(root/rel)
phase("forward",py+[str(P/"static/apply.py"),"--basis",str(S),"--output",str(FWD)],300)
comparisons=[]
for rel in rels:
 a,b=read(G/rel),read(FWD/rel);assert a==b and stat.S_IMODE((G/rel).stat().st_mode)==stat.S_IMODE((FWD/rel).stat().st_mode)
 comparisons.append({"path":rel,"forward":pin(a),"mode":stat.S_IMODE((G/rel).stat().st_mode)})
phase("reverse",py+[str(P/"static/apply.py"),"--basis",str(FWD),"--output",str(REV),"--reverse"],300)
for row in comparisons:
 rel=row["path"];a,b=read(S/rel),read(REV/rel);assert a==b and stat.S_IMODE((S/rel).stat().st_mode)==stat.S_IMODE((REV/rel).stat().st_mode);row["reverse"]=pin(a)
save(D/"ROUNDTRIP.json",{"status":"PASS_COMPLETE_47_FORWARD_47_REVERSE","comparisons":comparisons,"native_executions":0})
compiler=R/"build/pinned-tools/stack-module-compiler";linker=R/"build/pinned-tools/stack-linker-session"
cb=read(compiler);lb=read(linker);assert pin(cb)["sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"and pin(lb)["sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
phase("cold-build",py+[str(FWD/"tools/current_runtime/build.py"),"--manifest",str(FWD/"tools/current_runtime/source/manifest.json"),"--source-root",str(FWD/"tools/current_runtime/source"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(NATIVE)],1200)
br=read(FWD/"tools/current_runtime/build.py",{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"})
B=types.ModuleType("independent_fixed_builder");B.__file__=str(FWD/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
manifest_raw=read(NATIVE/"manifest.json");assert manifest_raw==read(FWD/"tools/current_runtime/source/manifest.json")
def bind(path,digest):
 b=read(path);assert pin(b)["sha256"]==digest;return b
runtime,units,summary=B.check_sources(json.loads(manifest_raw),FWD/"tools/current_runtime/source",bind)
assert len(units)==43 and summary["functions"]==4019 and read(NATIVE/"runtime.hepta")==runtime
calls=sum(sum(c.decode()in part["imports"]for c in B.CALL.findall(raw))for _,raw,part in units);assert calls==32686
build=json.loads(read(NATIVE/"build.json"));assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False and build["limits"]==B.LIMITS
assert len(build["processes"])==44 and len(build["units"])==43 and build["functions"]==4019
ip=FWD/"tools/stack_budget/inspect_stack.py";ib=read(ip);assert pin(ib)["sha256"]==B.INSPECTOR;I=types.ModuleType("independent_fixed_stack_inspector");exec(compile(ib,str(ip),"exec"),I.__dict__)
objects=[];views=[]
for index,(entry,raw,part)in enumerate(units):
 name=entry["name"];record=build["processes"][index];unit=build["units"][index];obj=read(NATIVE/(name+".o"));stderr=read(NATIVE/(name+".stderr"))
 assert record["name"]==unit["name"]==name and record["input_sha256"]==pin(raw)["sha256"]and record["input_bytes"]==len(raw)
 assert read(NATIVE/(name+".hepta"))==raw and record["stdout_sha256"]==unit["object_sha256"]==pin(obj)["sha256"]and record["stdout_bytes"]==unit["object_bytes"]==len(obj)
 assert record["exit_code"]==0 and record["started"]and record["stdout_EOF"]and record["stderr_EOF"]and record["stderr_bytes"]==len(stderr)==0
 assert record["stderr_sha256"]==pin(stderr)["sha256"]and len(obj)<=B.LIMITS["object_bytes"]
 assert obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1
 objects.append(obj);views.append(I.inspect(raw,obj))
stack=I.longest(views);assert {k:v for k,v in stack.items()if k!="per_function_path_bytes"}==build["stack"]and stack["maximum_path_bytes"]<=B.LIMITS["stack_path_bytes"]
request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
assert read(NATIVE/"link.request.bin")==request
image=read(NATIVE/"heptatorch");last=build["processes"][-1]
assert last["name"]=="link"and last["exit_code"]==0 and last["started"]and last["stdout_EOF"]and last["stderr_EOF"]
assert last["input_bytes"]==len(request)and last["input_sha256"]==pin(request)["sha256"]and last["stdout_bytes"]==build["native_bytes"]==len(image)and last["stdout_sha256"]==build["native_sha256"]==pin(image)["sha256"]
assert read(NATIVE/"link.stderr")==b""and last["stderr_bytes"]==0 and last["stderr_sha256"]==pin(b"")["sha256"]
assert image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and len(image)<=B.LIMITS["image_bytes"]
assert read(NATIVE/"toolchain/stack-module-compiler")==cb and read(NATIVE/"toolchain/stack-linker-session")==lb
for path,expected in build["inputs"].items():read(Path(path),expected)
products={}
for f in sorted(NATIVE.rglob("*")):
 assert not f.is_symlink()
 if f.is_file():b=read(f);products[str(f.relative_to(NATIVE))]={**pin(b),"physical9":watch[str(f)][1]}
assert len(products)==137
for path,(raw,n)in watch.items():assert Path(path).read_bytes()==raw and [getattr(Path(path).lstat(),k)for k in F]==n,str(path)
report={"status":"PASS_COMPLETE_47_FORWARD_INVERSE_AND_44_COLD_PRODUCTS","phases":phases,"forward_files":47,"reverse_files":47,"fresh_objects":43,"fresh_link_processes":1,"complete_products":products,"all_inputs_bytes_and_nine_fields_unchanged":True,"runtime":pin(runtime),"image":pin(image),"manifest":pin(manifest_raw),"functions":4019,"external_calls":calls,"remaining_calls":32768-calls,"stack":build["stack"],"all_original_limits_unchanged":True,"runtime_behavior_qualified":False,"full_pytorch_rewrite_complete":False}
rp=save(D/"report.json",report);print(json.dumps({"status":report["status"],"report":rp,"image":pin(image),"runtime":pin(runtime),"functions":4019,"external_calls":calls,"products":len(products)}),flush=True)
