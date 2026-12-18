function review3424ProductionInterfaces(sourcePacket,nativePacket,identityCode) {
"use strict";
const U=new Function(identityCode)(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error(m);};
const sf=Object.fromEntries(sourcePacket.complete_files.map(r=>[r.path,r.content]));
const nf=Object.fromEntries(nativePacket.complete_files.map(r=>[r.path,r.content]));
const sp="reports/rankn_f32_dag3424_v1/source-gate-v1/",np="tools/current_runtime/rankn_f32_dag_native3424_v1/";
const si=JSON.parse(sf[sp+"replay-inputs.json"]),gate={config:si.complete_source_config,files:Object.fromEntries(sourcePacket.source_file_paths.map(p=>[p,sf[p]]))};
const source=new Function(sourcePacket.complete_replay_loader+"\nreturn replayComplete3424SourceGatePackage;")()(sourcePacket);
const native=new Function(nativePacket.complete_replay_loader+"\nreturn replayComplete3424NativePackage;")()(nativePacket,gate);
need(source.whole_report_equal&&native.whole_report_equal&&native.all12_production_files_equal,"complete author execution and every native production byte");
const c=JSON.parse(nf[np+"contract.json"]),w=JSON.parse(nf[c.workflow_path]),sw=JSON.parse(sf[".github/workflows/hia-rankn-f32-dag-source3424.yml"]),s=nf[np+"source.py"],check=gate.files[gate.config.namespace+"/check.py"];
const assertions=[];
function a(v,m){need(v,m);assertions.push(m);}
a(c.source_publication_commit==="d7c2f9ab11b541a48a736b31dcc96dadd998b899","exact published source gate");
a(same(c.candidate,gate.config.candidate)&&c.functions===3424,"entire candidate identity and function population");
a(Object.keys(c.repository_inputs).length===gate.config.fixed_input_count+1&&gate.config.fixed_input_count===21,"all21 producer inputs plus actual checker");
for(const k of ["source_plan_path","source_checker_path","partitioner_path"])a(Object.hasOwn(c.repository_inputs,k==="source_plan_path"?c.source_plan_path:k==="source_checker_path"?c.source_checker_path:c.partitioner_path),"pinned repository interface "+k);
a(s.includes('result["complete_fixed_inputs"] == 21')&&check.includes('complete_fixed_inputs=CONFIG["fixed_input_count"]'),"producer-consumer input census");
a(s.includes("PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION")&&check.includes("PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"),"exact producer-consumer status");
for(const n of ["all3424_original_block_SSA_and_call_gates_executed","total_native_defined_functions","global_exports","actual62_partition","independent_source_check"])a(s.includes(n)&&check.includes(n),"actual complete producer field "+n);
a(c.units===62&&c.cold_builds===2&&c.expected_application_compiler_linker_children===126,"all62 units twice and126 compiler/linker children");
a(c.outer_phase_timeout_seconds===1800&&c.original_toolchain_phase_timeout_seconds===600&&c.native_tool_timeout_seconds===120,"all original process budgets");
a(c.limits.objects===64&&c.limits.parameters===16&&c.limits.functions===256&&c.limits.stack_bytes===8388608&&c.limits.link_bytes===33554432&&c.limits.image_bytes===16777216,"original compiler/linker/image/stack limits");
a(w.jobs.native.steps.length===13&&w.jobs.native["timeout-minutes"]===360&&!Object.hasOwn(w.jobs.native,"env"),"13 original native stages and step-local context");
a(Object.values(sw.jobs).length===1&&Object.values(sw.jobs)[0]["timeout-minutes"]===45,"original source CI job budget");
const steps=w.jobs.native.steps;
for(let i=4;i<=9;i++)a(steps[i].run.includes("--phase "+["source","toolchain","linker32","linker16","cold","custody"][i-4]),"phase argv "+i);
a(steps[10].run.includes("--contract-sha256 "+U.identity(nf[np+"contract.json"]).sha256),"archive binds whole current contract");
a(steps[11].with.path===steps[10].env.F32DAG3424_ARTIFACT+"/","artifact upload and archive output same path");
a(steps.slice(9).every(x=>x.if==="always()"),"custody/archive/upload/identity remain unconditional");
a(nf[np+"archive.py"].includes("len(raw) <= 1048576")&&nf[np+"archive.py"].includes("total <= 4194304")&&nf[np+"archive.py"].includes("complete_zlib_EOF_and_byte_roundtrip=True"),"whole transport preserves1MiB/4MiB/EOF");
a(nf[np+"cold.py"].includes("old.check_native")&&nf[np+"cold.py"].includes("old.check_receipt"),"original full native acceptance and receipt functions retained");
return {schema:"heptatorch3424.independent-production-interface-review.v1",status:"PASS_SOURCE_INTERFACES_ONLY",complete_source_reexecution:source,complete_native_reexecution:native,independent_interface_assertions:assertions,Python_executed:false,HIA_VM_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,full_original215_source_bytes_refetched:false,production_files_modified:false,qualification:"HOLD; actual Python/native and application conformance remain distinct gates."};
}