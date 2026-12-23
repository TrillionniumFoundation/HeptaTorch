#!/usr/bin/env python3
"""Reconstruct and qualify the scoped SGD NaN operand-order successor."""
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
for n in("native","source","client14","sgd-package","codec-package","wire3-package","training-package","torch-python","output","inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();own_inputs(a);C=json.loads(read(P/"CONTRACT.json"));G=pathlib.Path(a.wire3_package).absolute();T=pathlib.Path(a.training_package).absolute();S=pathlib.Path(a.sgd_package).absolute();K=pathlib.Path(a.codec_package).absolute();native=pathlib.Path(a.native).absolute();source=pathlib.Path(a.source).absolute();client=pathlib.Path(a.client14).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,G,T,S,K,source,client,native.parent));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.sgd-nan-operand-order.public-acceptance.v1",status="RUNNING",full_pytorch_rewrite_complete=False,full_SGD_closed=False,original18_reexecuted_by_this_entry=False,expanded96_reexecuted_by_this_entry=True,independent1920_reexecuted_by_this_entry=True,native_compiler_processes_started=0)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,native_python=sys.executable)))
def save(n,v):return put(O/n,enc(v))
def launch(name,argv,stdin=None,timeout=600):
 start=time.monotonic();p=subprocess.run(argv,input=stdin,capture_output=True,timeout=timeout)
 proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"processes"/(name+".stdout"),p.stdout),stderr=put(O/"processes"/(name+".stderr"),p.stderr),stdout_EOF=True,stderr_EOF=True)
 save("processes/"+name+".json",proc);return proc
def compressed_asset(root,e,chunkkey):
 if"file"in e:return read(root/e["file"],e["raw"])
 compressed=base64.b64decode(b"".join(read(root/x[chunkkey],x)for x in e["chunks"]),validate=True);assert pin(compressed)==e["compressed"];z=zlib.decompressobj();raw=z.decompress(compressed,e["raw"]["bytes"]+1);assert len(raw)<=e["raw"]["bytes"]and not z.unconsumed_tail;raw+=z.flush();assert z.eof and not z.unused_data and pin(raw)==e["raw"];return raw
