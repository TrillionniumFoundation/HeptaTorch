function reviewSaved24AliasCandidate(H, inputPin, inputRaw, bodies, closure) {
"use strict";
const checks=[];
function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw new Error("saved24-candidate: "+label);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
function read(pin){const raw=bodies[pin.path];need(typeof raw==="string"&&eq(H.identity(raw),id(pin)),"complete three-identity file "+pin.path);return raw;}
need(eq(H.identity(inputRaw),id(inputPin)),"complete input three identities");
const I=JSON.parse(inputRaw);
need(I.schema==="heptatorch.f64-normalization.saved24-output-alias.input.v1","closed candidate schema");
need(eq(I.authority,{native_compilation:false,original_Saved24:false,Torch:false,runtime_qualification:false,full_pytorch_rewrite:false}),"no source-only qualification transfer");
need(I.fixed_dependencies.length===16&&new Set(I.fixed_dependencies.map(x=>x.path)).size===16,"exact16 fixed dependency paths");
for(const p of I.fixed_dependencies)read(p);
const C=JSON.parse(read(I.original_contract)),P=JSON.parse(read(I.original_source_proof)),D=JSON.parse(read(I.complete_function_derivation));
need(eq(C.counts,{client_files:14,cold_processes:53,external_calls:22154,functions:4211,source_files:70,units:52}),"fixed complete current counts");
need(eq(P.after,C.after_source70)&&eq(P.client_after,C.after_client14),"original source proof and current contract endpoints");
need(P.functions===4211&&P.unit_count===52&&P.external_calls_after===22154&&Object.keys(P.ownership).length===4211,"complete current original ownership and counts");
need(P.source_summary.instructions===198436&&P.source_summary.blocks===43186,"original complete instruction and block counts");
need(eq(D.rows,I.whole_function_routes),"complete HIA derivation bound to candidate input");
need(I.whole_function_routes.length===2,"exact two complete function replacements");
const funcs=[];
for(const r of I.whole_function_routes){
 const before=read(r.before),after=read(r.after);let out=before;
 need(P.ownership[r.name]===r.owner_unit&&r.owner_unit==="scan3920v1_01","original owner "+r.name);
 need(P.changed_functions[r.name].after.bytes===r.before.bytes&&P.changed_functions[r.name].after.sha256===r.before.sha256,"current4211 before function "+r.name);
 for(const e of r.edits){need(e.count===1&&out.split(e.before).length===2,"unique forward "+r.name+" "+e.label);out=out.replace(e.before,e.after);}
 need(out===after,"entire forward function "+r.name);
 for(const e of [...r.edits].reverse()){need(out.split(e.after).length===2,"unique inverse "+r.name+" "+e.label);out=out.replace(e.after,e.before);}
 need(out===before,"entire inverse function "+r.name);
 const calls=x=>[...x.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(m=>m[1]);
 const blocks=x=>[...x.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\([^\n]*\)$/gm)].map(m=>m[0]);
 need(before.split("\n")[0]===after.split("\n")[0],"complete declaration preserved "+r.name);
 need(eq(calls(before),calls(after))&&eq(calls(after),r.unchanged_ordered_calls),"all ordered calls preserved "+r.name);
 need(eq(blocks(before),blocks(after))&&eq(blocks(after),r.unchanged_complete_block_headers),"all complete block headers preserved "+r.name);
 funcs.push({name:r.name,before:r.before,after:r.after,calls:calls(after).length,blocks:blocks(after).length,instruction_delta:after.split(" = ").length-before.split(" = ").length});
}
need(funcs.reduce((n,x)=>n+x.instruction_delta,0)===14,"exact14 additional instructions");
need(funcs.reduce((n,x)=>n+x.calls,0)===37&&funcs.reduce((n,x)=>n+x.blocks,0)===18,"all37 call sites and18 block headers");
for(const row of I.complete_original_file_copies){const body=read(row.copy);need(eq(H.identity(body),id(row.original))&&row.original_ref===I.basis_commit&&row.complete_bytes_equal===true,"whole original copy "+row.role);}
need(I.complete_original_file_copies.length===8,"eight complete original sources and controls");
const planRaw=read(I.original_controls.plan),plan=JSON.parse(planRaw),ref=JSON.parse(read(I.original_controls.reference));
need(plan.case_count===plan.cases.length&&plan.case_count===24&&eq(plan.cases.map(c=>c.id),I.original_case_ids),"all24 unchanged original plan rows");
need(plan.cases.filter(c=>c.scenario==="output_alias_mutation").length===6,"six exact original output-alias cases");
need(ref.backend==="torch"&&ref.observed===24&&ref.torch_git==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&eq(ref.cases.map(c=>c.id),I.original_case_ids),"whole fixed original Torch reference");
need(I.original_controls.worker.blob_sha==="23eb433640f201cdfd78d6f9b1a200a56f463302"&&I.original_controls.compare.blob_sha==="8dc19aaa4cfd3fcc571aafa44b05b571f3971107","original worker and comparator byte identity");
need(I.original_controls.owner_observer.path.replace(/[^/]+$/,"")===I.original_controls.owner_client.path.replace(/[^/]+$/,""),"original adjacent Owner transport lookup");
need(I.programs.supervisor.blob_sha==="d4341ebeaea9423433f92b1ea19807445a843724","unchanged original complete supervisor");
need(closure.namespace_existing===null&&closure.supervisor.type==="blob"&&closure.supervisor.sha===I.programs.supervisor.blob_sha,"fixed tree has no new namespace and exact supervisor");
const a=read(I.programs.apply),r=read(I.programs.regression);
for(const [label,fragment] of [
["original complete source validator","old_runtime, old_units, old_summary = builder.check_sources("],
["complete current source ownership","same(old_owner, proof[\"ownership\"])"],
["new full source revalidation","runtime, units, summary = builder.check_sources("],
["exact aggregate and owner inverse","inverse_runtime == parent[RUNTIME] and inverse_unit == parent[UNIT]"],
["all4211 and exact instruction counts","new_parsed[\"instructions\"] == old_parsed[\"instructions\"] + 14 == 198450"],
["complete physical custody","all_input_bytes_and_nine_fields_unchanged"]
])need(a.includes(fragment),"source application "+label);
for(const [label,fragment] of [
["both independent fresh cold builds",'for label in ("cold-a", "cold-b"):'],
["each original builder330 bound",'directory / "supervisor", 330,'],
["original worker600 bound",'600, output, {0}, False'],
["original comparator60 bound",'output / "comparison-supervisor", 60, output, {0, 1}, True'],
["original worker execve",'os.execve(sys.executable, argv, BASE_ENVIRONMENT)'],
["complete link packet",'custody.read(directory / "link.request.bin") == packet'],
["unchanged51 original objects",'all51 unchanged original object bytes'],
["all22154 relocations",'relocations == C["counts"]["external_calls"] == 22154'],
["only all24 actual comparisons pass",'passed = comparison["passed"] == 24'],
["all24 original Owner and fresh replay",'row["replay"]["all_wire_bytes_equal"] is True'],
["whole input revalidation after native",'A.verify_candidate(repository, I, Path(source_report["parent_source"])']
])need(r.includes(fragment),"regression implementation "+label);
need(r.includes('os.uname().machine == "x86_64"')&&!a.includes('os.uname().machine == "x86_64"'),"source application may run ARM; actual native remains x86-64");
need(r.includes('source_report["after_source70"][A.RUNTIME]["sha256"]')&&r.includes('comparison["policy"], plan["comparison_policy"]'),"actual source and exact original comparison policies");
return {schema:"heptatorch.f64-normalization.saved24-output-alias.hosted-candidate-review.v1",status:"PASS_COMPLETE_CANDIDATE_BINDING_ONLY",input:inputPin,checks,check_count:checks.length,complete_fixed_files:I.fixed_dependencies,complete_fixed_file_bytes:I.fixed_dependencies.reduce((n,p)=>n+p.bytes,0),functions:funcs,original24_ids:I.original_case_ids,original_whole_control_pins:I.original_controls,path_closure:closure,scope:{complete_function_inverses:true,complete_original_control_bytes:true,original_fixed_source_contract_whole:true,full_source70_body_restored_or_read:false,actual_CPython_executed:false,actual_HIA_compiled:false,actual_original24_executed:false,numeric_or_full_PyTorch_qualification:false}};
}
