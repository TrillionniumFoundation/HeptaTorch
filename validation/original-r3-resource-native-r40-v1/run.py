#!/usr/bin/env python3
"""Replay the exact R3 increment against the declared external frozen basis."""
import argparse,copy,json,sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
import frozen_io as f
P=Path(__file__).absolute().parent
def read_json(path,pin=None):return c.parse(c.read(path,pin)[0])
def invoke(out,label,program,input_path,input_pin,index,timeout):
 return phase(out,label,[sys.executable,"-I","-S","-B",P/"invoke_json.py","--program",P/program,"--program-sha256",index["files"][program]["sha256"],"--input",input_path,"--input-sha256",input_pin["sha256"]],timeout)
def phase(out,label,argv,timeout):
 result=c.phase(out,label,argv,timeout);terminal=read_json(Path(result["terminal"]["path"]))
 c.need(terminal["exit_code"]==0 and not terminal["timed_out"]and terminal["stdout_eof"]and terminal["stderr_eof"]and terminal["stderr"]["bytes"]==0,"complete successful phase streams: "+label)
 return result
def request(out,name,body,old,changed):
 inverse=copy.deepcopy(body)
 for k in changed:inverse[k]=copy.deepcopy(old[k])
 c.need(inverse==old and set(body)==set(old),"only explicit execution location and actual receipt/inventory bindings change")
 path=out/(name+".json");pin=c.put(path,c.encoded(body))
 proof=c.put(out/(name+"-inverse.json"),c.encoded(dict(original=old,actual=body,rebound_fields=sorted(changed),whole_original_request_inverse=True,numerical_predicates_changed=False)))
 return path,pin,proof
