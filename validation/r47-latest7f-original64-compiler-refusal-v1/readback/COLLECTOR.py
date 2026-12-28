"""Read complete failed cold records and all existing products; never execute a tool or native image."""
import hashlib,json,os,pathlib,resource,signal,stat,struct,sys,time,traceback,types
P=pathlib.Path
signal.alarm(60)
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
ROOT=P("/home/qq/HeptaTorch-work/r47-latest7f-public-bridge-original64-numeric-v1");OUT=ROOT/"failed-complete-readback-v1"
assert not OUT.exists()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(e):return{k:e[k]for k in("bytes","sha256")}
reads={}
def read(e):
 p=P(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_nlink","st_mode","st_uid","st_gid")
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in keys)
 actual=pin(b);assert actual==ident(e),(str(p),actual,e)
 reads[str(p)]={**e,"physical":{k:getattr(a,k)for k in keys}}
 return b
def physical(p):
 b=p.read_bytes();return dict(path=str(p),**pin(b))
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("readback excludes execution/network")
sys.addaudithook(audit)
start=time.monotonic();R=dict(status="CHECKING_FAILED_COLD_RECORDS",compiler_executed=False,native_executed=False,source_gate_executed=False,cold_qualification=False)
try:
 rp=dict(path=str(ROOT/"original-cold-v1/REPORT.json"),bytes=948881,sha256="cb53ccfcbc53a9e467c576713bdec6406a94f4425350931f0f6efdb16dbd62cc")
 bp=dict(path=str(ROOT/"original-cold-v1/cold/build.json"),bytes=68021,sha256="5ff0b494329e8ab8fa65033e8a950b2f4c7dfa97a516c39a5dc097f27d0279df")
 rr=json.loads(read(rp));J=json.loads(read(bp));I=json.loads(read(rr["source_index"]))
 assert rr["status"]=="FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD"and rr["native_executed"]is False and rr["compiler_executed"]is True
 assert J["status"]=="FAIL"and J["error"]=="native tool refused: f64_normalization_low_r46_v1"
 assert len(J["processes"])==len(rr["children"])==46 and len(J["units"])==45 and J["units_planned"]==64
 assert J["limits"]==I["limits"]==rr["all14limits"]and len(J["limits"])==14 and J["objects_reused"]is False
 assert J["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"and J["linker_sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
 cold=ROOT/"original-cold-v1/cold";invocations=[]
 for i,(p,c)in enumerate(zip(J["processes"],rr["children"])):
  name=p["name"];tool=str(cold/"toolchain/stack-module-compiler")
  assert c==dict(executable=tool,argv=[tool],cwd=str(cold),env={"PATH":""})
  assert p["started"]and p["stdout_EOF"]and p["stderr_EOF"]and not p.get("timed_out",False)
  src=read(I["source82"]["tools/current_runtime/source/units/"+name+".hepta"])
  assert pin(src)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])
  assert read(dict(path=str(cold/(name+".hepta")),**pin(src)))==src
  ob=read(dict(path=str(cold/(name+".o")),bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]))
  er=read(dict(path=str(cold/(name+".stderr")),bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))
  assert er==b""
  if i<45:
   row=J["units"][i]
   assert p["exit_code"]==0 and row["name"]==name and row["source_sha256"]==pin(src)["sha256"]
   assert pin(ob)==dict(bytes=row["object_bytes"],sha256=row["object_sha256"])
   assert ob[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",ob,16)==(1,62)and len(ob)<=J["limits"]["object_bytes"]
  else:assert name=="f64_normalization_low_r46_v1"and p["exit_code"]==2 and ob==b""and er==b""
  invocations.append(dict(position=i+1,original_process=p,original_child=c,source=dict(path=str(cold/(name+".hepta")),**pin(src)),stdout=dict(path=str(cold/(name+".o")),**pin(ob)),stderr=dict(path=str(cold/(name+".stderr")),**pin(er))))
 assert not(cold/"link.request.bin").exists()and not(cold/"heptatorch").exists(),"no linked product or link invocation"
 for name,size,digest in(("stack-module-compiler",729088,J["compiler_sha256"]),("stack-linker-session",450560,J["linker_sha256"])):
  read(dict(path=str(cold/"toolchain"/name),bytes=size,sha256=digest))
 for folder in("original-cold-v1","operator-cold-v1","readonly-preflight-v1","preflight-supervisor-v1"):
  for p in sorted((ROOT/folder).rglob("*")):
   assert not p.is_symlink()
   if p.is_file():read(physical(p))
 original_op=json.loads(read(physical(ROOT/"operator-cold-v1/ALL_ARTIFACTS.json")))
 for name,e in original_op["files"].items():assert e["path"]==str(ROOT/"operator-cold-v1"/name);read(e)
 receipt=physical(ROOT/"operator-cold-v1/RECEIPT.json");ar=json.loads(read(receipt))
 expected=dict(task_kind="cold",timeout_seconds=600,memory_max_bytes=4294967296,command=ar["command"],cwd=ar["cwd"],env={},controller=physical(ROOT/"controls-v1/COLD.py"),interpreter=json.loads(read(ar["request"]))["interpreter"],execution_mode="code",original_launch=physical(ROOT/"controls-v1/LAUNCH.json"),stdin=ar["stdin"],exit_code=1,unit=ar["unit"])
 observer=physical(ROOT/"operator/LOCAL_TASK_STAGE_ENTRY.py");vb=read(physical(ROOT/"operator/OPERATOR_RECORDS.py"))
 assert pin(vb)==dict(bytes=11863,sha256="16ae899dc52e4c579cdd8ac5dd42b9cb58e8fa6221b85cd9026b6622c1aaacd0")
 V=types.ModuleType("_independent_failed_actual_records");V.__file__=str(ROOT/"operator/OPERATOR_RECORDS.py");exec(compile(vb,V.__file__,"exec"),V.__dict__)
 fact=V.verify(read,dict(receipt=receipt,observer=observer),expected)
 assert ar["exit_code"]==1 and ar["output_complete"]and ar["observation_check"]and not ar["supervisor_timeout"]and ar["error"]is None
 assert ar["timeout_seconds"]==600 and ar["memory_max_bytes"]==4294967296
 R.update(status="PASS_COMPLETE_FAILED_COLD_RECORD_READBACK_ONLY",source_index=rr["source_index"],original_report=rp,original_build=bp,successful_compilations=45,failed_compilations=1,invocations=46,planned_compilations=64,link_started=False,native_product_present=False,actual_operator_record=fact,all14limits=J["limits"],failed_process=J["processes"][-1])
 pp=put("COMPLETE46_ORIGINAL_INVOCATIONS.json",dict(original_build=bp,invocations=invocations,all_input_output_bytes_checked=True));R["complete_invocations"]=pp
 index=put("ALL_ORIGINAL_PHYSICAL_FILES.json",dict(schema="r47.latest7f.failed-cold.physical-index.v1",files=reads,files_count=len(reads),total_bytes=sum(e["bytes"]for e in reads.values()),raw_products_retained_in_place=True,raw_products_uploaded=False))
 R["physical_index"]=index;R["original_file_count"]=len(reads);R["original_total_bytes"]=sum(e["bytes"]for e in reads.values())
except BaseException as e:R.update(status="FAIL_FAILED_COLD_RECORD_READBACK",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
R["elapsed_seconds"]=time.monotonic()-start;rp=put("REPORT.json",R);hp=put("HANDOFF.json",dict(status=R["status"],report=rp,physical_index=R.get("physical_index"),complete_invocations=R.get("complete_invocations"),native_qualification=None))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_COMPLETE_FAILED_COLD_RECORD_READBACK_ONLY"else 1)
