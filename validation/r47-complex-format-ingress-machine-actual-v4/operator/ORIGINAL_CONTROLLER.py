"""Complete e09 diagnostic original65 and independent machine-frame readback; no execution or full SOURCE admission."""
import ast,hashlib,json,os,stat,struct,sys,time,traceback,types,zlib
from pathlib import Path
raw=sys.stdin.buffer.read();Q=json.loads(raw);O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False)
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file")
 need(pin(b)==ident(e),"whole pinned input");WATCH[str(p)]=e;return b
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole durable output");return dict(path=str(p),**pin(b))
def module(name,e):
 b=read(e);ast.parse(b,e["path"]);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(b,e["path"],"exec"),m.__dict__);return m
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("readback cannot execute children")
sys.addaudithook(audit)
put("CONTROLLER.py",sys.orig_argv[-1].encode());put("REQUEST.raw.json",raw)
start=time.time_ns();cpu=time.process_time_ns();R=dict(status="STARTING_READONLY_CURRENT65",compiler_executed=False,linker_executed=False,native_executed=False,HIA_executed=False,models_reexecuted=False,units_decoded=0)
try:
 cq=Q["original65"];binding=read(cq["binding"])
 need(pin(binding)==Q["endpoint_verifier"],"complete fixed current65 endpoint verifier")
 need(pin(read(Q["original_cold_controller"]))==Q["original_cold_code"],"whole actually executed build controller")
 BM=module("_e09_original65_readback",cq["binding"]);M,I,fact=BM.verify(read,cq)
 need(I["full_SOURCE_admission"]is None and I["qualification"]is None,"complete SOURCE admission remains open")
 need(fact["status"]=="PASS_RECORDED_DIAGNOSTIC_CURRENT65_ONLY"and fact["native"]==cq["native"],"actual current65 verifier")
 J=json.loads(read(Q["build"]));CR=json.loads(read(cq["cold_report"]));PR=json.loads(read(CR["product_readback"]))
 need(CR["build"]==Q["build"]and CR["native"]==PR["native"]==cq["native"],"product linkage")
 need(len(J["processes"])==len(CR["children"])==65 and len(J["units"])==64 and J["processes"]==PR["all65_original_records"]and CR["children"]==PR["children"],"all65 original fields")
 inspector=module("_fp8_fixed_stack_inspector",Q["stack_inspector"])
 need(Q["stack_inspector"]==I["source82"]["tools/stack_budget/inspect_stack.py"]and Q["stack_inspector"]["sha256"]==M.INSPECTOR,"original inspector")
 C=Path(Q["build"]["path"]).parent;views=[];units=[];objects=[]
 for k,(u,p)in enumerate(zip(J["units"],J["processes"][:64])):
  name=u["name"];need(p["name"]==name and p["exit_code"]==0 and p["started"]and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and not p.get("timed_out",False),"compiler terminal")
  original=I["source82"]["tools/current_runtime/source/units/"+name+".hepta"];source=read(original)
  need(pin(source)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])and pin(source)["sha256"]==u["source_sha256"],"entire unit source")
  local=dict(path=str(C/(name+".hepta")),**pin(source));need(read(local)==source,"entire cold source")
  obj=dict(path=str(C/(name+".o")),bytes=u["object_bytes"],sha256=u["object_sha256"]);ob=read(obj)
  need(pin(ob)==dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])and len(ob)<=M.LIMITS["object_bytes"],"entire compiler output")
  err=dict(path=str(C/(name+".stderr")),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]);need(read(err)==b"","empty compiler stderr")
  view=inspector.inspect(source,ob);views.append(view);objects.append(ob)
  need(view["source_sha256"]==original["sha256"]and view["object_sha256"]==obj["sha256"],"decoded source/object")
  units.append(dict(name=name,original_source=original,actual_source=local,object=obj,stderr=err,decoded=view))
  need(PR["units"][k]==dict(name=name,source=pin(source),object=pin(ob),stderr=pin(b"")),"whole original product row")
  R["units_decoded"]=len(units)
 budget=inspector.longest(views);reported={k:v for k,v in budget.items()if k!="per_function_path_bytes"}
 need(reported==J["stack"]and reported["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]and reported["required_stack_bytes"]<=M.LIMITS["stack_bytes"],"whole independently recomputed stack")
 link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
 lp=J["processes"][-1];need(lp["name"]=="link"and lp["exit_code"]==0 and lp["started"]and lp["stdout_EOF"]and lp["stderr_EOF"]and not lp.get("timed_out",False),"link terminal")
 need(pin(link)==dict(bytes=lp["input_bytes"],sha256=lp["input_sha256"])==PR["link_payload"]and len(link)<=M.LIMITS["link_bytes"],"original64 linker payload")
 need(read(dict(path=str(C/"link.request.bin"),**pin(link)))==link,"all link bytes")
 nb=read(cq["native"]);need(pin(nb)==dict(bytes=lp["stdout_bytes"],sha256=lp["stdout_sha256"])==dict(bytes=J["native_bytes"],sha256=J["native_sha256"]),"whole image")
 need(nb[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",nb,16)==(2,62)and len(nb)<=M.LIMITS["image_bytes"],"ELF/original16MiB")
 need(read(dict(path=str(C/"link.stderr"),bytes=lp["stderr_bytes"],sha256=lp["stderr_sha256"]))==b"","whole link stderr")
 for name in("stack-module-compiler","stack-linker-session"):
  original=cq["compiler"if name=="stack-module-compiler"else"linker"];b=read(original);need(read(dict(path=str(C/"toolchain"/name),**pin(b)))==b,"unchanged tool snapshot")
 proof=dict(schema="r47.complex-format-ingress.original64-decoded-machine-stack.v1",source_index=cq["source_index"],corrected_source_index=cq["corrected_source_index"],source_index_correction=cq["source_index_correction"],native=cq["native"],original_build=Q["build"],original_inspector=Q["stack_inspector"],original_all14=M.LIMITS,units=units,complete_stack=budget,original_processes=J["processes"],complete_link_payload=pin(link),all64_source_call_matrices_equal_decoded_metadata=True,all64_machine_frames_equal_original_records=True,native_executed=False,HIA_model_executed=False,full_SOURCE_admission=None,native_behavior_qualification=None)
 plain=enc(proof);packed=zlib.compress(plain,9);need(zlib.decompress(packed)==plain,"lossless complete machine proof")
 pp=put("COMPLETE64_MACHINE_STACK_PROOF.json.zlib",packed);put("COMPLETE64_MACHINE_STACK_PROOF.json",plain)
 R.update(status="PASS_COMPLETE_ORIGINAL65_READBACK_AND_DECODED_STACK_ONLY",source_index=cq["source_index"],corrected_source_index=cq["corrected_source_index"],source_index_correction=cq["source_index_correction"],native=cq["native"],original65=Q["build"],original65_fact=fact,complete_machine_proof=dict(compressed=pp,decoded=pin(plain)),stack=reported,original_limits=M.LIMITS,image_headroom_bytes=M.LIMITS["image_bytes"]-len(nb),complete65_original_records=J["processes"],all65_products_fully_read=True,all64_call_matrices_recomputed=True,all64_frames_machine_decoded=True,original_stack_longest_recomputed=True,all14_limits_unchanged=True,full_SOURCE_admission=None,behavioral_native_qualification=None)
except BaseException as e:R.update(status="FAIL_CURRENT65_READONLY_RECHECK",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
for e in list(WATCH.values()):read(e)
R.update(started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,watched_inputs=dict(WATCH))
rp=put("REPORT.json",enc(R));hp=put("HANDOFF.json",enc(dict(status=R["status"],report=rp,source_index=Q["original65"]["source_index"],corrected_source_index=Q["original65"]["corrected_source_index"],source_index_correction=Q["original65"]["source_index_correction"],native=Q["original65"]["native"],complete_machine_proof=R.get("complete_machine_proof"),compiler_executed=False,native_executed=False,full_SOURCE_admission=None,behavioral_native_qualification=None)))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,native=Q["original65"]["native"],stack=R.get("stack"),image_headroom_bytes=R.get("image_headroom_bytes"),error=R.get("error")),sort_keys=True))
raise SystemExit(0 if R["status"]=="PASS_COMPLETE_ORIGINAL65_READBACK_AND_DECODED_STACK_ONLY"else 1)
