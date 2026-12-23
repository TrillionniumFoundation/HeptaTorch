#!/usr/bin/env python3
"""Execute fixed cross-Python factory28, scalar64 and IEEE96; preserve the IEEE96 failure status."""
import argparse,ast,base64,copy,hashlib,json,os,pathlib,stat,subprocess,sys,types,zlib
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

import concurrent.futures,io,tarfile,time,traceback

def verify_source(C,source,client):
 for root,expected in((source,C["after_source60"]),(client,C["after_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
def verify_native(C,native,source,client):
 verify_source(C,source,client);D=native.parent;read(native,C["image"]);build=json.loads(read(D/"build.json"))
 assert build["schema"]=="heptatorch.complete-runtime-build.v1"and build["status"]=="PASS_NATIVE_BUILD_ONLY"
 for k,v in C["build_counts"].items():assert build[k]==v,k
 assert build["limits"]==C["limits"]and build["all_inputs_unchanged"]and build["objects_reused"]is False and build["link_exit"]==0
 assert build["compiler_sha256"]==C["compiler"]["sha256"]and build["linker_sha256"]==C["linker"]["sha256"]and build["native_bytes"]==C["image"]["bytes"]and build["native_sha256"]==C["image"]["sha256"]
 assert build["source_sha256"]==C["after_source60"]["tools/current_runtime/source/runtime.hepta"]["sha256"]and build["manifest_sha256"]==C["after_source60"]["tools/current_runtime/source/manifest.json"]["sha256"]
 for path,e in build["inputs"].items():read(path,e)
 assert len(C["products"])==46 and len([n for n in C["products"]if n.endswith(".o")])==42
 for n,e in C["products"].items():read(D/n,e)
 units={u["name"]:u for u in build["units"]};assert len(units)==len(build["units"])==42 and len(build["processes"])==43 and {p["name"]for p in build["processes"]}==set(units)|{"link"}
 for p in build["processes"]:
  n=p["name"];assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];ip=D/("link.request.bin"if n=="link"else n+".hepta");op=native if n=="link"else D/(n+".o")
  read(ip,dict(bytes=p["input_bytes"],sha256=p["input_sha256"]));read(op,dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"]));assert not read(D/(n+".stderr"),dict(bytes=p["stderr_bytes"],sha256=p["stderr_sha256"]))
  if n!="link":
   u=units[n];assert u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["source_sha256"]==p["input_sha256"]and u["object_bytes"]==p["stdout_bytes"]and u["object_sha256"]==p["stdout_sha256"]and read(ip)==read(source/"tools/current_runtime/source/units"/(n+".hepta"))
 return build

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("native","source","client14","baseline-client14","source-proof","sgd-package","wire3-package","python314","torch-python","output","inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();own_inputs(a);C=json.loads(read(P/"CONTRACT.json"));G=pathlib.Path(a.sgd_package).absolute();W=pathlib.Path(a.wire3_package).absolute();native=pathlib.Path(a.native).absolute();source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();baseline=pathlib.Path(a.baseline_client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,G,W,source,client,baseline,native.parent));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.f32-nan-codec.public-acceptance.r46.v1",status="RUNNING",native_compiler_processes_started=0,HIA_source_changed=False,full_SGD_closed=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv)))
def save(n,v):return put(O/n,enc(v))
def launch(name,argv,stdin=None,timeout=600):
 started=time.monotonic();p=subprocess.run(argv,input=stdin,capture_output=True,timeout=timeout);r=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-started,stdout=put(O/"processes"/(name+".stdout"),p.stdout),stderr=put(O/"processes"/(name+".stderr"),p.stderr),stdout_EOF=True,stderr_EOF=True);save("processes/"+name+".json",r);return r
def compressed_asset(root,e,chunkkey):
 if"file"in e:return read(root/e["file"],e["raw"])
 compressed=base64.b64decode(b"".join(read(root/x[chunkkey],x)for x in e["chunks"]),validate=True);assert pin(compressed)==e["compressed"];z=zlib.decompressobj();raw=z.decompress(compressed,e["raw"]["bytes"]+1);assert len(raw)<=e["raw"]["bytes"]and not z.unconsumed_tail;raw+=z.flush();assert z.eof and not z.unused_data and pin(raw)==e["raw"];return raw
