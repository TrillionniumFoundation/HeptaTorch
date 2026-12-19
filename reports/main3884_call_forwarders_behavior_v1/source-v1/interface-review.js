function reviewMain3908Original48Interfaces(I,R,U){
"use strict";
const id=s=>U.identity(s),checks=[];
const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
const same=(a,b)=>canon(a)===canon(b);
function check(x,m){if(!x)throw Error(m);checks.push({label:m,ok:true});}
const A=R.complete_files,N=I.complete_stage1_input.complete_native_files,C=JSON.parse(A["contract.json"]),n=JSON.parse(I.complete_current_native_contract),sub=JSON.parse(A["original16/contract.json"]);
function definition(raw,name){const re=new RegExp("^def "+name+"\\(([^\\n]*)\\):","m"),m=raw.match(re);check(m!==null,"complete existing function "+name);return m[1].replace(/\s/g,"");}
for(const [file,name,args]of [
 ["source.py","originals","inputs,base,contract"],["source.py","fixed_plan","inputs,contract"],
 ["source.py","bind","admission,base,contract"],["source.py","check_partition","directory,contract,proof,candidate"],
 ["cold.py","check_native_arguments","output,report,contract"],["run.py","command","phase,root,base,upstream,contract"],
 ["relocations.py","readback","directory,contract,plan,original_report,expected"]]){
 check(definition(N[file],name)===args,"exact native argument interface "+file+"/"+name);
}
const mathRows=[
 ["current_build['runtime_compiler_linker_children']==128","current_build['runtime_compiler_linker_children']==130"],
 ["len(current_build['compared_files'])==130","len(current_build['compared_files'])==132"],
 ["paired_units=63,paired_products=130,compiler_link_processes=128","paired_units=64,paired_products=132,compiler_link_processes=130"]];
let compare=A["original16/compare.py"];
for(const [before,after]of mathRows){check(compare.split(after).length===2&&!compare.includes(before),"exact sole current comparator build-population row");compare=compare.replace(after,before);}
check(compare===I.complete_stage1_input.complete_parent_files["original16/compare.py"],"whole original numeric/wire/reference/resource comparator recovered");
const normals=N["run.py"].match(/^NORMAL = \((.*)\)$/m)[1].match(/"[^"]*"/g).map(x=>JSON.parse(x));
check(same(normals,["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"]),"complete seven original native phases");
check(A["build_admission.py"].includes('[r["phase"] for r in registry["phases"]]==list(R.NORMAL) and len(R.NORMAL)==7')
 &&A["original16/build_admission.py"].includes('tuple(row["phase"] for row in registry["phases"])==run.NORMAL'),"both complete current image readers require original pre-custody phase sequence");
for(const token of ["PASS_COMPLETE_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY"]){
 check(N["run.py"].includes(token)&&A["build_admission.py"].includes(token)&&A["original16/build_admission.py"].includes(token),"actual native build status agrees across readers");
}
check(N["cold.py"].includes('status="PASS_EXACT_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY"')
 &&A["original16/build_admission.py"].includes('actual["status"]=="PASS_EXACT_MAIN3908_STRICT_RELOCATION_DOUBLE_COLD_BUILD_ONLY"'),"actual cold status matches original16 reader");
check(N["source.py"].includes('root = admission / "wide-source"')
 &&N["source.py"].includes('directory = admission / "wide-source/prepared/source"')
 &&N["source.py"].includes('output / "complete-source/composed.hepta"'),"actual native source and original Owner materialization paths");
for(const [file,call]of [
 ["build_admission.py",'E.readback(output,c,plan,builds[side],cold["complete_actual_ELF_and_stack_audits"][side])'],
 ["original16/build_admission.py",'ELF.readback(native_dir,contract,plan,reports[side],actual["complete_actual_ELF_and_stack_audits"][side])']]){
 check(A[file].includes(call),"entire actual ELF and machine stack audit readback "+file);
 check(A[file].includes('["actual_ELF_relocation_rows"]==32732<')&&A[file].includes('["strict_limit"]==32768'),"unchanged strict actual relocation threshold "+file);
}
for(const token of ['summary == expected','source_fact == row["source_physical"]','object_fact == row["object_physical"]','complete_forwarder_frame_records','maximum_path_bytes','required_stack_bytes']){
 check(N["relocations.py"].includes(token),"original exact ELF/object/forwarder/stack rebind retained "+token);
}
check(n.expected_application_compiler_linker_children===130&&n.current_fresh_linker_native_children===8
 &&n.units===64&&n.Owner_imports===21,"actual native contract process/unit/Owner interface");
check(A["build_admission.py"].includes('len(compared)==132')
 &&A["original16/build_admission.py"].includes('len(comparisons)==132')
 &&A["original16/compare.py"].includes('paired_units=64,paired_products=132,compiler_link_processes=130'),"all132 actual products and current64/130 output census");
check(A["original16/build_admission.py"].includes('pin(registry_raw)==config["production"]["resource_report"]')
 &&A["original16/build_admission.py"].includes('pin(inputs.read(build_root/"cold/result.json"))==config["production"]["paired_report"]')
 &&A["original16/build_admission.py"].includes('not current_context or current_context==outer_context'),"full pinned outer context bridge under the unchanged restricted supervisor");
check(A["controller.py"].includes('extension["controller_returncode"]=E.main()')
 &&A["controller.py"].includes('finally:sys.argv=previous_argv')
 &&A["controller.py"].includes('previous_argv=sys.argv'),"in-process original16 controller and argv restoration");
check(A["controller.py"].includes('if (original16/"run.json").is_file():')
 &&A["controller.py"].includes('A.main()')
 &&A["controller.py"].includes('extension["status"]="FAIL_RETAINED"'),"attempted original16 archive and retained failures");
check(A["original16/controller.py"].includes('for side in ("a","b"):')
 &&A["original16/controller.py"].includes('except BaseException as error:')
 &&A["original16/controller.py"].includes('result.update(status="FAIL_RETAINED"'),"both original16 image attempts retain their whole failures");
for(const profile of ["f32step16","f64step16","original16"]){
 check(A[profile+"/cases.json"]===I.complete_stage1_input.complete_parent_files[profile+"/cases.json"],"complete unchanged case file "+profile);
 const parent=I.complete_stage1_input.complete_parent_files[profile+"/native.py"],current=A[profile+"/native.py"];
 const cut=s=>s.slice(s.indexOf("def observe("),s.indexOf("\ndef main(",s.indexOf("def observe(")));
 check(cut(parent)===cut(current),"whole numerical observer retained "+profile);
}
for(const profile of ["f32step16","f64step16"]){
 for(const leaf of ["reader.py","public_wire.py","compare_component.py"]){
  check(A[profile+"/"+leaf]===I.complete_stage1_input.complete_parent_files[profile+"/"+leaf],"whole pure original field/wire implementation "+profile+"/"+leaf);
 }
}
for(const name of ["basis-resource.py","basis-supervisor.py","original16/basis-resource.py","original16/basis-supervisor.py","original16/run_native.py"]){
 check(A[name]===I.complete_stage1_input.complete_parent_files[name],"whole original process/resource implementation "+name);
}
const oldSub=JSON.parse(I.complete_stage1_input.complete_parent_files["original16/contract.json"]);
for(const k of ["original_resource_limits","original_observer_outer_timeout_seconds","original_public_command_timeout_seconds","original_public_EOF_timeout_seconds","current_controller_outer_phase_timeout_seconds","comparison"]){
 check(same(sub[k],oldSub[k]),"complete original16 resource/numeric contract preserved "+k);
}
check(sub.original_observer_outer_timeout_seconds===1200&&sub.original_public_command_timeout_seconds===120
 &&sub.original_public_EOF_timeout_seconds===15&&sub.current_controller_outer_phase_timeout_seconds===1800
 &&sub.original_resource_limits.timeout_seconds===3600,"all original concrete application resource and EOF budgets");
check(same(C.native_producer.contract,id(I.complete_current_native_contract))
 &&same(sub.native_contract,C.native_producer.contract)
 &&C.native_producer.publication==="70104e04014a1e7523b84389d7058629495dc709","complete corrected current native contract in both consumers");
check(same(C.workflow_derivation_parent.identity,id(I.complete_corrected_native_workflow))
 &&I.complete_corrected_native_workflow.includes("--contract-sha256 "+C.native_producer.contract.sha256)
 &&!I.complete_corrected_native_workflow.includes("690f17b33b6c662a0c3e2be204182393003acda185c2bc0b00259f24d761fdb9"),"complete workflow parent retains the real archive-pin correction");
const bpin=id(A["original16/build_admission.py"]);
for(const name of ["original16/controller.py","original16/archive.py"]){
 const line=A[name].match(/^BINDING=(\{[^\n]+\})$/m);
 check(line!==null&&same(JSON.parse(line[1]),bpin),"whole original16 cold-reader consumer pin "+name);
}
for(const name of ["build_admission.py","controller.py","observe_resource.py","run_native.py","reference.py"]){
 check(A[name].includes(id(A["common.py"]).sha256),"whole actual application helper pin "+name);
}
check(A["check_source.py"].includes('original.main()')
 &&A["check_source.py"].includes('finally:sys.argv=previous')
 &&A["check_source.py"].includes('root/"check_source.py"'),"whole unchanged parent source gate invoked in this CPython process");
check(A["check_source.py"].includes('covered.isdisjoint(unchanged)')
 &&A["check_source.py"].includes('(covered|set(unchanged))==set(parent["files"])-{"check_source.py"}')
 &&A["check_source.py"].includes('comparator.encode("utf-8")==originals["original16/compare.py"]'),"all files covered and full original comparator inverse enforced");
check(C.current_runtime_image===null&&C.current_runtime_ELF===null&&C.current_runtime_stack===null
 &&C.runtime_qualified===false&&C.application_executed===false&&sub.actual_runtime_image===null,"no native or behavior qualification inherited");
check(C.original_global_source_prediction.accepted===true&&C.original_global_source_prediction.external_calls===32732
 &&C.preserved_parent_global_source_prediction.accepted===false&&C.preserved_parent_global_source_prediction.external_calls===40265,"separate current and parent strict source predictions");
return {status:"PASS_FINITE_COMPLETE_ORIGINAL48_SOURCE_INTERFACES",checks,check_count:checks.length,source:R.source,native_executed:false,Python_executed:false,application_executed:false,full_behavior_qualification:false};
}