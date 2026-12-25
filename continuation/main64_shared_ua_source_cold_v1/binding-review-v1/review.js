async function reviewSharedColdBindings(IO,H,pins) {
"use strict";
let checks=0;const whole=new Map(),cache=new Map();
const need=(ok,label)=>{checks++;if(!ok)throw Error(label);};
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const same=(a,b,label)=>need(eq(a,b),label);
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const emptyGit="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",emptySha="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
const valid=(p,allowEmpty=false)=>{need(p&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!=="..")&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&(allowEmpty?p.bytes>=0:p.bytes>0),"complete exact pin");if(p.bytes===0)need(p.blob_sha===emptyGit&&p.sha256===emptySha,"exact original empty byte identities");};
const read=async p=>{valid(p);const k=p.path+"@"+p.blob_sha;if(!cache.has(k)){const raw=await IO.read(p);same(H.identity(raw),id(p),"whole three identity read "+p.path);cache.set(k,raw);whole.set(k,p);}return cache.get(k);};
const json=async p=>JSON.parse(await read(p));
const QD=await json(pins.QD),WD=await json(pins.WD);
same(QD.actual_authorities,WD.actual_authorities,"same Q/outer actual source and M/batch authority");
same(QD.authoring,WD.authoring,"same exact authoring programs");
const A=QD.actual_authorities,F=A.final_source;
const before={Q:await read(QD.before.program),Iraw:await read(QD.before.input),W:await read(WD.before.workflow),PF:await read(WD.before.preflight),WIraw:await read(WD.before.input),donorI:await json(QD.original_union_base),donorWI:await json(WD.original_union_base)};
before.Ivalue=JSON.parse(before.Iraw);before.WIvalue=JSON.parse(before.WIraw);
const candidate={
Q:{pin:QD.after.program,raw:await read(QD.after.program)},
I:{pin:QD.after.input,raw:await read(QD.after.input)},
W:{pin:WD.after.workflow,raw:await read(WD.after.workflow)},
PF:{pin:WD.after.preflight,raw:await read(WD.after.preflight)},
WI:{pin:WD.after.input,raw:await read(WD.after.input)}
};
candidate.I.value=JSON.parse(candidate.I.raw);candidate.WI.value=JSON.parse(candidate.WI.raw);
const I=candidate.I.value,W=candidate.WI.value;
const FI=await json(F.input),FD=await json(F.derivation),FR=await json(F.ready),FP=await read(F.program);
const MI=await json(A.materializer_input),M=await read(A.materializer),BI=await json(A.batch_input),B=await read(A.batch),OI=await json(A.original_object_input),O=await read(A.original_object_program),C=await json(A.original_contract);
const oldMIpin=before.Ivalue.materializer_input,oldMI=await json(oldMIpin);
const oldBI=await json(oldMI.batch.input);
const mp=FD.after_files.find(x=>x.source_path==="tools/current_runtime/source/manifest.json").pin;
const manifest=await json(mp);
same(MI.program,A.materializer,"true M executing program");same(MI.batch,{program:A.batch,input:A.batch_input},"true batch authority");
same(MI.final_source,F,"M complete actual source authority");same(MI.original_object_input,A.original_object_input,"M true object input");
same(OI.program,A.original_object_program,"original O unchanged program");same(OI.original_contract,A.original_contract,"O original whole C authority");
same(OI.source_input,F.input,"OI actual source input");same(OI.source_derivation,F.derivation,"OI actual source derivation");same(OI.source_ready,F.ready,"OI actual source READY");
same(OI.source82,FI.source82,"OI true actual source82");
same(FI.program,F.program,"FI actual program");same(FI.derivation,F.derivation,"FI actual D");same(FR.program,F.program,"READY actual program");same(FR.input,F.input,"READY actual input");same(FR.derivation,F.derivation,"READY actual D");
same(FD.program,F.program,"D actual program");
need(FI.profile===FD.profile&&FI.profile===FR.profile&&FI.profile===MI.source_profile&&FI.profile===I.profile&&FI.profile===W.profile,"single actual4397 profile");
same(MI.source82_before,FI.source82,"true source82 admission root");same(MI.client14,FI.client14,"full14 clients unchanged");
same(FD.source82_after,FI.source82,"D source82 authority");same(FR.source82,FI.source82,"READY source82 authority");
same(FD.after_runtime,FI.source_runtime,"D full aggregate identity");same(FR.after_runtime,FI.source_runtime,"READY full aggregate identity");
same(FD.after_counts,{functions:4397,blocks:44504,instructions:207471,units:64,external_calls:24068},"true exact final count domain");
same(MI.final_census,FD.after_counts,"M explicit census");
same(MI.final_census_paths,Object.fromEntries(Object.keys(FD.after_counts).map(k=>[k,["after_counts",k]])),"all five actual census paths");
same(MI.retained_files,oldMI.retained_files,"all68 old retained identities");need(MI.retained_files.length===68,"original68 count");
same(MI.original14_limits,oldMI.original14_limits,"all14 old limits");same(MI.compiler,oldMI.compiler,"original compiler");same(MI.linker,oldMI.linker,"original linker");
const sourceChanges=Object.keys(MI.source82_before).filter(k=>!eq(MI.source82_before[k],MI.source82_after[k]));
same(sourceChanges,["tools/current_runtime/build.py"],"M observes only the builder substitution");
need(Object.keys(MI.source82_before).length===82&&Object.keys(MI.client14).length===14,"both whole source/client domains");
same(BI.stage_rows.slice(0,8),oldBI.stage_rows,"eight exact original stage rows in order");
need(BI.stage_rows.length===9&&BI.stage_rows[8].name==="shared-ua-entry"&&BI.process_seconds===600,"actual ninth stage under original600");
same(BI.base_conv,oldBI.base_conv,"whole original base six-stage authority");
for(const [k,p]of Object.entries({program:F.program,input:F.input,ready:F.ready}))same(BI.stage_rows[8][k],p,"new true stage role "+k);
need(BI.stage_rows[8].read_status==="PASS_COMPLETE_STOPPED_SHARED_UA_ENTRY_PUBLIC_SOURCE_READBACK"&&FP.includes('"'+BI.stage_rows[8].read_status+'"'),"actual21-argument stopped source status");
const defs=raw=>{const m=[...raw.matchAll(/^def (\w+)\(([\s\S]*?)\):/gm)],out={};for(let n=0;n<m.length;n++){let end=m[n+1]?.index??raw.length;const g=raw.indexOf('\nif __name__ == "__main__":',m[n].index);if(g>=0&&g<end)end=g;out[m[n][1]]={args:m[n][2].split(",").map(x=>x.trim()).filter(Boolean),body:raw.slice(m[n].index,end)};}return out;};
const bd=defs(B),md=defs(M),qd=defs(candidate.Q.raw),wd=defs(candidate.W.raw),pfd=defs(candidate.PF.raw);
same(bd.bind.args,["repository","input_path","input_sha256"],"batch bind3");
same(bd.read_source.args,["bound","scope","output"],"batch read3");
same(bd.run_source.args,["bound","scope","output"],"batch run3");
need(md.bind.args.length===4&&md.run_source.args.length===10&&md.read_source.args.length===10,"actual M4/10/10 interface");
need(md.bind.body.includes("len(batch_binding[4]) == 9")&&md.bind.body.includes("batch_binding[4][8]"),"M real ninth binding");
need(md.parent_source.body.includes('parent_output / "shared-ua-entry/source82"')&&md.parent_source.body.includes('parent_output / "shared-ua-entry/client14"'),"M true new physical roots");
need(md.parent_source.body.includes("independent_batch_report_recomputed")&&bd.read_source.body.includes("independent_batch_report_recomputed=True")&&bd.run_source.body.includes("independent_batch_report_recomputed=False"),"SAVED run is not independent stopped batch read");
const derive=Function("return "+await read(QD.authoring.domain_deriver))();
const domain=derive(C,FI.source82,manifest);
same(domain,FD.original_object_domain_after,"whole original52 expected object domain");
same(domain.counts,{original_units:52,current_units:64,unchanged_original_objects:23,changed_original_units:29,new_units:12,without_original_object_equality:41,omitted_original_units:0},"actual23/29/12/41 partition");
same(I.unchanged_original_objects,domain.unchanged_original_objects,"all eligible original object gates kept");
const binding={M:A.materializer,MI:A.materializer_input,B:A.batch,BI:A.batch_input,final:F,MIvalue:MI,BIvalue:BI,FI,FD,FR,domain};
const compose=Function("return "+await read(QD.authoring.composer))();
const derived=compose(H,before,binding);
for(const k of Object.keys(candidate)){same(derived[k].pin,candidate[k].pin,"actual derived pin "+k);need(derived[k].raw===candidate[k].raw,"whole deterministic authoring bytes "+k);}
const describe=Function("return "+await read(QD.authoring.whole_change_describer))();
const allowed={
Qfunctions:["require_bound","final_source_authority","bootstrap","source_state","verify_cold"],
Wfunctions:["workflow_contract","complete_result"],PFfunctions:["validate_workflow_contract"],
Ifields:["build_scope","file_count","files","full_file_bytes","profile","program","python_count","unchanged_original_objects","materializer","materializer_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"],
WIfields:["build_scope","emission_roles","file_count","files","full_file_bytes","inputs","priority_roles","profile","programs","python_count","role_count","source_provider","source_runtime"]
};
const changes=describe(H,before,derived,allowed);
same(changes.Q,QD.complete_program_derivation,"entire Q program derivation");
same(changes.Qinput,QD.complete_input_derivation,"entire Q JSON before/after");
same(changes.controller,WD.complete_workflow_derivation,"entire outer program derivation");
same(changes.preflight,WD.complete_preflight_derivation,"entire preflight program derivation");
same(changes.Winput,WD.complete_input_derivation,"entire W JSON before/after");
same([changes.Q.complete_literal_edits.length,changes.controller.complete_literal_edits.length,changes.preflight.complete_literal_edits.length],[23,14,10],"all precise complete literal edit counts");
same([changes.Q.complete_definitions.length,changes.controller.complete_definitions.length,changes.preflight.complete_definitions.length],[17,15,8],"all original Python definition populations");
const union=sets=>{const map=new Map();for(const p of sets.flat()){valid(p,true);need(!map.has(p.path)||eq(map.get(p.path),p),"one complete identity per path");map.set(p.path,p);}return [...map.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);};
const extra=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"].map(k=>I[k]);
same(I.files,union([before.donorI.files,MI.files,BI.files,FI.files,extra,[A.materializer,A.materializer_input,QD.after.program]]),"exact whole Q descriptor union");
same(W.files,union([before.donorWI.files,I.files,[W.previous_observing_workflow,W.previous_observing_preflight,W.previous_observing_workflow_input],Object.values(W.programs),[QD.after.input]]),"exact whole outer descriptor union");
for(const [label,V,counts]of [["Q",I,[876,130,103599281]],["W",W,[899,147,104534789]]]){
same([V.files.length,V.files.filter(p=>p.path.endsWith(".py")).length,V.files.reduce((n,p)=>n+p.bytes,0)],counts,"complete "+label+" declared runtime counts");
same([V.file_count,V.python_count,V.full_file_bytes],counts,"explicit "+label+" census");
const zero=V.files.filter(p=>p.bytes===0);need(zero.length===2&&zero.every(p=>p.blob_sha===emptyGit&&p.sha256===emptySha),"both original empty descriptors "+label);
}
same(I.budget,before.Ivalue.budget,"all Q budgets unchanged");same(W.budget,before.WIvalue.budget,"all outer budgets unchanged");same(I.budget,W.budget,"same Q and outer budget");
same([I.budget.phase_count,I.budget.run_phase_cap_sum_seconds,I.budget.new_run_process_envelope_seconds,I.budget.independent_complete_reader_seconds,I.budget.new_combined_parent_envelope_seconds],[16,10500,11524,600,12424],"all original phase and worker caps");
same([I.budget.outer_shell_timeout_seconds,I.budget.outer_shell_kill_after_seconds,W.execution_step_minutes,W.job_minutes,I.budget.total_step_minutes],[12514,30,211,249,247],"all original shell/step/job caps");
same(I.limits,before.Ivalue.limits,"original14 Q limits");need(Object.keys(I.limits).length===14,"exact14 caps");
same(W.actual_context,before.WIvalue.actual_context,"true original current context fields");
same(W.retained_files,before.WIvalue.retained_files,"exact68 retained checkout descriptors");need(W.retained_files.length===68,"all68 retained");
same(W.qualification,before.WIvalue.qualification,"original qualification boundaries");
same(W.emission_roles.slice(0,534),before.WIvalue.emission_roles,"all534 ordered original emission roles");
same(W.priority_roles.slice(0,207),before.WIvalue.priority_roles,"all207 ordered original priorities");
same(W.required_success_whole_roles,before.WIvalue.required_success_whole_roles,"all25 original required-success roles");
same([W.emission_roles.length,W.priority_roles.length,W.required_success_whole_roles.length,W.console_bytes],[536,209,25,2097152],"exact536/209/25/2MiB");
same(W.emission_roles.slice(534),[{path:"build/shared-ua-entry/REPORT.json",role:"shared-ua-entry-complete-source-report"},{path:"build/shared-ua-entry/FAILURE.json",role:"shared-ua-entry-source-failure"}],"only actual new stage report/failure");
same(W.priority_roles.slice(207),["shared-ua-entry-source-failure","shared-ua-entry-complete-source-report"],"only two appended priority roles");
same(I.build_scope.source_chain_order,before.Ivalue.build_scope.source_chain_order.concat("shared-ua-entry"),"original14 output roots plus new final stage");
same(W.build_scope,I.build_scope,"outer actual Q physical scope");
for(const[k,v]of Object.entries(FD.after_counts))same(I.build_scope[k],v,"all actual current source counts "+k);
need(I.build_scope.original_whole_unit_objects===23&&I.build_scope.products_per_build===68&&I.build_scope.tool_processes_per_build===65,"actual original-object gate count and unchanged65/68");
const constants=(raw,name)=>JSON.parse(raw.match(new RegExp("^"+name+" = ([^\\n]+)$","m"))[1]);
same(constants(candidate.Q.raw,"MATERIALIZER"),A.materializer,"Q actual materializer constant");
same(constants(candidate.Q.raw,"MATERIALIZER_INPUT"),A.materializer_input,"Q actual M input constant");
same(constants(candidate.Q.raw,"SOURCE_BATCH"),A.batch,"Q actual batch constant");same(constants(candidate.Q.raw,"SOURCE_BATCH_INPUT"),A.batch_input,"Q actual batch input constant");
for(const[role,p]of Object.entries(F))same(constants(candidate.Q.raw,"FINAL_SOURCE_"+role.toUpperCase()),p,"Q actual source "+role);
for(const raw of [candidate.W.raw,candidate.PF.raw]){same(constants(raw,"COLD"),QD.after.program,"outer/PF actual Q constant");same(constants(raw,"COLD_INPUT"),QD.after.input,"outer/PF actual Q input");same(constants(raw,"SOURCE_PROFILE"),FI.profile,"outer/PF actual source profile");}
need(qd.bootstrap.body.includes('len(batch_binding[2]["stage_rows"]) == 9')&&qd.source_state.body.includes('binding[4][4][8][0]["read_status"]'),"actual ninth-stage bootstrap and independent final read");
need(qd.source_state.body.includes('output / "shared-ua-entry/client14"')&&qd.source_state.body.includes('output / "shared-ua-entry/source82"'),"actual client/object physical roots");
need(qd.verify_cold.body.includes('B["functions"] == B["complete_core_bodies_matched"] == 4397')&&qd.verify_cold.body.includes("current_counts=dict(functions=4397"),"all actual cold4397 gates");
need(wd.workflow_contract.body.includes('counts["functions"] == 4397')&&pfd.validate_workflow_contract.body.includes('W["build_scope"]["functions"] == 4397'),"outer and PF exact new count gates");
need(qd.commands.body===defs(before.Q).commands.body&&qd.run.body===defs(before.Q).run.body&&qd.read_complete.body===defs(before.Q).read_complete.body&&qd.compare_builds.body===defs(before.Q).compare_builds.body,"complete original cold command/run/read/compare body preservation");
for(const name of ["run_workflow","supervise_workflow","retain_failed_tool","seal_common_report","emit_workflow"])need(wd[name].body===defs(before.W)[name].body,"whole original outer lifecycle body "+name);
same([QD.M_first_write_effective_limit_bytes,QD.report_limit_bytes,QD.output_tree_limit_bytes],[33554432,67108864,1073741824],"explicit32/64MiB and1GiB capacity boundaries");
same([WD.M_first_write_effective_limit_bytes,WD.report_limit_bytes,WD.output_tree_limit_bytes],[33554432,67108864,1073741824],"same outer inherited capacity boundaries");
need(QD.final_report_encoded_sizes_not_observed&&WD.final_report_encoded_sizes_not_observed,"no invented report fit");
const diff=(old,current)=>{const a=new Map(old.map(p=>[p.path,p])),b=new Map(current.map(p=>[p.path,p]));return{added:current.filter(p=>!a.has(p.path)),removed:old.filter(p=>!b.has(p.path)),same_path_changed:current.filter(p=>a.has(p.path)&&!eq(a.get(p.path),p))};};
const qdelta=diff(before.Ivalue.files,I.files),wdelta=diff(before.WIvalue.files,W.files);
same(qdelta,QD.runtime_inventory.old_successor_path_delta,"complete Q runtime path delta");same(wdelta,WD.runtime_inventory.old_successor_path_delta,"complete outer runtime path delta");
need(qdelta.added.length===33&&qdelta.removed.length===6&&qdelta.same_path_changed.length===0,"Q explicit33 additions/6 retired self paths");
need(wdelta.added.length===36&&wdelta.removed.length===9&&wdelta.same_path_changed.length===0,"outer explicit36 additions/9 retired self paths");
return {
schema:"heptatorch.shared-UA-cold-and-outer.author-binding-review.v1",
status:"PASS_COMPLETE_SMALL_BINDING_REVIEW",
authorship:"This is the Q/outer binding author's review. The same author wrote the shared-UA component and prior M/O components. It is not an independent SOURCE or Batch/M/O review.",
pins,execution:{Q:QD.after,outer:WD.after,actual_authorities:A},
checks,whole_read_count:whole.size,whole_read_bytes:[...whole.values()].reduce((n,p)=>n+p.bytes,0),whole_reads:[...whole.values()],
program_changes:{Q:{literal_edits:23,definitions:17,changed:allowed.Qfunctions,unchanged:12},outer:{literal_edits:14,definitions:15,changed:allowed.Wfunctions,unchanged:13},preflight:{literal_edits:10,definitions:8,changed:allowed.PFfunctions,unchanged:7}},
json_changes:{Q:changes.Qinput.complete_top_level_edits.map(e=>e.key),outer:changes.Winput.complete_top_level_edits.map(e=>e.key)},
runtime:{Q:{files:876,python:130,bytes:103599281},outer:{files:899,python:147,bytes:104534789},current_with_W_and_YAML:901,retained:68,all_runtime_bodies_read:false,two_original_empty_files_preserved:true},
source_scope:{counts:FD.after_counts,original_object_domain:domain.counts,source82:82,client14:14,batch_stages:9,final_index:8,final_root:"shared-ua-entry"},
inventory_changes:{Q:{added:qdelta.added.length,retired:qdelta.removed,changed:0},outer:{added:wdelta.added.length,retired:wdelta.removed,changed:0}},
budget:I.budget,emission:{roles:536,priorities:209,required_whole:25,console_bytes:2097152,original_ordered_prefixes_preserved:true},
capacity:{M_first_write_bytes:33554432,report_bytes:67108864,tree_bytes:1073741824,actual_final_report_sizes_observed:false},
boundaries:{SOURCE_or_closed_entry_execution:false,CPython_execution:false,cold_compiler_linker_execution:false,native_or_numeric_qualification:false,all_runtime_body_read:false,all_current_tree_paths_leased:false,workflow_YAML_in_this_review:false,Actions_or_artifact_GET:false,refs_written:false},
conclusion:"All actual small binding identities, whole forward/inverse derivations, precise descriptor unions and preserved lifecycle contracts checked. Actual execution, report sizes and emitted-packet fit remain unobserved."
};
}
return reviewSharedColdBindings;
