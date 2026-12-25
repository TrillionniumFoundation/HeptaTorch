return async function reviewSharedEntryComponent(IO,H,inputPin) {
"use strict";
const checks=[],readFiles=[],need=(x,m)=>{if(!x)throw Error("shared-entry review: "+m);checks.push(m);};
const same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m),simple=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const read=async p=>{const raw=await IO.read(p);same(H.identity(raw),simple(p),"whole identity "+p.path);if(!readFiles.some(x=>x.path===p.path))readFiles.push({path:p.path,...H.identity(raw)});return raw;};
const I=JSON.parse(await read(inputPin));
same(I.schema,"heptatorch.shared-ua-entry.component-input.v1","input schema");
same(I.actual_execution,false,"no execution claim");
same(I.selected_files,I.files.length,"selected file count");
same(I.total_selected_bytes,I.files.reduce((s,p)=>s+p.bytes,0),"selected byte count");
same(new Set(I.files.map(p=>p.path)).size,I.files.length,"unique paths");
const bodies={};for(const p of I.files)bodies[p.path]=await read(p);
const D=JSON.parse(bodies[I.derivation.path]),p=D.inputs,parent=JSON.parse(bodies[D.parent_derivation.path]);
same(I.profile,D.profile,"profile");
same(I.original_limits,D.original14_limits,"input limits");
same(D.original14_limits,parent.original14_limits,"all fourteen parent limits");
same(Object.keys(D.original14_limits).length,14,"fourteen limits exact");
same(D.parent_counts,parent.after_counts,"parent counts");
same(simple(p.before),parent.source82_after[D.unit_path],"actual finalseven unit provenance");
same(simple(p.witness.owner),parent.source82_after[D.owner_original_path],"actual owner provenance");
same(simple(p.witness.builder),parent.source82_after["tools/current_runtime/build.py"],"original builder provenance");
same(D.module_dependencies.before,parent.module_plan.dependencies.scan3920v1_28,"actual dependency list");
same(D.module_dependencies.after,D.module_dependencies.before,"dependencies unchanged");
same(I.program,p.transform,"transform binding");
const F=Function("return "+bodies[p.transform.path])()(H);
same(F.name,"shared_ua_entry_dispatch_v1","helper name");
const out=F.derive(bodies[p.before.path],bodies[p.witness.owner.path]);
same(out.after,bodies[p.after.path],"complete after unit regenerated");
same(out.helper,bodies[p.helper.path],"complete helper regenerated");
same(out.inverse(out.after),out.before,"whole unit exact inverse");
same(out.edits,D.complete_literal_edits,"all full literal edits");
same(out.before_census,D.before_census,"before census");
same(out.after_census,D.after_census,"after census");
same(out.after_census,I.expected_unit_counts,"input census");
same(out.mode_projections,D.full_mode_projections,"six complete projections");
same(out.old_audit,D.complete_old_and_new_audits.before,"all old audits");
same(out.new_audit,D.complete_old_and_new_audits.after,"all new audits");
same(out.local_callback_search,D.local_callback_search,"no callback search");
const before=F.parseUnit(out.before),after=F.parseUnit(out.after),owner=F.parseUnit(bodies[p.witness.owner.path]);
same(before.exports,D.exports_before,"old exports");
same(after.exports,D.exports_after,"new exports");
same(after.exports,[...before.exports,F.name],"94 exports exact order plus helper");
same(Object.keys(before.imports),D.imports_before,"all old imports");
same(Object.keys(after.imports),D.imports_after,"all new imports");
same(Object.keys(before.imports).filter(n=>n!=="so_saved_live"),Object.keys(after.imports),"only unused external removed");
for(const n of Object.keys(before.definitions)){
 same(before.signatures[n].header,after.signatures[n].header,"original ABI "+n);
 if(!F.modes.some(r=>r.name===n))same(before.definitions[n],after.definitions[n],"unchanged complete body "+n);
}
const unchanged=Object.keys(before.definitions).filter(n=>!F.modes.some(r=>r.name===n)).map(n=>({name:n,identity:H.identity(before.definitions[n])}));
same(unchanged.length,88,"88 unchanged bodies");
same(unchanged,D.unchanged_complete_definitions,"88 full identities");
same(Object.keys(before.definitions).map(name=>({name,header:before.signatures[name].header})),D.retained_original_headers,"94 full headers");
same(out.before.split("so_saved_live").length,2,"removed name only declaration");
same(out.after.split("so_saved_live").length,1,"declaration absent after");
need(owner.exports.includes("so_saved_live")&&owner.definitions.so_saved_live,"real owner preserved");
for(const n of D.removed_external.retained_same_owner_imports){
 need(after.imports[n]&&owner.exports.includes(n),"same owner retained import "+n);
 same(after.signatures[n].params.map(p=>p.type),owner.signatures[n].params.map(p=>p.type),"owner parameters "+n);
 same(after.signatures[n].results,owner.signatures[n].results,"owner results "+n);
 same(after.signatures[n].effects,owner.signatures[n].effects,"owner effects "+n);
}
for(const row of F.modes){
 same(F.specialize(out.helper,before.definitions.adam_scalar64_ua_entry,row.mode),before.definitions[row.name],"complete mode projection "+row.mode);
 const b=F.parseFunction(after.definitions[row.name]).blocks;
 same(b.length,1,"single wrapper block "+row.mode);
 same(b[0].ops,[
  '  shared_mode:u64 = const() {"value":'+row.mode+"}",
  '  shared_return:u32 = call(v0,v1,v2,v3,shared_mode) {"function":"'+F.name+'"}'
 ],"closed mode and exact resource forwarding "+row.mode);
 same(b[0].term,"  ret(shared_return)","unchanged scalar return "+row.mode);
 F.auditFunction(after.definitions[row.name],after.signatures);
}
const hf=F.parseFunction(out.helper),ha=F.auditFunction(out.helper,after.signatures),old=Object.values(out.old_audit)[0];
same([ha.blocks,ha.instructions,ha.edges,ha.edge_words,ha.ssa_names,ha.max_block_parameters],[71,303,99,1389,985,13],"complete helper metrics");
same(ha.parameter_types,["readbuf","mutbuf","mutbuf","mutbuf","u64"],"helper resource and mode types");
same(ha.returns,["u32"],"u32 result domain retained");
same(hf.effects,["read","write","trap"],"effects retained");
need(ha.max_block_parameters<=16&&ha.ssa_names<=2048&&ha.blocks<=256,"function limits retained");
const longest=[...out.helper.matchAll(/\b[A-Za-z_][A-Za-z0-9_]*\b/g)].reduce((s,m)=>m[0].length>s.length?m[0]:s,"");
need(longest.length<=128,"identifier bound");
need(!/ = (?:buffer\.(?:new|try_new|drop)|chain\.|borrow\.|loan\.)/.test(out.helper),"no new owned constructor or loan operation");
const base=F.parseFunction(before.definitions.adam_scalar64_ua_entry);
for(const[name,count]of [["b2",2],["b23",4],["b27",4]])same(hf.blocks.find(b=>b.name===name).ops.slice(0,count),base.blocks.find(b=>b.name===name).ops.slice(0,count),"complete prefix before "+name+" dispatch");

