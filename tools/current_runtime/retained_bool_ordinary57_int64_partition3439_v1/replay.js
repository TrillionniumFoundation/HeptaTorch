async function replayRetainedBoolOrdinaryInt643439SourcePreparation(packet,readBlobRawString){
"use strict";
const identity=new Function(packet.complete_identity_program)().identity,same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error("exact3439 Int64 preparation replay: "+m);};
const derived=new Function("return ("+packet.complete_plan_generator_deriver+");")()(packet.complete_plan_generator_derivation.complete_original,identity,packet.complete_plan_derivation_stages);
need(derived.complete_current===packet.complete_plan_generator_derivation.complete_current&&same(derived,packet.complete_plan_generator_derivation),"entire15-edit generator assembly and both inverses");
async function read(l){const raw=await readBlobRawString(l.blob);need(typeof raw==="string"&&same(identity(raw),{bytes:l.bytes,sha256:l.sha256}),"whole fixed remote input "+l.blob);return raw;}
const prep=packet.complete_source_preparation;
const chunks=[];
for(const part of prep.parent_source_index.parts)chunks.push(await read(part));
let parent=chunks.join("");chunks.length=0;
need(same(identity(parent),prep.parent_source_index.source),"entire exact3439 parent from all four original parts");
const compose=new Function("return ("+prep.complete_program+");")();
const sourceResult=compose({identity_program:packet.complete_identity_program,source_parser:prep.complete_source_parser,parent,before:prep.complete_before,after:prep.complete_after,Owner_source:prep.complete_Owner_source,retained_lock:prep.complete_retained_lock,Int64_component_lock:prep.complete_Int64_component_lock});
const planInputs={
 complete_original_plan:await read(packet.original_plan),
 complete_before_target:prep.complete_before,
 complete_after_target:prep.complete_after,
 complete_original_partitioner:packet.complete_original_partitioner,
 complete_original_builder:packet.complete_original_builder,
 complete_rng:packet.complete_rng,
 complete_owners:prep.complete_Owner_source,
 complete_candidate_owners:prep.complete_Owner_source,
 complete_composition_report:sourceResult.report
};
const generate=new Function("return ("+derived.complete_current+");")();
const partitionResult=generate(sourceResult.source,parent,planInputs,identity);
parent=null;
return{schema:"heptatorch.retained-bool-ordinary57-int643439.complete-source-and62-emission.v1",source:sourceResult.source,complete_composition_report:sourceResult.report,...partitionResult,Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false};
}