#!/usr/bin/env python3
"""Current portable cold entry, with the complete original r46 native verification."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,struct,subprocess,sys,types,zlib
P=pathlib.Path(__file__).absolute().parent
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row={**pin(b),"physical":ph};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def dependency(root,index,expected,complete=True):
 d=json.loads(read(root/index,expected))
 if complete:assert members(root)==sorted([index]+list(d["files"]))
 for n,e in d["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(root/n,e)
 return d
def own_inputs(a):
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 if a.inputs_sha256:return dependency(P,"INPUTS.json",a.inputs_sha256)
 return dependency(P,"SOURCE_INPUTS.json",a.source_inputs_sha256,False)
def stable():
 for path,row in list(watch.items()):read(path);assert watch[path]==row

import time,traceback


def norm(e):return{k:e[k]for k in("bytes","sha256")}
def verify_source(C,source,client):
 for root,expected in((source,C["after_source70"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 assert len(C["after_source70"])==70 and len(C["after_client14"])==14
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and len(C["limits"])==14 and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source70"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source70"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==56 and len([n for n in C["products"]if n.endswith(".o")])==52
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==52 and len(build["processes"])==53 and{p["name"]for p in build["processes"]}==set(units)|{"link"}
 objs={};relas=0
 for p in build["processes"]:
  n=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];ip=D/("link.request.bin"if n=="link"else n+".hepta");op=native if n=="link"else D/(n+".o")
  raw=read(ip,dict(bytes=p["input_bytes"],sha256=p["input_sha256"]));out=read(op,dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]));assert not read(D/(n+".stderr"),dict(bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))
  if n!="link":
   u=units[n];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"]and raw==read(source/"tools/current_runtime/source/units"/(n+".hepta"));objs[n]=out
   off=struct.unpack_from("<Q",out,40)[0];esize,count=struct.unpack_from("<HH",out,58)
   for i in range(count):
    h=struct.unpack_from("<IIQQQQIIQQ",out,off+i*esize)
    if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
 assert relas==C["counts"]["external_calls"]==22154
 request=b"HIACGS01"+struct.pack("<3Q",52,4,0)+b"step"+b"".join(struct.pack("<Q",len(objs[u["name"]]))+objs[u["name"]]for u in build["units"])
 assert read(D/"link.request.bin")==request
 assert read(D/"runtime.hepta")==read(source/"tools/current_runtime/source/runtime.hepta")and read(D/"manifest.json")==read(source/"tools/current_runtime/source/manifest.json")
 for k,n in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(D/"toolchain"/n,C[k])
 return build

# This entry consumes the actual retained-source recovery, not the old inverse result.
def id3(raw):
 return dict(**pin(raw),blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def decode(raw):
 def pairs(rows):
  result={}
  for key,value in rows:assert key not in result,"duplicate JSON key";result[key]=value
  return result
 def bad(value):raise ValueError("nonfinite JSON: "+value)
 return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=bad)
def fixed(root,p):
 path=root/p["path"];raw=read(path,p)
 assert id3(raw)=={k:p[k]for k in("bytes","sha256","blob_sha")}
 return raw
def current_fact(path):
 raw=read(path)
 return dict(path=str(path),identity=id3(raw),physical=watch[str(path)]["physical"])
def exact_fact(path,expected):
 raw=read(path,expected["identity"])
 assert current_fact(path)==expected
 return raw
def relative(name):
 assert type(name)is str and name and str(pathlib.PurePosixPath(name))==name
 p=pathlib.PurePosixPath(name);assert not p.is_absolute()and".."not in p.parts and"."not in p.parts
 return name
def require_recovery(I,R,S):
 K=decode(fixed(R,I["recovery_input"]));report_path=S/"report.json"
 report=decode(read(report_path))
 assert report["schema"]=="heptatorch.retained-r46.source-recovery.v1"and report["status"]=="PASS_COMPLETE_RETAINED_CURRENT_SOURCE_ONLY"
 assert report["actual_HIA_compilation"]is False and report["actual_HIA_execution"]is False
 assert report["historical_numerical_qualification_transferred"]is False and report["actual_original_restore_executed"]is True
 assert report["source70_count"]==70 and report["hardsigmoid_client14_count"]==14 and report["retained_toolchain_count"]==2 and report["selected_file_count"]==86
 assert report["all_selected_bytes_and_physical_facts_rechecked"]is True and report["retained_HIA_image_executed"]is False
 assert report["input"]["path"]==str(R/I["recovery_input"]["path"])
 exact_fact(R/I["recovery_input"]["path"],report["input"])
 original=report["original_restore"];saved=decode(exact_fact(S/"original-restore/REPORT.json",original["report"]["fact"]))
 assert saved==original["report"]["value"]and saved["status"]=="PASS_ACTUAL_COMPLETE_RESTORE"
 assert saved["archive"]==K["archive"]and saved["manifest"]==K["manifest"]and saved["files"]==5771 and saved["bytes"]==213102862
 exact_fact(S/"original-restore/ORIGINAL_FILES.json",original["manifest"])
 exact_fact(S/"original-restore/RESTORED_FILES.json",original["restored_files"])
 checked=decode(exact_fact(S/"complete-current-readback.json",report["complete_current_readback"]))
 assert checked["schema"]=="heptatorch.retained-r46.complete-current-readback.v1"
 expect={}
 for role,key,directory in(("source70","source70","source_output_directory"),("hardsigmoid-client14","hardsigmoid_client14","client_output_directory")):
  for name,e in K[key].items():expect[(role,name)]=(S/relative(K[directory])/relative(name),e)
 for role,e in K["toolchain"].items():expect[(role,e["file"])]=(S/relative(K["toolchain_output_directory"])/relative(e["file"]),e)
 assert len(expect)==86 and len(report["selected_rows"])==86
 seen=set()
 for row in report["selected_rows"]:
  key=(row["role"],row["relative_path"]);assert key in expect and key not in seen;seen.add(key)
  path,e=expect[key];assert row["current_source_fact"]["path"]==str(path)
  body=exact_fact(path,row["current_source_fact"]);assert pin(body)==norm(e)
  assert watch[str(path)]==checked["files"][str(path)]
 assert seen==set(expect)
 assert K["source70"]==I["source70"]and K["hardsigmoid_client14"]==I["hardsigmoid_client14"]
 return K,dict(fact=current_fact(report_path),value=report)
def full_stop(S,directory,receipt,command):
 raw=read(directory/"runner.json");assert decode(raw)==receipt
 assert receipt["argv"]==command and receipt["timeout_seconds"]==330
 assert receipt["started"]is True and type(receipt["exit_code"])is int and receipt["exit_code"]==0
 assert receipt["stdout_EOF"]is True and receipt["stderr_EOF"]is True
 assert receipt["forced_cleanup"]is False and not receipt.get("timed_out",False)and"execution_error"not in receipt
 assert receipt["cleanup_errors"]==[]and receipt["running_descendants_after_cleanup"]==[]and receipt["terminated_process_groups"]==[]
 assert receipt["termination_method"]=="exact-PID-starttime-and-pidfd-signals"
 streams={}
 for name in("stdout","stderr"):
  path=directory/("runner."+name);body=read(path,dict(bytes=receipt[name+"_bytes"],sha256=receipt[name+"_sha256"]))
  if name=="stderr":assert body==b""
  streams[name]=current_fact(path)
 table=S.process_table()
 for row in receipt["tracked_processes"]:
  now=table.get(row["pid"]);assert now is None or now["start_ticks"]!=row["start_ticks"]or now["state"]in("Z","X")
 return dict(fact=current_fact(directory/"runner.json"),value=receipt,streams=streams)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in("repository","input","input-sha256","recovery","output"):ap.add_argument("--"+n,required=True)
 a=ap.parse_args();R=pathlib.Path(a.repository);S=pathlib.Path(a.recovery);O=pathlib.Path(a.output);ip=pathlib.Path(a.input)
 assert __debug__ and sys.implementation.name=="cpython"and sys.version_info[:2]==(3,12)
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 import platform
 assert platform.machine()=="x86_64","the fixed HIA compiler/linker/image require x86_64"
 assert all(p.is_absolute()and p==p.resolve(strict=True)for p in(R,S))and pathlib.Path.cwd()==R
 assert ip==R/"continuation/current_r46_truth_sgd_joint_native_v1/cold-input.json"
 ir=read(ip);assert pin(ir)["sha256"]==a.input_sha256;I=decode(ir)
 assert I["schema"]=="heptatorch.r46-joint.current-cold-input.v1"
 for e in I["files"]:
  body=fixed(R,e)
  if e["path"].endswith(".py"):compile(body,str(R/e["path"]),"exec",dont_inherit=True,optimize=0)
 assert pathlib.Path(__file__)==R/I["programs"]["cold"]["path"]
 assert O.is_absolute()and O.parent.resolve(strict=True)==O.parent and not O.exists()and not O.is_symlink()
 assert all(O!=r and O not in r.parents and r not in O.parents for r in(R,S))
 O.mkdir(mode=0o700)
 result=dict(schema="heptatorch.r46-joint.current-cold53.v1",status="RUNNING",objects_reused=False,full_PyTorch_qualification=False,historical_numerical_qualification_transferred=False)
 try:
  C=decode(fixed(R,I["contract"]));assert C["after_source70"]==I["source70"]and C["after_client14"]==I["hardsigmoid_client14"]
  K,recovered=require_recovery(I,R,S)
  python=pathlib.Path(sys.executable).resolve(strict=True);read(python)
  invocation=dict(argv=sys.argv,cwd=str(R),python_version=sys.version,architecture=platform.machine(),interpreter=current_fact(python),
   flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.dont_write_bytecode),
   original_development_interpreter=C["native_python"],old_interpreter_identity_not_claimed=True,current_input=current_fact(ip))
  put(O/"INVOCATION.json",enc(invocation))
  source=S/K["source_output_directory"];client=S/K["client_output_directory"]
  compiler=S/K["toolchain_output_directory"]/K["toolchain"]["compiler"]["file"];linker=S/K["toolchain_output_directory"]/K["toolchain"]["linker"]["file"]
  verify_source(C,source,client);read(compiler,C["compiler"]);read(linker,C["linker"])
  sp=I["programs"]["supervisor"];supervisor=types.ModuleType("_r46_cold_original_supervisor");supervisor.__file__=str(R/sp["path"])
  exec(compile(fixed(R,sp),str(R/sp["path"]),"exec",dont_inherit=True,optimize=0),supervisor.__dict__)
  D=O/"native";argv=[str(python),"-I","-B","-S",str(source/"tools/current_runtime/build.py"),"--manifest",str(source/"tools/current_runtime/source/manifest.json"),"--source-root",str(source/"tools/current_runtime/source"),"--compiler",str(compiler),"--linker",str(linker),"--output",str(D)]
  process_root=O/"builder-process";process_root.mkdir()
  receipt=supervisor.execute(argv,process_root,330,cwd=R,mirror_stderr=False)
  complete=full_stop(supervisor,process_root,receipt,argv)
  build=verify_native(C,D/"heptatorch",source,client)
  K2,recovered_after=require_recovery(I,R,S);assert K2==K and recovered_after==recovered
  stable();products={name:current_fact(D/name)for name in C["products"]}
  inputs=put(O/"ALL_INPUTS.json",enc(watch))
  result.update(status="PASS_CURRENT_R46_COLD53_ALL56_IDENTICAL",recovery_before=recovered,recovery_after=recovered_after,
   invocation=invocation,native=current_fact(D/"heptatorch"),build=dict(fact=current_fact(D/"build.json"),value=build),
   compiler_processes_started=52,linker_processes_started=1,all53_exit_zero_and_full_streams=True,
   all56_whole_products_exact=True,complete_products=products,all14_limits_unchanged=True,counts=C["counts"],
   complete_original_verifier_executed=True,all_bound_input_bytes_and9_unchanged=True,inputs=inputs,
   complete_builder_process=complete,actual_current_HIA_compilation=True,actual_native_application_execution=False)
 except BaseException as error:
  result.update(status="FAIL_CURRENT_R46_COLD_PRESERVED",primary=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,native=result.get("native"),error=result.get("primary")),sort_keys=True,allow_nan=False),flush=True)
 return 0 if result["status"]=="PASS_CURRENT_R46_COLD53_ALL56_IDENTICAL"else 1
if __name__=="__main__":raise SystemExit(main())
