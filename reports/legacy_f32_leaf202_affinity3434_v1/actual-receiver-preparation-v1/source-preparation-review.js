function reviewAffinity3434ReceiverPreparation(packet,sources){
 "use strict";
 const {identity}=new Function(packet.complete_identity_utility)(),checks=[];
 const norm=x=>Array.isArray(x)?x.map(norm):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])])):x;
 const eq=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b)),need=(v,m)=>{if(!v)throw Error("affinity receiver source review: "+m);checks.push(m);},pin=(r,p,m)=>need(eq(identity(r),{bytes:p.bytes,sha256:p.sha256}),m);
 pin(packet.complete_identity_utility,{bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},"unchanged complete identity utility");
 const expectedNames=packet.dependencies.map(r=>r.name);need(new Set(expectedNames).size===13&&eq(Object.keys(sources).sort(),expectedNames.slice().sort()),"all13 complete receiving dependencies once");
 for(const dep of packet.dependencies)pin(sources[dep.name],dep,"entire immutable source dependency "+dep.name);
 const published=JSON.parse(sources["production-packet"]),files=published.complete_files,C=JSON.parse(files[published.namespace+"/contract.json"]),WF=JSON.parse(files[published.workflow_path]),P=JSON.parse(files[C.source_plan_path]),B=JSON.parse(sources["baseline-plan"]);
 need(Object.keys(files).length===17,"all17 original published production files");
 for(const row of packet.complete_production_identities)pin(files[row.path],row,"entire published production byte "+row.path);
 need(eq(packet.complete_production_identities.map(r=>r.path).sort(),Object.keys(files).sort()),"exact17 production pin roster");
 for(const[path,p]of Object.entries(C.local_inputs))pin(files[published.namespace+"/"+path],p,"all11 original local source pins "+path);
 const match=sources["source-checker"].match(/CONFIG = json\.loads\(r'''([\s\S]*?)'''\)/);need(match,"whole fixed Python CONFIG literal");const SC=JSON.parse(match[1]);
 pin(sources["source-checker"],C.repository_inputs[C.source_checker_path],"entire original3434 source gate");
 need(eq(SC,packet.source_config)&&SC.fixed_input_count===24&&SC.expected_total_native_definitions===3462&&SC.expected_global_exports===3445,"all original3434 config values preserved");
 need(Object.keys(C.base_inputs).length===215&&Object.keys(C.repository_inputs).length===29&&Object.keys(C.local_inputs).length===11,"original215 plus29 current plus11 local complete source populations");
 const baselineInputs=[...SC.parent_parts,...SC.candidate_parts,...SC.new_component_files,...SC.existing_inputs];
 need(baselineInputs.length===24&&new Set(baselineInputs.map(r=>r.path)).size===24,"all24 original source input paths");
 for(const row of baselineInputs)need(eq(C.repository_inputs[row.path],{bytes:row.bytes,sha256:row.sha256}),"original source-gate dependency retained "+row.path);
 pin(sources["original-cold"],C.base_inputs["tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"],"whole original native acceptance module");
 pin(sources["original-supervisor"],C.base_inputs["tests/current_runtime_process.py"],"whole unchanged process supervisor");
 need(sources["original-supervisor"].includes("console.buffer.write(raw); console.buffer.flush()")&&sources["original-supervisor"].includes("stdout_EOF")&&sources["original-supervisor"].includes("stderr_EOF"),"original full source exporter stdout mirrors through every supervisor");
 pin(files[C.source_plan_path],C.repository_inputs[C.source_plan_path],"whole affinity frozen plan");
 pin(sources["baseline-plan"],C.repository_inputs[C.baseline_source_plan_path],"whole preserved first-fit plan");
 for(const plan of[P,B])need(eq(plan.source,C.candidate)&&plan.units_planned===62&&plan.complete_function_count===3434&&plan.total_native_defined_functions===3462&&plan.global_exports===3445&&plan.unit_roster.length===62,"both full source plans and counts remain independent");
 need(C.cold_builds===2&&C.expected_application_compiler_linker_children===126&&C.units===62&&C.functions===3434,"two cold builds and all original126 native children");
 need(eq(C.limits,{source_bytes:1048576,object_bytes:1048576,functions:256,blocks:2560,blocks_per_function:256,instructions:8192,parameters:16,results:3,objects:64,link_bytes:33554432,image_bytes:16777216,stack_path_bytes:8384512,stack_bytes:8388608,stack_reserve_bytes:4096}),"every exact original native hard budget");
 need(C.native_tool_timeout_seconds===120&&C.original_toolchain_phase_timeout_seconds===600&&C.outer_phase_timeout_seconds===1800,"all original120/600/1800 process budgets");
 const profile=packet.profile;need(profile.run===50366347646&&profile.workflow_id===459626003&&profile.attempt===1&&profile.head==="7dc9d95d44b0cbf24b24db2b1d40d42a2e878459"&&profile.repository==="TrillionniumFoundation/HeptaTorch"&&profile.workflow_path===published.workflow_path,"fixed already-created run/head/workflow");
 need(eq(profile.source,C.candidate)&&eq(profile.original_transport,{maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304,chunkCharacters:16384,chunkMetadata:true}),"exact fixed source and original export bounds");
 const stepNames=WF.jobs.native.steps.map(s=>s.name);
 need(stepNames.length===13&&eq(profile.expected_success_step_names,["Set up job",...stepNames,...stepNames.slice(0,3).reverse().map(n=>"Post "+n),"Complete job"]),"all13 original workflow steps and complete18-step success population");
 need(WF.jobs.native.steps[11].with.name==="hia-legacy3434-affinity-native-${{ github.run_id }}-${{ github.run_attempt }}"&&profile.artifact_name==="hia-legacy3434-affinity-native-50366347646-1","exact original upload artifact template");
 const source=sources["source-checker"],archive=files[published.namespace+"/archive.py"];
 function py(raw,name){const start=raw.indexOf("def "+name+"(");need(start>=0,"one complete original Python producer "+name);const end=raw.indexOf("\ndef ",start+1);return raw.slice(start,end<0?raw.length:end);}
 const sourceEmit=py(source,"emit_complete_reports"),nativeEmit=py(archive,"emit");
 need(eq(identity(sourceEmit),packet.complete_original_exporter_functions.source.identity)&&sourceEmit===packet.complete_original_exporter_functions.source.content,"complete source exporter body retained");
 need(eq(identity(nativeEmit),packet.complete_original_exporter_functions.native.identity)&&nativeEmit===packet.complete_original_exporter_functions.native.content,"complete native exporter body retained");
 for(const[g,raw]of[[profile.groups[0],sourceEmit],[profile.groups[1],nativeEmit]]){
  for(const text of['len(raw) <= 1048576','total <= 4194304','zlib.compress(raw, 9)','zlib.decompress(compressed) == raw','(len(encoded) + 16383) // 16384','chunk_index=index, chunk_count=count, text_offset=index * 16384','complete_zlib_EOF_and_byte_roundtrip=True'])need(raw.includes(text),"whole original exporter predicate "+g.name+":"+text);
  need(raw.includes('original_member="'+g.prefix+'" + name')&&raw.includes('role="'+g.role+'"')&&raw.includes('status="'+g.terminal+'"'),"exact original member/role/terminal "+g.name);
 }
 const sourceNames=["result.json","failure.json","literal-composition.json","original-source-gates.json","complete-input-identities.json","candidate-custody.json","original65/manifest.json","packed62/manifest.json","packed62/partition.json","independent-source-check/build.json"];
 for(const phase of["compose","original65","packed62","independent-source-check"])for(const name of["process.json","stdout.bin","stderr.bin"])sourceNames.push("process-"+phase+"/"+name);
 const nativeNames=["run.json","admission/result.json","cold/result.json","custody/result.json"];
 for(const phase of["source","toolchain","linker32","linker16","cold","custody"])for(const name of["runner.json","runner.stdout","runner.stderr","controller-failure.txt"])nativeNames.push("processes/"+phase+"/"+name);
 for(const stage of["toolchain","linker32","linker16"])nativeNames.push(stage+"/build.json");
 for(const side of["a","b"])for(const name of["build.json","complete-native-argument-derivation.json"])nativeNames.push("cold/"+side+"/native/"+name);
 for(const side of["a","b"])nativeNames.push("cold/"+side+"/source/partition.json");
 for(const name of["result.json","failure.json","literal-composition.json","original-source-gates.json","complete-input-identities.json","original65/manifest.json","packed62/manifest.json","packed62/partition.json","independent-source-check/build.json"])nativeNames.push("admission/complete-source/"+name);
 for(const phase of["compose","original65","packed62","independent-source-check"])for(const name of["process.json","stdout.bin","stderr.bin"])nativeNames.push("admission/complete-source/process-"+phase+"/"+name);
 for(const name of["baseline-first-fit-result.json","affinity62/manifest.json","affinity62/partition.json","affinity-independent/build.json"])nativeNames.push("admission/"+name);
 for(const phase of["affinity-partition","affinity-independent"])for(const name of["runner.json","runner.stdout","runner.stderr"])nativeNames.push("admission/processes/"+phase+"/"+name);
 need(eq(profile.groups.map(g=>g.all_paths),[sourceNames,nativeNames])&&sourceNames.length===22&&nativeNames.length===68,"all22 and68 possible original export paths in writer order");
 need(eq(profile.groups[0].success_paths,sourceNames.filter(p=>p!=="failure.json"))&&eq(profile.groups[1].success_paths,nativeNames.filter(p=>!p.endsWith("controller-failure.txt")&&!p.endsWith("/failure.json"))),"all21 plus61 successful complete members without replacing failure populations");
 const sourceFirst=JSON.parse(sourceEmit.match(/names = (\[[\s\S]*?\])/)[1]),nativeFirst=JSON.parse(nativeEmit.match(/names = (\[[\s\S]*?\])/)[1]);
 need(eq(sourceFirst,sourceNames.slice(0,10))&&eq(nativeFirst,nativeNames.slice(0,4)),"entire original initial writer literals");
 const derive=new Function("return ("+packet.complete_whole_edit_helper+");")(),ledgers=[];
 for(const[key,oldKey,codeKey]of[["source_derivation","old-source-review","complete_source_reviewer"],["native_derivation","old-native-review","complete_native_reviewer"]]){
  const ledger=packet[key];need(ledger.complete_original===sources[oldKey],"fresh complete unchanged original "+oldKey);
  const replay=derive(sources[oldKey],ledger.edits.map(e=>({label:e.label,before:e.before,after:e.after,count:e.count})),identity);
  need(eq(replay,ledger)&&replay.complete_current===packet[codeKey],"whole forward/global/coordinate inverse "+codeKey);
  ledgers.push({name:codeKey,original:replay.original,current:replay.current,edits:replay.edits.length,whole_global_forward:replay.whole_global_forward,whole_coordinate_forward:replay.whole_coordinate_forward,whole_global_inverse:replay.whole_global_inverse,whole_coordinate_inverse:replay.whole_coordinate_inverse});
 }
 const rx=packet.receiver_derivation,again=derive(rx.complete_original,rx.edits.map(e=>({label:e.label,before:e.before,after:e.after,count:e.count})),identity);
 need(eq(again,rx)&&rx.complete_current===packet.complete_receiver,"entire new receiver draft-to-final forward and both inverses");
 const extraction=packet.binary_extraction,shared=sources["strict-host"];
 pin(shared,extraction.complete_parent,"whole fixed existing strict binary population parent");
 for(const row of extraction.pieces){need(shared.slice(row.start,row.end)===row.content,"whole unchanged existing strict helper "+row.name);pin(row.content,row.identity,"whole helper identity "+row.name);}
 const constants=extraction.constants;need(shared.slice(constants.start,constants.end)===constants.content,"unchanged CODEC_FIELDS and CHUNK_KEYS");
 const completeFactory=constants.content+"\n"+extraction.pieces.map(r=>r.content).join("\n")+"\nreturn binaryPopulation;\n";
 need(completeFactory===packet.complete_binary_population_factory&&completeFactory===extraction.complete_factory,"original four-helper strict binary factory exact assembly");pin(completeFactory,extraction.complete_factory_identity,"whole original factory assembly identity");
 const compiled=[
 ["source",packet.complete_source_reviewer],["native",packet.complete_native_reviewer],["admission",packet.complete_affinity_admission_reviewer],["receiver",packet.complete_receiver],["deriver",packet.complete_whole_edit_helper]
 ].map(([name,raw])=>{need(typeof new Function("return ("+raw+");")()==="function","JavaScript syntax and exported function "+name);return{name,...identity(raw)};});
 const parseJSON=new Function(sources["strict-json"])(),utf8=new Function(sources.utf8+"\nreturn createStrictUtf8;")()(),sha=new Function(sources["stream-sha"]+"\nreturn createStreamingSHA256;")()(),codec=new Function(sources.zlib)(),factory=new Function("return ("+sources.transport+");")(),transport=factory(identity,codec,parseJSON,sha),population=new Function(completeFactory)();
 need(typeof transport.records==="function"&&typeof transport.decodeChunks==="function"&&typeof population==="function"&&typeof utf8.decode==="function","unchanged original shared receiving interfaces instantiate");
 need(packet.actual_inputs_received===false&&packet.new_actual_reader_executed===false&&packet.synthetic_controls_added===false&&packet.native_executed===false,"source-only preparation and no simulated actual result");
 return{schema:"heptatorch.current3434-affinity.actual-receiver-source-review.v1",status:"PASS_COMPLETE_SOURCE_PREPARATION_ACTUAL_TERMINAL_INPUTS_PENDING",target:{run:profile.run,head:profile.head,workflow:profile.workflow_path},checks,complete_dependencies:packet.dependencies,complete_production_identities:packet.complete_production_identities,complete_review_derivations:ledgers,complete_code_identities:compiled,whole_existing_transport_and_binary_population_unchanged:true,original_maximum_raw_member_bytes:1048576,original_maximum_encoded_characters_per_export:4194304,source_success_member_count:21,native_success_member_count:61,possible_source_member_count:22,possible_native_member_count:68,source_config_fixed_inputs:24,native_fixed_inputs:{base:215,repository:29,local:11,contract:1,total:256},planned_native_children:126,planned_objects:124,actual_terminal_data_received:false,actual_native_or_Python_executed:false,qualification:"HOLD"};
}