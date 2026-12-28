#!/usr/bin/env python3
"""Reuse the exact upstream complex seed-alias and retained-clear HIA delta."""
import argparse,copy,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path,PurePosixPath
HERE=Path(__file__).absolute().parent
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source"
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
CLIENT_NAME="heptatorch/_rankn.py"
CLIENT_PINS={"client14":(6557,"4782f0d6249d61bfdcf9c768aecc5b28098dd85a1c945fd75bf979d17e3c7c1f"),"canonical_client14":(6302,"92ddedef0348188e7f36c22d0c2c0900a5868441b87bc2eb3bf817b3373b96eb")}
CLIENT_BEFORE=b"    if requires_grad and dtype.value not in (0, 4):\n"
CLIENT_AFTER=b"    if requires_grad and dtype.value not in (0, 4, 5, 6):\n"
STATUS="PASS_COMPLEX_SEED_ALIAS_SOURCE_ONLY"
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def unique(pairs):
 result={}
 for key,value in pairs:need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 path=Path(path).absolute();need(not any(p.is_symlink()for p in(path,*path.parents)),"symbolic input")
 with path.open("rb")as stream:
  before=os.fstat(stream.fileno());need(stat.S_ISREG(before.st_mode),"regular file required");raw=stream.read();after=os.fstat(stream.fileno())
 current=path.lstat();need(all(getattr(before,k)==getattr(after,k)==getattr(current,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"changed input")
 if expected is not None:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"input identity: "+str(path))
 return raw
def put(path,value):
 raw=value if isinstance(value,bytes)else encode(value);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as stream:stream.write(raw)
 need(read(path)==raw,"output readback");return dict(path=str(path),**pin(raw))
def load(name,path,raw):
 module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),"exec"),module.__dict__);return module
def replace(raw,before,after):
 need(raw.count(before)==1,"unique complete preimage");final=raw.replace(before,after,1)
 need(final.count(after)==1 and final.replace(after,before,1)==raw,"complete inverse");return final
