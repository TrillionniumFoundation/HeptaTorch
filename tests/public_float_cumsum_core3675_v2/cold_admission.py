"""Read every paired product, original process and resource record before ordinary I/O."""
import contextlib,io,json,stat,struct
from pathlib import Path
import common
from common import need,pin
PARENT=dict(bytes=11610531,sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15")
CANDIDATE=dict(bytes=11825347,sha256=common.SOURCE)
PACKAGE_MANIFEST=dict(bytes=14333,sha256="8beb00eba97af3ec66fe53e45805027258f6f404d7e391fd26244bedb431a656")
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
 need(manifest["source"]==CANDIDATE and manifest["production_parent"]==PARENT and manifest["functions"]==3675 and len(manifest["files"])==86,"entire fixed production package")
 for name,want in manifest["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts,"relative frozen source")
  inputs.bind(package/name,want)
 verifier=common.module(package/"verify_build.py",inputs.bind(package/"verify_build.py"),"public_cumsum_full_builder_inverse")
 original_stdout=io.StringIO()
 with contextlib.redirect_stdout(original_stdout):verifier.main()
 inverse_proof=json.loads(original_stdout.getvalue())
 successor_inverse=inverse_proof
 need(successor_inverse["status"]=="PASS_COMPLETE_CORE3675_BUILD_SOURCE_ONLY" and successor_inverse["source_files"]==87 and successor_inverse["total_build_inverses"]==8 and len(successor_inverse["new_complete_inverses"])==2 and all(x["complete_inverse"] for x in successor_inverse["new_complete_inverses"]) and successor_inverse["all_eight_frozen_builders_unchanged"] and successor_inverse["whole_original_limits_and_terminal_predicates_unchanged"] and successor_inverse["whole_original_supervisor_and_resource_unchanged"] and successor_inverse["all_inputs_unchanged"] and not successor_inverse["compiler_executed"] and not successor_inverse["linker_executed"] and not successor_inverse["runtime_executed"],"all eight complete production builder inverses and original predicates")
 inverse_proof=successor_inverse["complete_original_six_inverse_report"]
 need(inverse_proof["status"]=="PASS_COMPLETE_ORIGINAL_BUILD_AND_RESOURCE_INVERSES" and len(inverse_proof["records"])==6 and inverse_proof["original_limits_and_failure_predicates_unchanged"],"every original whole build/resource inverse executed")
 compiler=common.module(package/"compose.py",inputs.bind(package/"compose.py"),"public_cumsum_admission_compose")
 generated,source_proof=compiler.compose(parent)
 need(pin(generated)==CANDIDATE and pin(inputs.bind(parent))==PARENT,"entire parent and candidate source")
 outer=json.loads(inputs.bind(root/"report.json"));build=root/"build"
 need(outer["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY" and outer["functions"]==3675 and outer["source"]==CANDIDATE and outer["native"]==expected_native and outer["whole_3675_runtime_built"] and outer["all_inputs_unchanged"] and outer["all_original_resource_limits_preserved"] and outer["whole_original_resource_implementation_unchanged"] and outer["whole_original_supervisor_unchanged"] and not outer["HIA_native_executed"] and not outer["combined_public_APIs_qualified"],"complete actual paired resource producer outcome")
 clean(outer["process"],3600);streams(root/"control",outer["process"],inputs)
 need(json.loads(inputs.bind(root/"control/terminal.json"))==outer["process"],"complete original outer terminal")
 paired_raw=inputs.bind(build/"report.json",outer["paired_report"])
 paired=json.loads(paired_raw)
 need(paired["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY" and paired["functions"]==3675 and paired["source"]==CANDIDATE and paired["native"]==expected_native and paired["complete_products_identical"] and paired["native_limits_unchanged"] and paired["inputs_unchanged"] and paired["whole_3675_runtime_built"] and not paired["HIA_native_executed"] and not paired["combined_public_APIs_qualified"],"entire complete paired build")
 need(inputs.bind(build/"source/aggregate.hepta")==generated and json.loads(inputs.bind(build/"source/source-admission.json"))==source_proof,"full actual source regeneration and all source predicates")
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
 need(part["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and part["source_sha256"]==common.SOURCE and part["units_planned"]==paired["units"] and 0<paired["units"]<=64,"actual full source partition")
 for name,want in lock["builder_pins"].items():inputs.bind(build/"builder"/name,want)
 capacity_path=package/"basis-core3670/partition.py"
 planner=common.module(capacity_path,inputs.bind(capacity_path),"public_cumsum_full_capacity_planner")
 legacy_path=package/"basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
 legacy_raw=inputs.bind(legacy_path)
 legacy=common.module(legacy_path,legacy_raw,"public_cumsum_full_original_partition")
 derived_partition,partition_inverse=planner.derive(legacy_raw)
 need(partition_inverse==json.loads(inputs.bind(package/"basis-core3670/partition-inverse.json")) and partition_inverse==successor_inverse["complete_original_partition_inverse"] and partition_inverse["complete_original_file_inverse"] and partition_inverse["all_original_limits_preserved"] and partition_inverse["linker_patch_capacity_unchanged"]==32768,"whole original partition inverse with its exact original capacity")
 support=build/"builder/tools/current_runtime/integrated_is_set_to1317_v1"
 planned,capacity=planner.pack(generated,inputs.bind(support/"rng03.hepta"),inputs.bind(support/"owners.hepta"),"combinedcore3675",legacy.build,legacy.partition)
 capacity["complete_original_partition_source_inverse"]=True
 capacity["partition_derivation"]=partition_inverse
 capacity_raw=legacy.build.json_bytes(capacity)
 capacity=json.loads(capacity_raw)
 need(legacy.build.json_bytes(capacity)==capacity_raw,"complete original partition JSON writer round-trip")
 need(capacity==part["partition_capacity"] and capacity["source"]==CANDIDATE and capacity["functions"]==3675 and capacity["external_call_sites"]<=32768 and capacity["global_patch_capacity"]==32768 and capacity["all_original_unit_limits_preserved"] and capacity["all_complete_function_bodies_unchanged"] and capacity["whole_aggregate_bytes_unchanged"] and capacity["original_topological_order_unchanged"] and capacity["unchanged_support_sources"] and not capacity["numerical_qualification_granted"],"complete deterministic source packing reproduced under every original limit")
 wrapper_path=build/"builder/tools/current_runtime/linker_image16_v1/portable.py"
 wrapper=common.module(wrapper_path,inputs.bind(wrapper_path),"public_cumsum_original_image16_builder")
 B,derived_builder,native_builder_inverse=wrapper.module()
 need(common.sha(derived_builder)==native_builder_inverse["derived_sha256"] and native_builder_inverse["complete_original_source_inverse"] and native_builder_inverse["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"],"entire original actual image16/input32 builder inverse")
 full_manifest=json.loads(inputs.bind(partition/"manifest.json"),object_pairs_hook=B.unique_object)
 runtime,units,summary=B.check_sources(full_manifest,partition,inputs.bind)
 need(runtime==generated and summary["functions"]==3675 and summary["units_planned"]==paired["units"],"whole unchanged original partition reader")
 need([(entry["name"],source) for entry,source,parsed in units]==planned,"all complete emitted units equal the reproduced capacity plan")
 all_products=[];native_reports=[]
 for label in ("native-first","native-second"):
  directory=build/label;raw=inputs.bind(directory/"build.json",paired["builds"][label]["report"]);r=json.loads(raw)
  native=inputs.bind(directory/"heptatorch",expected_native)
  need(r["status"]=="PASS_NATIVE_BUILD_ONLY" and r["source_sha256"]==common.SOURCE and r["functions"]==3675 and r["native_sha256"]==expected_native["sha256"] and r["native_bytes"]==expected_native["bytes"] and not r["objects_reused"] and r["all_inputs_unchanged"] and r["units_planned"]==len(units)==paired["units"],"fresh complete actual native build")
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
 return binary,dict(status="PASS_COMPLETE_CORE3675_PAIRED_COLD_READBACK",source=CANDIDATE,native=expected_native,functions=3675,units=paired["units"],products=len(all_products[0]),native_reports=native_reports,paired_report=pin(paired_raw),source_report=pin(inputs.bind(build/"source/source-admission.json")),resource_report=outer["resource_report"],all_source_and_process_and_product_predicates=True,numerical_qualification=False)