const ext=raw=>{const u=F.parseUnit(raw),rows={};for(const[n,b]of Object.entries(u.definitions))rows[n]=[...b.matchAll(/ = call\([^)]*\) \{"function":"([^"]+)"\}/g)].filter(m=>Object.hasOwn(u.imports,m[1])).length;return{total:Object.values(rows).reduce((a,b)=>a+b,0),selected:Object.fromEntries(Object.entries(rows).filter(([n])=>F.modes.some(r=>r.name===n)||n===F.name))};};
const eb=ext(out.before),ea=ext(out.after);
same({before:eb,after:ea,delta:ea.total-eb.total},D.external_call_occurrences,"all external occurrences");
same([eb.total,ea.total],[1303,1153],"actual unit external call counts");
const expected={...parent.after_counts,functions:parent.after_counts.functions+1,blocks:parent.after_counts.blocks+out.after_census.blocks-out.before_census.blocks,instructions:parent.after_counts.instructions+out.after_census.instructions-out.before_census.instructions,external_calls:parent.after_counts.external_calls+ea.total-eb.total};
same(expected,D.expected_integration_counts,"explicit 4397 expected counts");
same({functions:1,blocks:out.after_census.blocks-out.before_census.blocks,instructions:out.after_census.instructions-out.before_census.instructions,external_calls:ea.total-eb.total},I.expected_global_delta,"changed unit delta");
const builder=bodies[p.witness.builder.path];
need(builder.includes('require(set(unit["exports"]) == unit["definitions"].keys(), "core unit must export all its functions")'),"original core export gate");
need(builder.includes('("functions", len(signatures))'),"signature cap includes imports");
same(out.after_census.signatures,256,"unchanged signature cap");
for(const[k,v]of [["blocks",out.after_census.blocks],["instructions",out.after_census.instructions],["source_bytes",out.after_census.source_bytes]])need(v<=D.original14_limits[k],"original unit cap "+k);
const g=bodies[p.witness.generator.path],names=bodies[p.witness.names.path],multi=bodies[p.witness.multi_results.path],sp=JSON.parse(bodies[p.witness.stack_profile.path]);
const pyfn=(raw,name)=>{const s=raw.indexOf("\ndef "+name+"(");need(s>=0,"complete fixed compiler function "+name);const e=raw.indexOf("\ndef ",s+1);return raw.slice(s+1,e<0?undefined:e+1).replace(/'''\s*$/,"");};
const mem=pyfn(g,"mem"),copyArg=pyfn(g,"copy_argument"),edge=pyfn(g,"edge"),start=pyfn(g,"function_start"),operation=pyfn(g,"operation"),instruction=pyfn(g,"instruction");
need(mem.includes("emit(o, w, 72)")&&mem.includes("emit(o, w, opcode)")&&mem.includes("emit(o, w, 128 + reg * 8 + base)")&&mem.includes("emit4(o, w, disp)"),"mem fixed seven bytes");
need(copyArg.includes("load_var(o, w, 0, v, 0)")&&copyArg.includes("0 - frame(w) + i * 16")&&copyArg.includes("if t >= 6 and t <= 9:"),"resource-aware copy template");
need(edge.includes("copy_argument(o, w, v, i, t)")&&edge.includes("store_var(o, w, v, 0)")&&edge.includes("store_var(o, w, v, 1)"),"edge stages and reloads complete words");
need(pyfn(g,"load_var").includes("mem(o, w, 139")&&pyfn(g,"store_var").includes("mem(o, w, 137"),"four mem operations per edge word");
need(start.includes("if amount > 4096:")&&start.includes("remain = remain - amount"),"stack page probes");
need(instruction.includes("emit8(o, w, x)")&&instruction.includes("copy_argument(o, w, av, i, typ)")&&instruction.includes("call_results(o, w, x)"),"constant and call template");
need(operation.includes("load_var(o, w, 1, b, 0)")&&operation.includes("if op >= @compare.eq@ and op <= @compare.ge@:"),"scalar comparison template");
need(pyfn(multi,"call_results").includes("mem(o, w, 139, 0, 5, 0 - frame(w) + 512 + i * 16)")&&pyfn(multi,"return_results").includes("emit(o, w, 201)"),"original result and return template");
need(pyfn(names,"read_value_name").includes("index = get(w, 480)")&&pyfn(names,"read_value_name").includes("put(w, 480, index + 1)"),"discovery-order SSA indices");
same(sp.compiler.executable_sha256,D.compiler_source_provenance.compiler_executable_sha256,"fixed compiler identity record");
same(sp.stack_contract.frame_formula,D.stack_contract.formula,"original frame formula");
same(sp.stack_contract.call_and_saved_rbp_bytes,16,"call and saved rbp bytes");
const frame=n=>(n+1)*16+576;
same([frame(old.ssa_names),frame(ha.ssa_names),frame(6)],[12304,16352,688],"static frame calculations");
same(frame(ha.ssa_names)+frame(6)-frame(old.ssa_names)+16,4752,"matched-mode path increment only");
same(D.stack_contract.global_graph_path_delta,null,"global stack not inferred");
const constants=hf.blocks.flatMap(b=>b.ops).filter(s=>/^  shared_(frame|typed|optimizer)_value_\d+:u64 = const/.test(s)).length;
const comparisons=hf.blocks.flatMap(b=>b.ops).filter(s=>/^  shared_(frame|typed|optimizer)_eq_\d+:bool = compare.eq/.test(s)).length;
same([constants,comparisons],[8,9],"exact added selector operations");
const b=D.template_accounting;
same([b.word_copy_before,b.word_copy_after],[6*old.edge_words,ha.edge_words],"all transferred machine words");
same(b.word_copy_byte_net,(6*old.edge_words-ha.edge_words)*28,"net edge-copy template bytes");
same(b.new_wrapper_byte_upper_each,4+11+7+8*14+17+(9*14+19+14)+23,"full wrapper template cost");
same(b.new_wrappers_byte_upper,6*b.new_wrapper_byte_upper_each,"six wrapper costs");
same(b.extra_helper_entry_parameter_bytes,14,"one extra scalar entry copy");
same(Math.ceil(frame(old.ssa_names)/4096),Math.ceil(frame(ha.ssa_names)/4096),"same old/helper probe count");
same(b.extra_hook_calls_byte_upper,4*(2*14+19+14)+2*(11*14+19+14)+3*(11*14+19+14),"all added hook calls");
same(b.new_selector_instructions_byte_upper,constants*17+comparisons*30,"all added selector op costs");
same(b.new_branch_predicate_byte_upper,comparisons*16,"all added branch predicate costs");
same(b.conservative_template_net_byte_lower,b.word_copy_byte_net-b.new_wrappers_byte_upper-b.extra_helper_entry_parameter_bytes-b.extra_hook_calls_byte_upper-b.new_selector_instructions_byte_upper-b.new_branch_predicate_byte_upper,"conservative source-template calculation");
same(b.conservative_template_net_byte_lower,115791,"static template delta");
need(b.classification.includes("not emitted machine code"),"not a machine result");
need(bodies[p.witness.owned_additions.path].includes("text = get(w, 56) - 64"),"export metadata follows captured text");
need(D.name_collision_boundary.complete_64_definition_import_export_scan.startsWith("Pending"),"full scope pending");
return {
 schema:"heptatorch.main64.shared-entry-component-review.v1",status:"PASS_LIMITED_STATIC_SOURCE_COMPONENT",profile:I.profile,
 input:inputPin,derivation:I.derivation,program:I.program,
 evidence_kind:"Hosted JavaScript whole source construction/inverse, six mode-specializations, local SSA/call/edge audit and frozen emitter-source accounting. No CPython or native execution.",
 checks:checks.length,check_labels:checks,whole_files:readFiles.length,whole_bytes:readFiles.reduce((s,p)=>s+p.bytes,0),readback:readFiles,
 before_unit:p.before,after_unit:p.after,helper:p.helper,unit_before:out.before_census,unit_after:out.after_census,
 expected_integration_counts:expected,expected_counts_are_not_full_aggregate_qualification:true,
 external_occurrences:D.external_call_occurrences,
 semantics:{mode_projections:out.mode_projections,old_audits:out.old_audit,new_audits:out.new_audit,unchanged_other_bodies:88,old_headers_preserved:94,local_callback_search:out.local_callback_search},
 template_accounting:b,stack_contract:D.stack_contract,name_collision_boundary:D.name_collision_boundary,
 required_future_checks:D.integration_requirements,
 limitations:["This is the component author's review. Separate independent peer scope must be identified.",
 "No complete 64-unit/source82 closure, aggregate construction, global callers or global stack graph is recomputed here.",
 "The 115791 B number is fixed-source template accounting; actual .text, ELF, relocation, stack and link results are pending.",
 "No prior native or numerical population qualification transfers to the explicit 4397-function successor."]
};
}