def relocate(files, rows, undo=False):
 for row in reversed(rows) if undo else rows:
  source,target=row['source'],row['target'];body=row['body'].encode();anchor=row['source_anchor'].encode()
  need(pin(body)==row['body_pin'],'relocated complete body identity')
  if undo:
   need(files[target].endswith(body),'relocated body remains at target tail');files[target]=files[target][:-len(body)]
   files[source]=replace(files[source],anchor,body+anchor)
  else:
   need(body not in files[target],'relocation target has no duplicate body')
   files[source]=replace(files[source],body+anchor,anchor)
  for member,before,after in ((source,'source_exports_before','source_exports_after'),(target,'target_exports_before','target_exports_after'),(target,'target_external_before','target_external_after')):
   a,b=row[before].encode(),row[after].encode();files[member]=replace(files[member],b,a) if undo else replace(files[member],a,b)
  if not undo:files[target]+=body
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in("base-assembly","base-index","output"):parser.add_argument("--"+name,required=True,type=Path)
 parser.set_defaults(native_only=True)
 args=parser.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use python3 -I -S -B")
 base,index_path,output=(p.absolute()for p in(args.base_assembly,args.base_index,args.output))
 need(base.is_dir()and not output.exists()and base!=output and base not in output.parents and output not in base.parents and HERE not in output.parents,"fresh separate output")
 need(not any(p.is_symlink()for p in(output,*output.parents)),"symbolic output")
 index_raw=read(index_path);old_index=parse(index_raw);dependencies=parse(read(HERE/"DEPENDENCIES.json"))
 dependency_raw={name:read(HERE.parent/name,expected)for name,expected in dependencies["files"].items()}
 spec_raw=read(HERE/"PATCH_SPEC.json",dependencies["patch"]);spec=parse(spec_raw);need(pin(index_raw)==spec["expected_parent_index"],"exact complete parent index");before={}
 for group,directory,count in GROUPS:
  root=base/directory;need(len(old_index[group])==count and not any(p.is_symlink()for p in root.rglob("*")),"complete regular group")
  need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(old_index[group]),"exact tree membership");before[group]={}
  for name,expected in old_index[group].items():
   rel=PurePosixPath(name);need(name and str(rel)==name and not rel.is_absolute()and ".."not in rel.parts and "\\"not in name,"relative name")
   before[group][name]=read(root/name,expected)
 need(pin(before["source82"][BP])==BUILDER,"original complete source checker")
 builder=load("_public_real_cast_original_builder",base/"source82"/BP,before["source82"][BP]);need(builder.LIMITS==old_index["limits"],"all original limits")
 output.mkdir(parents=True);report=dict(schema="heptatorch.complex-seed-alias.source.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,full_PyTorch_qualified=False,actual_native=None,actual_cold=None)
 try:
  def source_read(path,digest=None):
   raw=read(path);need(digest is None or pin(raw)["sha256"]==digest,"source hash");return raw
  manifest=parse(before["source82"][MP]);runtime,old_units,old_summary=builder.check_sources(manifest,base/"source82"/PREFIX,source_read)
  oldp=builder.parse_source(runtime);after={group:dict(files)for group,files in before.items()}
  need(len(spec["functions"])==6 and {row["name"]for row in spec["functions"]}=={'normalization_cast_backward_r46_v1', 'normalization_cast_step_r46_v1', 'complex_command_refusal_v1', 'normalization_cast_seed_r46_v1', 'normalization_cast_capture_r46_v1', 'normalization_cast_copy_r46_v1'},"six declared reused native functions")
  for row in spec["functions"]:
   old,new=row["whole_before"].encode(),row["whole_after"].encode();need(pin(old)==row["before"]and pin(new)==row["after"],"complete function identity")
   for name in(RP,row["owner"]):after["source82"][name]=replace(after["source82"][name],old,new)
  need(len(spec["imports"])==1 and spec["imports"][0]["function"]=="bind_alias" and not spec["relocations"],"one existing alias import; no relocation")
  vm=load("_seed_alias_frozen_vm",HERE/"FROZEN_VM.py",dependency_raw["complex_seed_alias_source_r51_v1/FROZEN_VM.py"])
  model=load("_seed_alias_bounded_model",HERE/"MODEL.py",dependency_raw["complex_seed_alias_source_r51_v1/MODEL.py"])
  model_result=model.verify(spec,vm,HERE/"upstream");need(model_result["status"]=="PASS_REUSED_UPSTREAM_ALIAS_BOUNDED_MODEL_ONLY","bounded model and six complete upstream replays")
  model_receipt=put(output/"MODEL_REPORT.json",model_result)
  for row in spec["imports"]:
   name=row["owner"];after["source82"][name]=replace(after["source82"][name],row["before"].encode(),row["after"].encode())
  for group,(length,digest)in (()if args.native_only else CLIENT_PINS.items()):
   raw=before[group][CLIENT_NAME];need(pin(raw)==dict(bytes=length,sha256=digest),"exact public client preimage")
   new=replace(raw,CLIENT_BEFORE,CLIENT_AFTER);compile(new,CLIENT_NAME,"exec");after[group][CLIENT_NAME]=new
  relocate(after['source82'],spec['relocations'])
  finalp=builder.parse_source(after["source82"][RP]);need(finalp["signatures"]==oldp["signatures"],"all aggregate ABIs unchanged")
  expected={k:oldp[k]+delta for k,delta in(("functions",0),("blocks",11),("instructions",128))}
  need({k:finalp[k]for k in expected}==expected,"exact native scope")
  changed={name for name,raw in oldp["definitions"].items()if raw!=finalp["definitions"][name]};need(changed=={'normalization_cast_backward_r46_v1', 'normalization_cast_step_r46_v1', 'complex_command_refusal_v1', 'normalization_cast_seed_r46_v1', 'normalization_cast_capture_r46_v1', 'normalization_cast_copy_r46_v1'},"all other HIA functions byte-identical")
  new_manifest=copy.deepcopy(manifest);need("expected_native_sha256"not in new_manifest,"no inherited native qualification")
  new_manifest["name"]="current_complex_seed_alias_r51_v1";new_manifest["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**expected)
  for row in new_manifest["units"]:
   need("expected_object_sha256"not in row,"no inherited object qualification");row["sha256"]=pin(after["source82"][PREFIX+"/"+row["path"]])["sha256"]
  after["source82"][MP]=encode(new_manifest);endpoints={}
  for group,directory,_ in GROUPS:endpoints[group]={name:put(output/"candidate"/directory/name,raw)for name,raw in after[group].items()}
  final_runtime,units,summary=builder.check_sources(new_manifest,output/"candidate/source82"/PREFIX,source_read)
  need(len(units)==64 and final_runtime==after["source82"][RP],"original complete 64-unit source gate")
  helpers="alpha_block_capacity_source_r47_v1/original/"
  guard=load("_public_real_cast_ssa_guard",HERE.parent/helpers/"NATIVE_SSA_CAPACITY_GUARD.py",dependency_raw[helpers+"NATIVE_SSA_CAPACITY_GUARD.py"])
  unique_guard=load("_public_real_cast_unique_guard",HERE.parent/helpers/"SSA_DECLARATION_UNIQUENESS.py",dependency_raw[helpers+"SSA_DECLARATION_UNIQUENESS.py"])
  ssa=guard.verify(builder,final_runtime,units,dependency_raw[helpers+"SSA_CHECK.original.py"],dependency_raw[helpers+"SSA_PROFILE.json"])
  uniqueness=unique_guard.scan(builder,final_runtime,units)
  need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and uniqueness["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","native SSA capacity and uniqueness")
  inverse={group:dict(files)for group,files in after.items()};inverse["source82"][MP]=before["source82"][MP]
  relocate(inverse['source82'],spec['relocations'],undo=True)
  for row in reversed(spec["imports"]):
   name=row["owner"];inverse["source82"][name]=replace(inverse["source82"][name],row["after"].encode(),row["before"].encode())
  for row in reversed(spec["functions"]):
   for name in(RP,row["owner"]):inverse["source82"][name]=replace(inverse["source82"][name],row["whole_after"].encode(),row["whole_before"].encode())
  for group in (()if args.native_only else CLIENT_PINS):inverse[group][CLIENT_NAME]=replace(inverse[group][CLIENT_NAME],CLIENT_AFTER,CLIENT_BEFORE)
  need(inverse==before,"complete source82/client28 inverse")
  for group,directory,_ in GROUPS:
   for name,raw in before[group].items():need(read(base/directory/name)==raw and read(output/"candidate"/directory/name)==after[group][name],"all110 final physical readbacks")
  need(read(index_path)==index_raw and read(HERE/"PATCH_SPEC.json")==spec_raw,"unchanged recipe and parent index")
  for name,raw in dependency_raw.items():need(read(HERE.parent/name)==raw,"unchanged source checker dependency")
  index=dict(schema="heptatorch.complex-seed-alias.index.v1",status=STATUS,**expected,unit_count=64,limits=builder.LIMITS,parent_index=dict(path=str(index_path),**pin(index_raw)),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  source_index=put(output/"STATIC_SOURCE_INDEX.json",index)
  report.update(status=STATUS,source_index=source_index,assembly=str(output/"candidate"),counts=expected,limits=builder.LIMITS,changed_functions=sorted(changed),unchanged_functions=len(oldp["definitions"])-len(changed),all110_exact_inverse=True,all64_original14_passed=True,all_native_ssa_passed=True,all_declarations_unique=True,maximum_ssa_slot=ssa["maximum_highest_slot"],before_module_summary=old_summary,after_module_summary=summary,changed_client_files=0 if args.native_only else 2,native_only=args.native_only,changed_source_files=sum(before["source82"][name]!=raw for name,raw in after["source82"].items()),added_existing_function_imports=["bind_alias"],model=model_receipt,native_Owner_validated=False)
 except BaseException as exc:report.update(status="FAIL_COMPLEX_SEED_ALIAS_SOURCE_ONLY",error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()))
 report["finished_time_ns"]=time.time_ns();receipt=put(output/"REPORT.json",report)
 put(output/"HANDOFF.json",dict(status=report["status"],report=receipt,source_index=report.get("source_index"),assembly=report.get("assembly")))
 print(json.dumps(dict(status=report["status"],report=receipt),sort_keys=True));return 0 if report["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
