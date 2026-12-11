#!/usr/bin/env python3
"""Prepare the unchanged original76 expectations with explicit getter transport and one actual four-body image."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";T=R/"tools/current_runtime"
OLD=B/"original35-1173-prepared-v1/candidate"
ACTUAL=T/"integrated_activation1217_common_inputs_v2"
ADAPTER=T/"integrated_activation1177_gradfn_mode/observer_adapter.py"
SOURCE="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
PROJECT="7867c67d06d1d57e087254cdfaca59b6f85b72eeb3e1e720dfb4ec4d6c09b219"
CONTRACT="abd85099b8e8a64f6b65a91c7a90de70f5ec0c1f21687d0ada6b5f34efc43ce9"
PROFILE="6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
DRIVER="e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42"
FACADE="e8c7d713f8d266e01f9474dcf836112ad538fed524b4b672cecb6820b570cb00"
ADAPTER_SHA="de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432"
REFERENCES=B/"original35-complete-1173-chain-v2/native-chain/original35/native/references/original76"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def stable(path,expected=None):
 path=Path(path);a=path.stat()
 need(not path.is_symlink() and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link source")
 raw=path.read_bytes();b=path.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable whole input")
 need(expected is None or sha(raw)==expected,"whole input identity: "+str(path))
 return raw,stat.S_IMODE(a.st_mode)
def load(path,name,expected,bind):
 raw=bind(path,expected);spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def replace(raw,before,after,reason,edits):
 need(before!=after and raw.count(before)==1 and after not in raw,"one exact declared derivation: "+reason)
 edits.append(dict(before=before.decode(),after=after.decode(),count=1,reason=reason))
 return raw.replace(before,after,1)
def inverse(raw,edits):
 for edit in reversed(edits):
  after=edit["after"].encode();before=edit["before"].encode()
  need(raw.count(after)==1,"one complete inverse role: "+edit["reason"]);raw=raw.replace(after,before,1)
 return raw
def derive_driver(original):
 need(sha(original)==DRIVER,"entire original76 driver")
 helper=("\ndef explicit_gradfn_observation_inputs(configuration, frozen, dependencies, observer, out, bind):\n"
 "    adapter_path = Path("+repr(str(ADAPTER))+")\n"
 "    adapter_raw = bind(adapter_path, "+repr(ADAPTER_SHA)+")\n"
 "    spec = importlib.util.spec_from_file_location('original76_explicit_gradfn_observer_adapter', adapter_path)\n"
 "    module = importlib.util.module_from_spec(spec)\n"
 "    exec(compile(adapter_raw, str(adapter_path), 'exec', dont_inherit=True, optimize=0), module.__dict__)\n"
 "    return module.apply(configuration, frozen, dependencies, observer, out, bind)\n\n").encode()
 edits=[];raw=replace(original,b"\ndef main():\n",helper+b"\ndef main():\n","load only the frozen whole observer adapter",edits)
 before=b"        configuration, frozen, dependencies, observer = frozen_sources(out, bind)\n"
 after=before+b"        configuration, frozen, dependencies, observer = explicit_gradfn_observation_inputs(configuration, frozen, dependencies, observer, out, bind)\n"
 raw=replace(raw,before,after,"map only actual explicit grad_fn observation sites after original source admission",edits)
 need(inverse(raw,edits)==original,"entire driver byte inverse")
 compile(raw,"run.py","exec",dont_inherit=True,optimize=0)
 return raw,dict(original_sha256=sha(original),derived_sha256=sha(raw),edits=edits,whole_file_byte_inverse=True,original_expectations_and_order_unchanged=True)
def derive_facade(original,manifest,native,objects):
 need(sha(original)==FACADE,"entire original physical qualification facade")
 need(re.fullmatch("[0-9a-f]{64}",native) and all(re.fullmatch("[0-9a-f]{64}",v) for v in objects.values()),"actual physical image and object identities")
 tree=ast.parse(original);candidates=[]
 for node in ast.walk(tree):
  if isinstance(node,ast.Dict) and node.keys and all(isinstance(k,ast.Constant) and isinstance(k.value,str) for k in node.keys) and all(isinstance(v,ast.Constant) and isinstance(v.value,str) and re.fullmatch("[0-9a-f]{64}",v.value) for v in node.values):
   mapping=dict(zip((k.value for k in node.keys),(v.value for v in node.values)))
   if "rng03" in mapping and "owners" in mapping:candidates.append(ast.get_source_segment(original.decode(),node).encode())
 need(len(candidates)==1,"one exact complete prior object identity map")
 matches=re.findall(rb"(?m)^PROFILE_PATH = Path\([^\n]+\)$",original);images=re.findall(rb"(?m)^IMAGE = '[0-9a-f]{64}'$",original)
 need(len(matches)==len(images)==1,"one actual source manifest and image role")
 edits=[];raw=replace(original,matches[0],("PROFILE_PATH = Path("+repr(str(manifest))+")").encode(),"actual full source partition manifest location",edits)
 raw=replace(raw,images[0],("IMAGE = "+repr(native)).encode(),"actual externally pinned final ELF",edits)
 raw=replace(raw,candidates[0],repr(objects).encode(),"all actual independently admitted native objects",edits)
 need(inverse(raw,edits)==original,"entire physical admission predicate byte inverse")
 compile(raw,"qualification.py","exec",dont_inherit=True,optimize=0)
 return raw,dict(original_sha256=sha(original),derived_sha256=sha(raw),edits=edits,whole_file_byte_inverse=True,all_physical_build_predicates_unchanged=True)
def write(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(mode)
def main(args):
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules and Path.cwd()==R,"pure isolated preparation in actual repository")
 stable(Path(__file__).resolve(),args.expected_script_sha256)
 out=args.output.absolute();need(not out.exists(),"fresh original76 preparation")
 out.mkdir(parents=True);snapshots=out/"source-inputs";snapshots.mkdir()
 sys.pycache_prefix=str(out/"NO_BYTECODE_CACHE");inputs={}
 def bind(path,expected=None):
  path=Path(path).resolve(strict=True);raw,mode=stable(path,expected);digest=sha(raw)
  row=dict(bytes=len(raw),sha256=digest,mode=mode,snapshot="source-inputs/"+digest+".bin")
  need(str(path) not in inputs or inputs[str(path)]==row,"one complete execution-preparation input")
  target=out/row["snapshot"]
  if target.exists():need(target.read_bytes()==raw,"complete duplicate source snapshot")
  else:write(target,raw,0o400)
  inputs[str(path)]=row;return raw
 try:
  bind(Path(__file__).resolve(),args.expected_script_sha256)
  cold=args.cold_root.resolve(strict=True)
  terminal=json.loads(bind(cold/"authoritative-terminal.json",args.expected_terminal_sha256))
  chain=json.loads(bind(cold/"chain.json",args.expected_chain_sha256))
  need(terminal["job_id"]==args.expected_cold_job_id and terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"] is terminal["output_durable"] is True and terminal["timed_out"] is terminal["cancelled"] is False,"one authoritative completed unique final cold job")
  need(not (cold/"failure.json").exists() and chain["status"] in ("PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY","PASS_COMPLETE_SOURCE_SEAL_AND_TWO_COLD_BUILDS_ONLY") and chain["source_sha256"]==SOURCE and chain["project_sha256"]==PROJECT and chain["source_contract_sha256"]==CONTRACT and chain["functions"]==1217 and chain["native_sha256"]==args.expected_native_sha256 and chain["build_sha256"]==[args.expected_first_build_sha256,args.expected_second_build_sha256],"all exact final source, source contract and unique actual build roles")
  bind(cold/"two-cold/report.json",chain["pair_report_sha256"]);bind(ACTUAL/"source-contract.json",CONTRACT)
  project=load(ACTUAL/"project.py","original76_actual_four_body_source",PROJECT,bind)
  profile_module=load(T/"successor_admission/profile.py","original76_complete_cold_pair",PROFILE,bind)
  first=cold/"two-cold/native-1";second=cold/"two-cold/native-2"
  load(Path(__file__).resolve().parent/"source_protocol.py","original76_original_tuple_protocol","439b443e063b09914a054f33c696bf7c5be45e5edfd37d5ce53ea07ef4791e9c",bind)
  proof_adapter=load(Path(__file__).resolve().parent/"common_protocol.py","original76_explicit_common_proof_alias","bf6642c5bac104b5633706da09491ec40bb3c7278112c116a6c8f4876d1d1ea0",bind)
  def common_source(source,bind):
   return proof_adapter.validate(project.verify_source(source,bind=bind),SOURCE,1217)
  profile,physical=profile_module.admit_pair(first,second,common_source,expected_build_sha256=(args.expected_first_build_sha256,args.expected_second_build_sha256),bind=bind)
  need(profile["source_sha256"]==SOURCE and profile["native_sha256"]==args.expected_native_sha256 and profile["functions"]==1217 and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"],"actual final image and whole original800 source inverse")
  built=json.loads(bind(first/"build.json",args.expected_first_build_sha256))
  manifest_raw=bind(first/"manifest.json",built["manifest_sha256"]);manifest=json.loads(manifest_raw)
  need(manifest["runtime"]["sha256"]==SOURCE and manifest["runtime"]["functions"]==1217 and len(manifest["units"])==len(built["units"]),"complete actual source partition")
  source_profile=out/"actual-source-profile";source_profile.mkdir();write(source_profile/"manifest.json",manifest_raw)
  def safe_relative(spelling):
   path=Path(spelling);need(not path.is_absolute() and spelling==path.as_posix() and all(p not in ("",".","..") for p in path.parts),"safe actual manifest member");return path
  write(source_profile/safe_relative(manifest["runtime"]["path"]),bind(first/"runtime.hepta",SOURCE))
  by_name={row["name"]:row for row in built["units"]};need(len(by_name)==len(built["units"]),"distinct actual object names")
  for row in manifest["units"]:
   need(row["name"] in by_name and row["sha256"]==by_name[row["name"]]["source_sha256"],"actual source/object correspondence")
   write(source_profile/safe_relative(row["path"]),bind(first/(row["name"]+".hepta"),row["sha256"]))
  original_driver=bind(OLD/"tests/current_runtime_legacy/run.py",DRIVER)
  original_facade=bind(OLD/"tools/current_runtime/qualification.py",FACADE)
  driver,driver_proof=derive_driver(original_driver)
  objects={row["name"]:row["object_sha256"] for row in built["units"]}
  facade,facade_proof=derive_facade(original_facade,source_profile/"manifest.json",args.expected_native_sha256,objects)
  tree=ast.parse(original_driver)
  definitions={n.targets[0].id:n.value for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
  dependencies=ast.literal_eval(definitions["DEPENDENCIES"])
  needed={"tests/current_runtime_legacy/run.py","tools/current_runtime/qualification.py","tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py","continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json",*dependencies.values()}
  candidate=out/"candidate";candidate.mkdir();copied={}
  for relative in sorted(needed):
   source=OLD/relative;raw=bind(source)
   replacement=driver if relative=="tests/current_runtime_legacy/run.py" else facade if relative=="tools/current_runtime/qualification.py" else raw
   write(candidate/relative,replacement,inputs[str(source.resolve())]["mode"])
   copied[relative]=dict(original_bytes=len(raw),original_sha256=sha(raw),actual_bytes=len(replacement),actual_sha256=sha(replacement),mode=inputs[str(source.resolve())]["mode"])
  adapter=load(ADAPTER,"original76_whole_explicit_getter_adapter",ADAPTER_SHA,bind)
  # The runtime repeats this exact original five-reader derivation at the original observation point.
  reference_inputs=json.loads(bind(T/"integrated_activation1177_gradfn_mode/observer-inputs.json","286e47dc12e1ea15c14293050d59dbe28d2d67a6a883d3f6bb1974aa42e9975d"))
  originals={}
  for role,(name,pin,count) in adapter.PINS.items():
   path=Path(reference_inputs["dependency_paths"]["replay_direct_view14.py"]) if role=="support" else Path(reference_inputs["original_roles"][role])
   originals[role]=bind(path,pin)
  preview_paths,observer_proof=adapter.prepare(originals,out/"complete-five-reader-source-preview")
  for role,path in preview_paths.items():
   adapter.verify_generated(role,originals[role],path.read_bytes(),observer_proof["readers"][role],observer_proof["readers"]["support"]["derived_sha256"])
  for spelling,row in reference_inputs["fixture_inputs"].items():
   raw=bind(Path(spelling),row["sha256"]);need(len(raw)==row["bytes"],"entire unchanged original76 fixture")
  for role,path in reference_inputs["reference_observations"].items():
   need(Path(path).resolve()==(REFERENCES/role/"actual.json").resolve(),"exact frozen original observation directory")
  dump(out/"driver-derivation.json",driver_proof);dump(out/"facade-derivation.json",facade_proof)
  dump(out/"admission-profile.json",profile);dump(out/"two-cold-admission.json",physical)
  dump(out/"copied-source-inputs.json",copied);dump(out/"source-input-manifest.json",inputs)
  for spelling,row in inputs.items():
   raw,mode=stable(spelling,row["sha256"]);need(len(raw)==row["bytes"] and mode==row["mode"],"all source, actual cold and reference inputs unchanged")
  need(not Path(sys.pycache_prefix).exists() and "torch" not in sys.modules,"no bytecode or Torch")
  run_output=args.native_output.absolute()
  need(not run_output.exists() and run_output!=out and out not in run_output.parents,"separate fresh future native output")
  argv=[sys.executable,"-I","-S","-B",str(candidate/"tests/current_runtime_legacy/run.py"),"--build-directory",str(first),"--expected-build-sha256",args.expected_first_build_sha256,"--references",str(REFERENCES),"--output",str(run_output)]
  report=dict(schema="heptatorch.original76.explicit-gradfn.prepare.v1",status="PASS_COMPLETE_FINAL_SOURCE_COLD_AND_OBSERVER_PREPARATION_ONLY",source_sha256=SOURCE,native_sha256=args.expected_native_sha256,functions=1217,native_units=len(manifest["units"]),cold_job=args.expected_cold_job_id,original_case_denominators=[26,32,14,4],total_cases=76,driver_sha256=sha(driver),facade_sha256=sha(facade),observer_adapter_sha256=ADAPTER_SHA,all_original_assertions_expectations_and_case_order_unchanged=True,only_explicit_original_getter_transport_calls_modified=True,whole_original_driver_and_facade_inverses=True,actual_source_cold_admission_reexecuted=True,native_executed=False,Torch_executed=False,old_original76_failures_reclassified=False,mode_native_gate_pass_transferred=False,full_pytorch_rewrite_complete=False,argv=argv,driver_derivation_sha256=sha((out/"driver-derivation.json").read_bytes()),facade_derivation_sha256=sha((out/"facade-derivation.json").read_bytes()),source_input_manifest_sha256=sha((out/"source-input-manifest.json").read_bytes()))
  dump(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  dump(out/"failure.json",dict(status="FAIL_PREPARATION_NOT_QUALIFIED",traceback=traceback.format_exc(),native_executed=False,old_results_reclassified=False));raise
if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("cold-root","output","native-output"):parser.add_argument("--"+name,type=Path,required=True)
 for name in ("expected-script-sha256","expected-terminal-sha256","expected-chain-sha256","expected-cold-job-id","expected-native-sha256","expected-first-build-sha256","expected-second-build-sha256"):parser.add_argument("--"+name,required=True)
 main(parser.parse_args())
