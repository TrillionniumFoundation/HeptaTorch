"""Read every paired product, original process and resource record before ordinary I/O."""
import contextlib,io,json,stat,struct
from pathlib import Path
import common
from common import need,pin
PARENT=dict(bytes=11610531,sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
CANDIDATE=dict(bytes=11958990,sha256=common.SOURCE)
PACKAGE_MANIFEST=dict(bytes=3635,sha256="225c5bc7e56e324168f20d3c53a54f760edde92d0625479678d2744e3aa6f25e")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def clean(row,timeout):
 need(row.get("started") is True and row.get("exit_code")==0 and row.get("stdout_EOF") is True and row.get("stderr_EOF") is True and row.get("stderr_bytes")==0 and not any(row.get(k) for k in BAD),"complete original process with dual EOF and clean terminal")
 need(row.get("timeout_seconds")==timeout,"unchanged original process timeout")
def streams(folder,row,inputs):
 for kind in ("stdout","stderr"):
  data=inputs.bind(folder/("runner."+kind))
  need(pin(data)==dict(bytes=row[kind+"_bytes"],sha256=row[kind+"_sha256"]),"every complete original phase stream")
def inventory(root,inputs):
 result={}
 for path in sorted(root.rglob("*")):
  need(not path.is_symlink(),"ordinary complete product")
  if path.is_dir():continue
  raw=inputs.bind(path)
  if path.name!="build.json":result[path.relative_to(root).as_posix()]={**pin(raw),"mode":stat.S_IMODE(path.stat().st_mode)}
 return result
def admit(package,root,parent,expected_native,inputs):
 package=Path(package).resolve(strict=True);root=Path(root).resolve(strict=True);parent=Path(parent).resolve(strict=True)
 manifest=json.loads(inputs.bind(package/"native-source-manifest.json",PACKAGE_MANIFEST))
 need(manifest["source"]==CANDIDATE and manifest["production_parent"]==PARENT and manifest["functions"]==3710 and len(manifest["files"])==19,"entire fixed production package")
 for name,want in manifest["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts,"relative frozen source")
  inputs.bind(package/name,want)
 S=common.module(package/"source_admission.py",inputs.bind(package/"source_admission.py"),"inspection_complete_physical_source")
 S.closed(package,inputs.bind,"native-source-manifest.json",PACKAGE_MANIFEST,20)
 build=root/"build"
 source_request=json.loads(inputs.bind(build/"processes/source/request.json"))
 argv=source_request["argv"]
 need(len(argv)==11 and argv[1:4]==["-I","-S","-B"] and Path(argv[4])==package/"source-package/compose.py",
      "entire actual versioned source phase invocation")
 flags=dict(zip(argv[5::2],argv[6::2],strict=True))
 need(set(flags)=={"--parent-output","--parent-native","--output"} and Path(flags["--output"])==build/"source",
      "exact actual source flag set and output root")
 parent_output=Path(flags["--parent-output"]);parent_native=Path(flags["--parent-native"])
 args,parent_request=S.check_arguments(parent_output,parent_native,inputs.bind)
 need(Path(args["--parent"])==parent and pin(inputs.bind(parent))==PARENT,"actual original Saved3595 parent argument")
 vflags={"basis-native":args["--basis-package"],"adam-native":Path("/tmp/HeptaTorch-adam-default-step3695-native-H-v1/package"),
         "common-native":args["--common-package"],"adam-package":args["--adam-package"],"mse-package":args["--mse-package"],
         "patch-package":args["--patch-package"],"parent":parent,"actual-parent":args["--actual-parent"],
         "actual-common":args["--actual-common"],"parent-output":parent_output,"parent-native":parent_native,"source-output":build/"source"}
 verifier=common.module(package/"verify_build.py",inputs.bind(package/"verify_build.py"),"inspection_all_original_build_inverses")
 original_stdout=io.StringIO()
 with contextlib.redirect_stdout(original_stdout):
  inverse_proof=verifier.main([item for name,value in vflags.items() for item in ("--"+name,str(value))])
 need(json.loads(original_stdout.getvalue())==inverse_proof and inverse_proof["status"]=="PASS_COMPLETE_VERSIONED_INSPECTION3710_BUILD_SOURCE_ONLY" and
      inverse_proof["source_files"]==20 and inverse_proof["source_component_files"]==10 and inverse_proof["total_build_inverses"]==18 and
      inverse_proof["original_parent_native_source_files"]==15 and inverse_proof["original_common_native_source_files"]==16 and
      inverse_proof["original_Adam_native_source_files"]==22 and inverse_proof["original_native_source_files"]==364 and
      len(inverse_proof["source_proof_corruption_controls"])==15 and len(inverse_proof["closed_directory_and_mode_controls"])==2 and
      inverse_proof["all_inputs_unchanged"] and inverse_proof["all_source_modes_preserved"] and
      inverse_proof["original1200s_phase_implementation_unchanged"] and inverse_proof["original3600s_resource_profile_unchanged"] and
      inverse_proof["whole_original_supervisor_and_resource_unchanged"] and inverse_proof["all_original_limits_and_terminal_predicates_unchanged"] and
      inverse_proof["original3675_builder_gate_still_required"],"all complete current and inherited builder gates")
 inherited,physical=S.admit(build/"source",package/"source-package",parent_output,parent_native,inputs.bind)
 physical_raw=inputs.bind(build/"complete-source-admission.json")
 need(json.loads(physical_raw)==physical and physical==inverse_proof["complete_physical_source_admission"] and
      inherited["status"]=="PASS_COMPLETE_CORE3675_SOURCE_ONLY" and inherited["source"]==S.COMMON,
      "entire actual original source chain and physical ledger")
 source_proof=json.loads(inputs.bind(build/"source/source-admission.json"))
 generated=inputs.bind(build/"source/aggregate.hepta",CANDIDATE)
 need(physical["source"]==CANDIDATE and source_proof["source"]==CANDIDATE and
      len(source_proof["all_seventeen_direct_whole_source_inverses"])==17,
      "whole actual source, all17 physical ancestor inverses and exact candidate identity")
 outer=json.loads(inputs.bind(root/"report.json"));build=root/"build"
 need(outer["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY" and outer["functions"]==3710 and outer["source"]==CANDIDATE and outer["native"]==expected_native and outer["whole_3710_runtime_built"] and outer["all_inputs_unchanged"] and outer["all_original_resource_limits_preserved"] and outer["whole_original_resource_implementation_unchanged"] and outer["whole_original_supervisor_unchanged"] and not outer["HIA_native_executed"] and not outer["combined_public_APIs_qualified"],"complete actual paired resource producer outcome")
 clean(outer["process"],3600);streams(root/"control",outer["process"],inputs)
 need(json.loads(inputs.bind(root/"control/terminal.json"))==outer["process"],"complete original outer terminal")
 paired_raw=inputs.bind(build/"report.json",outer["paired_report"])
 paired=json.loads(paired_raw)
 need(paired["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY" and paired["functions"]==3710 and paired["source"]==CANDIDATE and paired["native"]==expected_native and paired["complete_products_identical"] and paired["native_limits_unchanged"] and paired["inputs_unchanged"] and paired["whole_3710_runtime_built"] and not paired["HIA_native_executed"] and not paired["combined_public_APIs_qualified"],"entire complete paired build")
 need(inputs.bind(build/"source/aggregate.hepta")==generated and json.loads(inputs.bind(build/"source/source-admission.json"))==source_proof and
      paired["complete_source_admission"]==pin(physical_raw),"full actual source regeneration and all source predicates")
 need([x["phase"] for x in paired["processes"]]==["source","partition","native-first","native-second"],"all four original build phases")
 for phase in paired["processes"]:
  folder=build/"processes"/phase["phase"];terminal=phase["terminal"]
  clean(terminal,1200);streams(folder,terminal,inputs)
  need(json.loads(inputs.bind(folder/"terminal.json"))==terminal,"full phase terminal")
  request=json.loads(inputs.bind(folder/"request.json"))
  need(request["timeout_seconds"]==1200 and request["cwd"]==str(build) and request["argv"][1:4]==["-I","-S","-B"],"actual isolated original phase request")
 lock=json.loads(inputs.bind(package/"native-builder-lock.json"))
 for path,want in paired["inputs"].items():inputs.bind(path,want)
 complete_inputs=json.loads(inputs.bind(root/"complete-inputs.json"))
 need(len(complete_inputs)==outer["complete_input_count"],"complete sampled input census")
 for path,want in complete_inputs.items():inputs.bind(path,want)
 partition=build/"partition";part=json.loads(inputs.bind(partition/"partition.json"))
 need(part["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and part["source_sha256"]==common.SOURCE and part["units_planned"]==paired["units"] and paired["units"]==32 and paired["units"]<=64,"actual full source partition")
 old=S.legacy(parent_native,inputs.bind);original_common=old.legacy(args["--common-package"],inputs.bind)
 original_common.capacity(part,CANDIDATE,3710)
 need(part["partition_capacity"]["external_call_sites"]<=32768,"complete original global link capacity")
 for name,want in lock["builder_pins"].items():inputs.bind(build/"builder"/name,want)
 wrapper_path=build/"builder/tools/current_runtime/linker_image16_v1/portable.py"
 wrapper=common.module(wrapper_path,inputs.bind(wrapper_path),"public_cumsum_original_image16_builder")
 B,derived_builder,native_builder_inverse=wrapper.module()
 need(common.sha(derived_builder)==native_builder_inverse["derived_sha256"] and native_builder_inverse["complete_original_source_inverse"] and native_builder_inverse["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"],"entire original actual image16/input32 builder inverse")
 full_manifest=json.loads(inputs.bind(partition/"manifest.json"),object_pairs_hook=B.unique_object)
 runtime,units,summary=B.check_sources(full_manifest,partition,inputs.bind)
 need(runtime==generated and summary["functions"]==3710 and summary["units_planned"]==paired["units"],"whole unchanged original partition reader")
 all_products=[];native_reports=[]
 for label in ("native-first","native-second"):
  directory=build/label;raw=inputs.bind(directory/"build.json",paired["builds"][label]["report"]);r=json.loads(raw)
  native=inputs.bind(directory/"heptatorch",expected_native)
  need(r["status"]=="PASS_NATIVE_BUILD_ONLY" and r["source_sha256"]==common.SOURCE and r["functions"]==3710 and r["native_sha256"]==expected_native["sha256"] and r["native_bytes"]==expected_native["bytes"] and not r["objects_reused"] and r["all_inputs_unchanged"] and r["units_planned"]==len(units)==paired["units"],"fresh complete actual native build")
  need(r["limits"]["image_bytes"]==16777216 and r["limits"]["objects"]==64 and r["limits"]["instructions"]==8192 and r["limits"]["functions"]==256 and r["limits"]["stack_bytes"]==8388608,"all original native limits")
  need(r["compiler_sha256"]==lock["tool_pins"]["compiler"]["sha256"] and r["linker_sha256"]==lock["tool_pins"]["linker"]["sha256"] and r["linker_image16_derivation"]["complete_original_source_inverse"],"original toolchain and whole builder inverse")
  need(not r["result_executable_executed"] and not r["torch_executed"] and r["link_exit"]==0 and len(r["processes"])==len(units)+1,"all compile/link processes only")
  for path,want in r["inputs"].items():inputs.bind(path,want)
  need(r["limits"]==B.LIMITS and r["linker_image16_derivation"]==native_builder_inverse,"all original actual input32/image16 limit fields and whole builder inverse")
  inspectors=[path for path in r["inputs"] if Path(path).parts[-3:]==("tools","stack_budget","inspect_stack.py")]
  need(len(inspectors)==1 and r["stack_inspector_sha256"]==B.INSPECTOR,"unique original stack inspector")
  inspector=common.module(inspectors[0],inputs.bind(inspectors[0],B.INSPECTOR),"public_cumsum_original_stack_inspector")
  views=[];objects=[]
  wanted={"heptatorch","runtime.hepta","manifest.json","link.request.bin","link.stderr","toolchain/stack-module-compiler","toolchain/stack-linker-session"}
  need(len(r["units"])==len(units),"entire original unit count")
  for (entry,source,parsed),row,process in zip(units,r["units"],r["processes"][:-1],strict=True):
   name=entry["name"];obj=inputs.bind(directory/(name+".o"))
   need(row["name"]==process["name"]==name and inputs.bind(directory/(name+".hepta"))==source,"whole unit source and exact process order")
   need(row["source_sha256"]==common.sha(source) and row["object_sha256"]==common.sha(obj) and row["object_bytes"]==len(obj) and all(row[k]==parsed[k] for k in ("functions","blocks","instructions")) and row["compiler_exit"]==0 and row["compiler_stderr_bytes"]==0,"all compiled unit fields")
   need(len(obj)<=r["limits"]["object_bytes"] and obj[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62,"every bounded actual x86-64 relocatable object")
   if "expected_object_sha256" in entry:need(common.sha(obj)==entry["expected_object_sha256"],"original expected object identity")
   views.append(inspector.inspect(source,obj));objects.append(obj)
   wanted.update(name+suffix for suffix in (".hepta",".o",".stderr"))
   need(process["input_sha256"]==common.sha(source) and process["input_bytes"]==len(source),"complete compiler input")
   need(process["stdout_bytes"]==len(obj) and process["stdout_sha256"]==common.sha(obj),"complete compiler stdout")
  for process in r["processes"]:
   need(process["started"] and process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"]==0 and not process.get("timed_out"),"original every compiler/linker terminal")
   err=inputs.bind(directory/(process["name"]+".stderr"))
   need(pin(err)==dict(bytes=0,sha256=process["stderr_sha256"]),"every actual empty native stderr")
  budget=inspector.longest(views)
  need(budget["maximum_path_bytes"]<=r["limits"]["stack_path_bytes"] and {k:v for k,v in budget.items() if k!="per_function_path_bytes"}==r["stack"],"entire original actual stack budget recalculated")
  link=r["processes"][-1];request=inputs.bind(directory/"link.request.bin")
  exact_request=b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
  need(request==exact_request and len(request)<=r["limits"]["link_bytes"] and len(native)<=r["limits"]["image_bytes"],"entire original linker request and all byte limits")
  need(link["name"]=="link" and pin(request)==dict(bytes=link["input_bytes"],sha256=link["input_sha256"]) and pin(native)==dict(bytes=link["stdout_bytes"],sha256=link["stdout_sha256"]),"whole actual linker input and output")
  need(native[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",native,16)[0]==2 and struct.unpack_from("<H",native,18)[0]==62,"actual complete x86-64 executable")
  actual=inventory(directory,inputs)
  need(set(actual)==wanted and actual==json.loads(inputs.bind(build/(label+"-products.json"))) and len(actual)==paired["builds"][label]["products"],"every complete native product and mode")
  need(inputs.bind(directory/"runtime.hepta")==generated and json.loads(inputs.bind(directory/"manifest.json"))==full_manifest,"complete emitted source and manifest")
  for key,name in (("compiler","stack-module-compiler"),("linker","stack-linker-session")):inputs.bind(directory/"toolchain"/name,lock["tool_pins"][key])
  all_products.append(actual);native_reports.append(pin(raw))
 need(all_products[0]==all_products[1],"all products from both actual builds are identical")
 resources=json.loads(inputs.bind(root/"control/resource-report.json",outer["resource_report"]))
 resource=common.module(package/"resource_build.py",inputs.bind(package/"resource_build.py"),"public_cumsum_resource_profile")
 limits=resource.LIMITS
 need(resources["profile"]==limits and resources["sample_count"]==outer["sample_count"] and resources["sample_count"]>0 and resources["final_resource_violation"] is None and resources["actual_process_resource_violation"] is None,"complete unchanged sampled resource profile")
 need(resources["minima"]["disk_free_bytes"]>=limits["disk_reserve_bytes"] and resources["minima"]["memory_available_bytes"]>=limits["memory_reserve_bytes"] and max(resources["peaks"]["group_logical_bytes"],resources["peaks"]["group_allocated_bytes"])<limits["stop_before_group_bytes"],"original sampled minima and maxima")
 inverse=resources["complete_original_process_inverse"]
 need(inverse["complete_original_file_inverse"] and inverse["original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"],"whole original resource process inverse")
 sampler=common.module(root/"sampler-repository/tools/ci/common2699_original_groups_v1/resource.py",inputs.bind(root/"sampler-repository/tools/ci/common2699_original_groups_v1/resource.py",resource.RESOURCE),"public_cumsum_original_resource")
 initial=json.loads(inputs.bind(root/"resource-start.json"))
 need(initial["profile"]==limits and sampler.violation(initial["actual"],limits,startup=True) is None and sampler.violation(outer["final_resource"],limits) is None,"all original startup and final resource guards")
 binary=build/"native-first/heptatorch"
 return binary,dict(status="PASS_COMPLETE_INSPECTION_PAIRED_COLD_READBACK",source=CANDIDATE,native=expected_native,functions=3710,units=paired["units"],products=len(all_products[0]),native_reports=native_reports,paired_report=pin(paired_raw),source_report=pin(inputs.bind(build/"source/source-admission.json")),resource_report=outer["resource_report"],all_source_and_process_and_product_predicates=True,complete_builder_verifier=inverse_proof,complete_physical_admission=physical,
  complete_source_phase_request=source_request,original17_whole_source_inverses=True,original18_build_inverses=True,
  original14_qualification=False,Owner_qualification=False,full35_qualification=False,numerical_qualification=False)
