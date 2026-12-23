#!/usr/bin/env python3
"""Accept the fixed cumulative4068 HIA image with frozen original controls."""
import argparse,base64,concurrent.futures,copy,hashlib,json,os,pathlib,stat,subprocess,sys,time,traceback,zlib
P=pathlib.Path(__file__).resolve().parent
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("native","source","client14","torch-python","output"):ap.add_argument("--"+n,required=True)
ap.add_argument("--repository");ap.add_argument("--inputs-sha256");a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
O=pathlib.Path(a.output).absolute();assert not O.exists()and P not in O.parents and O not in P.parents;O.mkdir(parents=True,mode=0o700)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={};results={}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def members(p):return sorted(x.relative_to(p).as_posix()for x in pathlib.Path(p).rglob("*")if x.is_file())
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p);b=p.read_bytes();v={**pin(b),"physical":{k:str(getattr(s,k))for k in F}};assert v["physical"]=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert v["sha256"]==e,str(p)
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 if str(p)in watch:assert watch[str(p)]==v,str(p)
 watch[str(p)]=v;return b
def blob(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return {"path":str(p),**pin(b)}
def save(n,v):return blob(n,enc(v))
def asset(name):
 e=C["assets"][name]
 if "file"in e:return read(P/e["file"],e["raw"])
 b=b"".join(read(P/r["path"],r)for r in e["chunks"]);compressed=base64.b64decode(b,validate=True);assert pin(compressed)==e["compressed"];z=zlib.decompressobj();b=z.decompress(compressed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(b)==e["raw"];return b
def stage(name):
 n="assets/"+name;p=O/n
 if p.exists():assert p.read_bytes()==asset(name);return {"path":str(p),**pin(p.read_bytes())}
 return blob(n,asset(name))
def bind(old,new,name):
 changes={k:{"before":old.get(k),"after":v,"original_present":k in old}for k,v in new.items()if k not in old or old[k]!=v};rev=copy.deepcopy(new)
 for k,e in changes.items():
  if e["original_present"]:rev[k]=e["before"]
  else:del rev[k]
 assert rev==old
 return save("bindings/"+name+".json",{"changes":changes,"whole_request_inverse":True,"all_numeric_owner_error_and_wire_assertions_unchanged":True})
def sgd_summary(r):
 z={k:r[k]for k in("status","passed","total","full_owner_qualification")if k in r}
 if isinstance(r.get("summary"),dict):z["summary"]={k:r["summary"][k]for k in("passed","count","total")if k in r["summary"]}
 if isinstance(r.get("cases"),list):z.update(case_ids=[c.get("id")for c in r["cases"]if isinstance(c,dict)],case_verdicts=[{k:c[k]for k in("id","passed","status")if k in c}for c in r["cases"]if isinstance(c,dict)])
 return z
def complex_summary(r):return{k:v for k,v in r.items()if k in("status","passed","cases","failed","total","candidate_passed","candidate_failed","full_owner_qualification","complex_ad_operators_qualified","original35_qualified")}
report={"schema":"heptatorch.cumulative4068.portable-acceptance.v1","status":"RUNNING","full_pytorch_rewrite_complete":False,"original35_qualified":False,"complex_ad_operators_complete":False,"native_compiler_processes_started":0}
save("INVOCATION.json",{"argv":sys.argv,"native_python":sys.executable})
try:
 raw=read(P/"INPUTS.json",a.inputs_sha256);I=json.loads(raw);assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))
 for n,e in I["files"].items():assert not pathlib.PurePosixPath(n).is_absolute()and".."not in pathlib.PurePosixPath(n).parts;read(P/n,e)
 C=json.loads(read(P/"CONTRACT.json"));native=pathlib.Path(a.native).absolute();D=native.parent;source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();read(native,C["image"])
 for root,key in((source,"source60"),(client,"client14")):
  assert members(root)==sorted(C[key])
  for rel,e in C[key].items():read(root/rel,e)
 build=json.loads(read(D/"build.json"));assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["schema"]=="heptatorch.complete-runtime-build.v1"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["source60"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["source60"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==42 and len(build["processes"])==43 and{p["name"]for p in build["processes"]}==set(units)|{"link"}
 for p in build["processes"]:
  n=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];inp=D/("link.request.bin"if n=="link"else n+".hepta");out=native if n=="link"else D/(n+".o")
  read(inp,dict(bytes=p["input_bytes"],sha256=p["input_sha256"]));read(out,dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]));err=read(D/(n+".stderr"),dict(bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]));assert not err
  if n!="link":
   u=units[n];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"];assert read(inp)==read(source/"tools/current_runtime/source/units"/(n+".hepta"))
 dependency=C["parent_public"];rel=dependency["repository_relative"]
 if a.repository:R=pathlib.Path(a.repository).absolute()
 else:
  found=[p for p in(P,*P.parents)if(p/rel/"INPUTS.json").is_file()];assert found,"Pass --repository for the published145-file original SGD dependency";R=found[0]
 H=R/rel;assert members(H)==sorted(dependency["files"])
 for n,e in dependency["files"].items():read(H/n,e)
 assert pin(read(H/"INPUTS.json"))["sha256"]==dependency["inputs_sha256"]
 tc="import importlib,json,torch;m=importlib.import_module('torch.optim.sgd');print(json.dumps({'version':torch.__version__,'git_version':torch.version.git_version,'source':m.__file__}))";argv=[a.torch_python,"-I","-B","-c",tc];t=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=120);blob("torch.stdout",p.stdout);blob("torch.stderr",p.stderr);save("torch.PROCESS.json",{"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-t,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True});assert p.returncode==0;torch=json.loads(p.stdout);assert torch["version"]==C["torch_version"];read(torch["source"],C["torch_sgd_source"])
 actual_build={"path":str(D/"build.json"),**pin(read(D/"build.json"))};products={"directory":str(D),"whole_products":C["products"],"build":pin(read(D/"build.json")),"native_processes":43}
 coldone=save("bindings/actual43.json",{"schema":"heptatorch.verified-supplied-cumulative4068.v1","status":"PASS_ONE_COLD_BUILD","functions":4068,"units":42,"native_compiler_and_linker_processes":43,"actual_elf_external_calls":20613,"objects_reused":False,"limits":C["limits"],"products":{"cold1":products},"actual_build":actual_build,"all43_full_process_streams_verified":True})
 cold=save("bindings/sgd-cold.json",{"schema":"heptatorch.supplied-cumulative4068.sgd-compatible.v1","status":"PASS_SGD_FRESH43_NATIVE_BUILD","functions":4068,"units":42,"external_calls":20613,"cold_report":coldone,"products":{"cold1":products},"qualification_basis":"Actual supplied43 process records and all source, object, image and stream bytes; this entry did not invoke a compiler."})
 cps=json.loads(asset("origin/CLIENT14_PROOF.json"));cpbefore=copy.deepcopy(cps);cps["modules_after"]={n:{**e,"path":str(client/n)}for n,e in C["client14"].items()};cp=save("bindings/CLIENT14_PROOF.json",cps);bind(cpbefore,cps,"client-proof-paths")
 ss=json.loads(asset("origin/SOURCE_PROOF.json"));ssbefore=copy.deepcopy(ss);ss.update(candidate=str(source),client14=str(client),client14_proof=cp,after=C["source60"]);sp=save("bindings/SOURCE_PROOF.json",ss);bind(ssbefore,ss,"source-proof-paths")
 native_python=str(pathlib.Path(sys.executable).resolve());jobs=[]
 for name in C["sgd"]:
  old=json.loads(asset("sgd/"+name+"/REQUEST.json"));q=copy.deepcopy(old)
  if name=="v1-wire2":jobs.append((name,q,"v1wire"));continue
  q.update(output=str(O/"sgd"/name),image=str(native),expected=C["image"]["sha256"],client=str(client))
  if "owner_path"in q.get("plan",{}):q["plan"]["owner_path"]=stage("helpers/owner_observer.py")["path"];stage("helpers/owner_client.py")
  if"torch_python"in q:q["torch_python"]=a.torch_python;q["torch_source"]=torch["source"]
  bind(old,q,"sgd-"+name);jobs.append((name,q,"sgd"))
 for name in C["complex"]:
  old=json.loads(asset("complex/"+name+"/REQUEST.json"));q=copy.deepcopy(old);q.update(output=str(O/"complex"/name),source=sp,cold=coldone,cumulative_limits=C["limits"])
  if"client"in q:q["client"]=str(client)
  if"python"in q:q["python"]=native_python
  if"torch_python"in q:q["torch_python"]=a.torch_python
  for helper in q["helpers"]:q["helpers"][helper]=stage("helpers/"+helper)
  q["supervisor"]=stage("helpers/complex-supervisor.py")
  if"composition"in q:q["composition"]=stage("helpers/complex-composition.py")
  if"original_failure"in q:q["original_failure"]=stage("complex/"+name+"/original-failure.json")
  for label in q.get("frozen_reports",{}):q["frozen_reports"][label]=stage("complex/"+name+"/frozen-"+label+".json")
  bind(old,q,"complex-"+name);jobs.append((name,q,"complex"))
 old=json.loads(asset("family/REQUEST.json"));q=copy.deepcopy(old);q.update(output=str(O/"original-family"),source=sp,cold=cold,candidate=str(source),client=str(client),client14=C["client14"],image=C["image"],functions=4068,public=str(H),repository=str(R),python=native_python,controller=asset("family/controller.py").decode(),portable_contract={"path":str(P/"CONTRACT.json"),**pin(read(P/"CONTRACT.json"))},cumulative_limits=C["limits"])
 for k in("original_failure","previous_version3_failure"):
  if k in q["protocol_extension"]:q["protocol_extension"][k]=stage("family/"+k+".json")
 q["derivation"]=json.loads(asset("family/DERIVATION.json"));bind(old,q,"family");jobs.append(("original-family",q,"family"))
 def runjob(item):
  name,q,kind=item;t=time.monotonic();job={"name":name,"kind":kind}
  try:
   if kind=="v1wire":
    wp=blob("v1wire/worker.py",q["worker"].encode());target=O/"v1wire/actual";argv=[native_python,"-I","-S","-B",wp["path"],"--backend","native","--output",str(target),"--image",str(native),"--expected",C["image"]["sha256"],"--client",str(client)];inp=enc(q["plan"])
   else:
    wp=blob("launchers/"+name+".py",q["controller"].encode());save("requests/"+name+".json",q);argv=[native_python,"-I","-B","-S",wp["path"]];inp=enc(q)
   p=subprocess.run(argv,input=inp,capture_output=True,timeout=1800);so=blob("processes/"+name+".stdout",p.stdout);se=blob("processes/"+name+".stderr",p.stderr);proc={"argv":argv,"exit_code":p.returncode,"seconds":time.monotonic()-t,"stdout":so,"stderr":se,"stdout_EOF":True,"stderr_EOF":True};save("processes/"+name+".json",proc)
   if kind=="v1wire":
    rr=target/"REPORT.json";r=json.loads(read(rr));frozen=json.loads(asset("v1wire/REPORT.json"));assert r["cases"]==frozen["cases"];streams={}
    for case in q["plan"]["cases"]:
     for n in("requests.frames.bin","responses.frames.bin"):
      current=read(target/(case["id"]+"-trace")/n);expected=asset("v1wire/"+case["id"]+"/"+n);assert current==expected;streams[case["id"]+"/"+n]=pin(current)
    actual={"status":"PASS_ORIGINAL_V1_SGD_COMPLETE_WIRE_AND_OBSERVATIONS","cases":len(q["plan"]["cases"]),"streams":streams};okay=p.returncode==0
   else:
    rr=pathlib.Path(q["output"])/"REPORT.json";r=json.loads(read(rr))if rr.exists()else{}
    if kind=="sgd":actual=sgd_summary(r);okay=p.returncode==C["sgd"][name]["exit_code"]and actual==C["sgd"][name]["expected"]
    elif kind=="complex":actual=complex_summary(r);okay=p.returncode==C["complex"][name]["exit_code"]and actual==C["complex"][name]["expected"]
    else:
     actual={k:r.get(k)for k in("status","replayed_frames","full_owner_snapshots","full_owner_bytes")};okay=p.returncode==0 and r.get("status")=="PASS_SAME_IMAGE_ROOT_F32_SGD_CONTROLS"and r["original82"]["passed"]==82 and r["protocol25"]["passed"]==25 and r["original52"]["passed"]==52 and r["root220"]["matrix156"]["passed"]==156 and r["root220"]["gradfn64"]["passed"]==64 and r["replayed_frames"]==4000 and r["full_owner_snapshots"]==196 and r["full_owner_bytes"]==79337024
   job.update(passed=bool(okay),status="PASS_BOUNDED_ORIGINAL_SCOPE"if okay else"FAIL_UNEXPECTED",actual=actual,process=proc,report={"path":str(rr),**pin(rr.read_bytes())}if rr.exists()else None)
  except BaseException as e:job.update(passed=False,status="FAIL_PRESERVED",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
  save("results/"+name+".json",job);print(json.dumps({"phase":name,"passed":job["passed"],"status":job["status"]},sort_keys=True),flush=True);return name,job
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:results=dict(ex.map(runjob,jobs))
 for path,v in list(watch.items()):read(path);assert watch[path]==v
 assert members(P)==sorted(["INPUTS.json"]+list(I["files"]))and members(client)==sorted(C["client14"])and members(source)==sorted(C["source60"])
 report.update(status="PASS_PORTABLE_CUMULATIVE4068_SGD_AND_COMPLEX_BOUNDED_SCOPE"if len(results)==18 and all(v["passed"]for v in results.values())else"FAIL_PRESERVED",results=results,source=str(source),client14=str(client),image={"path":str(native),**C["image"]},actual43_build=actual_build,inputs=watch,all_input_bytes_and_nine_fields_unchanged=True,all_original_numerical_owner_error_and_wire_assertions_unchanged=True,whole_request_binding_inverse=True,known_failures={"complex_original35":"33/35, two tracked arithmetic AD failures retained","scalar64":"20/64;44 scalar-domain failures retained","protocol_original59":"58/59;the old negative-dampening rejection expectation retained"},native_compiler_processes_started=0)
except BaseException as e:report.update(status="FAIL_PRESERVED",results=results,error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()},inputs=watch)
rp=save("REPORT.json",report);print(json.dumps({"status":report["status"],"report":rp,"error":report.get("error")},sort_keys=True),flush=True);sys.exit(0 if report["status"].startswith("PASS")else 1)
