import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc(q));S=json.loads(read(q["source"]["path"],q["source"]))
assert S["schema"]=="heptatorch.layernorm-normal-api.native-source.r46.v1"and S["status"]=="PASS_SOURCE_ONLY"and S["complete67_parent_inverse"]and S["complete14_client_inverse"]and S["all_existing_ABIs_preserved"]and S["all14limits_unchanged"]
I=json.loads(read(S["all_inputs"]["path"],S["all_inputs"]))
for path,e in I.items():read(path,e);assert watch[path]["physical"]==e["physical"]
sources=tree(S["candidate"],S["after"]);assert len(sources)==71 and S["functions"]==4234 and S["unit_count"]==53 and S["external_calls_after"]==22345
P=json.loads(read(S["parent"]["path"],S["parent"]));assert S["before"]==P["after"]and S["client_before"]==P["client_after"]and S["limits"]==P["limits"]
original=tree(P["candidate"],S["before"]);assert len(original)==67 and tree(Path(q["source"]["path"]).parent/"reverse-parent67",S["before"])==original
clients=tree(S["client14"],S["client_after"]);original_client=tree(P["client14"],S["client_before"]);assert len(clients)==14 and tree(Path(q["source"]["path"]).parent/"reverse-client-parent14",S["client_before"])==original_client
read(q["base_native"]["path"],q["base_native"])
for x in q["tools"].values():read(x["path"],x)
a=json.loads(read(q["source_process"]["path"],q["source_process"]));assert a["schema"]=="heptatorch.real-os-child-process.r46.v1"and a["process_kind"]=="subprocess.Popen"and a["pid"]>0 and a["exit_code"]==0 and a["stdout_EOF"]and a["stderr_EOF"]and not a["timed_out"]and a["logs_written_fsynced_and_read_back"]and a["H_authority_claimed"]is False
for key in("stdout","stderr"):read(a[key]["path"],a[key])
put(O/"SOURCE_PROCESS.json",enc(a))
C=Path(S["candidate"]);D=Path(q["cold"]);argv=["/usr/bin/python3","-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",q["tools"]["compiler"]["path"],"--linker",q["tools"]["linker"]["path"],"--output",str(D)]
bp=put(O/"INPUTS_BEFORE.json",enc(watch));start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=330,env={"PATH":""})
process=put(O/"PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-start)))
br=read(D/"build.json");B=json.loads(br);assert p.returncode==0 and not p.stderr and B["status"]=="PASS_NATIVE_BUILD_ONLY",p.stderr.decode(errors="replace")
assert B["functions"]==4234 and B["units_planned"]==53 and len(B["units"])==53 and len(B["processes"])==54 and not B["objects_reused"]and B["limits"]==S["limits"]and B["complete_core_bodies_matched"]==4234
assert read(D/"runtime.hepta")==sources["tools/current_runtime/source/runtime.hepta"]and read(D/"manifest.json")==sources["tools/current_runtime/source/manifest.json"]
processes={p["name"]:p for p in B["processes"]};assert len(processes)==54
products={};objects=[];relas=0;manifest=json.loads(sources["tools/current_runtime/source/manifest.json"]);entries={x["name"]:x for x in manifest["units"]}
for u in B["units"]:
 n=u["name"];b=read(D/(n+".o"),dict(bytes=u["object_bytes"],sha256=u["object_sha256"]));raw=sources["tools/current_runtime/source/"+entries[n]["path"]];assert read(D/(n+".hepta"))==raw
 rec=processes[n];assert rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0 and read(D/(n+".stderr"))==b""
 assert rec["stdout_bytes"]==len(b)and rec["stdout_sha256"]==pin(b)["sha256"]and rec["input_bytes"]==len(raw)and rec["input_sha256"]==pin(raw)["sha256"]
 off=struct.unpack_from("<Q",b,40)[0];esize,count=struct.unpack_from("<HH",b,58)
 for i in range(count):
  h=struct.unpack_from("<IIQQQQIIQQ",b,off+i*esize)
  if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
 products[n+".o"]=dict(path=str(D/(n+".o")),**pin(b));objects.append(b)
request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);assert read(D/"link.request.bin")==request
image=read(D/"heptatorch",dict(bytes=B["native_bytes"],sha256=B["native_sha256"]));rec=processes["link"]
assert rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0 and read(D/"link.stderr")==b""and rec["input_bytes"]==len(request)and rec["input_sha256"]==pin(request)["sha256"]and rec["stdout_bytes"]==len(image)and rec["stdout_sha256"]==pin(image)["sha256"]
products["heptatorch"]=dict(path=str(D/"heptatorch"),**pin(image));assert relas==S["external_calls_after"]and len(products)==54
for name,x in q["tools"].items():
 snap="stack-module-compiler"if name=="compiler"else"stack-linker-session";assert read(D/"toolchain"/snap,x)==read(x["path"],x)
finish_watch();r=dict(schema="heptatorch.layernorm-normal-api.cold54.r46.v1",status="PASS_NATIVE_BUILD_ONLY",source=q["source"],base_native=q["base_native"],native=products["heptatorch"],build=dict(path=str(D/"build.json"),**pin(br)),functions=4234,units=53,processes=54,external_calls=relas,source_files=71,client_files=14,limits=S["limits"],all67_and14_complete_parent_inverse=True,complete67_source_and14_client_parent_inverse=True,all54_child_processes_reread=True,all54_ELF_products_reread=True,all53_compiler_source_inputs_reread=True,complete_link_request_independently_reconstructed=True,all_bound_bytes_and_nine_fields_unchanged=True,process=process,inputs_before=bp,inputs_after=put(O/"ALL_INPUTS.json",enc(watch)),products=products,behavior_qualified=False,full_pytorch_rewrite_complete=False)
rp=put(O/"REPORT.json",enc(r));print(json.dumps(dict(status=r["status"],report=rp,native=r["native"],build=r["build"],functions=4234,units=53,processes=54,external_calls=relas)),flush=True)
