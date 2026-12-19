function reviewCallForwarderSourceGate(I,U){
"use strict";
const rows=[],eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),stable=x=>Array.isArray(x)?x.map(stable):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,stable(x[k])])):x;
function N(v,label){if(!v)throw Error(label);rows.push({label,pass:true});}
const X=I.complete_files,M=JSON.parse(X["preflight/input-pins.json"]),L=JSON.parse(X["source/source-lock.json"]),P=JSON.parse(I.complete_plan),E=I.complete_emission,S="tools/current_runtime/main3884_call_forwarders_source_v1",F="tools/current_runtime/main3884_call_forwarders_preflight_v1";
for(const [name,p] of Object.entries(I.complete_file_pins))N(eq(U.identity(X[name]),p),"complete input "+name);
const rs=I.complete_source_file_roster,by=new Map(rs.map(r=>[r.path,r]));
N(rs.length===89&&by.size===89&&Object.keys(L.files).length===88,"exact89 candidate files");
for(const [name,p] of Object.entries(L.files)){const r=by.get(name);N(r&&r.bytes===p.bytes&&r.sha256===p.sha256&&r.mode==="100644","lock whole file "+name);}
N(E.status==="PASS_SOURCE_ONLY"&&E.files.length===74&&E.summary.functions===3908&&E.summary.units===64,"actual complete source emission");
N(I.actual_emission_replay.status==="PASS_COMPLETE_SOURCE_EMISSION"&&I.actual_emission_replay.expected_complete_result_equal===true&&I.actual_emission_replay.all74_actual_outputs_full_readback===true,"actual final source replay");
for(const r of E.files){const p=by.get(r.path);N(p&&p.blob===r.blob&&p.bytes===r.bytes&&p.sha256===r.sha256,"actual emitted file "+r.path);}
N(P.units_planned===64&&P.complete_function_count===3908&&P.total_native_defined_functions===3936&&P.global_exports===3919,"complete plan population");
N(P.unit_roster.length===64&&P.unit_storage_receipts.length===64&&P.complete_unit_call_metrics.length===64,"complete unit interfaces");
const shape=["blocks","complete_defined_function_order","exports","functions","imports","instructions","name","path","signatures","source"].sort();
for(let i=0;i<64;i++){const r=P.unit_roster[i],p=P.unit_storage_receipts[i],s=by.get(r.path);N(eq(Object.keys(r).sort(),shape),"exact original ten-field ABI row "+i);N(s&&p.blob_sha===s.blob&&r.source.bytes===s.bytes&&r.source.sha256===s.sha256,"unit full source/storage "+i);}
N(P.source_call_prediction.all_calls===43583&&P.source_call_prediction.external_calls===32732&&P.source_call_prediction.original_strict_threshold===32768&&P.source_call_prediction.original_global_prediction_accepted===true&&P.source_call_prediction.actual_ELF_relocation_rows_received===false,"strict prediction separate from ELF");
N(P.manifest.runtime.path==="runtime.hepta"&&P.manifest.runtime.functions===3908&&P.manifest.units.length===64&&eq(JSON.parse(P.manifest_raw),P.manifest)&&eq(U.identity(P.manifest_raw),P.manifest_identity),"whole original manifest interface");
const A=JSON.parse(X["source/parent-inputs.json"]),old=JSON.parse(X["original/input-pins.json"]);
N(eq(stable(A.files),stable(old.inputs))&&Object.keys(A.files).length===118,"all original parent input values");
for(const [n,p] of Object.entries(A.files))N(eq(M.inputs[n],p),"unchanged parent input "+n);
for(const r of rs)N(eq(M.inputs[S+"/"+r.path],{bytes:r.bytes,sha256:r.sha256}),"candidate input "+r.path);
N(Object.keys(M.inputs).length===M.complete_inputs&&M.complete_inputs===207&&M.input_bytes===95828832&&M.Python_source_count===19&&eq(M.limits,old.limits),"all fixed inputs and original transport limits");
function body(s,name){const m=new RegExp("^def "+name+"\\(","m").exec(s);N(!!m,"whole function "+name);const next=/\n(?:def |if __name__)/.exec(s.slice(m.index+1)),end=next?m.index+1+next.index+1:s.length;return s.slice(m.index,end).replace(/\n+$/,"\n");}
for(const n of ["need","pin","encode","unique","document","read","write","module","write_report_parts"])N(body(X["source/compose.py"],n)===body(X["original/compose.py"],n),"complete original helper "+n);
N(body(X["original/compose.py"],"scoped_calls").replace('len(done) == 3912, "all3884+18+10 complete scoped functions"','len(done) == 3936, "all3908+18+10 complete scoped functions"')===body(X["source/compose.py"],"scoped_calls"),"only scoped function population changed");
N(X["source/build_portable.py"]===X["original/build_portable.py"],"complete original builder unchanged");
for(const D of [I.partition_derivation,I.verifier_derivation]){let raw=D.complete_before;for(const e of D.complete_edits){const count=raw.split(e.before).length-1;N(count===(e.occurrences||1),"exact edit before "+(e.label||e.at));raw=raw.split(e.before).join(e.after);}N(raw===D.complete_after,"whole forward derivation");for(const e of D.complete_edits.slice().reverse())raw=raw.split(e.after).join(e.before);N(raw===D.complete_before,"whole reverse derivation");}
const Q=X["source/prepare.py"],C=X["source/compose.py"],D=X["source/partition.py"],V=X["preflight/verify.py"];
for(const [src,n] of [[Q,"prepare"],[C,"compose"],[D,"partition"]])N(!/\bsubprocess\b|\bPopen\b|\bos\.system\b/.test(src),"no native subprocess in "+n);
for(const k of ["parent_module.main()","P.main()","P.build.main(build_argv)",'"--check-only"',"complete_original_parent_report=parent_report",'parent_report["original_global_prediction_accepted"] is False',"actual_stack_path_checked=False","actual_performance_compared=False"])N(Q.includes(k),"actual producer API "+k);
N(D.includes("original_global_prediction_accepted = external_calls < 32768")&&D.includes('len(groups) + 2 <= build.LIMITS["objects"]'),"original strict call and object limits");
N(C.includes('encode(rebuilt) == inputs["facts.json"]')&&C.includes("global_back == coordinate_back == old")&&C.includes("highest <= 2047"),"whole facts/two inverses/original SSA gates");
N(V.includes('compile(raw, str(path), "exec", dont_inherit=True, optimize=0)')&&V.includes('preparation["complete_original_parent_report"] == parent')&&V.includes('metrics["external_calls"] < manifest["strict_global_call_limit"]'),"actual Python compile and after report interface");
N(V.includes("MANIFEST_PIN = "+JSON.stringify(U.identity(X["preflight/input-pins.json"])))&&Q.includes('COMPOSER = dict(bytes='+U.identity(C).bytes+', sha256="'+U.identity(C).sha256+'")'),"complete consumer whole input pins");
const WResult=new Function("return ("+I.complete_workflow_generator+");")()(I.workflow_input,U);N(WResult.complete_workflow===X.workflow&&WResult.whole_inverse,"complete workflow replay and inverse");
const W=JSON.parse(X.workflow),steps=W.jobs.source_preflight.steps;
N(steps.length===7&&W.jobs.source_preflight["timeout-minutes"]===30&&eq(W.permissions,{contents:"read"}),"unchanged execution budget and authority");
N(steps[2].run.includes(S+"/prepare.py --producer-root")&&steps[3].run.includes("--phase after")&&steps[4].if==="${{ always() }}"&&steps[5].if==="${{ always() }}","producer/after/always export/archive sequence");
N(eq(steps[0].with["sparse-checkout"].split("\n").map(p=>p.slice(1)).sort(),Object.keys(M.inputs).concat([F+"/verify.py",F+"/input-pins.json"]).sort()),"all209 exact checkout paths");
N(M.actual_native_image===null&&M.native_executed===false&&M.qualification==="HOLD"&&M.old_global_prediction_accepted===false&&M.candidate_global_prediction_accepted===true,"honest original refusal and runtime boundaries");
return{schema:"heptatorch.main3884-call-forwarders.source-gate-interface-review.v1",status:"PASS_FINITE_SOURCE_INTERFACES",checks:rows.length,complete_checks:rows,source:E.source,source_units:64,Python_execution:"PENDING_ACTUAL_CI",ELF_stack_behavior_performance:"PENDING_SEPARATE_NATIVE_CI",original_limit_changes:0,native_executed:false,qualification:"HOLD"};
}
