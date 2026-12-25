async function executePreparedSourceConstruction(IO,H,C){
 "use strict";
 const P="continuation/main64_bn_nll_gather_affine_source_v1/";
 const DRIVER={path:P+"run_construct_source.js",blob_sha:"0bfc74b09088b94011171b5dc85b0c605bc3c3d7",bytes:1557,sha256:"48aeda2e95b80b0afbd253d1b86d06bf70157da12c62a74db84a8dfcaac00ca8"};
 const INPUT={path:P+"construction-input.json",blob_sha:"3c3ec82341a0a776141d25aa361f8e07c930f8b4",bytes:93187,sha256:"dc2924fcef179493aedfa5c9d0e89000f9e0b8ab6134c63a033580d073ce431d"};
 const GENERATOR={path:P+"construct_source.js",blob_sha:"e761348ea5b7dcb58e3cfc3f42764f3fc385630b",bytes:31219,sha256:"efdf12d951d505cf6df49835844e75787cbda24794358bd3722839427f4750bc"};
 const pins=[],unitPins=[],out={status:"STARTED_NOT_PASSED",driver:DRIVER,input:INPUT,generator:GENERATOR,units_completed:0},enc=x=>JSON.stringify(x,null,2)+"\n";
 async function put(path,raw){const p=await IO.put(P+path,raw);pins.push(p);return p;}
 async function publish(path,raw,manifestPath){
  const identity=H.identity(raw);
  if(identity.bytes<=1048576)return {logical_path:P+path,identity,whole:await put(path,raw)};
  if(!/^[\x00-\x7f]*$/.test(raw))throw Error("explicit UTF-8 parts implementation required for non-ASCII large output");
  const parts=[];let offset=0;
  for(let ordinal=0;offset<raw.length;ordinal++){
   const body=raw.slice(offset,offset+400000),p=await put(path+".parts/part-"+String(ordinal).padStart(3,"0")+".txt",body);
   parts.push({ordinal,byte_offset:offset,pin:p});offset+=body.length;
   if(ordinal%8===7){C.notify({stage:"publishing-complete-parts",logical_path:path,parts:parts.length,bytes:offset});await C.yield();}
  }
  const manifest={schema:"heptatorch.complete-utf8-parts.v1",logical_path:P+path,original:identity,part_bytes:400000,parts};
  return {logical_path:P+path,identity,parts_manifest:await put(manifestPath||path+".parts.json",enc(manifest)),parts};
 }
 async function checkpoint(){
  C.record({...out,physical_artifacts:pins.length,last_completed_unit:unitPins.at(-1)||null});
 }
 out.attempt=await put("construction-checkpoints/attempt.json",enc({schema:"heptatorch.new-source-construction-attempt.v1",status:"STARTED_NOT_PASSED",driver:DRIVER,input:INPUT,generator:GENERATOR,body_cache_used:false,old_closed_entries_invoked:false}));
 await checkpoint();
 try{
  const raw=await IO.read(DRIVER),run=Function(raw+";return runFourComponentSourceConstruction;")();
  const result=await run(IO,H,{
   prepared:async s=>{
    out.stage="PREPARE_PASSED_GLOBAL_CHECKS_PENDING";
    out.after_runtime=await publish("after/runtime.hepta",s.after_runtime,"after/runtime.parts.json");
    out.after_manifest=await publish("after/manifest.json",s.after_manifest_raw);
    out.after_units={};
    for(const [path,body]of Object.entries(s.after_units))out.after_units[path]=await publish("after/units/"+path.split("/").at(-1),body);
    out.prepared=await put("construction-checkpoints/prepare.json",enc({
     schema:"heptatorch.four-component-source-prepared-stage.v1",status:out.stage,input:INPUT,generator:GENERATOR,
     aggregate_statistics:s.global_after.stats,after_runtime:out.after_runtime,after_manifest:out.after_manifest,after_units:out.after_units,
     exact_component_intermediate_whole_units:s.component_stage_units,checks:s.checks,whole64_completed:false,
     complete_global_graph_checked:false,qualification_transferred:false
    }));
    await checkpoint();C.notify({stage:out.stage,prepare:out.prepared,aggregate_statistics:s.global_after.stats});await C.yield();
   },
   unit:async(row,checks)=>{
    const p=await put("construction-checkpoints/units/"+String(row.index).padStart(2,"0")+"-"+row.name+".json",enc(row));
    unitPins.push(p);out.units_completed=unitPins.length;out.stage="UNITS_IN_PROGRESS";out.checks=checks;
    await checkpoint();
    if(unitPins.length%8===0){C.notify({stage:out.stage,units:unitPins.length,checks,last:p});await C.yield();}
   }
  });
  out.stage="FULL_HOSTED_SOURCE_CONSTRUCTION_PASSED";
  out.counts=result.finding.after_counts;out.before_counts=result.finding.before_counts;out.deltas=result.finding.source_deltas;
  out.graph_summaries=result.finding.graph_summaries;out.original52_domain_counts=result.finding.original_object_domain_after.counts;
  out.graph_before=await publish("complete-call-graph-before.json",result.artifacts.graph_before);
  out.graph_after=await publish("complete-call-graph-after.json",result.artifacts.graph_after);
  out.complete_unit_records=await publish("complete-unit-records.json",result.artifacts.complete_unit_records);
  out.finding=await publish("construction-findings.json",enc(result.finding));
  out.checks=result.finding.checks;out.actual_reads=result.finding.actual_reads;
  out.status="PASS_COMPLETE_HOSTED_SOURCE_CONSTRUCTION_ONLY";out.unit_checkpoints=unitPins;
  out.qualification={actual_CPython:false,actual_compile:false,actual_native:false,physical_stack:false,runtime:false};
  out.IO={...IO.stats,identity_roster_entries:Object.keys(IO.identity_roster).length};
  out.payload=pins.slice();
  const index=await put("construction-output-index.json",enc(out));
  C.record({status:out.status,index,counts:out.counts,deltas:out.deltas,graphs:out.graph_summaries,domain:out.original52_domain_counts,checks:out.checks,units_completed:64,body_cache_used:false,physical_artifact_pins:pins});
  C.notify({status:out.status,index,counts:out.counts,deltas:out.deltas,graphs:out.graph_summaries,domain:out.original52_domain_counts,checks:out.checks});
  return {index,status:out.status,counts:out.counts,checks:out.checks};
 }catch(error){
  out.status="FAILED_NEW_CONSTRUCTION_NOT_PASSED";out.error={name:error.name,message:error.message};
  out.IO={...IO.stats};out.completed_unit_pins=unitPins;out.physical_artifacts=pins;
  const failure=await put("construction-checkpoints/failure.json",enc(out));
  C.record({status:out.status,failure,units_completed:unitPins.length,error:out.error});
  C.notify({status:out.status,failure,units_completed:unitPins.length,error:out.error});
  throw error;
 }
}
