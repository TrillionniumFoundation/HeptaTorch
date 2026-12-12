#!/usr/bin/env python3
"""Create-only singleton1445 whole1443 inverse and whole1433 projection; no compiler/native/Torch."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-singleton1445-complete-source-payload-v1.json")
PAYLOAD_SHA="26426b052028452c628bbe054a951ae9e302d73a0ca11636579206681798e435"
Q=T/"rankn_i64_dims_singleton_copy1445_v1"
O=B/"rankn152-singleton-copy1445-draft-v1/source-v1"
READS={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"complete stable input")
 need(pin is None or sha(raw)==pin,"whole input SHA "+str(path))
 meta=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in READS or READS[str(path)]==meta,"stable input identity");READS[str(path)]=meta;return raw
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path,sha(raw))==raw and stat.S_IMODE(path.stat().st_mode)==mode,"published bytes and explicit mode")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load(path,pin,name):
 raw=read(path,pin);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","resource.prlimit","resource.setrlimit"):raise RuntimeError("source-only refuses execution or resource change")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("source-only refuses Torch")
def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic();read(Path(__file__));payload=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(payload["directory"]==str(Q)and payload["output"]==str(O)and payload["expected_functions"]==1445,"exact source scope")
 derivation_path=B/"continuation-inputs/prepare-scope-singleton1445-complete-composition-source-v1-derivation.json"
 derivation=json.loads(read(derivation_path));restored=read(Path(__file__))
 for edit in reversed(derivation["edits"]):
  before_edit=edit["before"].encode();after_edit=edit["after"].encode()
  need(restored.count(after_edit)==edit["count"],"entire source-controller inverse occurrences");restored=restored.replace(after_edit,before_edit)
 original_controller=read(B/"continuation-inputs/prepare-rankn152-singleton1433-complete-composition-source-v1.py","4ee98fe8ff14a8fc901cf179385eaf824e2905be9446cf28c74c102b26849fd7")
 need(restored==original_controller and derivation["original_complete_text"].encode()==restored and derivation["derived"]["sha256"]==sha(read(Path(__file__))),"complete original1433 source-controller inverse")
 Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 try:
  names=set()
  for row in payload["files"]:
   name=row["name"];need(name not in names and not Path(name).is_absolute()and".."not in Path(name).parts,"unique relative source path");names.add(name)
   raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete source payload")
   if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
   need(type(row["mode"])is int and row["mode"]in(0o600,0o644),"fixed source mode");write(Q/name,raw,row["mode"])
  need(len(names)==31,"all31 complete preparation files")
  pins={r["name"]:r["sha256"]for r in payload["files"]};p=load(Q/"project.py",pins["project.py"],"singleton1445_frozen_composer")
  p.verify_inputs(read);parent=read(p.PARENT,p.CONFIG["parent_source_sha256"]);candidate=p.construct(parent)
  need(len(candidate)==payload["expected_source_bytes"]and len(p.functions(candidate))==1445,"source length and count")
  proof=p.verify_source(candidate,read);need(p.recover_previous(candidate,read)==parent,"entire1443 inverse")
  need(proof["complete_original1411_projection"]and proof["all_shared1409_math_allocation_ownership_bodies_unchanged"]and proof["complete_original1433_projection"]and proof["all155_156_157_dispatch_and_kernel_bodies_unchanged"],"full1433 and1411 component projections and unchanged shared closure")
  need(p.recover_component(candidate,read)==read(p.COMPONENT1433,p.CONFIG["component1433_source_sha256"]),"entire1433 projection from final1445")
  need(proof["native_executed"]is proof["compiler_executed"]is proof["native_qualification_transferred"]is False,"no qualification transfer")
  bodies=p.functions(candidate);before=read(Q/"before/rankn_i64_dims_fill.hepta");after=read(Q/"after/rankn_i64_dims_fill.hepta");previous=read(Q/"added/rankn_i64_dims_previous_fill.hepta");fast=read(Q/"added/rankn_i64_dims_singleton_copy.hepta")
  def one(raw,old,new):
   need(raw.count(old)==1,"one full control body");return raw.replace(old,new,1)
  variants=[("original1443-without-fix",parent),("remove-singleton-helper",one(candidate,fast,b"")),("remove-previous-fill",one(candidate,previous,b"")),("restore-old-fill",one(candidate,after,before)),("alter-general-alias",one(candidate,previous,previous.replace(b'"value":9',b'"value":7',1))),("alter-singleton-helper",one(candidate,fast,fast.replace(b'const() {"value":1}',b'const() {"value":0}',1))),("alter-wrapper",one(candidate,after,after.replace(b'const() {"value":1}',b'const() {"value":0}',1))),("drop-cumsum-command",one(candidate,bodies["rankn_i64_cumsum_command"],b"")),("drop-prod-command",one(candidate,bodies["rankn_i64_prod_command"],b"")),("drop-dims-command",one(candidate,bodies["rankn_i64_dims_command"],b"")),("extra-unparsed-byte",candidate+b" "),("truncate-final-newline",candidate[:-1])]
  inherited_controls=json.loads(read(Q/"origins/component1433-source-controls.json","a9166e6cb69f345aa6577560051b6f3091649229f16f243b7ed80519f6577de5"))
  inherited_labels=[row["label"]for row in inherited_controls["controls"]]
  need(len(inherited_labels)==12 and [label.replace("original1443-without-fix","original1431-without-fix")for label,_ in variants]==inherited_labels,"all12 original source-refusal constructions retained")
  component_bodies=p.functions(read(p.COMPONENT1433,p.CONFIG["component1433_source_sha256"]))
  variants.extend([
   ("drop-cumprod156-command",one(candidate,bodies["rankn_i64_cumprod_command"],b"")),
   ("drop-cumextrema157-command",one(candidate,bodies["rankn_i64_cumextrema_command"],b"")),
   ("alter-inherited156-dispatch",one(candidate,bodies["rankn_i64_cumextrema_previous_command"],one(bodies["rankn_i64_cumextrema_previous_command"],b'{"value":156}',b'{"value":155}'))),
   ("alter-inherited155-dispatch",one(candidate,bodies["rankn_i64_cumprod_previous_command"],one(bodies["rankn_i64_cumprod_previous_command"],b'{"value":155}',b'{"value":154}'))),
   ("restore-component1433-outer-command",one(candidate,bodies["command"],component_bodies["command"])),
   ("mistake-component1433-for-combined1445",read(p.COMPONENT1433,p.CONFIG["component1433_source_sha256"])),
   ("alter-singleton-constant-word",one(candidate,fast,one(fast,b"call(rs_s,rs_at,rs_value)",b"call(rs_s,rs_at,rs_index)"))),
   ("alter-inherited157-empty-output",one(candidate,bodies["rankn_i64_cumextrema_fill"],one(bodies["rankn_i64_cumextrema_fill"],b"branch is_empty done() geometry",b"branch is_empty corrupt(em_s) geometry")))
  ])
  need(len(variants)==20 and len({sha(v)for _,v in variants})==20 and all(v!=candidate for _,v in variants),"twenty distinct complete bad sources; original12 plus8 combined-core cases")
  negatives=[]
  for label,bad in variants:
   refusals=[]
   for name,checker in(("verify_source",p.verify_source),("recover_parent",p.recover_parent)):
    try:checker(bad,read)
    except (ValueError,AssertionError)as e:refusals.append(dict(checker=name,exception=type(e).__name__,reason=str(e)))
    else:raise AssertionError("bad source accepted: "+label+" "+name)
   negatives.append(dict(label=label,bytes=len(bad),sha256=sha(bad),refused=True,refusals=refusals))
  dump(O/"source-controls.json",dict(status="PASS_20_COMPLETE_SOURCE_VARIANTS_40_IDENTITY_REFUSALS_ONLY",controls=negatives,inherited_refusal_constructions=12,new_combined_core_constructions=8,refusals=sum(len(row["refusals"])for row in negatives),semantic_or_native_execution=False))
  toolkit=T/"tensor_rankn_unified1396_v2";build_path=toolkit/"build_portable.py";part_path=toolkit/"partition_portable.py"
  build=load(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","singleton1445_original_fixed_builder")
  part=load(part_path,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","singleton1445_original_fixed_partitioner")
  read(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
  rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
  owners=read(toolkit/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  parsed=build.parse_source(candidate);units=part.partition(candidate,rng,owners,"rankn152_singleton1445")
  partition=O/"partition";partition.mkdir();write(O/"aggregate.hepta",candidate);write(partition/"runtime.hepta",candidate)
  entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="rankn152_singleton1445",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{k:parsed[k]for k in("functions","blocks","instructions")}),units=entries)
  dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1445,"fixed parser/import-signature/unit coverage")
  dump(partition/"partition.json",dict(status="PASS_FIXED_COMPLETE_SOURCE_PARTITION_ONLY",summary=summary,limits=build.LIMITS,compiler_executed=False,full_HIA_semantics_claimed=False))
  contract=dict(schema="heptatorch.rankn-i64-dims-singleton-copy1445.source-contract.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1445,parent_source_sha256=p.CONFIG["parent_source_sha256"],parent_source_bytes=len(parent),parent_functions=1443,parent_directory=str(p.PARENT_DIRECTORY),parent_project_sha256=p.CONFIG["parent_compose_sha256"],parent_contract_sha256=p.CONFIG["parent_contract_sha256"],original_component_source_sha256="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668",original_component_contract_sha256="6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996",local_inputs=pins,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],unchanged_parent_functions=1442,complete_parent_inverse=True,complete_original1411_projection=True,complete_original1433_projection=True,component1433_source_sha256=p.CONFIG["component1433_source_sha256"],component1433_contract_sha256=p.CONFIG["component1433_contract_sha256"],all1442_other_parent_bodies_unchanged=True,all1408_shared_math_allocation_release_bodies_unchanged=True,original_public152_constructor_admission_transactions_unchanged=True,original153_through157_bodies_unchanged=True,compiler_executed=False,native_executed=False,native_qualification_transferred=False,full_upstream_contract_qualified=False,source_only_controls=20,source_identity_refusals=40,inherited_source_refusal_constructions=12,new_combined_core_source_variants=8,units_planned=len(units),unit_limits=build.LIMITS,full_HIA_semantics_claimed=False)
  contract["source_controller_sha256"]=sha(read(Path(__file__)));contract["source_controller_derivation_sha256"]=sha(read(derivation_path));contract["source_payload_sha256"]=PAYLOAD_SHA
  dump(Q/"source-contract.json",contract);dump(O/"source-contract.json",contract);dump(O/"source-proof.json",proof)
  write(O/"source-controller.py",read(Path(__file__)));write(O/"source-controller-origin.py",original_controller);write(O/"source-controller-derivation.json",read(derivation_path))
  write(O/"source-payload.json",read(PAYLOAD,PAYLOAD_SHA))
  dump(O/"parent-proof.json",dict(parent_contract=json.loads(read(p.PARENT_DIRECTORY/"source-contract.json",p.CONFIG["parent_contract_sha256"])),whole_parent_inverse_sha256=sha(p.recover_previous(candidate,read)),all_inputs_reexecuted_by_parent_composer=False))
  for spelling,row in list(READS.items()):need(len(read(spelling,row["sha256"]))==row["bytes"],"all physical inputs unchanged")
  dump(O/"input-inventory.json",READS)
  result=dict(status="PASS_SINGLETON1445_COMPLETE_SOURCE_1443_INVERSE_1433_PROJECTION_AND_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1445,parent_source_sha256=sha(parent),parent_functions=1443,original_component_source_sha256=proof["original_component_source_sha256"],project_sha256=pins["project.py"],source_contract_sha256=sha(read(Q/"source-contract.json")),complete1443_inverse=True,complete1433_projection=True,component1433_source_sha256=p.CONFIG["component1433_source_sha256"],complete1411_projection=True,unchanged_parent_functions=1442,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],all1408_shared_functions_except_outer_dispatcher_byte_equal=True,source_variants=len(negatives),source_identity_refusals=sum(len(row["refusals"])for row in negatives),inherited_refusal_constructions=12,new_combined_core_constructions=8,source_inputs=len(proof["inputs"]),partition_units=len(units),fixed_limits=build.LIMITS,source_proof_sha256=sha(read(O/"source-proof.json")),input_inventory_sha256=sha(read(O/"input-inventory.json")),manifest_sha256=sha(read(partition/"manifest.json")),compiler_executed=False,native_executed=False,Torch_executed=False,native_qualification_transferred=False,seconds=time.monotonic()-started)
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_SOURCE_COMPOSITION_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False));raise
if __name__=="__main__":main()
