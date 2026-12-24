(async function reviewReachableUnion(readWholePinnedBlob, identityUTF8) {
"use strict";
const DP={"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/complete-publication-derivation.json","blob_sha":"ce7bca10fedaf2c8ca7ed278b8e9722eeeaea1f9","bytes":55551,"sha256":"12e18cac482e0ca9d5ea815819c070101e1e67662e53a17b671200a1c946277e"}, checks=[], facts=[], cache=new Map();
function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v;}
const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function fact(p,raw){need(typeof raw==="string"&&same(identityUTF8(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole "+p.path);facts.push(p);cache.set(p.blob_sha,raw);return raw;}
async function get(p){return fact(p,cache.has(p.blob_sha)?cache.get(p.blob_sha):await readWholePinnedBlob(p));}
function registry(rows){const m=new Map();for(const p of rows){need(p&&same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&Number.isInteger(p.bytes)&&p.bytes>=0,"typed dependency "+p.path);if(m.has(p.path))need(same(m.get(p.path),p),"same dependency "+p.path);m.set(p.path,p);}return [...m.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0);}
function patch(before,edits,label){let v=before;for(const [i,e] of edits.entries()){need(Number.isInteger(e.count)&&e.count>0&&typeof e.old==="string"&&e.old&&typeof e.new==="string"&&e.new&&e.old!==e.new&&v.split(e.old).length-1===e.count,"literal forward "+label+" "+i);v=v.split(e.old).join(e.new);}return v;}
function inverse(after,edits,label){let v=after;for(const [i,e] of [...edits].reverse().entries()){need(v.split(e.new).length-1===e.count,"literal reverse "+label+" "+i);v=v.split(e.new).join(e.old);}return v;}
function section(raw,name){const re=new RegExp("^def "+name+"\\(","m"),m=re.exec(raw);if(!m)throw Error("missing function "+name);const start=m.index,tail=raw.slice(start+1),n=/^(?:def |class |if __name__)/m.exec(tail);return raw.slice(start,n?start+1+n.index:raw.length);}

async function many(pins){for(let n=0;n<pins.length;n+=4){const group=pins.slice(n,n+4),out=await Promise.allSettled(group.map(p=>cache.has(p.blob_sha)?cache.get(p.blob_sha):readWholePinnedBlob(p)));for(let i=0;i<group.length;i++){need(out[i].status==="fulfilled","completed declared input "+group[i].path);fact(group[i],out[i].value);}}}
function replace(raw,before,after,label){need(before&&after&&before!==after&&raw.split(before).length===2,"whole unique replacement "+label);return raw.replace(before,after);}
const D=JSON.parse(await get(DP)),PD=JSON.parse(await get(D.program_derivation)),programs={},jsons={};
for(const r of PD.routes){const b=await get(r.before),a=await get(r.after);need(patch(b,r.edits,r.role)===a,"complete program forward "+r.role);need(inverse(a,r.edits,r.role)===b,"complete program inverse "+r.role);programs[r.role]={before:b,after:a,route:r};}
need(PD.routes.length===10&&PD.routes.reduce((n,r)=>n+r.edits.length,0)===55,"ten complete program routes and55 exact literal groups");
for(const jp of D.json_derivations){const part=JSON.parse(await get(jp));for(const r of part.routes){const b=JSON.parse(await get(r.before)),a=JSON.parse(await get(r.after)),v=JSON.parse(JSON.stringify(b));need(new Set(r.changes.map(c=>c.key)).size===r.changes.length,"distinct JSON fields "+r.role);for(const c of r.changes){need((c.key in v)===c.before_present&&(!c.before_present||same(v[c.key],c.before)),"JSON before "+r.role+" "+c.key);if(c.after_present)v[c.key]=c.after;else delete v[c.key];}need(same(v,a),"whole JSON forward "+r.role);for(const c of [...r.changes].reverse()){need((c.key in v)===c.after_present&&(!c.after_present||same(v[c.key],c.after)),"JSON after "+r.role+" "+c.key);if(c.before_present)v[c.key]=c.before;else delete v[c.key];}need(same(v,b),"whole JSON inverse "+r.role);jsons[r.role]={before:b,after:a,route:r};}}
need(Object.keys(jsons).length===7,"seven complete JSON routes");
const I=jsons.input.after,oldI=jsons.input.before,CD=jsons.composition.after,E=jsons.ordered_composition.after,SW=jsons.source_workflow.after,oldSW=jsons.source_workflow.before,J=jsons.cold_input.after,oldJ=jsons.cold_input.before,W=jsons.cold_workflow.after,oldW=jsons.cold_workflow.before;
const BI=JSON.parse(await get(I.parents.inputs.input)),OI=JSON.parse(await get(I.parents.ordered_client.input)),UI=JSON.parse(await get(I.parents.operator.input));
need(same(E.original_composition,CD)&&same(E.original_composition_pin,I.composition_predecessor)&&E.entire_HIA_070_and53_manifest_unchanged===false,"explicit final ordered composition over repaired HIA");
need(same(I.parents.operator,oldI.parents.operator)&&same(I.final_client14,oldI.final_client14)&&same(I.final_client14,OI.expected_client14),"operator parent and complete final9bf14 unchanged");
need(I.final_client14["heptatorch/_tensor.py"].blob_sha==="9bf8c8b49c9621e6855e2de42f6259f15ef261e7"&&Object.keys(I.final_client14).length===14,"exact ordered final Tensor and14 modules");
need(same(I.parents.inputs.program,BI.programs.apply)&&same(I.parents.ordered_client.program,OI.programs.apply),"both strict repaired producer inputs");
need(same(I.reachable_block_predecessor,{input:jsons.input.route.before,program:programs.program.route.before}),"explicit complete original070 predecessor retained");
const direct=[...Object.values(I.programs),I.manifest,I.derivation,I.composition_predecessor,...Object.values(I.parents).flatMap(v=>Object.values(v)),...Object.values(I.reachable_block_predecessor)];
need(same(I.files,registry([...oldI.files,...UI.files,...BI.fixed_dependencies,...OI.fixed_dependencies,...direct])),"exact complete two-baseline and historical070 registry");
need(I.file_count===281&&I.python_count===135&&I.full_file_bytes===17692958,"complete281/135/17692958 core census");
const packet=JSON.parse(await get(D.candidate_packet)),oldPacket=JSON.parse(await get(D.original_packet)),delta=JSON.parse(await get(D.function_delta));
need(same(BI.function_packet,D.candidate_packet)&&same(BI.reachability_repair.function_delta,D.function_delta)&&same(BI.expected_runtime,D.aggregate.inputs),"complete fixed repaired inputs core");
need(same(packet.complete_function_ownership,oldPacket.complete_function_ownership)&&same(packet.complete_module_dependencies,oldPacket.complete_module_dependencies)&&same(packet.complete_topological_layers,oldPacket.complete_topological_layers),"all4230 owners and whole module DAG unchanged");
need(Object.keys(packet.complete_function_ownership).length===4230&&packet.new_functions.length===19&&packet.changed_functions.length===2,"original19 additions and2 replacements remain exact");

const partIndex=JSON.parse(await get(D.original_aggregate_parts));
await many(partIndex.parts.map(p=>p.pin));
const basis=partIndex.parts.map(p=>cache.get(p.pin.blob_sha)).join("");
need(same(identityUTF8(basis),D.aggregate.basis),"whole original6fa from21 exact UTF8 parts");
let oldInputs=basis;
for(const row of oldPacket.changed_functions)oldInputs=replace(oldInputs,row.before_body,row.body,"old inputs "+row.name);
oldInputs+=oldPacket.new_functions.map(r=>r.body).join("");
need(same(identityUTF8(oldInputs),D.aggregate.old_inputs),"whole original d570 inputs aggregate");
let inputs=oldInputs;
for(const row of delta.changes)inputs=replace(inputs,row.before_body,row.body,"repaired inputs "+row.name);
need(same(identityUTF8(inputs),D.aggregate.inputs),"whole repaired71ecee aggregate");
let oldCombined=oldInputs,combined=inputs,operator=basis;
for(const row of CD.operator_three_complete_routes){need(same(identityUTF8(row.before.body),{blob_sha:row.before.blob_sha,bytes:row.before.bytes,sha256:row.before.sha256})&&same(identityUTF8(row.after.body),{blob_sha:row.after.blob_sha,bytes:row.after.bytes,sha256:row.after.sha256}),"complete operator function identities "+row.name);oldCombined=replace(oldCombined,row.before.body,row.after.body,"old070 "+row.name);combined=replace(combined,row.before.body,row.after.body,"new070 "+row.name);operator=replace(operator,row.before.body,row.after.body,"operator965 "+row.name);}
need(same(identityUTF8(operator),D.aggregate.operator),"whole frozen operator965 aggregate");
need(same(identityUTF8(oldCombined),D.aggregate.old_combined),"whole original070 aggregate");
need(same(identityUTF8(combined),D.aggregate.combined)&&same(D.aggregate.combined,I.final_runtime),"whole repairedacb9 combined aggregate");
let reversed=combined;
for(const row of delta.changes.slice().reverse())reversed=replace(reversed,row.body,row.before_body,"whole070 repair inverse "+row.name);
need(reversed===oldCombined&&oldCombined.length-combined.length===112,"entire original070 inverse exactly112 bytes");
reversed=combined;
for(const row of CD.operator_three_complete_routes.slice().reverse())reversed=replace(reversed,row.after.body,row.before.body,"inputs projection "+row.name);
need(reversed===inputs,"entire repaired inputs inverse preserves all other definitions");
const counts=raw=>({functions:[...raw.matchAll(/^fn .+ entry\(/gm)].length,blocks:[...raw.matchAll(/^block /gm)].length,instructions:raw.split(" = ").length-1});
need(same(counts(combined),{functions:4230,blocks:43415,instructions:199420})&&same(counts(combined),I.runtime_counts)&&I.external_source_call_sites===22398,"whole aggregate counts and22398 exact call contract");
const headers={};for(const m of basis.matchAll(/^fn (\w+)\([^\n]+$/gm))headers[m[1]]=m[0];
const typed=Function(await get(D.typed_checker))();
need(same(typed(packet.new_functions.concat(packet.changed_functions),headers),packet.complete_typed_SSA),"all21 candidate typed observations recomputed");
const moduleRaw=await get(D.candidate_module);let oldModule=moduleRaw;
for(const row of delta.changes.slice().reverse())oldModule=replace(oldModule,row.body,row.before_body,"whole module inverse "+row.name);
need(same(identityUTF8(oldModule),{blob_sha:D.original_module.blob_sha,bytes:D.original_module.bytes,sha256:D.original_module.sha256}),"entire failed892 module restored from ad040");
const manifest=jsons.manifest.after,priorManifest=jsons.manifest.before,mv=JSON.parse(JSON.stringify(priorManifest));
mv.runtime={path:"runtime.hepta",sha256:I.final_runtime.sha256,...I.runtime_counts};mv.units.find(r=>r.name===I.new_unit).sha256=D.candidate_module.sha256;
need(same(mv,manifest)&&manifest.units.length===53,"entire53 manifest changed only repaired aggregate and module");
need(same(identityUTF8(JSON.stringify(sort(manifest),null,2)+"\n"),{blob_sha:I.manifest.blob_sha,bytes:I.manifest.bytes,sha256:I.manifest.sha256}),"exact canonical full manifest bytes");
for(const [name,pin] of Object.entries(CD.final_units)){await get(pin);need(manifest.units.find(r=>r.name===name).sha256===pin.sha256,"complete final source unit identity "+name);}

const es=registry([...oldSW.files,...I.files,D.core_input,...Object.values(SW.programs),jsons.source_workflow.route.before]);
need(same(es,SW.files)&&same(SW.reachability_predecessor_workflow_input,jsons.source_workflow.route.before),"entire original302 plus repaired source closure");
const ej=registry([...SW.files,...oldJ.files,D.source_workflow_input,jsons.cold_input.route.before,...Object.values(J.programs)]);
need(same(ej,J.files)&&same(J.reachability_predecessor_cold_input,jsons.cold_input.route.before),"entire original304 plus repaired cold closure");
const ew=registry([...oldW.files,...J.files,D.cold_input,...Object.values(W.programs),jsons.cold_workflow.route.before]);
need(same(ew,W.files)&&same(W.reachability_predecessor_cold_workflow_input,jsons.cold_workflow.route.before),"entire original308 plus current334 workflow closure");
for(const [name,value,files,py,bytes] of [["core",I,281,135,17692958],["source",SW,322,167,19116867],["cold",J,326,169,19411067],["workflow",W,334,175,19821793]]){
need(value.files.length===files&&value.file_count===files&&value.python_count===py&&value.full_file_bytes===bytes,"exact census "+name);
need(value.files.filter(p=>p.path.endsWith(".py")).length===py&&value.files.reduce((n,p)=>n+p.bytes,0)===bytes&&same(value.files.map(p=>p.path),[...new Set(value.files.map(p=>p.path))].sort()),"whole sorted complete files "+name);
}
for(const p of oldW.files)need(W.files.some(q=>same(p,q)),"original cold workflow dependency retained "+p.path);
need(same(SW.core_input,D.core_input)&&same(W.core_input,D.core_input)&&same(J.source_input,D.core_input)&&same(SW.core_program,I.programs.apply)&&same(J.programs.apply,I.programs.apply)&&same(W.core_program,I.programs.apply),"single exact final composition producer across all consumers");
need(same(J.source_workflow_input,D.source_workflow_input)&&same(W.source_workflow_input,D.source_workflow_input)&&same(W.cold_input,D.cold_input),"exact new SOURCE workflow and cold input bindings");
need(same(J.runtime_counts,I.runtime_counts)&&same(W.source_gate.runtime,I.final_runtime)&&same(SW.source_gate.runtime,I.final_runtime)&&same(W.source_gate.runtime_counts,I.runtime_counts),"whole aggregate identity propagated into producer and all gates");
need(SW.source_gate.core_registry_files===281&&SW.source_gate.core_registry_python===135&&SW.source_gate.core_registry_bytes===17692958&&SW.source_gate.complete_output_files===506,"full281 input and506 output admission");
need(SW.source_gate.strict_metadata_classifier_observations===1438&&SW.source_gate.original_five_family_owner_controls===400&&SW.source_gate.final_None_observations===108&&SW.source_gate.final_inputs_observations===64&&SW.source_gate.final_ordered_observations===12,"all metadata400 and1438 plus public108/64/12 populations preserved");
need(same(SW.source_gate.complete_final_client14,I.final_client14)&&same(W.source_gate.complete_final_client14,I.final_client14),"final14 completely bound in both SOURCE consumers");
for(const k of ["deadlines_seconds","budgets","console","execution","retained_files","retained_commit","retained_tree","recovery_input","recovery_programs","recovery_program_files","public_context_fields"])need(same(SW[k],oldSW[k])&&same(W[k],oldW[k]),"original SOURCE and cold workflow field unchanged "+k);
need(SW.console.roles.length===44&&W.console.roles.length===60&&W.console.one_shared_budget_bytes===2097152&&same(W.console,oldW.console),"all original60 roles and failure priority inside one2MiB");
for(const k of ["builder_seconds","tool_seconds","cold_count","processes_each","products_each","output_tree_bytes","complete_report_bytes","process_receipt_bytes","external_source_call_sites","unchanged_object_count","changed_owner_units","original_contract","known_GC_release_blocker_pending"])need(same(J[k],oldJ[k]),"original cold acceptance bound unchanged "+k);
need(J.units_each===53&&J.processes_each===54&&J.products_each===57&&J.external_source_call_sites===22398&&J.unchanged_object_count===46&&J.builder_seconds===330&&J.tool_seconds===120,"complete53 modules54 processes57 products46 object comparisons22398 relocations");
need(same(I.future_original46_objects,oldI.future_original46_objects)&&same(I.budgets,oldI.budgets),"all original46 object bodies and core limits preserved");
for(const role of ["source:stage","source:syntax","source:emit","cold:syntax","cold:emit"]){
for(const m of programs[role].before.matchAll(/^def (\w+)\(/gm))need(section(programs[role].before,m[1])===section(programs[role].after,m[1]),"whole preserved function "+role+"."+m[1]);}
need(section(programs["source:runner"].after,"read_source")===section(programs["cold:runner"].after,"read_source"),"same complete stopped SOURCE reader in both callers");
const Q=programs["cold:Q"].after,core=programs.program.after,reader=programs["source:runner"].after;
for(const phrase of ['A.whole_tree(custody, original_client, C["after_client14"])','A.whole_tree(custody, build_client, JI["expected_client14"])','A.whole_tree(custody, public_client, I["final_client14"])'])need(Q.includes(phrase),"three distinct actual client trees "+phrase);
need(Q.includes('R.stopped(A, custody, S, directory, argv, 2040, saved, {0}, True)')&&Q.includes('complete506_source_outputs_verified=True'),"two stopped SOURCE processes and complete506 admission precede cold");
need(core.includes("reachability_projection = original070_reachability_projection(root, I, custody, bases, D, E, final)")&&core.includes("complete_original070_reachability_projection=reachability_projection"),"actual final composition calls and retains complete inverse projection");
need(reader.includes('len(expected_names) == 506')&&reader.includes('len(fixed) == 282')&&reader.includes('len(cfg["complete19_current_graphs"]) == 19')&&reader.includes('len(cfg["complete_two_original_rejections"]) == 2'),"all506 outputs282 fixed facts and19/2 additions required");
const Bprogram=await get(I.parents.inputs.program),Bcontrols=await get(BI.programs.controls),Ocontrols=await get(OI.programs.controls);
need(Bprogram.includes("reachability_projection = controls.repair_provenance(")&&Bcontrols.includes("reachability = reachability_controls(A, packet, parsed_after, old_packet, delta, signatures)"),"underlying strict producer actually retains original whole lineage and19/2 SOURCE");
for(const name of ["input_observation","input_controls","client_controls"]){const oldControlPin=JSON.parse(await get(jsons.input.before.parents.ordered_client.input)).programs.controls;const oldControl=await get(oldControlPin);need(section(oldControl,name)===section(Ocontrols,name),"all original ordered client exercise unchanged "+name);}
await many(W.files);
const wf=programs["cold:workflow"].after,marker="          sparse-checkout: |\n",start=wf.indexOf(marker)+marker.length,end=wf.indexOf("      - name: Check out fixed versioned",start),actual=wf.slice(start,end).trimEnd().split("\n").map(x=>x.trim().slice(1));
need(same(actual,D.checkout)&&same(actual,[...W.files.map(p=>p.path),D.workflow_input.path,D.workflow.path].sort())&&actual.length===336,"all336 fixed current checkout entries");
need(D.retained.length===68&&same(D.retained,W.retained_files),"all68 unchanged retained carrier paths");
need(wf.split(D.workflow_input.sha256).length-1===3&&wf.includes(W.programs.syntax_preflight.sha256),"all three input bindings and whole pre-import compile hash");
need(wf.includes("    runs-on: ubuntu-24.04")&&wf.includes("    timeout-minutes: 165")&&wf.includes("        timeout-minutes: 150")&&wf.includes("permissions:\n  contents: read"),"original x86 combined envelope and read-only workflow permissions");
need(Object.values(D.qualifications).every(v=>v===false),"no inherited actual execution or numerical qualification");
return {schema:"heptatorch.operator-inputs-union.reachable-complete-hosted-review.v1",status:"PASS_COMPLETE_HOSTED_SOURCE_DERIVATION_ONLY",assertions:checks.length,complete_checks:checks,whole_inputs:facts,whole_versions:facts.length,whole_bytes:facts.reduce((n,p)=>n+p.bytes,0),aggregate:D.aggregate,closure:D.closure,current_checkout:336,retained_checkout:68,all_output_count:506,metadata_client_domains:"original hardsigmoid14 / exact JI-derived metadata14 / final ordered9bf14",GC_repair_included:false,actual_CPython:false,actual_HIA_compilation:false,actual_HIA_execution:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
})
