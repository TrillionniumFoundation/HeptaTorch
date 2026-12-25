import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)


q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","source_admission")}))
assert read(q["source_admission_pin"]["path"],q["source_admission_pin"])==q["source_admission"].encode()
ap=put(O/"SOURCE_ADMISSION.py",q["source_admission"].encode());A=types.ModuleType("nll_fields_role_cfg_source_admission");A.__file__=ap["path"];exec(compile(read(ap["path"],ap),ap["path"],"exec"),A.__dict__)
S,PB,PS,PK,proof=A.admit_source(read,json.loads(read(q["source_admission_request"]["path"],q["source_admission_request"])));assert S["external_calls_after"]==q["expected_external_calls"];put(O/"SOURCE_ADMISSION_RESULT.json",enc(proof));authority=q["source_authority"];assert authority["exit_code"]==0 and authority["output_complete"]and authority["output_durable"]and authority["terminal_publication_confirmed"]and not authority["cancelled"]and not authority["timed_out"];put(O/"SOURCE_AUTHORITY.json",enc(q["source_authority"]))
sources={r:read(Path(S["candidate"])/r,e)for r,e in S["after"].items()}
for e in q["tools"].values():read(e["path"],e)
C=Path(S["candidate"]);D=Path(q["cold"]);argv=["/usr/bin/python3","-I","-B","-S",str(C/"tools/current_runtime/build.py"),"--manifest",str(C/"tools/current_runtime/source/manifest.json"),"--source-root",str(C/"tools/current_runtime/source"),"--compiler",q["tools"]["compiler"]["path"],"--linker",q["tools"]["linker"]["path"],"--output",str(D)]
bp=put(O/"INPUTS_BEFORE.json",enc(watch));start=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=330,env={"PATH":""})
process=put(O/"PROCESS.json",enc(dict(argv=argv,exit_code=p.returncode,stdout=put(O/"stdout.bin",p.stdout),stderr=put(O/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True,seconds=time.monotonic()-start)))
br=read(D/"build.json");B=json.loads(br)
if p.returncode!=0 or p.stderr or B["status"]!="PASS_NATIVE_BUILD_ONLY":
 products={};objects=[]
 for u in B.get("units",[]):
  b=read(D/(u["name"]+".o"),dict(bytes=u["object_bytes"],sha256=u["object_sha256"]));products[u["name"]+".o"]=dict(path=str(D/(u["name"]+".o")),**pin(b));objects.append(b)
 requests=None
 if (D/"link.request.bin").exists():
  expected=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);raw=read(D/"link.request.bin");assert raw==expected;requests=dict(path=str(D/"link.request.bin"),**pin(raw))
 streams={}
 for rec in B.get("processes",[]):
  stderr=D/(rec["name"]+".stderr")
  if stderr.exists():streams[rec["name"]+".stderr"]=dict(path=str(stderr),**pin(read(stderr)))
 if (D/"link.stdout").exists():streams["link.stdout"]=dict(path=str(D/"link.stdout"),**pin(read(D/"link.stdout")))
 finish_watch();report=dict(status="FAIL_NATIVE_BUILD_ONLY",source=q["source"],build=dict(path=str(D/"build.json"),**pin(br)),error=B.get("error"),functions=S["functions"],limits=S["limits"],compiled_objects=len(products),processes=B.get("processes",[]),products=products,link_request=requests,streams=streams,process=process,all_inputs=put(O/"ALL_INPUTS.json",enc(watch)),no_native_or_Torch_executed=True,behavior_qualified=False,all_original_limits_preserved=True)
 rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,compiled_objects=len(products),error=report["error"]),sort_keys=True));raise SystemExit(1)

