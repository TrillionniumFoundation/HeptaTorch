async function replayRetained3439Partition(packet,readBlobRawString,executeWholeSource){
 "use strict";
 executeWholeSource=executeWholeSource===true;
 const id=new Function(packet.complete_identity_utility)().identity;
 let checks=0;const labels=[],need=(v,m)=>{if(!v)throw Error("3439 partition package: "+m);checks++;labels.push(m);};
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
 const cache=new Map();
 async function get(p){if(cache.has(p.blob))return cache.get(p.blob);const raw=await readBlobRawString(p.blob);need(typeof raw==="string"&&eq(id(raw),{bytes:p.bytes,sha256:p.sha256}),"complete remote bytes "+p.blob);cache.set(p.blob,raw);return raw;}
 need(eq(id(packet.complete_identity_utility),packet.identity_utility),"original complete identity utility");
 const input=JSON.parse(await get(packet.inputs)),planRaw=await get(packet.plan),plan=JSON.parse(planRaw),old=JSON.parse(input.complete_original_plan),reportRaw=await get(packet.actual_source_report),report=JSON.parse(reportRaw),deriv=JSON.parse(await get(packet.derivation)),program=await get(packet.program),assembly=JSON.parse(await get(packet.program_assembly)),units=JSON.parse(await get(packet.complete_unit_roster));
 const currentPartition=await get(packet.partitioner),currentBuilder=await get(packet.builder);
 need(assembly.complete_new_program+"\n"===program,"complete frozen program assembly");
 for(const[k,range]of [["complete_reused_parser_and_limits","original_parser_interval"],["complete_reused_emit_and_fact","original_emit_interval"]]){
  const [a,b]=assembly[range];need(assembly.complete_original_planner.slice(a,b)===assembly[k]&&program.split(assembly[k]).length===2,"exact original parser/emitter range "+k);
 }
 need(eq(id(assembly.complete_original_planner),{bytes:assembly.original_planner.bytes,sha256:assembly.original_planner.sha256}),"whole original planner identity");
 need(eq(plan.source,packet.source)&&plan.complete_function_count===3439&&plan.units_planned===62&&plan.total_native_defined_functions===3467&&plan.global_exports===3450,"full current source/definitions/exports");
 need(eq(plan.unchanged_original_builder_limits,old.unchanged_original_builder_limits),"every original builder limit unchanged");
 need(eq(plan.dependency_constrained_regrouping.unchanged_group_thresholds,old.dependency_constrained_regrouping.unchanged_group_thresholds),"every original packing threshold unchanged");
 need(plan.prefix===old.prefix&&plan.manifest.name==="retained-bool-ordinary57-3439-v1","module symbol prefix preserved and manifest fixed");
 need(plan.manifest_raw===await get(packet.manifest)&&eq(JSON.parse(plan.manifest_raw),plan.manifest),"whole manifest bytes and object");
 const added=["retainedfreed57_v1_request","retainedfreed57_v1_select","retainedfreed57_v1_audit","retainedfreed57_v1_prepare"];
 const a=plan.dependency_constrained_regrouping.assignment,b=old.dependency_constrained_regrouping.assignment;
 need(Object.keys(a).length===3439&&Object.keys(b).length===3435,"complete assignments");
 for(const[n,g]of Object.entries(b))need(a[n]===g,"old assignment "+n);
 for(const n of added)need(a[n]===56,"new group56 "+n);
 const changed=[];
 need(plan.unit_roster.length===62&&units.units.length===62&&units.total_bytes===11806162,"full62 unit roster");
 for(let i=0;i<62;i++){
  const x=plan.unit_roster[i],y=old.unit_roster[i],u=units.units[i];
  need(x.name===y.name&&u.ordinal===i&&u.name===x.name&&u.bytes===x.source.bytes&&u.sha256===x.source.sha256,"whole emitted unit roster "+i);
  need(x.source.bytes<=plan.unchanged_original_builder_limits.source_bytes&&x.signatures<=plan.unchanged_original_builder_limits.functions&&x.blocks<=plan.unchanged_original_builder_limits.blocks&&x.instructions<=plan.unchanged_original_builder_limits.instructions,"all fixed unit source limits "+i);
  if(!eq(x,y))changed.push(i);
  if(i>0&&i<61)need(x.functions<=65&&x.blocks<=1000&&x.instructions<=3600,"all original core packing limits "+i);
 }
 need(eq(changed,[57,61])&&eq(plan.unit_roster[0],old.unit_roster[0]),"only group56 and literal Owner changed");
 need(eq(plan.unit_roster[61].source,id(input.complete_candidate_owners))&&eq(plan.candidate_Owner_source,id(input.complete_candidate_owners)),"complete literal Owner identity");
 function transaction(d,oldRaw,newRaw,label){
  need(d.complete_original===oldRaw&&d.complete_current===newRaw,"complete endpoints "+label);
  const edits=d.edits??[{at:d.at,before:d.before,after:d.after}];let f=oldRaw;
  for(const e of edits){need(f.split(e.before).length===2&&f.slice(e.at,e.at+e.before.length)===e.before,"unique forward interval "+label);f=f.replace(e.before,e.after);}
  need(f===newRaw,"whole forward "+label);let global=newRaw,coordinate=newRaw;
  for(const e of edits.slice().reverse()){need(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"unique inverse interval "+label);global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);}
  need(global===oldRaw&&coordinate===oldRaw,"whole global and coordinate inverses "+label);
 }
 transaction(deriv.partition,input.complete_original_partitioner,currentPartition,"partitioner");
 transaction(deriv.builder,input.complete_original_builder,currentBuilder,"builder Owner support pin");
 need(deriv.partition.edits.length===9&&deriv.builder.before==='"owners": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"'&&deriv.builder.after==='"owners": "4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d"',"exact9 source-binding edits and single Owner pin");
 need(report.check_count===208697&&report.all62_current_units_emitted_and_reparsed===true&&report.all62_original_units_reproduced===true,"recorded actual full source emission/reparse");
 need(report.source_call_sites===38699&&report.predicted_external_source_call_sites===32127&&report.unchanged32768_prediction_margin===641,"source-call prediction fixed without native promotion");
 need(report.complete_import_declarations_checked===3830&&report.Owner_imports===20,"full import census");
 need(report.Python_executed===false&&report.compiler_executed===false&&report.linker_executed===false&&report.native_executed===false&&report.Torch_executed===false,"execution scope stays source-only");
 need(report.Bool25_CI_application_step_failure_preserved===true&&report.Bool25_native_execution_unknown===true&&report.independent_I64_argument_patch_excluded===true,"original failure and independent I64 boundary");
 let full=null;
 if(executeWholeSource){
  let source="";for(const p of packet.source_index.parts)source+=await get(p);
  need(eq(id(source),packet.source),"whole3439 source");
  const actual=new Function("return ("+program+");")()(source,source.slice(0,11275912),input,id);
  need(actual.complete_plan===planRaw&&actual.complete_partitioner===currentPartition&&actual.complete_builder===currentBuilder&&JSON.stringify(actual.report,null,2)+"\n"===reportRaw,"actual full generator output byte equal");
  for(let i=0;i<62;i++)need(actual.complete_units[i].complete_source===await get(units.units[i]),"complete emitted and remote unit bytes "+i);
  full={actual_source_checks:actual.report.check_count,all62_whole_units_equal:true};
 }
 return{schema:"heptatorch.retained3439-partition-package-replay.v1",status:"PASS",mode:executeWholeSource?"FULL_SOURCE_GENERATOR_AND62_UNIT_REPLAY":"FROZEN_SOURCE_ARTIFACT_AND_WHOLE_DERIVATION_REVIEW",checks,complete_check_labels:labels,source:packet.source,plan:id(planRaw),actual_source_report:id(reportRaw),fixed_complete_units:62,source_prediction:{calls:38699,external:32127,margin:641},full_source_replay:full,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
