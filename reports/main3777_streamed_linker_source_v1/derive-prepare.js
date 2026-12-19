function deriveMain3777SourcePreparation(input,identity){
 const need=(v,m)=>{if(!v)throw new Error(m);},pin=x=>({bytes:x.bytes,sha256:x.sha256});
 let source=input.complete_original;
 need(identity(source).bytes===11007&&identity(source).sha256==="e9d1b82e0d84295c415cee1404e1dbf6e1d80bee878491bd5b93f67658f398e8","fixed original3727 compose source");
 const edits=[];
 function one(before,after,label){
   need(source.split(before).length-1===1,"one original interval "+label);
   const offset=source.indexOf(before),prior=source,next=source.replace(before,after);
   need(next.split(after).length-1===1&&next.replace(after,before)===prior,"whole inverse "+label);
   need(next.slice(offset,offset+after.length)===after&&next.slice(0,offset)+before+next.slice(offset+after.length)===prior,"coordinate inverse "+label);
   edits.push({label,offset,before,after,original:identity(prior),candidate:identity(next)});
   source=next;
 }
 function all(before,after,label){
   const offsets=[];for(let at=0;(at=source.indexOf(before,at))>=0;at+=before.length)offsets.push(at);
   need(offsets.length>0,"nonempty exact population "+label);
   for(let i=offsets.length-1;i>=0;i--){
     const at=offsets[i],prior=source,next=source.slice(0,at)+after+source.slice(at+before.length);
     need(next.slice(0,at)+before+next.slice(at+after.length)===prior,"coordinate inverse "+label);
     edits.push({label,offset:at,before,after,original:identity(prior),candidate:identity(next)});
     source=next;
   }
 }
 const oldPrelude=source.slice(0,source.indexOf("EXPECTED_EXTERNAL = "));
 const prelude=input.prelude.replace("__LOCK_PIN__",JSON.stringify(pin(input.lock_pin))).replace("__BUILDER_PIN__",JSON.stringify(pin(input.builder_pin)));
 one(oldPrelude,prelude,"standalone fixed-byte source input custody");
 const startAt=source.indexOf("def compose(output, base, contract):"),endAt=source.indexOf("    parsed = builder.parse_source(source)\n",startAt)+"    parsed = builder.parse_source(source)\n".length;
 need(startAt>0&&endAt>startAt,"original compose begin interval");
 one(source.slice(startAt,endAt),input.start,"actual whole two-parent composer and five literal parts");
 one('{"functions": 3727, "blocks": 39639, "instructions": 168497}','{"functions": 3777, "blocks": 40065, "instructions": 171456}',"whole actual3777 counts");
 one('"all complete actual main3727 source counts"','"all complete actual main3777 source counts"',"count label");
 one('checker_paths = contract["basis_checker_paths"]','checker_paths = lock["basis_checker_paths"]',"original checker paths");
 for(const name of ["structure","calls","ssa"]){
   one('inputs.module(common.relative(common.ROOT, checker_paths["'+name+'"])','inputs.module(checker_paths["'+name+'"]',"exact relative checker module "+name);
   one('contract["repository_inputs"][checker_paths["'+name+'"]]','lock["core_component_files"][checker_paths["'+name+'"]]',"complete checker pin "+name);
   one('"main3727_original_'+(name==="structure"?"structure":name==="calls"?"call":"ssa_slot")+'_checker"','"main3777_original_'+(name==="structure"?"structure":name==="calls"?"call":"ssa_slot")+'_checker"',"module label "+name);
 }
 for(const key of ["rng_path","RNG_source","owners_path","Owner_source","facts_path","original_scoped_parser"]){
   all('contract["'+key+'"]','lock["'+key+'"]',"fixed source lock field "+key);
 }
 one("raw = inputs.read(common.relative(common.ROOT, path), expected)","raw = inputs.relative(path, expected)","exact complete support read");
 one('and len(unit["imports"]) == 19 and not any("freed57" in fn for fn in unit["imports"]),\n                 "original19708-byte19-import Owner, no substituted retained Owner")','and len(unit["imports"]) == 21\n                 and {"retainedfreed57_v1_prepare", "saved6prefix_v1_prepare"}.issubset(unit["imports"]),\n                 "exact26483-byte21-import Owner; every import ABI is bound to the merged core")',"actual complete merged Owner interface");
 one('inputs.read(common.relative(common.ROOT, facts_path),\n                            contract["repository_inputs"][facts_path])','inputs.relative(facts_path, lock["current_files"][facts_path])',"complete actual cost facts input");
 all("common.SOURCE","SOURCE","fixed3777 whole source constant");
 one("len(core) == 3727","len(core) == 3777","core population");
 one("len(exported) == 3738","len(exported) == 3788","unique export population");
 one('    output.mkdir(parents=True, exist_ok=False)\n    common.write_new(output / "aggregate.hepta", source)\n',input.output,"complete output and lossless composition report");
 one('schema="heptatorch.main3727.complete-literal-source-admission.v1"','schema="heptatorch.main3777.complete-literal-source-admission.v1"',"new source admission schema");
 one('status="PASS_COMPLETE_MAIN3727_LITERAL_SOURCE_ADMISSION_ONLY"','status="PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY"',"new source-only status");
 one("functions=3727, blocks=39639, instructions=168497","functions=3777, blocks=40065, instructions=171456","actual source report counts");
 one('source_index=contract["repository_inputs"][index_path],','source_index=identity(index_raw),\n        actual_two_parent_composition_executed=True,\n        complete_composition_report=composition_parts["whole"],\n        complete_composition_report_path="composition.json",\n        complete_composition_parts=composition_parts,\n        complete_plan=identity(plan_raw),\n        complete_preparation_lock=identity(lock_raw),\n        all348_main_added_bodies_unchanged=True, all3727_main_ABIs_unchanged=True,',"complete source provenance report");
 one("unique_global_exports=3738","unique_global_exports=3788","complete global export report");
 one('    save(output / "source-admission.json", report)\n','    composer.write_report(output / "source-admission.json", report)\n',"full admission and complete lossless sidecars");
 const oldMain=source.slice(source.indexOf("def main():"));one(oldMain,input.main,"standalone producer-root CLI");
 need(!source.includes("common.")&&!source.includes("contract["),"no undeclared native-controller dependency");
 let inv=source;for(const e of [...edits].reverse()){
   need(inv.slice(e.offset,e.offset+e.after.length)===e.after,"inverse exact recorded interval "+e.label);
   inv=inv.slice(0,e.offset)+e.before+inv.slice(e.offset+e.after.length);
 }
 need(inv===input.complete_original,"whole original source restored");
 const unchanged=["abi","function_fact"].map(name=>{
   const match=new RegExp("^def "+name+"\\([\\s\\S]*?(?=^def |$(?![\\s\\S]))","m");
   const a=input.complete_original.match(match)?.[0],b=source.match(match)?.[0];
   need(a&&a===b,"whole original helper unchanged: "+name);
   return {name,...identity(a)};
 });
 return {schema:"heptatorch.main3777.portable-source-preparation-derivation.v1",status:"PASS_SOURCE_DERIVATION_ONLY",complete_original:input.complete_original,complete_candidate:source,original:identity(input.complete_original),candidate:identity(source),complete_edits:edits,unchanged_complete_helpers:unchanged,whole_forward_and_coordinate_inverse:true,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}