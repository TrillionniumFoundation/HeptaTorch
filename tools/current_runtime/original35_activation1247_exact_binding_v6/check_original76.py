#!/usr/bin/env python3
"""Verify the final original76 preparation's full-source derivations without any native or reference execution."""
import ast,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
PREP=R/"tools/current_runtime/original76_activation1247_exact_v2/prepare.py"
PIN="ab89dcb6d975c6c23897ff28ee7d2927865b17eba76389d2775d5c0c990f4dfb"
OUT=B/"exact1247-original76-preparation-source-controls-v2"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,obj):
 with path.open("x") as f:json.dump(obj,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated CPython3.12 source checks")
 OUT.mkdir(parents=True,exist_ok=False);watched={}
 def bind(path,expected=None):
  path=Path(path).resolve(strict=True);a=path.stat();raw=path.read_bytes();b=path.stat()
  need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"whole regular source")
  need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable input")
  need(expected is None or sha(raw)==expected,"externally pinned input")
  row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
  need(str(path) not in watched or watched[str(path)]==row,"one full source identity");watched[str(path)]=row;return raw
 def module(path,name,pin):
  raw=bind(path,pin);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
 try:
  bind(Path(__file__).resolve());p=module(PREP,"original76_source_prepare_controls",PIN)
  driver=bind(p.OLD/"tests/current_runtime_legacy/run.py",p.DRIVER)
  facade=bind(p.OLD/"tools/current_runtime/qualification.py",p.FACADE)
  derived,dp=p.derive_driver(driver)
  need(p.inverse(derived,dp["edits"])==driver and len(dp["edits"])==2,"whole original driver and all original assertions restored")
  dt=ast.parse(driver);nt=ast.parse(derived)
  original_functions={n.name:ast.get_source_segment(driver.decode(),n) for n in dt.body if isinstance(n,ast.FunctionDef)}
  new_functions={n.name:ast.get_source_segment(derived.decode(),n) for n in nt.body if isinstance(n,ast.FunctionDef)}
  need(set(new_functions)==set(original_functions)|{"explicit_gradfn_observation_inputs"},"one declared added adapter loader")
  need(all(new_functions[n]==v for n,v in original_functions.items() if n!="main"),"all original non-main functions whole bytes")
  call=b"        configuration, frozen, dependencies, observer = explicit_gradfn_observation_inputs(configuration, frozen, dependencies, observer, out, bind)\n"
  need(derived.count(call)==1 and new_functions["main"].replace(call.decode().rstrip("\n")+"\n","",1)==original_functions["main"],"main adds only the adapter call at its original observation boundary")
  mappings=[]
  for n in ast.walk(ast.parse(facade)):
   if isinstance(n,ast.Dict):
    try:v=ast.literal_eval(n)
    except (ValueError,TypeError):continue
    if isinstance(v,dict) and "rng03" in v and "owners" in v and all(isinstance(x,str) for x in v.values()):mappings.append(v)
  need(len(mappings)==1 and len(mappings[0])==24,"actual previous complete 24 object roles")
  symbolic_objects={k:sha(("SOURCE_ONLY_ROLE:"+v).encode()) for k,v in mappings[0].items()}
  symbolic_image=sha(b"SOURCE_ONLY_NO_NATIVE_IMAGE")
  revised,fp=p.derive_facade(facade,OUT/"source-only-symbolic-manifest.json",symbolic_image,symbolic_objects)
  need(p.inverse(revised,fp["edits"])==facade and len(fp["edits"])==3,"complete physical facade and all guards restored")
  need(len([n for n in ast.walk(ast.parse(revised)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="require"])==len([n for n in ast.walk(ast.parse(facade)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="require"]),"all physical require calls retained")
  refusals=[]
  def reject(label,fn):
   try:fn()
   except (AssertionError,ValueError,KeyError,TypeError) as e:refusals.append(dict(name=label,error_type=type(e).__name__,error=str(e)))
   else:raise AssertionError("production derivation accepted "+label)
  reject("driver-whole-source-trailing-byte",lambda:p.derive_driver(driver+b"\n"))
  reject("driver-original-assertion-byte",lambda:p.derive_driver(driver.replace(b"require(",b"require( ",1)))
  reject("facade-whole-source-trailing-byte",lambda:p.derive_facade(facade+b"\n",OUT/"manifest.json",symbolic_image,symbolic_objects))
  reject("facade-original-physical-assertion-byte",lambda:p.derive_facade(facade.replace(b"require(",b"require( ",1),OUT/"manifest.json",symbolic_image,symbolic_objects))
  reject("malformed-actual-image-role",lambda:p.derive_facade(facade,OUT/"manifest.json","G"*64,symbolic_objects))
  reject("short-actual-image-role",lambda:p.derive_facade(facade,OUT/"manifest.json",symbolic_image[:-1],symbolic_objects))
  wrong=dict(symbolic_objects);wrong["rng03"]="0"*63
  reject("short-actual-object-role",lambda:p.derive_facade(facade,OUT/"manifest.json",symbolic_image,wrong))
  reject("duplicate-whole-inverse-anchor",lambda:p.inverse(derived+dp["edits"][0]["after"].encode(),dp["edits"]))
  reject("missing-whole-inverse-anchor",lambda:p.inverse(derived.replace(dp["edits"][1]["after"].encode(),b"",1),dp["edits"]))
  adapter=module(p.ADAPTER,"original76_source_prepare_observer",p.ADAPTER_SHA)
  original_namespace={"__name__":"source_only_original76_frozen_inputs","Path":Path,"ROOT":p.OLD,"json":json,"hashlib":hashlib}
  wanted={"sha","require","dump","frozen_sources"}
  selected=[n for n in dt.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
  constants={}
  for n in dt.body:
   if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ("INTENT_SHA","DEPENDENCIES"):
    constants[n.targets[0].id]=ast.literal_eval(n.value)
  need(len(selected)==4 and set(constants)=={"INTENT_SHA","DEPENDENCIES"},"all original source-admission functions and dependency constants")
  original_namespace.update(constants);original_namespace["INTENT"]=p.OLD/"continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json"
  exec(compile(ast.Module(body=selected,type_ignores=[]),str(p.OLD/"tests/current_runtime_legacy/run.py"),"exec",dont_inherit=True,optimize=0),original_namespace)
  preview=OUT/"original-source-admission-and-explicit-mapping";preview.mkdir()
  cfg,frozen,deps,observer=original_namespace["frozen_sources"](preview,bind)
  old_expectations=[(x["name"],x["cases"],x["reference"],x["probe"]) for x in cfg["suites"]]
  actual,generated,newdeps,newobserver=adapter.apply(cfg,frozen,deps,observer,preview,bind)
  need([(x["name"],x["cases"],x["reference"],x["probe"]) for x in actual["suites"]]==old_expectations,"all original76 expectation bytes and suite order unchanged")
  need(newobserver==observer and observer.read_bytes()==bind(observer),"original wire decoder unchanged")
  changed={k for k in deps if bind(deps[k])!=bind(newdeps[k])}
  need(changed=={"replay_direct_view14.py"},"only explicit-getter support dependency changed")
  for suite in actual["suites"]:
   for role,name in (("reference","actual.json"),("probe","probe.py")):
    raw=bind(p.REFERENCES/suite["name"]/name,suite[role]["sha256"]);need(len(raw)==suite[role]["bytes"],"all complete pinned original reference/probe files")
  all_required=set(constants["DEPENDENCIES"].values())|{"tests/current_runtime_legacy/run.py","tools/current_runtime/qualification.py","tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py","continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json"}
  need(len(all_required)==11,"exact eleven source files, without copying unrelated oracle installations")
  for spelling in all_required:bind(p.OLD/spelling)
  need("torch" not in sys.modules,"no Torch executed")
  for spelling,row in watched.items():need(sha(Path(spelling).read_bytes())==row["sha256"] and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],"all complete inputs unchanged")
  save(OUT/"driver-derivation.json",dp);save(OUT/"facade-symbolic-role-derivation.json",fp)
  save(OUT/"read-inputs.json",watched);save(OUT/"refusals.json",refusals)
  result=dict(status="PASS_SOURCE_DERIVATIONS_AND_COMPLETE_ORIGINAL76_INPUT_MAPPING_ONLY",preparer_sha256=PIN,production_source_refusals=len(refusals),all_original_case_denominators=[26,32,14,4],all_reference_and_probe_files_read=True,complete_original_driver_and_facade_byte_inverse=True,all_original_physical_build_predicates_preserved=True,original_source_admission_and_five_reader_mapping_executed=True,minimal_required_source_files=len(all_required),source_files_read=len(watched),native_executed=False,Torch_executed=False,actual_cold_admission_executed=False,symbolic_object_roles_only_for_source_derivation=True,full_original76_qualified=False)
  save(OUT/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  save(OUT/"failure.json",dict(status="FAIL_SOURCE_ONLY",traceback=traceback.format_exc(),native_executed=False,Torch_executed=False));raise
if __name__=="__main__":main()
