#!/usr/bin/env python3
"""Reproduce one frozen HIA optimizer candidate from repository-owned inputs."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPOSITORY=HERE.parents[2]
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec);sys.modules[name]=obj;spec.loader.exec_module(obj);return obj
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--compiler",type=Path)
 ap.add_argument("--linker",type=Path)
 ap.add_argument("--oracle48",type=Path)
 ap.add_argument("--oracle8",type=Path)
 ap.add_argument("--beta27",action="store_true")
 ap.add_argument("--oracle-beta27",type=Path)
 a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert HERE.relative_to(REPOSITORY)==Path("tools/current_runtime/optimizer_scalar66_powcompat3811_v1")
 a.beta27=bool(a.beta27 or a.oracle_beta27)
 inputs={};own_lock=json.loads((HERE/"source-lock.json").read_bytes())
 for row in own_lock["files"]:
  path=HERE/row["path"];assert path.resolve().is_relative_to(HERE) and not path.is_symlink()
  raw=path.read_bytes();assert pin(raw)=={k:row[k] for k in ("bytes","sha256")}
  inputs[str(path.resolve())]=pin(raw)
 inputs[str((HERE/"source-lock.json").resolve())]=pin((HERE/"source-lock.json").read_bytes())
 A=module(HERE/"archive_reader.py","portable3811_complete_archive_reader")
 config=json.loads(A.admit(HERE/"candidate.json",None,inputs))
 assert config["schema"]=="heptatorch.portable-optimizer-candidate.v1"
 assert config["partition_units"]==31 and config["products_count"]==66
 assert config["limits"]["image_bytes"]==16777216
 A.admit(HERE/"basis-process.py",config["supervisor"],inputs)
 P=module(HERE/"basis-process.py","portable3811_unchanged_process_supervisor")
 base_package=A.safe(REPOSITORY,config["base_package"]["path"])
 base_lock=json.loads(A.admit(base_package/"source-lock.json",config["base_package"]["source_lock"],inputs))
 base_members={row["path"]:row for row in base_lock["files"]}
 assert len(base_members)==len(base_lock["files"])
 for name in ("unpack_archive.py","recovery/selected-base-parts.json","recovery/selected-base.tar.xz.part00","recovery/selected-base.tar.xz.part01"):
  A.admit(A.safe(base_package,name),base_members[name],inputs)
 source_package,_=A.publication(REPOSITORY,config["source_package"],inputs)
 consumer_package,_=A.publication(REPOSITORY,config["consumer_package"],inputs)
 for path,key in ((a.compiler,"compiler"),(a.linker,"linker")):
  if path is not None:A.admit(path,config[key],inputs)
 for path,key in ((a.oracle48,"public48"),(a.oracle8,"wide8"),(a.oracle_beta27,"beta27")):
  if path is not None:A.admit(path,config["references"][key],inputs)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 phases=[];restorations=[];work=out/"work";work.mkdir();old_umask=os.umask(0o022)
 def phase(name,args):
  folder=out/"phases"/name;folder.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,"-I","-S","-B",*map(str,args)]
  save(folder/"request-intent.json",dict(argv=argv,cwd=str(out),timeout_seconds=1200,supervisor=config["supervisor"]))
  terminal=P.execute(argv,folder,1200,cwd=out);save(folder/"terminal.json",terminal)
  phases.append(dict(name=name,terminal=terminal))
  print(json.dumps(dict(phase=name,exit_code=terminal.get("exit_code"),seconds=terminal.get("elapsed_seconds")),sort_keys=True),flush=True)
  assert terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0,name
  assert not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),name
 try:
  base_index=json.loads(A.admit(base_package/"recovery/selected-base-parts.json",None,inputs));raw=bytearray()
  for row in base_index["parts"]:raw.extend(A.admit(A.safe(base_package,row["path"]),row,inputs))
  assert pin(raw)==base_index["archive"]==config["base_package"]["archive"]
  archive=out/"selected-base.tar.xz";archive.write_bytes(raw);base=out/"restored-base"
  phase("restore-base",[base_package/"unpack_archive.py","--archive",archive,"--output",base])
  manifest=json.loads((base/"archive-manifest.json").read_bytes());assert manifest["files_count"]==len(manifest["files"])==config["base_package"]["files"]
  for row in manifest["files"]:
   path=A.safe(base,row["path"]);A.admit(path,row,inputs);assert stat.S_IMODE(path.stat().st_mode)==row["mode"]
  restorations.append(dict(name="base",verified_and_restored_files=len(manifest["files"]),archive=pin(raw),all_complete_bytes_and_modes_verified=True))
  source_inputs=out/"source-inputs";source_inputs.mkdir()
  restored=A.restore_encoded(source_package,source_inputs,inputs,expected_archive=config["source_package"]["archive"]);restorations.append(dict(name="source",**restored))
  context=dict(source_inputs=str(source_inputs),base=str(base),work=str(work))
  derivation=config["source_generation"];script=A.safe(source_inputs,derivation["script"])
  phase("derive-source",[script,*[value.format_map(context) for value in derivation["args"]]])
  source=work/"source-v2/aggregate.hepta";A.admit(source,config["source"],inputs)
  assert source.read_bytes()==(source_inputs/"source-v2/aggregate.hepta").read_bytes()
  proof=json.loads((work/"source-v2/derivation.json").read_bytes())
  assert proof["functions"]==config["functions"] and proof["unchanged_parent_functions"]==derivation["expected_unchanged_parent_functions"]
  assert all(proof[key] for key in derivation["required_true_fields"])
  prefix_names=("public48-v2/","legacy65-wide8-package-v1/","boundary88-package-v1/")
  exact_names={"inputs/fixed48-reference.json","inputs/fixed65-wide8-reference.json"}
  def select_consumer(name):
   if name.startswith(prefix_names) or name in exact_names:return name
   if name=="build-v2/paired.json":return "inputs/frozen-paired.json"
   return None
  restored=A.restore_encoded(consumer_package,work,inputs,selection=select_consumer,expected_archive=config["consumer_package"]["archive"])
  restorations.append(dict(name="consumers",**restored))
  expected_pair=json.loads((work/"inputs/frozen-paired.json").read_bytes())
  assert expected_pair["source"]==config["source"] and expected_pair["native"]==config["native"]
  if a.beta27:
   restored=A.restore_encoded(HERE/"beta27-inputs",work,inputs,expected_archive=config["optional_beta27"]["archive"])
   assert restored["restored_files"]==config["optional_beta27"]["files"];restorations.append(dict(name="beta27",**restored))
  compiler=(a.compiler or base/"inputs/toolchain/stack-module-compiler").resolve(strict=True)
  linker=(a.linker or base/"inputs/toolchain/stack-linker-session").resolve(strict=True)
  A.admit(compiler,config["compiler"],inputs);A.admit(linker,config["linker"],inputs)
  original=A.admit(source_inputs/"build_candidate.py",config["build_script"],inputs)
  text=original.decode()
  edits=[
   (" a=p.parse_args();",' p.add_argument("--compiler",type=Path,required=True);p.add_argument("--linker",type=Path,required=True)\n a=p.parse_args();'),
   (' compiler=inputs/"toolchain/stack-module-compiler";linker=inputs/"toolchain/stack-linker-session"',' compiler=a.compiler.resolve(strict=True);linker=a.linker.resolve(strict=True)'),
  ]
  records=[]
  for before,after in edits:
   assert text.count(before)==1;text=text.replace(before,after);records.append(dict(before=before,after=after,count=1))
  inverse=text
  for edit in reversed(records):assert inverse.count(edit["after"])==1;inverse=inverse.replace(edit["after"],edit["before"])
  assert inverse.encode()==original;ast.parse(text)
  builder=out/"build-with-explicit-tools.py";builder.write_text(text);A.admit(builder,pin(text.encode()),inputs)
  save(out/"build-wrapper-inverse.json",dict(before=pin(original),after=pin(text.encode()),edits=records,whole_original_inverse=True,only_explicit_tool_arguments_added=True,all_original_build_bounds_preserved=True))
  phase("paired-build",[builder,"--source",source,"--base",base,"--output",work/"build-v2","--compiler",compiler,"--linker",linker])
  pair=json.loads((work/"build-v2/paired.json").read_bytes())
  assert pair["products_count"]==66 and pair["all_products_whole_bytes_and_modes_identical"]
  assert pair["source"]==config["source"] and pair["native"]==config["native"] and pair["projected_source"]==config["projected_source"]
  assert pair["products"]==expected_pair["products"],"every source/object/link/image byte and mode matches frozen qualification"
  assert len(json.loads((work/"build-v2/partition/manifest.json").read_bytes())["units"])==31
  for name in ("native-first","native-second"):
   build=json.loads((work/"build-v2"/name/"build.json").read_bytes())
   assert build["link_exit"]==0 and build["all_inputs_unchanged"] and not build["objects_reused"]
   assert build["limits"]==config["limits"]
  references={
   "public48":(a.oracle48 or work/"inputs/fixed48-reference.json").resolve(strict=True),
   "wide8":(a.oracle8 or work/"inputs/fixed65-wide8-reference.json").resolve(strict=True),
  }
  if a.beta27:references["beta27"]=(a.oracle_beta27 or work/"inputs/fixed-beta27-reference.json").resolve(strict=True)
  for key,path in references.items():A.admit(path,config["references"][key],inputs)
  rows=[]
  for name,package,expected in [
   ("public48","public48-v2",dict(cases=48,cycles=384,snapshots=9312,fields=111744,frames=37536)),
   ("wide8","legacy65-wide8-package-v1",dict(cases=8,cycles=64,snapshots=1552,fields=18624,frames=6252)),
  ]+([("beta27","beta27-package-v1",dict(cases=16,cycles=128,snapshots=3104,fields=37248,frames=12504))] if a.beta27 else []):
   folder=work/package;native=work/(name+"-native");exact=work/(name+"-exact")
   phase(name+"-native",[folder/"run_native.py","--root",work,"--output",native])
   phase(name+"-exact",[folder/"compare_component.py","--native",native,"--reference",references[name],"--output",exact])
   result=json.loads((exact/"report.json").read_bytes())
   assert result["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS" and result["difference_count"]==0
   assert all(result[key]==value for key,value in expected.items())
   assert result["audit"]==dict(process_attempts=0,Torch_import_attempts=0) and len(result["negative_controls"])==3
   rows.append(dict(component=name,**{key:result[key] for key in ("status","cases","cycles","snapshots","fields","frames","words","difference_count","negative_controls","audit")},complete_report=pin((exact/"report.json").read_bytes())))
  folder=work/"boundary88-package-v1";native=work/"boundary88-native";pure=work/"boundary88-pure"
  phase("boundary88-native",[folder/"qualify.py","--binary",work/"build-v2/native-first/heptatorch","--source",source,"--output",native])
  phase("boundary88-pure",[folder/"pure.py","--package",folder,"--native",native,"--output",pure])
  result=json.loads((pure/"report.json").read_bytes())
  assert result["status"]=="PASS_ALL_COMPLETE_NATIVE_BOUNDARY_ASSERTIONS_REPLAYED" and (result["cases"],result["frames"],result["snapshots"])==(88,8976,3064)
  assert result["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
  rows.append(dict(component="boundary88",**{key:result[key] for key in ("status","cases","frames","snapshots","audit")},complete_report=pin((pure/"report.json").read_bytes())))
  for path,want in inputs.items():assert pin(Path(path).read_bytes())==want,path
  report=dict(schema="heptatorch.portable3811.complete-run.v1",status="PASS_COMPLETE_SOURCE_PAIRED_BUILD_AND_FROZEN_REGRESSIONS",candidate=config["name"],repository=str(REPOSITORY),output=str(out),source=config["source"],native=config["native"],projected_source=config["projected_source"],restorations=restorations,paired_products=66,all_frozen_product_bytes_and_modes_reproduced=True,partition_units=31,limits=config["limits"],phases=phases,components=rows,inputs=inputs,all_inputs_unchanged=True,compiler=str(compiler),linker=str(linker),oracles={k:str(v) for k,v in references.items()},beta27_enabled=a.beta27,Torch_resampled=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
  save(out/"report.json",report);print(json.dumps({key:report[key] for key in ("status","candidate","source","native","paired_products","partition_units","beta27_enabled","components")},sort_keys=True),flush=True)
 except BaseException:
  save(out/"failure.json",dict(status="FAIL_PORTABLE_REPRODUCTION",failure=traceback.format_exc(),phases=phases,restorations=restorations,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False))
  raise
 finally:os.umask(old_umask)
if __name__=="__main__":main()