try:
 for root,name in((G,"wire3"),(T,"training"),(S,"sgdv2"),(K,"codec")):
  d=C["dependencies"][name];dependency(root,d["index"],d["inputs"])
 GC=json.loads(read(G/"CONTRACT.json"));SC=json.loads(read(S/"CONTRACT.json",C["parent_sgd_contract"]));KC=json.loads(read(K/"CONTRACT.json",C["parent_codec_contract"]));assert SC["after_source60"]==C["before_source60"]and KC["client_after"]==C["after_client14"]
 build=verify_native(C,native,source,client)
 tc="import importlib,json,sys,torch;m=importlib.import_module('torch.optim.sgd');print(json.dumps({'version':torch.__version__,'git_version':torch.version.git_version,'source':m.__file__,'capability':torch.backends.cpu.get_cpu_capability(),'python':sys.version,'config':torch.__config__.show()}))"
 proc=launch("torch-version-cpu",[a.torch_python,"-I","-B","-c",tc],timeout=120);assert proc["exit_code"]==0;torch=json.loads(read(proc["stdout"]["path"],proc["stdout"]));assert torch["version"]==C["torch_version"]and torch["git_version"]==C["torch_git"];read(torch["source"],C["torch_sgd_source"]);read(pathlib.Path(a.torch_python).resolve(strict=True))
 scope=C["cpu_scope"];assert torch["capability"]==scope["capability"]=="AVX512"and torch["python"]==scope["torch_python"]and torch["config"]==scope["torch_config"]
 def asset(name):return compressed_asset(G,GC["assets"][name],"path")
 for n,e in C["helpers"].items():put(O/"helpers"/n,asset("helpers/"+n));read(O/"helpers"/n,e)
 helper=str(O/"helpers/owner_observer.py")
 spec96=C["tests"]["ieee96"];ae=SC["evidence_assets"][spec96["parent_archive"]];archive=compressed_asset(S,ae,"file");tf=tarfile.open(fileobj=io.BytesIO(archive),mode="r:");entries=tf.getmembers();assert all(e.isfile()and not e.linkname and not pathlib.PurePosixPath(e.name).is_absolute()and".."not in pathlib.PurePosixPath(e.name).parts for e in entries);assert len({e.name for e in entries})==len(entries)
 manifest=tf.extractfile("ARCHIVE_MANIFEST.json").read();assert pin(manifest)==ae["manifest"];mi=json.loads(manifest);assert set(e.name for e in entries)=={"ARCHIVE_MANIFEST.json"}|set(mi["files"])and len(mi["files"])==ae["files"]
 old96raw=tf.extractfile(spec96["request_member"]).read();assert pin(old96raw)==mi["files"][spec96["request_member"]]==spec96["parent_request"]
 original38=tf.extractfile(spec96["baseline_report_member"]).read();assert pin(original38)==mi["files"][spec96["baseline_report_member"]]==spec96["baseline_report"];assert json.loads(original38)["passed"]==38
 save("bindings/preserved-original38.json",dict(report=spec96["baseline_report"],passed=38,total=96,original_failure_unchanged_in_dependency=True))
 def scalar(name):
  spec=C["tests"][name];raw=asset(spec["request_asset"])if name=="scalar64"else old96raw;assert pin(raw)==spec["parent_request"];old=json.loads(raw);q=copy.deepcopy(old)
  q.update(output=str(O/name),image=str(native),expected=C["image"]["sha256"],client=str(client),torch_python=a.torch_python,torch_source=torch["source"]);q["plan"]["owner_path"]=helper
  if name=="ieee96":q.update(source_proof=str(source.parent/"REPORT.json"),cold_report=str(native.parent.parent/"REPORT.json"))
  inverse=copy.deepcopy(q)
  for k in("output","image","expected","client","torch_python","torch_source","source_proof","cold_report"):
   if k in old:inverse[k]=old[k]
  inverse["plan"]["owner_path"]=old["plan"]["owner_path"];assert inverse==old and len(q["plan"]["cases"])==spec["cases"]
  assert pin(q["controller"].encode())==spec["controller"]and pin(q["worker"].encode())==spec["worker"]
  put(O/"bound-tests"/name/"CONTROLLER.py",q["controller"].encode());put(O/"bound-tests"/name/"REQUEST.json",enc(q));save("bindings/"+name+".json",dict(parent_request=spec["parent_request"],whole_request_inverse=True,all_cases_unchanged=spec["cases"],whole_controller_and_worker_unchanged=True,owner_and_fresh_wire_replay_predicates_unchanged=True,binding_fields=["output","image","expected","client","torch_python","torch_source","plan.owner_path"]+(["source_proof","cold_report"]if name=="ieee96"else[])))
  proc=launch(name,[sys.executable,"-I","-B","-S",str(O/"bound-tests"/name/"CONTROLLER.py")],enc(q));rp=O/name/"REPORT.json";r=json.loads(read(rp))if rp.exists()else{}
  passed=proc["exit_code"]==0 and r.get("status")==spec["status"]and r.get("passed")==r.get("total")==spec["cases"]and r.get("full_owner_qualification")is True and{k:r.get("image",{}).get(k)for k in("bytes","sha256")}==C["image"]and r.get("torch_version")==C["torch_version"]
  if passed:
   assert len(r["cases"])==spec["cases"]and all(x["passed"]for x in r["cases"])and len(r["owner_summaries"])==spec["cases"]and{x["id"]for x in r["cases"]}=={x["id"]for x in q["plan"]["cases"]}
   assert set(r["processes"])=={"native","torch"}
   for e,p in r["processes"].items():
    assert p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"];read(O/name/(e+".stdout"),p["stdout"]);read(O/name/(e+".stderr"),p["stderr"])
   for x in r["owner_summaries"]:assert x["ownership"]["only_descriptor_pages_remain"]and x["replay"]["every_request_response_byte_equal"]
  row=dict(passed=bool(passed),process=proc,report=dict(path=str(rp),**pin(read(rp)))if rp.exists()else None,summary={k:r[k]for k in("status","passed","total","full_owner_qualification","torch_version")if k in r});save("results/"+name+".json",row);print(json.dumps(dict(phase=name,passed=bool(passed)),sort_keys=True),flush=True);return name,row
 def training(name):
  spec=C["tests"][name];fixed=T/"tests"/name;oldidx=json.loads(read(fixed/"INPUTS.json",spec["parent_inputs"]));newidx=json.loads(read(P/"tests"/name/"INPUTS.json",spec["inputs"]));assert set(newidx["files"])==set(oldidx["files"])=={"run.py","worker.py","EXPECTED.json","PLAN.json"}
  oldplan=json.loads(read(fixed/"PLAN.json",oldidx["files"]["PLAN.json"]));plan=json.loads(read(P/"tests"/name/"PLAN.json",newidx["files"]["PLAN.json"]));inverse=copy.deepcopy(plan);inverse["native"]=oldplan["native"];assert inverse==oldplan and plan["native"]==C["image"]
  oldexpected=json.loads(read(fixed/"EXPECTED.json",oldidx["files"]["EXPECTED.json"]));expected=json.loads(read(P/"tests"/name/"EXPECTED.json",newidx["files"]["EXPECTED.json"]));inverse=copy.deepcopy(expected);inverse.update(native=oldexpected["native"],client14=oldexpected["client14"]);assert inverse==oldexpected and expected["native"]==C["image"]and expected["client14"]==C["after_client14"]
  for n,e in newidx["files"].items():
   origin=fixed/n if n in("run.py","worker.py")else P/"tests"/name/n
   if n in("run.py","worker.py"):assert e==oldidx["files"][n]
   put(O/"bound-tests"/name/n,read(origin,e))
  put(O/"bound-tests"/name/"INPUTS.json",read(P/"tests"/name/"INPUTS.json",spec["inputs"]));save("bindings/"+name+".json",dict(parent_inputs=spec["parent_inputs"],current_inputs=spec["inputs"],whole_plan_inverse=True,whole_expected_inverse=True,whole_run_and_worker_unchanged=True))
  argv=[sys.executable,"-I","-B","-S",str(O/"bound-tests"/name/"run.py"),"--native",str(native),"--client14",str(client),"--torch-python",a.torch_python,"--torch-source",torch["source"],"--output",str(O/name),"--inputs-sha256",spec["inputs"]["sha256"]]
  proc=launch(name,argv);rp=O/name/"REPORT.json";r=json.loads(read(rp))if rp.exists()else{}
  passed=proc["exit_code"]==0 and r.get("status")==spec["status"]and r.get("cases")==r.get("passed")==spec["cases"]and r.get("native")==C["image"]and r.get("all_bound_bytes_and9_unchanged")is True and r.get("fresh_native_wire_replays")==spec["replays"]and r.get("numerical_fields")==spec["numerical_fields"]
  if name=="training":passed=passed and r.get("actual_forward_backward")is True and r.get("gradient_assignment_used")is False and r.get("native_owner_audits")==208
  row=dict(passed=bool(passed),process=proc,report=dict(path=str(rp),**pin(read(rp)))if rp.exists()else None,summary={k:r[k]for k in("status","cases","passed","numerical_fields","fresh_native_wire_replays","native_owner_audits","maximum_absolute_difference","errors")if k in r});save("results/"+name+".json",row);print(json.dumps(dict(phase=name,passed=bool(passed)),sort_keys=True),flush=True);return name,row
 def kernel1920():
  spec=C["tests"]["kernel1920"];reference=json.loads(compressed_asset(P,spec["oracle"],"file"));assert len(reference["rows"])==1920 and reference["capability"]==scope["capability"]
  root=O/"kernel1920";plan=dict(rows=reference["rows"],owner_path=helper);put(root/"PLAN.json",enc(plan));put(root/"native-worker.py",read(P/spec["native_worker"]["file"],spec["native_worker"]));put(root/"torch-worker.py",read(P/spec["torch_worker"]["file"],spec["torch_worker"]))
  def run(engine):
   if engine=="native":argv=[sys.executable,"-I","-B","-S",str(root/"native-worker.py"),"--output",str(root/"native"),"--image",str(native),"--client",str(client),"--expected",C["image"]["sha256"]];inp=enc(plan)
   else:argv=[a.torch_python,"-I","-B",str(root/"torch-worker.py"),"--output",str(root/"torch")];inp=None
   return engine,launch("kernel1920-"+engine,argv,inp,1500)
  with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:processes=dict(ex.map(run,("native","torch")))
  fresh=json.loads(read(root/"torch/REPORT.json"));nr=json.loads(read(root/"native/REPORT.json"));assert processes["torch"]["exit_code"]==0 and len(fresh["rows"])==len(nr["cases"])==1920
  for k in("capability","torch_version","torch_git","python","config"):assert fresh[k]==reference[k]
  keys=("dtype","pattern","length","op","base_bits","grad_bits","alpha64","alpha_bits","output_hex")
  for x,y in zip(fresh["rows"],reference["rows"]):assert{k:x[k]for k in keys}=={k:y[k]for k in keys}
  checks=[]
  for x,y in zip(nr["cases"],fresh["rows"]):
   assert{k:x[k]for k in keys if k!="output_hex"}=={k:y[k]for k in keys if k!="output_hex"}
   ok=x["status"]=="PASS_OBSERVATION"and x.get("output_hex")==y["output_hex"]and x.get("ownership",{}).get("only_descriptor_pages_remain")and x.get("replay",{}).get("every_request_response_byte_equal")
   checks.append(dict(id=x["id"],passed=bool(ok),alpha_nan=(int(x["alpha64"],16)&0x7fffffffffffffff)>0x7ff0000000000000))
  count=sum(x["passed"]for x in checks);passed=processes["native"]["exit_code"]==0 and count==1920 and nr["full_owner_qualification"]is True
  report=dict(status="PASS_PUBLIC_KERNEL1920_FULL_OWNER_REPLAY"if passed else"FAIL_KERNEL1920_PRESERVED",passed=count,total=1920,alpha_nan_passed=sum(x["passed"]and x["alpha_nan"]for x in checks),alpha_nan_total=sum(x["alpha_nan"]for x in checks),full_owner_qualification=nr["full_owner_qualification"],fresh_torch1920_equals_original=True,cpu_scope={k:fresh[k]for k in("capability","torch_version","torch_git","python","config")},checks=checks,processes=processes,native_report=dict(path=str(root/"native/REPORT.json"),**pin(read(root/"native/REPORT.json"))),torch_report=dict(path=str(root/"torch/REPORT.json"),**pin(read(root/"torch/REPORT.json"))))
  rp=put(root/"REPORT.json",enc(report));row=dict(passed=bool(passed),processes=processes,report=rp,summary={k:report[k]for k in("status","passed","total","alpha_nan_passed","alpha_nan_total","full_owner_qualification","fresh_torch1920_equals_original")});save("results/kernel1920.json",row);print(json.dumps(dict(phase="kernel1920",passed=bool(passed)),sort_keys=True),flush=True);return"kernel1920",row
 def execute(name):return scalar(name)if name in("scalar64","ieee96")else kernel1920()if name=="kernel1920"else training(name)
 names=("scalar64","ieee96","training","composition","kernel1920")
 with concurrent.futures.ThreadPoolExecutor(max_workers=5)as ex:results=dict(ex.map(execute,names))
 assert set(results)==set(names);stable();verify_source(C,source,client)
 result.update(status="PASS_PUBLIC_SGD64_IEEE96_TRAINING8_COMPOSITION52_KERNEL1920"if all(r["passed"]for r in results.values())else"FAIL_PRESERVED",results=results,image=dict(path=str(native),**C["image"]),source=str(source),client14=str(client),actual43_build=dict(path=str(native.parent/"build.json"),**pin(read(native.parent/"build.json"))),all46_native_products_verified=True,all43_full_process_streams_verified=True,all14_limits_unchanged=True,all_bound_input_bytes_and9_unchanged=True,cpu_scope=C["cpu_scope"],frozen_scope=C["scope"],inputs=watch)
except BaseException as e:result.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=watch)
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
