async function emitFrozenStep64_3884Units(input, identity, saveUnit, onProgress) {
"use strict";
const need=(x,m)=>{if(!x)throw Error("step64-3884 original emission: "+m);};
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const fixed={
 sourceRaw:{bytes:12706504,sha256:"d6dd286c47414d25e48b042fd69e1fe8ffcb1806d72fe0a1640e119c21b842d6"},
 factsRaw:{bytes:3853553,sha256:"3e283b7b43769bf114bc6eac8c7db5faf0fa3efde36b9aa59763638e317341b5"},
 planRaw:{bytes:274711,sha256:"33722a975ed025d0562fa92cbff9761b9f7f6f736c8cfc4223e1a3ba48678063"},
 plannerRaw:{bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 parserRaw:{bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},
 rngRaw:{bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},
 ownerRaw:{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}
};
for(const[n,p]of Object.entries(fixed))need(typeof input[n]==="string"&&same(identity(input[n]),p),"complete fixed input "+n);
need(typeof saveUnit==="function"&&typeof onProgress==="function","explicit stable complete output sink");
const facts=JSON.parse(input.factsRaw),plan=JSON.parse(input.planRaw);
need(plan.units_planned===63&&plan.core_functions===3884&&plan.complete_groups.length===61&&plan.source_call_prediction.external_calls===40265&&plan.source_call_prediction.original_global_prediction_accepted===false,"complete actual grouping and original prediction refusal");
const planner=new Function("return ("+input.plannerRaw+");")()(identity);
const scoped=new Function(input.parserRaw+"\nreturn createScopedSupportReview;")()(identity);
const saved=[];
const result=await planner.emit(input.sourceRaw,{rng03:input.rngRaw,owners:input.ownerRaw},facts,plan,scoped,async(name,raw,row)=>{
 const actual=identity(raw);need(same(actual,row.source),"exact entire emitted unit before save");
 const pin=await saveUnit(name,raw,row);
 need(pin&&typeof pin.blob_sha==="string"&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&same({bytes:pin.bytes,sha256:pin.sha256},actual)&&pin.whole_readback===true,"entire saved unit actually read back");
 const rec={ordinal:saved.length,name,path:row.path,...pin};saved.push(rec);
 await onProgress({phase:"unit_frozen_and_reparsed",completed:saved.length,total:63,unit:rec});
 return rec;
});
need(saved.length===63&&result.total_native_defined_functions===3912&&result.global_exports===3895&&result.total_call_sites===43559&&result.predicted_external_call_sites===40265,"complete actual emitted populations and calls");
need(result.unit_roster[0].name==="rng03"&&result.unit_roster.at(-1).name==="owners"&&Object.keys(result.unit_roster.at(-1).imports).length===21,"both actual support modules and21 Owner imports");
result.complete_function_count=3884;result.units_planned=63;result.prefix=plan.prefix;result.profile=plan.profile;
result.complete_grouping=plan;result.complete_grouping_input=identity(input.planRaw);
result.manifest_identity=identity(result.manifest_raw);
result.unchanged_original_builder_limits=planner.HARD;result.unchanged_original_packing_limits=planner.PACK;
result.source_call_prediction={all_calls:43559,external_calls:40265,original_strict_threshold:32768,original_global_prediction_accepted:false,actual_ELF_relocation_rows_received:false};
result.native_linker_requirement={qualification:"HOLD",actual_binary_identity:null,actual_full_native_receipt_required:true,reason:"source-call global prediction remains false; new exact source requires its own actual complete native build"};
result.actual_Python_partition_executed=false;result.native_application_executed=false;
result.complete_input_identities=fixed;result.complete_original_emission_program_unchanged=true;
return result;
}
