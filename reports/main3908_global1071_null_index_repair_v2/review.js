function verifyGlobalNullIndexes54(controllerBefore,controllerAfter,helper,derivation,plan,stagePlan,originalReader){
"use strict";
const checks=[],need=(x,m)=>{if(!x)throw Error("Global null index54 review: "+m);checks.push(m);};
let forward=controllerBefore;for(const e of derivation.edits){need(forward.split(e.before).length===2,"unique full forward span");forward=forward.replace(e.before,e.after);}need(forward===controllerAfter,"entire controller forward equality");
let inverse=controllerAfter;for(const e of [...derivation.edits].reverse()){need(inverse.split(e.after).length===2,"unique full inverse span");inverse=inverse.replace(e.after,e.before);}need(inverse===controllerBefore,"entire controller inverse equality");
need(controllerAfter.split(helper).length===2,"exact production helper body extracted once");
need(originalReader.includes("if(entry.saved_part_indexes!==null){need(entry.saved_part_indexes.length===w.complete_parts.length"),"unchanged original reader supports explicit null format");
const bind=new Function("need","return ("+helper+");")((x,m)=>{if(!x)throw Error(m);});
need(plan.complete_originals.length===1071&&stagePlan.complete_stages.length===301,"whole original populations");
const entries=new Map(plan.complete_originals.map(e=>[e.complete_original.ordinal,e])),rows=[];let nullable=0,indexed=0,totalIndexes=0;
for(const e of plan.complete_originals){const got=new Map();bind(e,got);const expected=e.saved_part_indexes===null?[]:e.saved_part_indexes;
need(got.size===expected.length,"all exact declared part indexes for original "+e.complete_original.ordinal);
for(let i=0;i<expected.length;i++)need(got.get(e.complete_original.complete_parts[i].ordinal)===expected[i],"same original pin object "+e.complete_original.ordinal+"/"+i);
if(e.saved_part_indexes===null)nullable++;else indexed++;totalIndexes+=got.size;
rows.push({ordinal:e.complete_original.ordinal,format:e.saved_part_indexes===null?"WHOLE_RECEIPT_ONLY":"WHOLE_RECEIPT_AND_PART_INDEXES",part_indexes:got.size});}
const stages=[];
for(const stage of stagePlan.complete_stages){const ord=[...new Set(stage.complete_original_operations.map(x=>x.file_ordinal).concat(stage.explicit_bridge_rereads.map(x=>x.ordinal)))],got=new Map();let count=0;for(const n of ord){const e=entries.get(n);need(!!e,"all declared original metadata present");bind(e,got);count+=e.saved_part_indexes===null?0:e.saved_part_indexes.length;}need(got.size===count,"all unique fixed stage index mappings "+stage.index);stages.push({index:stage.index,originals:ord,part_indexes:got.size});}
let oldError=null;try{new Function("entry","indexPins",derivation.edits[0].before)(entries.get(1001),new Map());}catch(e){oldError={name:e.name,message:e.message,complete_stack:e.stack};}
need(oldError?.name==="TypeError"&&/null/.test(oldError.message),"finite original null-index bug reproduced without external IO");
for(const n of [1001,935]){const e=entries.get(n),got=new Map();need(e.saved_part_indexes===null,"actual failed bridge nullable original "+n);bind(e,got);need(got.size===0,"actual bridge legitimately declares no index calls "+n);}
const indexedEntry=plan.complete_originals.find(e=>Array.isArray(e.saved_part_indexes)&&e.saved_part_indexes.length);
need(!!indexedEntry,"real indexed format available");
const mutations=[
["missing-property",e=>{delete e.saved_part_indexes;}],
["wrong-type",e=>{e.saved_part_indexes={length:1};}],
["wrong-count",e=>{e.saved_part_indexes.push(e.saved_part_indexes[0]);}],
["oversized-index",e=>{e.saved_part_indexes[0].bytes=1048577;}],
["negative-byte-count",e=>{e.saved_part_indexes[0].bytes=-1;}],
["bad-Git-identity",e=>{e.saved_part_indexes[0].blob_sha="invalid";}],
["bad-SHA-identity",e=>{e.saved_part_indexes[0].sha256="invalid";}],
["negative-part-ordinal",e=>{e.complete_original.complete_parts[0].ordinal=-1;}],
["nonintegral-part-ordinal",e=>{e.complete_original.complete_parts[0].ordinal=0.5;}]];
const refusals=[];
for(const [label,mutate]of mutations){const e=JSON.parse(JSON.stringify(indexedEntry));mutate(e);let err=null;try{bind(e,new Map());}catch(x){err={name:x.name,message:x.message};}need(!!err,"exact malformed roster refused "+label);refusals.push({label,error:err});}
const duplicateMap=new Map();bind(indexedEntry,duplicateMap);let duplicate=null;try{bind(indexedEntry,duplicateMap);}catch(e){duplicate={name:e.name,message:e.message};}need(!!duplicate,"duplicate original part mapping refused");refusals.push({label:"duplicate-part-mapping",error:duplicate});
return{schema:"heptatorch.main3908.global1071.null-index-controller-review.v1",status:"PASS_EXACT_SOURCE_REPAIR_AND_COMPLETE_METADATA_FORMAT_CONTROLS",checks:checks.length,complete_checks:checks,originals:1071,nullable_originals:nullable,indexed_originals:indexed,total_part_indexes:totalIndexes,complete_original_format_roster:rows,stages:301,complete_stage_index_roster:stages,complete_original_finite_failure:oldError,malformed_controls:refusals,control_count:refusals.length,production_helper_executed_unchanged:true,original_data_bytes_read:0,actual_controller_executions:0,native_or_Torch_executed:false,old_scope_restarted:false,global_qualification:"HOLD"};
}
