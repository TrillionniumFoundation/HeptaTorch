#!/usr/bin/env python3
"""Cold-build all 49 native modules and link the exact Float64 normalization successor."""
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

ap=argparse.ArgumentParser(allow_abbrev=False)
for name in ("parent","output"):ap.add_argument("--"+name,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256")
a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));parent=pathlib.Path(a.parent).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,parent));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.saved-messages.public-source67.r46.v1",status="RUNNING",native_executed=False,parent_behavior_transferred=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
def norm(e):return{k:e[k]for k in("bytes","sha256")}
def ref(p):return dict(path=str(p),**pin(read(p)))
try:
 prior_raw=read(P/"transform/PARENT.private.json",C["parent_private"]);prior=json.loads(prior_raw)
 assert prior["functions"]==4195 and prior["unit_count"]==49 and prior["external_calls_after"]==21866 and prior["source_count"]==67
 pr=json.loads(read(parent/"REPORT.json"));assert pr["status"]=="PASS_PUBLIC_SOURCE67_PARENT64_INVERSE"and pr["complete64_source_and14_client_inverse"]and pr["all_bound_bytes_and_nine_fields_unchanged"]
 assert pathlib.Path(pr["source"]["path"])==parent/"SOURCE_PROOF.json"
 ps=json.loads(read(pr["source"]["path"],pr["source"]));assert ps["status"]=="PASS_SOURCE_ONLY"and ps["candidate"]==str(parent/"candidate")and ps["client14"]==str(parent/"client14")
 assert ps["after"]==prior["after"]==C["before_source67"]and ps["client_after"]==prior["client_after"]==C["before_client14"]
 assert ps["before"]==prior["before"]and ps["client_before"]==prior["client_before"]and ps["ownership"]==prior["ownership"]and ps["limits"]==prior["limits"]==C["limits"]
 assert ps["functions"]==4195 and ps["unit_count"]==49 and ps["external_calls_after"]==21866 and ps["complete64_parent_inverse"]and ps["complete14_client_inverse"]
 for key in("parent_process","generator_process"):
  proc=pr[key];assert proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]
 for root,pins in((parent/"candidate",C["before_source67"]),(parent/"client14",C["before_client14"]),(parent/"reverse-parent64",prior["before"]),(parent/"reverse-client-parent14",prior["client_before"])):
  assert members(root)==sorted(pins)
  for n,e in pins.items():read(root/n,e)
 for n,e in prior["before"].items():assert read(parent/"parent18c/candidate"/n,e)==read(parent/"reverse-parent64"/n,e)
 for n,e in prior["client_before"].items():assert read(parent/"parent18c/client14"/n,e)==read(parent/"reverse-client-parent14"/n,e)
 rebound=copy.deepcopy(prior);rebound["candidate"]=str(parent/"candidate");rebound["client14"]=str(parent/"client14")
 inverse=copy.deepcopy(rebound)
 for key in("candidate","client14"):inverse[key]=prior[key]
 assert enc(inverse)==prior_raw
 pp=put(O/"inputs/PARENT.rebound.json",enc(rebound));put(O/"inputs/PARENT_REBINDING.json",enc(dict(original=C["parent_private"],actual_public_parent=ref(parent/"REPORT.json"),actual_public_source=pr["source"],changed_fields=["candidate","client14"],whole_file_inverse_exact=True)))
 original_request=read(P/"source/REQUEST.private.json",C["generator_request"]);before=json.loads(original_request);q=copy.deepcopy(before)
 q["output"]=str(O/"generated");q["parent"]=pp;q["composition"]=dict(path=str(P/"source/composition.py"),**C["composition"])
 q["patch"]["before"]=dict(path=str(P/"transform/runtime_saved_failure.before.hepta"),**C["native_delta"]["before"])
 q["patch"]["client"]["before"]=dict(path=str(P/"transform/saved_failure_message.before.py"),**C["client_delta"]["before"])
 q["program"]=read(P/"source/GENERATE.py",C["generator_program"]).decode()
 inv=copy.deepcopy(q);inv.pop("program")
 for key in("output","parent","composition"):inv[key]=before[key]
 inv["patch"]["before"]=before["patch"]["before"];inv["patch"]["client"]["before"]=before["patch"]["client"]["before"]
 assert enc(inv)==original_request
 put(O/"inputs/GENERATOR_REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}));put(O/"inputs/REQUEST_REBINDING.json",enc(dict(original=C["generator_request"],changed_fields=["output","parent","composition","patch.before.path","patch.client.before.path"],whole_request_inverse_exact=True,all_patch_bodies_unchanged=True)))
 argv=[sys.executable,"-I","-B","-S",str(P/"source/GENERATE.py")];start=time.monotonic();p=subprocess.run(argv,input=enc(q),capture_output=True,timeout=240)
 process=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(O/"generator.stdout",p.stdout),stderr=put(O/"generator.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True)
 put(O/"GENERATOR_PROCESS.json",enc(process));assert p.returncode==0
 generated_raw=read(O/"generated/SOURCE_PROOF.json");sp=json.loads(generated_raw);private=json.loads(read(P/"transform/SOURCE_PROOF.private.json",C["private_source"]))
 assert sp["status"]=="PASS_SOURCE_ONLY"and(sp["functions"],sp["unit_count"],sp["source_count"],sp["cold_processes_expected"],sp["external_calls_after"])==(4195,49,67,50,21866)
 assert sp["before"]==C["before_source67"]and sp["after"]==C["after_source67"]and sp["client_before"]==C["before_client14"]and sp["client_after"]==C["after_client14"]
 assert sp["limits"]==C["limits"]and sp["ownership"]==private["ownership"]==prior["ownership"]and sp["new_functions"]==sp["moved_functions"]=={}
 assert list(sp["changed_functions"])==["runtime_saved_failure_command_v1"]
 assert all(sp[k]is True for k in("complete67_parent_inverse","complete14_client_inverse","all_existing_ABIs_preserved","all14limits_unchanged","all_existing_owners_and_imports_preserved","all_other4194_function_bodies_unchanged","all_normalization_mathematical_bodies_unchanged"))
 native_change=sp["changed_functions"]["runtime_saved_failure_command_v1"];assert native_change["owner"]==C["native_delta"]["owner"]
 for key,filename in(("before","runtime_saved_failure.before.hepta"),("after","runtime_saved_failure.after.hepta")):
  assert norm(native_change[key])==C["native_delta"][key]
  assert read(native_change[key]["path"],native_change[key])==read(P/"transform"/filename,C["native_delta"][key])
 for key,filename in(("before","saved_failure_message.before.py"),("after","saved_failure_message.after.py")):
  assert norm(sp["client_delta"][key])==C["client_delta"][key]
  assert read(sp["client_delta"][key]["path"],sp["client_delta"][key])==read(P/"transform"/filename,C["client_delta"][key])
 for name,expected in(("candidate",C["after_source67"]),("client14",C["after_client14"]),("reverse-parent67",C["before_source67"]),("reverse-client-parent14",C["before_client14"])):
  root=O/"generated"/name;assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 sp["actual_public_parent_report"]=ref(parent/"REPORT.json");sp["public_generated_proof"]=dict(path=str(O/"generated/SOURCE_PROOF.json"),**pin(generated_raw));sp["public_original_generator_byte_unchanged"]=True
 source=put(O/"SOURCE_PROOF.json",enc(sp));stable()
 result.update(status="PASS_PUBLIC_SOURCE67_PARENT67_INVERSE",source=source,candidate=sp["candidate"],client14=sp["client14"],parent_report=ref(parent/"REPORT.json"),generator_process=process,counts=C["counts"],complete67_parent_and14_client_inverse=True,one_native_function_and_one_client_method_only=True,all4194_other_native_bodies_unchanged=True,all49_owners_ABIs_and14limits_unchanged=True,original_generator_and_patch_bodies_unchanged=True,all_bound_bytes_and_nine_fields_unchanged=True,inputs=put(O/"ALL_INPUTS.json",enc(watch)))
except BaseException as e:result.update(status="FAIL_PUBLIC_SOURCE_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,source=result.get("source"),error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