try:
 for root,key in((G,"sgdv2"),(W,"wire3")):
  d=C["dependencies"][key];dependency(root,d["index"],d["inputs"])
 PC=json.loads(read(G/"CONTRACT.json",C["parent_sgd_contract"]));WC=json.loads(read(W/"CONTRACT.json"));assert PC["after_client14"]==C["client_before"]and PC["image"]==C["image"]and PC["limits"]==C["limits"]
 NC=copy.deepcopy(PC);NC["after_client14"]=C["client_after"];build=verify_native(NC,native,source,client);assert members(baseline)==sorted(C["client_before"])
 for n,e in C["client_before"].items():read(baseline/n,e)
 sp=pathlib.Path(a.source_proof).absolute();sraw=read(sp);proof=json.loads(sraw);assert proof["status"]=="PASS_PUBLIC_CODEC_PACK_WHOLE14_INVERSE_SOURCE60_UNCHANGED"and proof["client_before"]==C["client_before"]and proof["client_after"]==C["client_after"]and proof["whole14_physical_inverse"]and proof["all60_HIA_source_files_unchanged"]and proof["native_compiler_processes_started"]==0
 assert proof["source"]==str(source)and proof["client14"]==str(client)and proof["baseline_client14"]==str(baseline);sourceproof=dict(path=str(sp),**pin(sraw))
 probe="import json,sys;print(json.dumps({'version':sys.version,'version_info':list(sys.version_info[:3])}))"
 py=launch("python314",[a.python314,"-I","-B","-S","-c",probe],timeout=120);assert py["exit_code"]==0;pyinfo=json.loads(read(py["stdout"]["path"],py["stdout"]));assert pyinfo["version_info"]==C["python_versions"]["native314"]
 assert read(pathlib.Path(a.python314).resolve(strict=True))==read(pathlib.Path("/usr/bin/python3").resolve(strict=True))
 tc="import importlib,json,sys,torch;m=importlib.import_module('torch.optim.sgd');print(json.dumps({'python':sys.version,'version_info':list(sys.version_info[:3]),'version':torch.__version__,'git_version':torch.version.git_version,'source':m.__file__}))"
 tp=launch("torch312",[a.torch_python,"-I","-B","-c",tc],timeout=120);assert tp["exit_code"]==0;torch=json.loads(read(tp["stdout"]["path"],tp["stdout"]));assert torch["version_info"]==C["python_versions"]["torch312"]and torch["version"]==PC["torch_version"]and torch["git_version"]==PC["torch_git"];read(torch["source"],PC["torch_sgd_source"]);read(pathlib.Path(a.torch_python).resolve(strict=True))
 for n,e in C["helpers"].items():put(O/"helpers"/n,compressed_asset(W,WC["assets"]["helpers/"+n],"path"));read(O/"helpers"/n,e)
 helper=str(O/"helpers/owner_observer.py")
 ae=PC["evidence_assets"][C["tests"]["ieee96"]["parent_archive"]];archive=compressed_asset(G,ae,"file");tf=tarfile.open(fileobj=io.BytesIO(archive),mode="r:");entries=tf.getmembers();assert all(e.isfile()and not e.linkname and not pathlib.PurePosixPath(e.name).is_absolute()and".."not in pathlib.PurePosixPath(e.name).parts for e in entries);assert len({e.name for e in entries})==len(entries)
 manifest=tf.extractfile("ARCHIVE_MANIFEST.json").read();assert pin(manifest)==ae["manifest"];mi=json.loads(manifest);assert set(e.name for e in entries)=={"ARCHIVE_MANIFEST.json"}|set(mi["files"])and len(mi["files"])==ae["files"]
 def ancestor_member(name,expected):
  b=tf.extractfile(name).read();assert pin(b)==mi["files"][name]and pin(b)==expected;return b
 old96raw=ancestor_member(C["tests"]["ieee96"]["request_member"],C["tests"]["ieee96"]["parent_request"]);old38raw=ancestor_member(C["tests"]["ieee96"]["baseline_report_member"],C["tests"]["ieee96"]["baseline_report"]);old38=json.loads(old38raw);assert old38["passed"]==38 and old38["total"]==96 and old38["status"]=="SCALAR_IEEE96_GAPS_PRESERVED"
 save("bindings/ancestor-ieee96-baseline.json",dict(report=C["tests"]["ieee96"]["baseline_report"],passed=38,total=96,status=old38["status"],unchanged_dependency_evidence=True))
 def execute(name):
  spec=C["tests"][name]
  if name=="factory28":old=json.loads(read(P/spec["request_file"],spec["request"]));q=copy.deepcopy(old);q.update(output=str(O/name),baseline=str(baseline),candidate=str(client),client_source_proof=sourceproof,native=dict(path=str(native),**C["image"]));q["plan"]["owner_path"]=helper
  else:
   raw=compressed_asset(W,WC["assets"][spec["request_asset"]],"path")if name=="scalar64"else old96raw;assert pin(raw)==spec["parent_request"];old=json.loads(raw);q=copy.deepcopy(old);q.update(output=str(O/name),image=str(native),expected=C["image"]["sha256"],client=str(client),torch_python=a.torch_python,torch_source=torch["source"]);q["plan"]["owner_path"]=helper
  inverse=copy.deepcopy(q)
  if name=="factory28":
   assert len(q["runs"])==5 and {x["id"]for x in q["runs"]}=={"baseline314","baseline312","candidate314","candidate312","torch312"}
   for run in q["runs"]:
    run["python"]=a.python314 if run["id"].endswith("314")else a.torch_python
    if"client"in run:run["client"]=str(baseline if run["id"].startswith("baseline")else client)
   inverse=copy.deepcopy(q)
   for k in("output","baseline","candidate","client_source_proof","native","runs"):inverse[k]=old[k]
  else:
   for k in("output","image","expected","client","torch_python","torch_source"):inverse[k]=old[k]
  inverse["plan"]["owner_path"]=old["plan"]["owner_path"];assert inverse==old and len(q["plan"]["cases"])==spec["cases"]and pin(q["controller"].encode())==spec["controller"]and pin(q["worker"].encode())==spec["worker"]
  if name=="factory28":
   for x,y in zip(old["runs"],q["runs"]):
    rev=copy.deepcopy(y);rev["python"]=x["python"]
    if"client"in x:rev["client"]=x["client"]
    assert rev==x
  put(O/"bound-controls"/name/"CONTROLLER.py",q["controller"].encode());put(O/"bound-controls"/name/"REQUEST.json",enc(q));save("bindings/"+name+".json",dict(whole_original_request_inverse=True,whole_controller_and_worker_unchanged=True,all_original_cases_and_predicates_unchanged=True,fresh_complete_owner_and_wire_replay_required=True,source_proof=sourceproof))
  proc=launch(name,[sys.executable,"-I","-B","-S",str(O/"bound-controls"/name/"CONTROLLER.py")],enc(q));rp=O/name/"REPORT.json";r=json.loads(read(rp))if rp.exists()else{};qualified=proc["exit_code"]==spec["exit_code"]and r.get("status")==spec["status"]
  if name=="factory28":
   qualified=qualified and r.get("cases_per_run")==28 and r.get("candidate_passed")==spec["expected_counts"]and r.get("original_baseline_results_preserved")is True
   if qualified:
    assert set(r["comparisons"])==set(spec["expected_outcomes"])and set(r["processes"])=={"baseline314","baseline312","candidate314","candidate312","torch312"}
    for key,rows in r["comparisons"].items():assert len(rows)==28 and {x["id"]:x["passed"]for x in rows}==spec["expected_outcomes"][key]and all(x["owner_and_replay"]for x in rows)
    for key,p in r["processes"].items():
     assert p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]
     for stream in("stdout","stderr"):read(O/name/(key+"."+stream),p[stream])
     wr=json.loads(read(O/name/key/"REPORT.json"));assert wr["observed"]==28 and len(wr["cases"])==28 and wr["python"].split()[0]==("3.14.4"if key.endswith("314")else"3.12.16")
   summary={k:r[k]for k in("status","cases_per_run","candidate_passed","original_baseline_results_preserved")if k in r}
  else:
   qualified=qualified and r.get("passed")==spec["passed"]and r.get("total")==spec["cases"]and r.get("full_owner_qualification")is True and r.get("torch_version")==PC["torch_version"]and {k:r.get("image",{}).get(k)for k in("bytes","sha256")}==C["image"]
   if qualified:
    assert len(r["cases"])==spec["cases"]and {x["id"]:x["passed"]for x in r["cases"]}==spec["expected_outcomes"]and len(r["owner_summaries"])==spec["cases"]and set(r["processes"])=={"native","torch"}
    for key,p in r["processes"].items():
     assert p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]
     for stream in("stdout","stderr"):read(O/name/(key+"."+stream),p[stream])
    for x in r["owner_summaries"]:assert x["ownership"]["only_descriptor_pages_remain"]and x["replay"]["every_request_response_byte_equal"]
   summary={k:r[k]for k in("status","passed","total","full_owner_qualification","torch_version")if k in r}
   if name=="ieee96":summary.update(original_controller_exit_code=proc["exit_code"],remaining_differences=spec["cases"]-r.get("passed",0),diagnostic_pass=False)
  row=dict(bounded_qualification=bool(qualified),original_controller_pass=proc["exit_code"]==0,process=proc,report=dict(path=str(rp),**pin(read(rp)))if rp.exists()else None,summary=summary);save("results/"+name+".json",row);print(json.dumps(dict(phase=name,bounded_qualification=bool(qualified),original_controller_exit=proc["exit_code"]),sort_keys=True),flush=True);return name,row
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as ex:results=dict(ex.map(execute,("factory28","scalar64","ieee96")))
 assert set(results)=={"factory28","scalar64","ieee96"};stable();verify_source(NC,source,client)
 result.update(status="PASS_PUBLIC_CODEC28_BOTH_PYTHONS_SCALAR64_WITH_IEEE96_68_GAPS_PRESERVED"if all(x["bounded_qualification"]for x in results.values())else"FAIL_PRESERVED",results=results,image=dict(path=str(native),**C["image"]),source=str(source),client14=str(client),baseline_client14=str(baseline),source_proof=sourceproof,unchanged_actual43_build=dict(path=str(native.parent/"build.json"),**pin(read(native.parent/"build.json"))),all46_native_products_unchanged=True,all60_HIA_source_files_unchanged=True,all14_limits_unchanged=True,all_bound_bytes_and9_unchanged=True,frozen_diagnostic_failure_preserved=True,scope=C["scope"],inputs=watch)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=watch)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_PUBLIC_CODEC")else 1)
