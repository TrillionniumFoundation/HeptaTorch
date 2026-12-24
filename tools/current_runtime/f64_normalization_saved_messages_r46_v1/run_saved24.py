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
for name in("source","native","output"):ap.add_argument("--"+name,required=True)
g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--inputs-sha256");g.add_argument("--source-inputs-sha256")
a=ap.parse_args();own_inputs(a)
C=json.loads(read(P/"CONTRACT.json"));S=pathlib.Path(a.source).absolute();native=pathlib.Path(a.native).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=r and O not in r.parents and r not in O.parents for r in(P,S,native.parent));O.mkdir(parents=True,mode=0o700)
public=dict(schema="heptatorch.saved-messages.original24.public-binding.r46.v1",status="RUNNING",cases=24,image=C["image"],all24_qualification=False,full_pytorch_rewrite_complete=False)
put(O/"INVOCATION.json",enc(dict(argv=sys.argv,python=sys.executable,CPU_profile={k:os.environ.get(k)for k in("ATEN_CPU_CAPABILITY","OMP_NUM_THREADS","MKL_NUM_THREADS")})))
builder=None;exit_code=1
def ref(p):return dict(path=str(p),**pin(read(p)))
try:
 assert os.environ.get("ATEN_CPU_CAPABILITY")in(None,""),"The original fixed reference uses default AVX512 without an override"
 sr=json.loads(read(S/"REPORT.json"));assert sr["status"]=="PASS_PUBLIC_SOURCE67_PARENT67_INVERSE"and sr["complete67_parent_and14_client_inverse"]and sr["all_bound_bytes_and_nine_fields_unchanged"]
 sp=json.loads(read(sr["source"]["path"],sr["source"]));assert sp["status"]=="PASS_SOURCE_ONLY"and sp["before"]==C["before_source67"]and sp["after"]==C["after_source67"]and sp["client_before"]==C["before_client14"]and sp["client_after"]==C["after_client14"]
 assert sp["complete67_parent_inverse"]and sp["complete14_client_inverse"]and sp["all_other4194_function_bodies_unchanged"]and sp["all14limits_unchanged"]
 source=pathlib.Path(sp["candidate"]);client=pathlib.Path(sp["client14"])
 assert source==S/"generated/candidate"and client==S/"generated/client14"
 for root,expected in((S/"generated/reverse-parent67",C["before_source67"]),(S/"generated/reverse-client-parent14",C["before_client14"])):
  assert members(root)==sorted(expected)
  for n,e in expected.items():read(root/n,e)
 raw=read(P/"build.py",C["unchanged_public_build"]);tree=ast.parse(raw);cut=next(n.lineno for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="ap"for t in n.targets))
 prefix=b"".join(raw.splitlines(keepends=True)[:cut-1]);assert b"def verify_native"in prefix and b"def verify_source"in prefix
 builder=types.ModuleType("saved24_complete_cold_verifier");builder.__file__=str(P/"build.py");exec(compile(prefix,builder.__file__,"exec",dont_inherit=True,optimize=0),builder.__dict__)
 build=builder.verify_native(C,native,source,client);builder.stable()
 public_cold=json.loads(read(native.parent.parent/"REPORT.json"));assert public_cold["status"]=="PASS_PUBLIC_COLD50_ALL53_IDENTICAL"and public_cold["all50_exit_zero_and_full_streams"]and public_cold["all53_whole_products_exact"]
 assert public_cold["native"]==dict(path=str(native),**C["image"])
 before=put(O/"COLD_INPUTS_BEFORE.json",enc(builder.watch));builder.stable();after=put(O/"COLD_INPUTS_AFTER.json",enc(builder.watch));assert read(before["path"],before)==read(after["path"],after)
 products={}
 for proc in build["processes"]:
  path=native if proc["name"]=="link"else native.parent/(proc["name"]+".o")
  products[proc["name"]]=ref(path)
 assert len(products)==50 and set(products)=={u["name"]for u in build["units"]}|{"link"}
 cold=dict(status="PASS_NATIVE_BUILD_ONLY",processes=50,products=products,functions=4195,units=49,external_calls=21866,all49_compiler_source_inputs_reread=True,all50_ELF_products_reread=True,all50_child_processes_reread=True,all67_and14_complete_parent_inverse=True,all_bound_bytes_and_nine_fields_unchanged=True,native=dict(path=str(native),**C["image"]),build=ref(native.parent/"build.json"),process=ref(native.parent.parent/"BUILDER_PROCESS.json"),inputs_before=before,inputs_after=after,actual_public_cold_report=ref(native.parent.parent/"REPORT.json"),actual_public_source_report=ref(S/"REPORT.json"),derivation="Complete unchanged public verifier checks every source, 50 process records, 50 ELF products, all 53 whole products, link packet, 21866 relocations and all14 limits before this exact metadata envelope is emitted.")
 cold_pin=put(O/"COLD_BINDING.json",enc(cold))
 for name,e in C["controls"].items():read(P/"controls"/name,e)
 original_plan=read(P/"controls/PLAN.original.json",C["controls"]["PLAN.original.json"]);plan=json.loads(original_plan)
 assert plan["case_count"]==len(plan["cases"])==24 and[c["id"]for c in plan["cases"]]==C["fixed_case_ids"]
 old_owner=plan["owner_path"];plan["owner_path"]=str(P/"controls/owner_observer.py");inverse=copy.deepcopy(plan);inverse["owner_path"]=old_owner;assert enc(inverse)==original_plan
 plan_pin=put(O/"PLAN.json",enc(plan));put(O/"PLAN_DERIVATION.json",enc(dict(original=C["controls"]["PLAN.original.json"],derived=plan_pin,changed_field="owner_path",original_value=old_owner,derived_value=plan["owner_path"],whole_file_inverse_exact=True,all24_cases_and_comparison_policy_unchanged=True)))
 original=read(P/"controls/CONTROLLER.private.py",C["private_saved_controller"]).decode();derived=original;edits=[]
 def replace(before,after,label):
  global derived
  count=derived.count(before);assert count>0 and before!=after,label
  derived=derived.replace(before,after);edits.append(dict(label=label,before=before,after=after,count=count))
 old_header=original.splitlines()[1]
 assert old_header.startswith('W=pathlib.Path("/home/qq/HeptaTorch-work");P=')and';R='in old_header and';T='in old_header
 new_header="W=pathlib.Path("+repr(str(P.parent))+");P=pathlib.Path("+repr(str(P))+");R=pathlib.Path("+repr(str(O))+");T=pathlib.Path("+repr(str(S/"generated"))+")"
 replace(old_header,new_header,"explicit package/output/generated-source roots")
 gp=ref(S/"generated/SOURCE_PROOF.json")
 replace('dict(bytes=274866,sha256="6d6382c19bcd65d72ffc6a84515a85a9304677f98e46fcd6891774e09a38295f")',"dict(bytes="+str(gp["bytes"])+",sha256="+repr(gp["sha256"])+")","complete newly generated source proof binding")
 replace('T/"cold-v1/heptatorch"',"pathlib.Path("+repr(str(native))+")","actual public cold executable")
 replace('T/"cold-control-v1/REPORT.json"',"pathlib.Path("+repr(cold_pin["path"])+")","strict public cold metadata envelope")
 replace('dict(bytes=16904,sha256="1119b1fbb446b82bd91b8f912ce162ad305c68e42de791ae4119eee47989e287")',"dict(bytes="+str(cold_pin["bytes"])+",sha256="+repr(cold_pin["sha256"])+")","entire actual cold envelope identity")
 replace('dict(bytes=10372,sha256="e1ed1bf957a30bb4073f53e0433afe2616a97be2a42fb85d5e1b56e68b59e024")',"dict(bytes="+str(plan_pin["bytes"])+",sha256="+repr(plan_pin["sha256"])+")","only owner-path derived complete plan")
 replace('for n,row in controls.items():bind(P/"inputs"/n,row)','for n,row in controls.items():bind(pathlib.Path('+repr(plan_pin["path"])+') if n=="PLAN.json" else P/"controls"/n,row)',"fixed control file locations")
 replace('P/"inputs/PLAN.json"','R/"PLAN.json"',"plan location")
 replace('P/"inputs/worker.py"','P/"controls/worker.py"',"unchanged original worker location")
 replace('P/"inputs/compare.py"','P/"controls/compare.py"',"unchanged original comparison location")
 replace('P/"reference-v1/actual/REPORT.json"','P/"controls/reference.REPORT.json"',"unchanged exact AVX512 reference location")
 restored=derived
 for e in reversed(edits):
  assert restored.count(e["after"])==e["count"],e["label"]
  restored=restored.replace(e["after"],e["before"])
 assert restored==original
 compile(derived,str(O/"CONTROLLER.py"),"exec",dont_inherit=True,optimize=0)
 controller=put(O/"CONTROLLER.py",derived.encode());binding=put(O/"CONTROLLER_BINDING.json",enc(dict(original=C["private_saved_controller"],derived=controller,edits=edits,whole_file_inverse_exact=True,original24_worker_and_comparator_byte_unchanged=True,all_original24_assertions_timeouts_and_exit_rules_unchanged=True,strict_cold_metadata_envelope=cold_pin)))
 started=time.monotonic()
 try:exec(compile(derived,str(O/"CONTROLLER.py"),"exec",dont_inherit=True,optimize=0),{"__name__":"__main__"})
 except SystemExit as e:exit_code=int(e.code or 0)
 else:exit_code=0
 result=json.loads(read(O/"REPORT.json"));comparison=json.loads(read(O/"COMPARISON.json"));known=json.loads(read(P/"reports/private0a6.COMPARISON.json",C["private_comparison"]))
 assert exit_code==1 and result["status"]=="FAIL_FIXED24_COMPARISON"and result["passed"]==18 and result["cases"]==24
 assert comparison==known and [r["id"]for r in comparison["rows"]if not r["passed"]]==C["known_failed_ids"]
 assert result["all24_owner_and_full_replay"]and result["original_controls_unchanged"]and result["source67_client14_bound"]and result["cold50_envelope_bound"]
 builder.stable();stable()
 public.update(status="REPRODUCED_KNOWN_FIXED24_FAILURE",actual_original_exit_code=exit_code,actual_original_report=ref(O/"REPORT.json"),actual_original_comparison=ref(O/"COMPARISON.json"),passed=18,failed_ids=C["known_failed_ids"],seconds=time.monotonic()-started,known18_of24_result_reproduced_exactly=True,all24_owner_and_full_fresh_replay=True,original_controller_whole_inverse=binding,only_plan_owner_path_changed=True,original_AVX512_reference_unchanged=True,reference_reexecuted=False)
except BaseException as e:public.update(status="FAIL_PUBLIC_BINDING_OR_REPRODUCTION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));exit_code=1
finally:
 if builder is not None:
  builder.stable()
  for path,row in builder.watch.items():read(path,row)
 stable();public["public_inputs"]=put(O/"PUBLIC_INPUTS.json",enc(watch));public["all_bound_bytes_and_nine_fields_unchanged"]=True
 rp=put(O/"PUBLIC_REPORT.json",enc(public));print(json.dumps(dict(status=public["status"],passed=public.get("passed"),actual_original_exit_code=public.get("actual_original_exit_code"),report=rp,error=public.get("error")),sort_keys=True),flush=True)
sys.exit(exit_code)
