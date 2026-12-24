#!/usr/bin/env python3
"""Run the original F32 333 controls against the publicly reconstructed and cold-built union."""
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


import concurrent.futures,time,traceback
from pathlib import Path

def norm(e):return{k:e[k]for k in("bytes","sha256")}
def verify_source(C,source,client):
 for root,expected in((source,C["after_source67"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 assert len(C["after_source67"])==67 and len(C["after_client14"])==14
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and len(C["limits"])==14 and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source67"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source67"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==53 and len([n for n in C["products"]if n.endswith(".o")])==49
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==49 and len(build["processes"])==50 and{p["name"]for p in build["processes"]}==set(units)|{"link"}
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
 assert relas==C["counts"]["external_calls"]==21866
 request=b"HIACGS01"+struct.pack("<3Q",49,4,0)+b"step"+b"".join(struct.pack("<Q",len(objs[u["name"]]))+objs[u["name"]]for u in build["units"])
 assert read(D/"link.request.bin")==request
 assert read(D/"runtime.hepta")==read(source/"tools/current_runtime/source/runtime.hepta")and read(D/"manifest.json")==read(source/"tools/current_runtime/source/manifest.json")
 for k,n in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):read(D/"toolchain"/n,C[k])
 return build
def verify_public_source(C,S):
 sr=json.loads(read(S/"REPORT.json"));assert sr["status"]=="PASS_PUBLIC_SOURCE67_PARENT64_INVERSE"
 sp=json.loads(read(sr["source"]["path"],sr["source"]));assert sp["functions"]==4195 and sp["unit_count"]==49 and sp["external_calls_after"]==21866 and sp["complete64_parent_inverse"]and sp["complete14_client_inverse"]and sp["all_existing_ABIs_preserved"]and sp["all14limits_unchanged"]
 assert{n:norm(e)for n,e in sp["after"].items()}==C["after_source67"]and{n:norm(e)for n,e in sp["client_after"].items()}==C["after_client14"]
 for rel,e in C["before_source64"].items():assert read(S/"parent18c/candidate"/rel,e)==read(S/"reverse-parent64"/rel,e)
 for rel,e in C["before_client14"].items():assert read(S/"parent18c/client14"/rel,e)==read(S/"reverse-client-parent14"/rel,e)
 parent=json.loads(read(sr["parent_report"]["path"],sr["parent_report"]));assert parent["status"]=="PASS_PUBLIC_SOURCE64_THREE_PARENT_INVERSES"
 psp=json.loads(read(parent["source"]["path"],parent["source"]));assert psp["complete_source64_and_client14_inverses"]and psp["complete_normalization62_and_highrank62_inverses"]and psp["parent4148_complete_inverse_checked_by_published_parent_entry"]and psp["all_owners_ABIs_and14limits_unchanged"]
 for evidence in(sr["inputs"],parent["inputs"]):
  for path,e in json.loads(read(evidence["path"],evidence)).items():read(path,e);assert watch[path]["physical"]==e["physical"]
 return sr

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source-directory","native","torch-python","torch-package","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--execution-inputs-sha256");a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
if a.inputs_sha256:dependency(P,"INPUTS.json",a.inputs_sha256)
else:dependency(P,"F32_INPUTS.json",a.execution_inputs_sha256,False)
C=json.loads(read(P/"CONTRACT.json"));FC=json.loads(read(P/"F32_CONTRACT.json"));RC=json.loads(read(P/"CORE_RUN_CONTRACT.json"))
S=Path(a.source_directory).absolute();source=S/"candidate";native=Path(a.native).absolute();client=S/"client14";O=Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,S,native.parent));O.mkdir(parents=True,mode=0o700);seen=watch;result=dict(status="RUNNING")
def ref(p):return dict(path=str(p),**pin(read(p)))
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
try:
 build=verify_native(C,native,source,client);sr=verify_public_source(C,S);source_report=sr
 read(Path(a.torch_python).resolve(),RC["torch_python"]);torchroot=Path(a.torch_package).absolute()
 for n,e in RC["torch_package"].items():read(torchroot/n,e)
 candidate=source;client=P/"f32/client57";source_files=C["after_source67"];cp={"modules":FC["client57"]}
 assert members(client)==sorted(cp["modules"])and len(cp["modules"])==14
 for n,e in cp["modules"].items():read(client/n,e)
 original_q=read(P/"f32/original-REQUEST.json",FC["original_request"]);original_controller=read(P/"f32/original-CONTROLLER.py",FC["original_controller"])
 oq=json.loads(original_q);assert oq["atomic57_original_client_required"]and oq["client14"]==cp["modules"]and oq["expected_limits"]==C["limits"]
 put(O/"ORIGINAL_REQUEST.json",original_q);put(O/"ORIGINAL_CONTROLLER.py",original_controller)
 image=dict(path=str(native),**C["image"]);q=dict(source=sr["source"],cold=ref(native.parent/"build.json"),candidate=str(candidate),client=str(client),client14=cp["modules"],image=image,torch_python=a.torch_python,ordinary=[],original={},expected_limits=C["limits"],atomic57_original_client_required=True)
 preliminary=[]
 for spec in FC["ordinary"]:
  original_raw=read(P/spec["request"]["package_path"],spec["request"]);old=json.loads(original_raw);worker=read(P/spec["worker"]["package_path"],spec["worker"]);assert old["controller"].encode()==worker
  new=copy.deepcopy(old)
  for field,e in spec["helpers"].items():
   path=str(P/e["package_path"]);read(path,e);assert old["pins"][old[field]]=={k:e[k]for k in("bytes","sha256")};new[field]=path;del new["pins"][old[field]];new["pins"][path]={k:e[k]for k in("bytes","sha256")}
  inv=copy.deepcopy(new)
  for field in spec["helpers"]:inv[field]=old[field]
  inv["pins"]=old["pins"];assert enc(inv)==original_raw
  req=put(O/"relocated"/(spec["name"]+".REQUEST.json"),enc(new));q["ordinary"].append(dict(name=spec["name"],count=spec["count"],request=req,worker=dict(path=str(P/spec["worker"]["package_path"]),**{k:spec["worker"][k]for k in("bytes","sha256")})))
  preliminary.append(dict(name=spec["name"],original=spec["request"],relocated=req,only_helper_paths_and_pin_keys_changed=True,whole_byte_inverse=True))
 spec=FC["original"];raw=read(P/spec["request"]["package_path"],spec["request"]);old=json.loads(raw);new=copy.deepcopy(old);oldtests=old["tests"];tests=P/"f32/original-tests";new["tests"]=str(tests);new["python"]=a.torch_python
 inv=copy.deepcopy(new);inv["tests"]=old["tests"];inv["python"]=old["python"];assert enc(inv)==raw
 original_index_raw=read(P/spec["inputs"]["package_path"],spec["inputs"]);original_index=json.loads(original_index_raw);index=copy.deepcopy(original_index);mapping={}
 for path,e in original_index.items():
  if path.startswith(oldtests+"/"):
   rel=path[len(oldtests)+1:];read(tests/rel,e);replacement=str(tests/rel);mapping[path]=replacement;del index[path];index[replacement]=e
 assert len(mapping)==7 and members(tests)==sorted(FC["original_tests"])
 inv=copy.deepcopy(index)
 for before,after in mapping.items():inv[before]=inv.pop(after)
 assert enc(inv)==original_index_raw
 rq=put(O/"relocated/original221.REQUEST.json",enc(new));ri=put(O/"relocated/original221.INPUTS.json",enc(index))
 q["original"]=dict(request=rq,inputs=ri,controller=dict(path=str(P/spec["controller"]["package_path"]),**{k:spec["controller"][k]for k in("bytes","sha256")}))
 preliminary.append(dict(name="original221",original=spec["request"],relocated=rq,original_index=spec["inputs"],relocated_index=ri,only_tests_and_python_paths_changed=True,seven_test_paths_rekeyed_with_complete_index_inverse=True,whole_byte_inverse=True))
 put(O/"PORTABILITY_DERIVATION.json",enc(preliminary));put(O/"REQUEST.json",enc(q))
 put(O/"SOURCE_BINDING.json",enc(dict(source=sr["source"],native=image,build=q["cold"],all_source67_and_active14_complete_inverses=True,all50_cold_receipts_and53_whole_products_checked=True,legacy57_client14=FC["client57"],legacy57_client_exact_original=True,old_controller_source_envelope_replaced_by_public_complete_source_cold_inverse_validation=True,original_four_execution_and_comparison_blocks_byte_identical=True)))
 jobs=[];derivations=[];basis=O/"inputs"
 for spec in q["ordinary"]:
  raw=read(spec["request"]["path"],spec["request"]);old=json.loads(raw);worker=read(spec["worker"]["path"],spec["worker"]);assert old["controller"].encode()==worker and enc(old)==raw
  put(basis/(spec["name"]+"-request.json"),raw);wp=put(basis/(spec["name"]+".py"),worker)
  for k in("observer","oracle_lock"):
   read(old[k],old["pins"][old[k]])
  new=copy.deepcopy(old);new.update(root=str(O/spec["name"]),binary=image["path"],client=str(client))
  del new["pins"][old["binary"]];new["pins"][image["path"]]={k:image[k]for k in("bytes","sha256")}
  inv=copy.deepcopy(new)
  for k in("root","binary","client","pins"):inv[k]=old[k]
  assert enc(inv)==raw
  derivations.append(dict(name=spec["name"],whole_program_unchanged=True,request_before=old,request_after=new,request_inverse_exact=True,only_changed_fields=["root","binary","client","pins.image"]))
  jobs.append((spec["name"],[q["torch_python"],"-I","-B",wp["path"]],new,spec["count"],"ordinary"))
 raw=read(q["original"]["request"]["path"],q["original"]["request"]);old=json.loads(raw);program=read(q["original"]["controller"]["path"],q["original"]["controller"]);assert old["controller"].encode()==program and enc(old)==raw
 put(basis/"original-request.json",raw);entry=put(basis/"original-controller.py",program);idx=json.loads(read(q["original"]["inputs"]["path"],q["original"]["inputs"]));oldtests=Path(old["tests"]);source={str(Path(p).relative_to(oldtests)):e for p,e in idx.items()if str(p).startswith(str(oldtests)+"/")};assert len(source)==7
 assert {p.relative_to(oldtests).as_posix()for p in oldtests.rglob("*")if p.is_file()}==set(source)
 tests=basis/"original-tests"
 for rel,e in source.items():put(tests/rel,read(oldtests/rel,e))
 new=copy.deepcopy(old);new.update(root=str(O/"original221"),binary=image["path"],client=str(client),tests=str(tests),directories=[str(tests),str(client),str(candidate)])
 del new["pins"][old["binary"]];new["pins"][image["path"]]={k:image[k]for k in("bytes","sha256")}
 inv=copy.deepcopy(new)
 for k in("root","binary","client","tests","directories","pins"):inv[k]=old[k]
 assert enc(inv)==raw
 derivations.append(dict(name="original221",whole_program_unchanged=True,all7_tests_files_unchanged=True,request_before=old,request_after=new,request_inverse_exact=True,only_changed_fields=["root","binary","client","tests.path","directories.paths","pins.image"]))
 jobs.append(("original221",[sys.executable,"-I","-S","-B",entry["path"]],new,221,"original"))
 put(O/"BINDING_DERIVATION.json",enc(derivations))
 def execute(job):
  name,argv,d,count,kind=job;pd=O/"phases"/name;pd.mkdir(parents=True,exist_ok=False);put(pd/"request.json",enc(dict(argv=argv,stdin=d)));env=dict(os.environ);env.update(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1");start=time.monotonic();p=subprocess.run(argv,input=enc(d),capture_output=True,env=env,timeout=1800,check=False)
  proc=dict(exit=p.returncode,seconds=time.monotonic()-start,stdout=put(pd/"stdout",p.stdout),stderr=put(pd/"stderr",p.stderr));put(pd/"process.json",enc(proc));return name,proc,count,kind
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:executed=list(pool.map(execute,jobs))
 results=[]
 for name,proc,count,kind in executed:
  assert proc["exit"]==0,proc
  path=O/name/"REPORT.json";raw=read(path);j=json.loads(raw)
  if kind=="ordinary":
   assert j["status"]=="PASS" and j["case_count"]==j["passed"]==len(j["cases"])==count and j["failed"]==0 and j["all_input_bytes_and_nine_fields_unchanged"] and j["native"]=={k:image[k]for k in("bytes","sha256")}
   assert all(r["status"]=="PASS" and r["transport"]["exit_code"]==0 and r["transport"]["clean_eof"] for r in j["cases"])
   details=dict(cases=count,passed=count,frames=j["frames"],original_observer_predicates_unchanged=True)
  else:
   assert j["status"]=="PASS_ORIGINAL_PARTITION_TESTS" and j["all_inputs_bytes_and_nine_fields_unchanged"]
   expected={"partitions":177,"protocol":30,"stale":14};actual={}
   for row in j["processes"]:
    assert row["name"]in expected and row["exit_code"]==0
    rr=json.loads(read(row["report"]["path"],row["report"]));assert rr["status"]=="PASS" and rr["passed"]==expected[row["name"]] and rr.get("failed",0)==0
    actual[row["name"]]=dict(passed=rr["passed"],frames=rr["frames"],report=row["report"])
   assert set(actual)==set(expected);details=dict(cases=count,passed=count,groups=actual)
  results.append(dict(name=name,report=dict(path=str(path),**pin(raw)),details=details,process=proc))
 for path,e in list(seen.items()):read(path,e)
 assert {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(source_files) and {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules"])
 result.update(status="PASS_SAME_IMAGE_F32_ORIGINAL221_AND_ORDINARY112",source=q["source"],cold=q["cold"],image=image,client=str(client),results=results,ordinary112=112,original177=177,original30=30,original14=14,all_original_programs_and_predicates_unchanged=True,all_input_bytes_and_nine_fields_unchanged=True)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
result["inputs"]=seen;rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error"),results=result.get("results")),sort_keys=True),flush=True);sys.exit(result["status"]!="PASS_SAME_IMAGE_F32_ORIGINAL221_AND_ORDINARY112")