def main():
 c.guard();ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("basis","compiler","linker","output"):ap.add_argument("--"+name,type=Path,required=True)
 ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
 index=c.index(P,a.inputs_sha256);out=c.direct(a.output);basis=c.direct(a.basis)
 c.need(not out.exists()and out.parent.is_dir()and not out.is_relative_to(basis),"fresh public run outside frozen basis");out.mkdir(mode=0o700)
 report=dict(schema="heptatorch.r3-resource.public-run.r40.v1",status="RUNNING",external_frozen_basis_required=True,basis_git_commit=None,
 all_original18943_inputs_publicly_distributed=False,all_resource7_qualified=False,current35_qualified=False,full_pytorch_rewrite_complete=False,phases=[])
 external_before=None
 try:
  materials=out/"materials"
  report["phases"].append(phase(out,"restore-complete-materials",[sys.executable,"-I","-S","-B",P/"restore_records.py","--archive",P/"materials/ARCHIVE.json","--archive-sha256",index["files"]["materials/ARCHIVE.json"]["sha256"],"--output",materials],900))
  archive=read_json(P/"materials/ARCHIVE.json");restored=read_json(out/"materials-restoration.json")
  c.need(restored["records"]==archive["record_count"]and restored["all_full_bytes_and_nine_fields"],"every selected original source/history/native byte physically restored")
  dependency_index=read_json(materials/"indexes/frozen-external-inputs.json",archive["files"]["indexes/frozen-external-inputs.json"])
  external_before=f.pinned_paths(dependency_index);report["external_dependencies_before"]=c.put(out/"external-inputs-before.json",c.encoded(external_before))
  report["external_dependency_count"]=len(external_before);report["external_dependency_bytes"]=sum(v["bytes"]for v in external_before.values())
  candidate=out/"candidate";inverse=out/"reverse"
  report["phases"].append(phase(out,"source40-and-whole3-forward",[sys.executable,"-I","-S","-B",P/"apply.py","--basis",basis,"--output",candidate,"--report",out/"forward.json","--materials",materials,"--inputs-sha256",a.inputs_sha256],1800))
  forward=read_json(out/"forward.json");c.need(forward["status"]=="PASS_COMPLETE_SOURCE_FORWARD"and forward["input_files"]==18903 and forward["output_files"]==18943,"complete original frozen basis forward")
  report["phases"].append(phase(out,"source40-and-whole3-reverse",[sys.executable,"-I","-S","-B",P/"apply.py","--basis",candidate,"--output",inverse,"--report",out/"reverse.json","--materials",materials,"--inputs-sha256",a.inputs_sha256,"--reverse"],1800))
  reverse=read_json(out/"reverse.json");c.need(reverse["status"]=="PASS_COMPLETE_SOURCE_REVERSE"and reverse["input_files"]==18943 and reverse["output_files"]==18903,"entire original source basis restored")
  native_source=materials/"native-source"
  report["phases"].append(phase(out,"original-source-domain-and-six-controls",[sys.executable,"-I","-S","-B",P/"source/domain/run.py","--runtime",native_source/"tools/current_runtime/source/runtime.hepta","--output",out/"source-domain","--inputs-sha256","1baa9a30eb07d3b3d05d63d81b655a625b54c3af55129a3364db152f9831efad"],600))
  domain=read_json(out/"source-domain/REPORT.json")
  c.need(domain["status"]=="PASS_R3_ORIGINAL_ALLOCATION_SOURCE_DOMAIN"and domain["native_executed"]is False and len(domain["negative_controls"])==6 and all(x["rejected"]for x in domain["negative_controls"]),"original source admission and complete original six source mutations")
  old_cold=read_json(P/"original/cold_request.json");raw,histpin=c.read(P/"original/historical-build.json");historical=c.parse(raw)
  native_index=read_json(materials/"indexes/native-source.json",archive["files"]["indexes/native-source.json"]);f.exact(f.inventory(native_source),native_index)
  compiler=c.direct(a.compiler);linker=c.direct(a.linker)
  f.stable(compiler,historical["inputs"][old_cold["compiler"]]);f.stable(linker,historical["inputs"][old_cold["linker"]])
  changes=[(old_cold["source_repository"],str(native_source)),(old_cold["compiler"],str(compiler)),(old_cold["linker"],str(linker))]
  history=raw;edits=[]
  for old,new in changes:
   if old==new:continue
   before=old.encode();after=new.encode();count=history.count(before);c.need(count>0 and after not in history,"exact fresh input spelling replacement")
   history=history.replace(before,after);edits.append(dict(before=old,after=new,count=count))
  undone=history
  for edit in reversed(edits):
   before=edit["before"].encode();after=edit["after"].encode();c.need(undone.count(after)==edit["count"],"one complete path occurrence population");undone=undone.replace(after,before)
  c.need(undone==raw,"whole original historical cold receipt inverse")
  rebound=c.parse(history);expected={}
  for name,pin in historical["inputs"].items():
   renamed=name
   for old,new in changes:renamed=renamed.replace(old,new)
   c.need(renamed not in expected,"unique original source input correspondence");expected[renamed]=pin
  c.need(rebound["inputs"]==expected and len(expected)==48,"all original source/toolchain inputs retain byte pins")
  history_path=out/"original-build-path-rebound.json";history_pin=c.put(history_path,history)
  report["cold_history_path_inverse"]=c.put(out/"original-build-path-inverse.json",c.encoded(dict(original=histpin,derived=history_pin,edits=edits,whole_original_byte_inverse=True,source_pins_unchanged=True)))
  coldq=copy.deepcopy(old_cold);coldq.update(output=str(out/"cold"),historical_build={k:v for k,v in history_pin.items()if k in("path","bytes","sha256")},source_repository=str(native_source),supervisor=str(candidate/"tests/current_runtime_process.py"),compiler=str(compiler),linker=str(linker))
  cold_path,cold_pin,cold_inverse=request(out,"cold-request",coldq,old_cold,("output","historical_build","source_repository","supervisor","compiler","linker"));report["cold_request_inverse"]=cold_inverse
  report["phases"].append(invoke(out,"original-42-compiles-and-one-link","original/cold_controller.py",cold_path,cold_pin,index,3300))
  cold=read_json(out/"cold/REPORT.json");c.need(cold["status"]=="PASS_ORIGINAL_R3_EXACT_COLD_REBUILD"and cold["native_compiler_processes"]==42 and cold["native_link_processes"]==1 and cold["complete_object_outputs_unchanged"],"complete exact original cold build")
  build_path=Path(cold["build_receipt"]["path"]);build_raw,build_pin=c.read(build_path,cold["build_receipt"]);build=c.parse(build_raw)
  c.need(build["native_sha256"]=="8c624412fcb8d3569bea5393631078f6a2e5f513ea1c7ab6dcd730f87104bc22"and build["source_sha256"]=="891aff8766f2bf9d65f8db2fd2fc09a1013a2b74b34c18cff93b007e8d504782"and len(build["units"])==42 and len(build["processes"])==43,"exact original source/native/42-unit identity")
  old_native=read_json(P/"original/native_request.json");inv_path=Path(forward["output_inventory"]["path"]);_,inv_pin=c.read(inv_path,forward["output_inventory"])
  observed=f.inventory(candidate);c.need(observed==read_json(inv_path),"actual new candidate complete physical inventory remains stable")
  nativeq=copy.deepcopy(old_native);nativeq.update(repository=str(candidate),build=str(build_path.parent),build_bytes=build_pin["bytes"],build_sha256=build_pin["sha256"],inventory={k:v for k,v in inv_pin.items()if k in("path","bytes","sha256","physical")},output=str(out/"native"))
  np,nip,niproof=request(out,"native-request",nativeq,old_native,("repository","build","build_bytes","build_sha256","inventory","output"));report["native_request_inverse"]=niproof
  report["phases"].append(invoke(out,"original-r3-all-three-and-independent-qualifier","original/native_controller.py",np,nip,index,2400))
  native=read_json(out/"native/REPORT.json")
  c.need(native["status"]=="PASS_ORIGINAL_R3_NATIVE_AND_INDEPENDENT_QUALIFIER"and native["native_executed"]is True and native["cases"]==3 and native["frames"]==112 and native["checks"]==241 and native["OOM_limit_restored"]is True,"all original native resource recipes and exact denominator")
  c.need(native["all18943_source_files_and_nine_fields_unchanged"]and native["all_actual_build_bytes_and_nine_fields_unchanged"]and native["original_recipe_and_numeric_thresholds_unchanged"]and native["original_source_budget_unchanged"],"whole original native/source/owner obligations and fences")
  original_qualifier=read_json(Path(native["original_qualifier_report"]["path"]),native["original_qualifier_report"])
  c.need(original_qualifier["status"]=="PASS_SELECTED_RESOURCES"and original_qualifier["selected_suites"]==["r3"]and len(original_qualifier["suites"])==1 and not original_qualifier["failures"],"no unrelated suite credit")
  physical=original_qualifier["suites"][0]["physical_original_domain"];c.need(physical["status"]=="PASS_COMPLETE_RESOURCE_ORIGINAL_RAW_DOMAIN"and physical["native_executed"]is True,"independent complete actual owner domain")
  report.update(status="PASS_PUBLIC_R3_FROZEN_BASIS_SOURCE_AND_NATIVE",native_executed=True,cases=3,frames=112,checks=241,full_source_basis_forward_reverse=True,source_basis_files=18903,source_target_files=18943,added_source_files=40,changed_whole_source_files=3,
   exact_original43_cold_processes=True,all42_objects_and_original8c_image_exact=True,build_receipt=build_pin,source_forward=c.read(out/"forward.json")[1],source_reverse=c.read(out/"reverse.json")[1],source_domain=c.read(out/"source-domain/REPORT.json")[1],
   cold_report=c.read(out/"cold/REPORT.json")[1],native_report=c.read(out/"native/REPORT.json")[1],original_qualifier_report=native["original_qualifier_report"],original_native_report=native["native_report"],
   physical_original_domain=physical,all_original_numeric_owner_wire_recovery_predicates_retained=True,restored_material_records=archive["record_count"],
   original_native_controller_sha256=index["files"]["original/native_controller.py"]["sha256"],original_cold_controller_sha256=index["files"]["original/cold_controller.py"]["sha256"],whole_original_controllers_byte_identical=True)
 except BaseException as e:report.update(status="FAIL_PUBLIC_R3_FROZEN_BASIS",error=repr(e),traceback=traceback.format_exc())
 finally:
  try:
   if external_before is not None:
    after=f.pinned_paths(dependency_index);report["external_dependencies_after"]=c.put(out/"external-inputs-after.json",c.encoded(after));c.need(after==external_before,"all static historical external dependencies and nine fields unchanged")
    report["all_external_dependency_bytes_and_nine_fields_unchanged"]=True
   c.unchanged();report["all_public_inputs_and_nine_fields_unchanged"]=True
  except BaseException as e:report.update(status="FAIL_PUBLIC_R3_FROZEN_BASIS",fence_error=repr(e),fence_traceback=traceback.format_exc())
  report["complete_public_phase_terminals"]={p.parent.name:c.parse(p.read_bytes())for p in sorted((out/"phases").glob("*/terminal.json"))}
 pin=c.put(out/"REPORT.json",c.encoded(report))
 print(c.encoded(dict(status=report["status"],cases=report.get("cases"),frames=report.get("frames"),checks=report.get("checks"),error=report.get("error"),fence_error=report.get("fence_error"),report=pin)).decode(),end="",flush=True)
 return 0 if report["status"]=="PASS_PUBLIC_R3_FROZEN_BASIS_SOURCE_AND_NATIVE"else 1
if __name__=="__main__":raise SystemExit(main())
