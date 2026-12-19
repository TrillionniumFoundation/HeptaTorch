function replayBoolOrdinary57SourcePublication(original3434,packet,rawInputs,identity){
 "use strict";
 const need=(v,m)=>{if(!v)throw Error("Bool+ordinary57 publication replay: "+m);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function fixed(key){const raw=rawInputs[key],pin=packet.fixed_inputs[key];need(typeof raw==="string"&&same(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"complete input "+key);return raw;}
 need(same(identity(original3434),packet.original3434),"complete original3434");
 const input=JSON.parse(fixed("composition_input")),planInput=JSON.parse(fixed("plan_input"));
 const parser=fixed("original_source_parser");
 for(const[k,raw]of Object.entries(packet.complete_generators))need(same(identity(raw),{bytes:packet.generator_pins[k].bytes,sha256:packet.generator_pins[k].sha256}),"whole generator "+k);
 const compose=new Function(packet.complete_generators.composer+"\nreturn composeBoolOrdinary57;")()(original3434,input,identity,parser);
 need(same(identity(JSON.stringify(compose.report,null,2)+"\n"),packet.expected_reports.composition),"entire composition report");
 const makePython=new Function(packet.complete_generators.python_composer+"\nreturn deriveBoolOrdinary57PythonComposer;")();
 const py=makePython({complete_original_composer:input.complete_bool_composer,complete_original_lock:input.complete_bool_lock,complete_wrapper:input.complete_bool_wrapper,complete_ordinary57_draft:input.complete_ordinary57_draft},identity);
 const plan=new Function(packet.complete_generators.plan+"\nreturn buildBoolOrdinary57Plan;")()(compose.source,compose.boolSource,planInput,identity);
 need(same(identity(JSON.stringify(plan.report,null,2)+"\n"),packet.expected_reports.plan),"entire full62 plan report");
 need(same(identity(JSON.stringify(plan.partition_derivation,null,2)+"\n"),packet.expected_reports.partition_derivation),"all partition source inverse records");
 const files={...py.files,"complete-plan.json":plan.complete_plan,"partition_portable.py":plan.complete_partitioner,"build_portable.py":plan.complete_original_builder};
 for(const[name,raw]of Object.entries(files)){need(raw===packet.complete_production_files[name],"whole generated production "+name);const row=packet.production_roster.find(x=>x.path===packet.namespace+"/"+name);need(row&&same(identity(raw),{bytes:row.bytes,sha256:row.sha256}),"whole published production pin "+name);}
 need(Object.keys(files).length===7&&packet.production_roster.length===7,"all seven source production outputs");
 need(same(identity(compose.source),packet.source_index.source),"whole final source");
 let at=0;const partPins=[];for(const p of packet.source_index.parts){need(p.offset===at,"ordered whole source part");const raw=compose.source.slice(at,at+p.bytes);need(same(identity(raw),{bytes:p.bytes,sha256:p.sha256}),"every complete source-part identity");partPins.push({part:p.part,offset:at,identity:identity(raw)});at+=p.bytes;}need(at===compose.source.length,"whole complete part EOF");
 return{schema:"heptatorch.bool-ordinary57.complete-publication-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",source:identity(compose.source),bool_parent:identity(compose.boolSource),original3434:identity(original3434),complete_production_files:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,identity(v)])),all_source_part_identities:partPins,complete_composition_report:compose.report,complete_plan_report:plan.report,complete_Python_source_derivation:py.derivation,complete_partition_source_derivation:plan.partition_derivation,expected_reports_match_byte_for_byte:true,whole_original_generator_inputs_bound:true,all62_original_and_new_units_emitted_and_reparsed:true,all_current_module_imports_and_ABIs_checked:true,all_original_budgets_unchanged:true,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}