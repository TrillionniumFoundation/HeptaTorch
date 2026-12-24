#!/usr/bin/env python3
"""Reproduce the frozen Float64 normalization implementation and original qualifications."""
import argparse,ast,base64,copy,hashlib,json,lzma,os,pathlib,stat,struct,subprocess,sys,time,traceback,types,zlib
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

ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("repository","output"):ap.add_argument("--"+n,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256");a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));repo=pathlib.Path(a.repository).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,repo));O.mkdir(parents=True,mode=0o700)
result=dict(schema="heptatorch.f64-normalization.public-source67.r46.v1",status="RUNNING",native_executed=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable)))
def norm(e):return{k:e[k]for k in("bytes","sha256")}
def ref(p):return dict(path=str(p),**pin(read(p)))
def asset(e,label):
 b=read(P/e["package_path"],e["stored"])
 if e["encoding"]=="xz-base64":b=lzma.decompress(base64.b64decode(b))
 assert pin(b)==norm(e["original"])
 if e["encoding"]=="plain":return dict(path=str(P/e["package_path"]),**pin(b))
 return put(O/"materialized"/label,b)
try:
 dep=C["parent_publication"];D=repo/dep["namespace"];index=dependency(D,"INPUTS.json",dep["inputs"],True);assert index["files"]==dep["files"]
 argv=[sys.executable,"-I","-B","-S",str(D/"reconstruct.py"),"--repository",str(repo),"--output",str(O/"parent18c"),"--inputs-sha256",dep["inputs"]["sha256"]]
 t=time.monotonic();p=subprocess.run(argv,capture_output=True,timeout=1200);proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-t,stdout=put(O/"parent.stdout",p.stdout),stderr=put(O/"parent.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"PARENT_PROCESS.json",enc(proc));assert p.returncode==0
 pr=json.loads(read(O/"parent18c/REPORT.json"));assert pr["status"]=="PASS_PUBLIC_SOURCE64_THREE_PARENT_INVERSES";ps=json.loads(read(pr["source"]["path"],pr["source"]))
 assert{n:norm(e)for n,e in ps["after"].items()}==C["before_source64"]and{n:norm(e)for n,e in ps["client_after"].items()}==C["before_client14"]
 for root,pins in((O/"parent18c/candidate",C["before_source64"]),(O/"parent18c/client14",C["before_client14"])):
  assert members(root)==sorted(pins)
  for n,e in pins.items():read(root/n,e)
 parent_raw=read(P/"transform/PARENT.private.json",C["parent_private"]);parent=json.loads(parent_raw);parent0=copy.deepcopy(parent);parent["candidate"]=str(O/"parent18c/candidate");parent["client14"]=str(O/"parent18c/client14")
 inv=copy.deepcopy(parent);inv["candidate"]=parent0["candidate"];inv["client14"]=parent0["client14"];assert enc(inv)==parent_raw and parent["after"]==C["before_source64"]and parent["client_after"]==C["before_client14"]
 pp=put(O/"inputs/PARENT.rebound.json",enc(parent));put(O/"inputs/PARENT_REBINDING.json",enc(dict(original=C["parent_private"],actual_public_parent=pr["source"],only_fields=["candidate","client14"],whole_byte_inverse=True)))
 q=json.loads(read(P/"source/REQUEST.private.json"));q["output"]=str(O/"generated");q["parent"]=pp;q["composition"]=dict(path=str(P/"source/composition.py"),**C["composition"]);q["program"]=read(P/"source/GENERATE.py",C["generator_program"]).decode()
 q["modules"]={n:read(P/"source/generators"/n,C["generators"][n]).decode()for n in C["generator_order"]};q["frozen_controls"]={n:asset(e,"frozen-"+n+".json")for n,e in C["frozen_controls"].items()}
 q["primary_sources"]=copy.deepcopy(C["primary_sources"])
 for n,e in q["primary_sources"].items():e["file"]=dict(path=str(P/e.pop("package_path")),**norm(e["file"]))
 put(O/"inputs/GENERATOR_REQUEST.json",enc({k:v for k,v in q.items()if k not in("program","modules")}));argv=[sys.executable,"-I","-B","-S",str(P/"source/GENERATE.py")];t=time.monotonic();p=subprocess.run(argv,input=(json.dumps(q,sort_keys=False,indent=2,allow_nan=False)+"\n").encode(),capture_output=True,timeout=240)
 proc2=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-t,stdout=put(O/"generator.stdout",p.stdout),stderr=put(O/"generator.stderr",p.stderr),stdout_EOF=True,stderr_EOF=True);put(O/"GENERATOR_PROCESS.json",enc(proc2));assert p.returncode==0
 original_proof=read(O/"generated/SOURCE_PROOF.json");sp=json.loads(original_proof);assert sp["status"]=="PASS_SOURCE_ONLY"and sp["functions"]==4195 and sp["unit_count"]==49 and sp["source_count"]==67 and sp["external_calls_after"]==21866
 assert sp["after"]==C["after_source67"]and sp["client_after"]==C["after_client14"]and sp["before"]==C["before_source64"]and sp["client_before"]==C["before_client14"]and sp["limits"]==C["limits"]
 assert sp["complete64_parent_inverse"]and sp["complete14_client_inverse"]and sp["all_existing_ABIs_preserved"]and sp["all14limits_unchanged"]
 for key,field in(("changed_functions","changed_functions"),("new_functions","new_functions")):
  assert set(sp[key])==set(C[field])
  for n,row in sp[key].items():
   expected=C[field][n];assert row["owner"]==expected["owner"]
   for part in("before","after")if key=="changed_functions"else("body",):
    assert norm(row[part])==norm(expected[part])and read(row[part]["path"],row[part])==read(P/expected[part]["package_path"],expected[part])
 assert sp["moved_functions"]==C["moved_functions"]
 for directory,expected in(("candidate",C["after_source67"]),("client14",C["after_client14"]),("reverse-parent64",C["before_source64"]),("reverse-client-parent14",C["before_client14"])):
  root=O/"generated"/directory;assert members(root)==sorted(expected)
  for n,e in expected.items():put(O/directory/n,read(root/n,e),(root/n).stat().st_mode&0o777);read(O/directory/n,e)
 sp["candidate"]=str(O/"candidate");sp["client14"]=str(O/"client14");sp["public_generated_proof"]=dict(path=str(O/"generated/SOURCE_PROOF.json"),**pin(original_proof));sp["actual_public_parent_report"]=ref(O/"parent18c/REPORT.json");sp["public_candidate_and_client_copies_exact"]=True;sp["runtime"]=ref(O/"candidate/tools/current_runtime/source/runtime.hepta");sp["manifest"]=ref(O/"candidate/tools/current_runtime/source/manifest.json")
 spp=put(O/"SOURCE_PROOF.json",enc(sp));stable()
 result.update(status="PASS_PUBLIC_SOURCE67_PARENT64_INVERSE",source=spp,candidate=sp["candidate"],client14=sp["client14"],counts=C["counts"],complete64_source_and14_client_inverse=True,all12_old_bodies_and24_new_bodies_exact=True,three_byte_identical_owner_moves_exact=True,all_existing_ABIs_and14limits_preserved=True,public_parent_three_side_inverses_actually_executed=True,parent_report=ref(O/"parent18c/REPORT.json"),parent_process=proc,generator_process=proc2,inputs=put(O/"ALL_INPUTS.json",enc(watch)),all_bound_bytes_and_nine_fields_unchanged=True)
except BaseException as e:result.update(status="FAIL_PUBLIC_SOURCE_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
rp=put(O/"REPORT.json",enc(result));print(json.dumps(dict(status=result["status"],report=rp,source=result.get("source"),error=result.get("error")),sort_keys=True),flush=True);sys.exit(0 if result["status"].startswith("PASS_")else 1)
