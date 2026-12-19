function deriveMain3777PendingContract(parent, files, sourcePackage, sourceLock, coreLock, sourceIndex, plan, correctedGate, identity) {
"use strict";
const need=(ok,why)=>{if(!ok)throw Error(why);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const c=JSON.parse(JSON.stringify(parent));
need(parent.functions===3727&&parent.units===64&&parent.native_execution_enabled===false
 &&parent.linker===null&&parent.qualified_streamed_linker===null&&parent.recorded_builder===null,"complete pending original controller");
const ns="tools/current_runtime/main3777_streamed_linker_native_v1";
const sourceNS="tools/current_runtime/main3777_streamed_linker_source_v1";
need(sourcePackage.namespace===sourceNS&&sourcePackage.source_functions===3777&&sourcePackage.units===63
 &&plan.units_planned===63&&plan.complete_function_count===3777
 &&same(sourcePackage.source,sourceLock.source)&&same(sourceLock.source,sourceIndex.source),"exact published current source and emitted modules");
c.schema="heptatorch.main3777.streamed-linker.complete-native-build-contract.v1";
c.namespace=ns;c.source_namespace=sourceNS;
c.source_publication_commit="382b418c128f624f62e83543ebcf56ab334060cb";
c.source_preparation_publication_commit="f90bdb36d3288d4f289f7f92488443c49e04c5ff";
c.candidate=sourceLock.source;c.functions=3777;c.units=63;
c.expected_application_compiler_linker_children=128;
c.partition_name=plan.profile;c.partition_prefix=plan.prefix;
c.source_plan_path=sourceNS+"/complete-plan.json";
c.partitioner_path=sourceNS+"/partition.py";c.affinity_builder_path=sourceNS+"/build_portable.py";
c.rng_path=sourceNS+"/units/rng03.hepta";c.owners_path=sourceNS+"/units/owners.hepta";
c.Owner_source=sourceLock.Owner_source;c.RNG_source=sourceLock.RNG_source;
c.source_index_path="reports/main3727_saved6_core_v1/source-v1/source-index.json";
c.source_parts=sourceIndex.parts.map(row=>({...row,path:"reports/main3727_saved6_core_v1/source-v1/aggregate.part-"+row.ordinal+".hepta"}));
c.facts_path=sourceNS+"/facts.json";
c.source_preparer_path=sourceNS+"/prepare.py";
c.source_preparation_lock_path=sourceNS+"/source-lock.json";
c.core_composition_lock_path="tools/current_runtime/main3727_saved6_core_v1/source-lock.json";
c.composition_parents={main:coreLock.main.source,donor:coreLock.donor.source};
c.source_packing_limits=plan.unchanged_original_packing_limits;
c.total_native_defined_functions=3805;c.global_exports=3788;c.import_declarations=5513;
c.Owner_imports=21;
c.original_global_source_prediction={...parent.original_global_source_prediction,external_calls:38026,accepted:false};
c.streamed_gate_publication="6fe9c58becbc23c47ffcf5c085bc89b1b7512f70";
c.streamed_gate_run=50455917374;
c.workflow_path=".github/workflows/hia-main3777-qualified-streamed-linker-native.yml";
c.scope="Only the exact merged3777 source with its26483-byte21-import Owner. Complete actual two-parent source composition, all63 emitted modules and original source gates precede two cold runtime builds. Historical finite linker qualification and current runtime qualification remain separate.";
const repository={...sourcePackage.complete_required_repository_inputs};
for(const [path,pin]of Object.entries(parent.repository_inputs)){
 if(path.startsWith("tools/current_runtime/linker_image16_object_stream_v1/")
 ||path.startsWith("tools/current_runtime/linker_image16_object_stream_native_v1/")
 ||path===".github/workflows/hia-linker-image16-object-stream-native.yml"){
  need(!repository[path]||same(repository[path],pin),"nonconflicting original source pin");
  repository[path]=pin;
 }
}
for(const row of correctedGate){
 need(same(identity(row.content),{bytes:row.bytes,sha256:row.sha256})
 &&Object.hasOwn(repository,row.path),"complete exact existing corrected gate source");
 repository[row.path]={bytes:row.bytes,sha256:row.sha256};
}
c.repository_inputs=repository;
c.local_inputs={};
for(const [name,raw]of Object.entries(files)){
 need(name!=="contract.json"&&typeof raw==="string"&&!name.includes("/"),"complete local source");
 c.local_inputs[name]=identity(raw);
}
need(Object.keys(c.local_inputs).length===11&&Object.keys(c.repository_inputs).length===113,"complete fixed local and repository input populations");
need(same(c.limits,parent.limits)&&same(c.source_partition_limits,parent.source_partition_limits)
 &&same(c.base_inputs,parent.base_inputs)&&same(c.original_Owner_source,parent.original_Owner_source)
 &&c.original_Owner_source.bytes===19708&&c.Owner_source.bytes===26483
 &&c.current_fresh_linker_native_children===8&&c.current_fresh_linker_builds===2&&c.cold_builds===2
 &&c.native_execution_enabled===false&&c.linker===null&&c.qualified_streamed_linker===null
 &&c.recorded_builder===null&&c.actual_native_identity===null,"all original native limits, parents and pending identity boundaries");
return c;
}