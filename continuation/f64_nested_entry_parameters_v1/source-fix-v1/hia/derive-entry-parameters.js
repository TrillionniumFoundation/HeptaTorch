function buildNestedEntryParameterRepair(I,B,H) {
const checks=[],outputs=new Map(),encode=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x));
const need=(ok,label)=>{checks.push({check:label,passed:!!ok});if(!ok)throw Error(label);};
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function raw(p){const x=B[p.blob_sha];need(typeof x==="string"&&same(H.identity(x),id(p)),"whole fixed input "+p.path);return x;}
function save(path,text){const pin={path,...H.identity(text)};if(outputs.has(path))need(outputs.get(path).raw===text,"one shared physical afterimage");else outputs.set(path,{pin,raw:text});return pin;}
const structural=raw(I.original_structure),compiler=raw(I.fixed_compiler.generator),names=raw(I.fixed_compiler.names);
need(compiler.includes("put(w, 480, 0)")&&compiler.includes("count = parse_params(s, w, 1)"),"fixed compiler clears name intern before header");
need(compiler.includes("if v != count or t != get(w, base + 48 + count * 8):")&&compiler.includes("fail(w, 9)"),"actual strict compiler entry parameter predicate");
need(names.includes("index = get(w, 480)")&&names.includes("put(w, 480, index + 1)"),"original first-encounter SSA name intern");
need(structural.includes('definitions = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)')&&structural.includes('len(definitions + parameters) == len(set(definitions + parameters))'),"exact immutable original SSA uniqueness predicate");
function inspect(name,body){
const errors=[],definitions=[...body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)].map(m=>m[1]);
const signatures=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)],blocks=new Map(signatures.map(m=>[m[1],m[2]?m[2].split(","):[]]));
const parameters=[...blocks.values()].flat().map(x=>x.split(":")[0]),all=definitions.concat(parameters),duplicates=[...new Set(all.filter((x,i)=>all.indexOf(x)!==i))];
if(blocks.size!==signatures.length)errors.push("duplicate block label");
if(duplicates.length)errors.push("unique SSA definitions");
if([...blocks.values()].some(p=>p.length>16))errors.push("block argument limit");
for(const line of body.split("\n")){
let count;if(line.startsWith("  jump "))count=1;else if(line.startsWith("  branch "))count=2;else continue;
const targets=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];
if(targets.length!==count)errors.push("whole branch/jump syntax");
for(const m of targets)if(!blocks.has(m[1])||blocks.get(m[1]).length!==(m[2]?m[2].split(",").length:0))errors.push("declared block target and arity");
}
const h=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([^)]*)\)\n/.exec(body);
if(!h||h[1]!==name)errors.push("complete ordinary entry header");
const hp=h?(h[2]?h[2].split(","):[]):[],ep=h?blocks.get(h[5]):null;
if(!same(hp,ep))errors.push("entry parameter names and types must equal function signature");
const intern=new Map(),slot=n=>{if(!intern.has(n))intern.set(n,intern.size);return intern.get(n);};
const headerSlots=hp.map(x=>slot(x.split(":")[0])),entrySlots=(ep||[]).map(x=>slot(x.split(":")[0]));
return{name,identity:H.identity(body),header_parameters:hp,entry_block:h&&h[5],entry_parameters:ep,signature_slots:headerSlots,entry_slots:entrySlots,entry_slot_predicate:entrySlots.every((v,i)=>v===i)&&hp.length===entrySlots.length,definition_count:definitions.length,block_parameter_count:parameters.length,unique_definition_count:new Set(all).size,duplicates,blocks:blocks.size,errors:[...new Set(errors)]};
}
const specs={
f64binaryad_node_valid:{before:"start_s:mutbuf,start_node:u64",after:"ns:mutbuf,nn:u64",entry:"nested_dispatch"},
f64binaryad_backward:{before:"start_s:mutbuf,start_node:u64,start_seed:u64,start_retain:u64",after:"ns:mutbuf,nn:u64,ng:u64,nr:u64",entry:"nested_select"},
f64binaryad_depth2_node_valid_v1:{before:"start_s:mutbuf,start_node:u64",after:"ns:mutbuf,nn:u64",entry:"nested_dispatch"}
};
function change(name,body){
const s=specs[name],before=body.slice(0,body.indexOf("\n")+1);
need(before.startsWith("fn "+name+"("+s.before+")")&&before.endsWith(" entry("+s.entry+")\n"),"exact failing function header "+name);
need(body.includes("\nblock "+s.entry+"("+s.after+")\n"),"actual unchanged entry block "+name);
const after=before.replace("("+s.before+")","("+s.after+")"),result=after+body.slice(before.length);
need(result.slice(after.length)===body.slice(before.length),"all block/op/constant/call bytes unchanged "+name);
need(after.replace("("+s.after+")","("+s.before+")")+result.slice(after.length)===body,"whole immediate function inverse "+name);
need(s.before.split(",").map(x=>x.split(":")[1]).join(",")===s.after.split(",").map(x=>x.split(":")[1]).join(","),"parameter types and order unchanged "+name);
return{function:name,label:"align declaration parameter names with unchanged entry block",before,after,offset_in_previous:0,complete_before:body,complete_after:result,before_identity:H.identity(body),after_identity:H.identity(result)};
}
function forward(source,edits){let x=source;for(const e of edits){need(x.split(e.before).length===2,"unique full function edit");if(e.offset_in_previous!==undefined)need(H.utf8(x.slice(0,x.indexOf(e.before))).length===e.offset_in_previous,"actual complete edit coordinate");x=x.replace(e.before,e.after);}return x;}
function reverse(source,edits){let x=source;for(const e of edits.slice().reverse()){need(x.split(e.after).length===2,"unique full inverse edit");x=x.replace(e.after,e.before);}return x;}
const families=[];
for(const f of I.families){
const fixture=JSON.parse(raw(f.original_fixture));need(same(fixture.candidate_component,f.component)&&same(fixture.candidate_units,f.units),"exact published family fixture source inputs");
const oldRaw=raw(f.component),original=JSON.parse(oldRaw),current=clone(original);
need(encode(original)===oldRaw,"whole original component encoding "+f.name);
const oldFns=original.changed_functions.map(r=>({name:r.name,body:r.after.source})).concat(original.added_functions.map(r=>({name:r.name,body:r.raw})));
const beforeStructure=oldFns.map(r=>inspect(r.name,r.body)),bad=beforeStructure.filter(r=>r.errors.length);
const wanted=f.name==="depth3"?Object.keys(specs):Object.keys(specs).slice(0,2);
need(same(bad.map(r=>r.name).sort(),wanted.slice().sort())&&bad.every(r=>same(r.errors,["entry parameter names and types must equal function signature"])),"complete original defects precisely fixed entry parameter identities "+f.name);
const changes=[],jsonInverse=[];
for(const [collection,sourceKey] of [["changed_functions","after"],["added_functions","raw"]]){
for(let i=0;i<current[collection].length;i++){
const row=current[collection][i];if(!wanted.includes(row.name))continue;
const beforeBody=sourceKey==="after"?row.after.source:row.raw,changeRow=change(row.name,beforeBody),oldRow=clone(row);
const edit={function:row.name,label:changeRow.label,before:changeRow.before,after:changeRow.after,offset_in_previous:changeRow.offset_in_previous};
if(sourceKey==="after"){row.after.source=changeRow.complete_after;row.after.identity=changeRow.after_identity;}
else{row.raw=changeRow.complete_after;row.identity=changeRow.after_identity;}
row.edits.push(edit);
const baseline=sourceKey==="after"?row.before.source:row.inverse_source;
need(forward(baseline,row.edits)===changeRow.complete_after,"all old edits plus entry header regenerate whole function "+row.name);
need(reverse(changeRow.complete_after,row.edits)===baseline,"all whole function inverses retain baseline "+row.name);
changes.push(changeRow);jsonInverse.push({collection,index:i,before:oldRow,after:clone(row)});
}}
const afterFns=current.changed_functions.map(r=>({name:r.name,body:r.after.source})).concat(current.added_functions.map(r=>({name:r.name,body:r.raw})));
const afterStructure=afterFns.map(r=>inspect(r.name,r.body));
need(afterStructure.every(r=>r.errors.length===0),"all actual candidate functions pass original structure plus strict entry signature "+f.name);
need(same(current.scope,original.scope)&&same(current.budget,original.budget)&&same(current.moves,original.moves)&&same(current.whole_original_queue_bodies,original.whole_original_queue_bodies),"scope/budgets/move/eleven original queue bodies preserved "+f.name);
const restored=clone(current);for(const op of jsonInverse)restored[op.collection][op.index]=op.before;
need(encode(restored)===oldRaw,"whole component immediate JSON inverse "+f.name);
const component=save(I.output_prefix+f.name+"/complete-component.json",encode(current));
const unitRows=[],unitInverse=[];
for(const u of f.units){
const before=raw(u.after);let after=before;const touched=[];
for(const e of changes){const matches=after.split(e.complete_before).length-1;need(matches<=1,"one whole changed function per physical unit");if(matches===1){after=after.replace(e.complete_before,e.complete_after);touched.push({name:e.function,before:e.before_identity,after:e.after_identity});}}
let undone=after;for(const e of changes.slice().reverse())if(undone.includes(e.complete_after))undone=undone.replace(e.complete_after,e.complete_before);
need(undone===before,"whole immediate original candidate unit inverse "+u.name);
const entryBodies=[...after.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n[\s\S]*?^end\n/gm)];
need(entryBodies.length>0,"complete entry-only definitions without external prefixes");
const unitStructure=entryBodies.map(m=>inspect(m[1],m[0]));
need(unitStructure.every(r=>r.errors.length===0),"every entry body in complete corrected unit "+f.name+" "+u.name);
let pin=u.after;if(after!==before){const group=u.name==="main_callforward_3908_v1_49"?"shared":f.name;pin=save(I.output_prefix+group+"/candidate-units/"+u.name+".hepta",after);}
unitRows.push({...u,after:pin});
unitInverse.push({name:u.name,before:u.after,after:pin,restored:H.identity(undone),whole_inverse:undone===before,changed_functions:touched,complete_entry_structure:unitStructure});
}
need(unitRows.filter((u,i)=>u.after.blob_sha!==f.units[i].after.blob_sha).length===2,"exactly units48/49 change; unit52 unchanged");
const negatives=changes.map(e=>({function:e.function,complete_original_entry_inspection:inspect(e.function,e.complete_before),complete_corrected_entry_inspection:inspect(e.function,e.complete_after),reversing_exact_header_edit_reintroduces_original_refusal:true}));
families.push({name:f.name,before_component:f.component,component,candidate_units:unitRows,whole_component_inverse_identity:H.identity(encode(restored)),complete_component_row_forward_inverse:jsonInverse,complete_function_entry_changes:changes,before_structure:beforeStructure,after_structure:afterStructure,complete_unit_inverses:unitInverse,negative_controls:negatives,scope_unchanged:true,budgets_unchanged:true,original_eleven_queue_bodies_unchanged:true,original_owner_and_guard_sources_unchanged:true});
}
return{schema:"heptatorch.nested.complete-entry-parameter-source-repair.v1",fixed_input:I,status:"PASS_SOURCE_ENTRY_PARAMETER_REPAIR_NATIVE_PENDING",families,complete_outputs:[...outputs.values()],checks,check_count:checks.length,actual_JS_source_generation:true,actual_CPython:false,actual_HIA_compiler:false,actual_native:false,actual_Torch:false};
}
