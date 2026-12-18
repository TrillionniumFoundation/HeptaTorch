function reviewCurrent3424SingleOwnerNativeController(built, parent, gate, publication, identity, helpers) {
"use strict";
const need=(v,m)=>{if(!v)throw Error("3424 native review: "+m);},canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const eq=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m);
const ns="tools/current_runtime/rankn_f32_dag_single_owner_native3424_v1",oldns="tools/current_runtime/rankn_f32_leaf_fill_native3394_v1",wf=".github/workflows/hia-rankn-f32-dag-single-owner3424-native.yml",oldwf=".github/workflows/hia-rankn-f32-leaf-fill3394-native.yml";
const old=Object.fromEntries(parent.files.map(r=>{eq(identity(r.content),{bytes:r.bytes,sha256:r.sha256},"complete old file");return[r.path,r.content];})),f=built.files,c=JSON.parse(f[ns+"/contract.json"]),prior=JSON.parse(old[oldns+"/contract.json"]);
need(publication==="c5bc57e7899fb8042b5326f9e1acfa76d446209e"&&c.source_publication_commit===publication,"fixed published source gate");
eq(c,built.contract,"complete contract");
eq(c.candidate,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"exact3424 source");
need(c.functions===3424&&c.units===62&&c.cold_builds===2&&c.expected_application_compiler_linker_children===126,"full dual cold census");
for(const k of ["baseline_commit","upstream_commit","compiler","linker","limits","source_partition_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","recorded_builder","base_inputs"])eq(c[k],prior[k],"whole original "+k);
need(Object.keys(c.base_inputs).length===215&&Object.keys(c.local_inputs).length===10&&Object.keys(c.repository_inputs).length===22,"215baseline10local22source");
need(c.native_tool_timeout_seconds===120&&c.outer_phase_timeout_seconds===1800&&c.original_toolchain_phase_timeout_seconds===600,"all original timeouts");
need(c.limits.objects===64&&c.limits.link_bytes===33554432&&c.limits.image_bytes===16777216&&c.limits.stack_bytes===8388608&&c.limits.stack_path_bytes===8384512,"original input32/image16/stack budgets");
eq(c.source_partition_limits,gate.config.original_limits,"all original partition budgets");
const rows=[...gate.config.parent_parts,...gate.config.candidate_parts,...gate.config.new_component_files,...gate.config.existing_inputs],repo=Object.fromEntries(rows.map(r=>[r.path,{bytes:r.bytes,sha256:r.sha256}]));
repo[gate.config.namespace+"/check.py"]=identity(gate.files[gate.config.namespace+"/check.py"]);eq(c.repository_inputs,repo,"all source pins");
for(const [key,tail]of [["source_plan_path","complete-plan.json"],["source_checker_path","check.py"],["partitioner_path","partition_portable.py"]])need(c[key]===gate.config.namespace+"/"+tail,"actual gate path "+key);
eq(c.partition_name,gate.config.profile,"whole profile");eq(c.partition_prefix,gate.config.prefix,"whole prefix");
for(const [n,pin]of Object.entries(c.local_inputs))eq(identity(f[ns+"/"+n]),pin,"whole local "+n);
need(f[ns+"/native-build-edits.json"]===old[oldns+"/native-build-edits.json"],"whole original builder recording ledger");
const d=JSON.parse(f[ns+"/source-derivations.json"]),checks={};eq(d,built.derivations,"all derived controller records");eq(d.complete_parent_derivations,parent.complete_derivations,"complete parent derivations");
for(const [n,ledger]of Object.entries(d.files))checks[n]=helpers.whole(old[oldns+"/"+n],f[ns+"/"+n],ledger);
need(Object.keys(checks).length===7,"all seven module inverses");
function defs(raw){const out={};for(const m of raw.matchAll(/^def ([A-Za-z_]\w*)\([^\n]*\):\n(?:[ \t][^\n]*(?:\n|$)|\n)*/gm))out[m[1]]=m[0];return out;}
const critical={"common.py":["need","identity","unique","decode","canonical","state","read","relative","save","write_new","environment","apply_edits"],"native_build.py":["main"],"cold.py":["check_native_arguments","execute"],"run.py":["command","workflow_context","main"],"archive.py":["files_below"]},preserved={};
for(const [file,names]of Object.entries(critical)){const a=defs(old[oldns+"/"+file]),b=defs(f[ns+"/"+file]);preserved[file]={};for(const n of names){need(a[n]&&a[n]===b[n],"whole original critical definition "+file+":"+n);preserved[file][n]=identity(b[n]);}}
const cold=f[ns+"/cold.py"],source=f[ns+"/source.py"],run=f[ns+"/run.py"],archive=f[ns+"/archive.py"];
for(const token of ['result["complete_fixed_inputs"] == 21','result["total_native_defined_functions"] == 3452','result["global_exports"] == 3435',"all3424_original_block_SSA_and_call_gates_executed","PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"])need(source.includes(token),"actual source-gate producer interface "+token);
for(const token of ['for side in ("a", "b"):','need(len(report["processes"]) == 63','independently_produced_objects=124','== 126,','row["environment"] == {"PATH": ""}','row["timeout_seconds"] == 120','str(HERE / "native_build.py")',"old.check_native","SOURCE_MODULE.check_partition",'a == b and (fa["stat"]["st_dev"], fa["stat"]["st_ino"])','left[field] == right[field]','"link.request.bin"','for suffix in (".hepta", ".o")'])need(cold.includes(token),"complete original cold requirement "+token);
const oldCold=parent.complete_original_cold_module,od=defs(oldCold),oldColdPath="tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py";
eq(identity(oldCold),c.base_inputs[oldColdPath],"whole fixed original cold module");
need(od.check_native&&od.check_receipt,"whole original acceptance helpers");
for(const token of ['row["stdout_EOF"] is True','row["stderr_EOF"] is True','len(stderr) == 0','report["limits"] == contract["limits"]','identity(payload) == dict(bytes=row["input_bytes"], sha256=row["input_sha256"])'])need(od.check_native.includes(token),"unchanged full native acceptance "+token);
need(run.includes('NORMAL = ("source", "toolchain", "linker32", "linker16", "cold")')&&run.includes('"PASS_EXACT_CURRENT3424_DOUBLE_COLD_BUILD_ONLY"'),"full stage ordering and exact current outcome");
for(const token of ['len(raw) <= 1048576','total <= 4194304',"16384","complete_zlib_EOF_and_byte_roundtrip=True"])need(archive.includes(token),"original proof transport "+token);
const workflowCheck=helpers.whole(old[oldwf],f[wf],built.workflow_derivation),w=JSON.parse(f[wf]),ow=JSON.parse(old[oldwf]),steps=w.jobs.native.steps,os=ow.jobs.native.steps;
need(steps.length===os.length&&steps.length===13&&w.jobs.native["timeout-minutes"]===360&&w.concurrency["cancel-in-progress"]===false,"all13 original stages and original360min budget");
eq(w.permissions,ow.permissions,"read-only contents");eq(w.jobs.native.defaults,ow.jobs.native.defaults,"original shell");eq(w.on.push.branches,ow.on.push.branches,"original continuation branch");
eq(steps[1],os[1],"entire215 original checkout");eq(steps[2],os[2],"entire fixed Hepta bootstrap checkout");
need(steps[0].uses===os[0].uses&&steps[0].with["persist-credentials"]===false&&steps[0].with["fetch-depth"]===1&&steps[0].with["sparse-checkout-cone-mode"]===false,"original pinned source checkout");
eq(steps[0].with["sparse-checkout"].split("\n"),[...Object.keys(c.repository_inputs),ns,wf],"every exact source checkout");
const line=steps[3].run.split("\n").find(s=>s.startsWith("expected = "));need(line,"whole preflight map");
const expected=JSON.parse(line.slice("expected = ".length)),wanted=Object.fromEntries(Object.entries(f).filter(([p])=>p.startsWith(ns+"/")).map(([p,s])=>[p,identity(s)]));eq(expected,wanted,"all11 complete preflight pins");
need(steps[3].run.includes("compile(raw, str(path)")&&steps[3].run.includes("sys.flags.isolated")&&steps[3].run.includes("ulimit -s 8192"),"whole original preflight and compile");
for(let i=4;i<=10;i++){need(steps[i].run.includes(ns+"/")&&steps[i].run.includes("ulimit -s 8192")&&steps[i].run.includes('F32DAG3424_SINGLE_OWNER_ROOT'),"complete actual stage scope");eq(Object.keys(steps[i].env),["F32DAG3424_SINGLE_OWNER_ROOT","F32DAG3424_SINGLE_OWNER_ARTIFACT"],"explicit complete stage environment");}
for(let i=9;i<=12;i++)need(steps[i].if==="always()","all original unconditional custody/archive/upload stages");
need(steps[10].run.includes("--contract-sha256 "+identity(f[ns+"/contract.json"]).sha256),"whole archive contract pin");
need(steps[11].uses===os[11].uses,"fixed upload action");
for(const key of ["if-no-files-found","include-hidden-files","retention-days","compression-level"])eq(steps[11].with[key],os[11].with[key],"original artifact option "+key);
eq(steps[12],{...os[12],run:os[12].run.replace("CURRENT3394_NATIVE_ARTIFACT_IDENTITY","CURRENT3424_NATIVE_ARTIFACT_IDENTITY")},"entire official artifact recorder with exact current status label");
for(const key of ["runtime_qualified","application_executed","Torch_executed","full_pytorch_rewrite_complete"])need(c[key]===false,"explicit qualification boundary "+key);
return {schema:"heptatorch.f32-dag3424.complete-native-controller-source-review.v1",status:"PASS_COMPLETE_NATIVE_CONTROLLER_SOURCE_ONLY",source:c.candidate,whole_source_publication:"8ffa529d852dc652e76a7d6beb70858eb715bf0c",source_gate_publication:publication,original_controller_publication:parent.publication,complete_file_roster:Object.entries(f).map(([path,s])=>({path,...identity(s)})),complete_module_inverses:checks,complete_original_critical_definitions:preserved,complete_original_native_gate:{source:identity(oldCold),check_native:identity(od.check_native),check_receipt:identity(od.check_receipt)},complete_workflow_inverse:workflowCheck,complete_original_base_input_pins:c.base_inputs,complete_repository_pins:c.repository_inputs,complete_local_pins:c.local_inputs,all_original_hard_limits:c.limits,source_partition_limits:c.source_partition_limits,functions:3424,units_per_cold:62,cold_builds:2,compiler_and_linker_children:126,full_objects:124,exact_source_inputs:21,complete_repository_inputs:22,original_workflow_steps:13,baseline215_whole_bytes_refetched_in_this_review:false,whole_original_baseline215_pins_preserved:true,Python_executed:false,compiler_executed:false,linker_executed:false,native_executed:false,application_executed:false,Torch_executed:false,qualification:"HOLD: actual original-budget source and two full cold builds remain pending."};
}