assert B["functions"]==S["functions"] and B["units_planned"]==64 and len(B["units"])==64 and len(B["processes"])==65 and not B["objects_reused"]and B["limits"]==S["limits"]and B["complete_core_bodies_matched"]==S["functions"]
assert read(D/"runtime.hepta")==sources["tools/current_runtime/source/runtime.hepta"]and read(D/"manifest.json")==sources["tools/current_runtime/source/manifest.json"]
processes={p["name"]:p for p in B["processes"]};assert len(processes)==65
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
products["heptatorch"]=dict(path=str(D/"heptatorch"),**pin(image));assert relas==S["external_calls_after"]and len(products)==65
for name,x in q["tools"].items():
 snap="stack-module-compiler"if name=="compiler"else"stack-linker-session";assert read(D/"toolchain"/snap,x)==read(x["path"],x)

def elf_section_symbols(raw,wanted):
 off=struct.unpack_from("<Q",raw,40)[0];stride,count,si=struct.unpack_from("<HHH",raw,58);sh=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)for i in range(count)]
 names=raw[sh[si][4]:sh[si][4]+sh[si][5]]
 def word(tab,at):return tab[at:tab.index(b"\0",at)].decode()
 out={"text_bytes":0,"symbols":[]}
 for h in sh:
  if h[2]&4:out["text_bytes"]+=h[5]
  if h[1]==2:
   t=sh[h[6]];tab=raw[t[4]:t[4]+t[5]]
   for at in range(h[4],h[4]+h[5],h[9]):
    no,typ,other,section,value,size=struct.unpack_from("<IBBHQQ",raw,at);name=word(tab,no)
    if any(n in name for n in wanted):out["symbols"].append({"name":name,"bytes":size,"value":value,"section":section,"type":typ})
 return out
deltas=[];wanted=list(S["changed_functions"])+list(S["new_functions"])
for key,e in products.items():
 if key=="heptatorch":continue
 old=read(PK["products"][key]["path"],PK["products"][key]);new=read(e["path"],e)
 a=elf_section_symbols(old,wanted);b=elf_section_symbols(new,wanted)
 if key[:-2]not in S["changed_units"]:assert old==new
 deltas.append({"object":key,"before":PK["products"][key],"after":e,"whole_equal":old==new,"before_elf":a,"after_elf":b,"text_delta":b["text_bytes"]-a["text_bytes"]})
read(PK["native"]["path"],PK["native"])
finish_watch();r=dict(schema="heptatorch.nll-fields-role-cfg-capacity.cold65.r46.v1",status="PASS_NATIVE_BUILD_ONLY",source=q["source"],base_native=PK["native"],native=products["heptatorch"],build=dict(path=str(D/"build.json"),**pin(br)),functions=S["functions"],units=64,processes=65,external_calls=relas,source_files=82,client_files=14,limits=S["limits"],complete82_parent_inverse=True,complete14_current_client_unchanged=True,all65_child_processes_reread=True,all65_ELF_products_reread=True,all64_compiler_source_inputs_reread=True,complete_link_request_independently_reconstructed=True,all_bound_bytes_and_nine_fields_unchanged=True,process=process,inputs_before=bp,inputs_after=put(O/"ALL_INPUTS.json",enc(watch)),products=products,image_headroom=S["limits"]["image_bytes"]-len(image),behavior_qualified=False,full_pytorch_rewrite_complete=False,native_bytes_delta_against_parent=len(image)-PK["native"]["bytes"],parent_image_bytes=PK["native"]["bytes"],actual_cold65_measurement=True,all62_other_objects_whole_unchanged=True,changed_units=S["changed_units"],object_measurements=deltas,total_text_delta=sum(x["text_delta"]for x in deltas))
rp=put(O/"REPORT.json",enc(r));print(json.dumps(dict(status=r["status"],report=rp,native=r["native"],build=r["build"],functions=S["functions"],units=64,processes=65,external_calls=relas,image_headroom=r["image_headroom"],native_bytes_delta=r["native_bytes_delta_against_parent"],total_text_delta=r["total_text_delta"],changed_objects=[x for x in deltas if not x["whole_equal"]])),flush=True)
