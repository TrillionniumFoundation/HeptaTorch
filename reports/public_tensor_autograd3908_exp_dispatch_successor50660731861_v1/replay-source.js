async function replayExp42DispatchCascade(input, readPinRaw, U, Git, capture) {
"use strict";
const checks=[],readRoster=[],raws=new Map();
const need=(ok,label)=>{if(!ok)throw Error("Exp42 SOURCE replay: "+label);checks.push(label);};
const strip=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ident=raw=>({blob_sha:Git(raw,U),...U.identity(raw)});
need(input.schema==="heptatorch.public.autograd.main3908-Exp42-dispatch-successor-replay-input.v1","exact replay schema");
need(input.source_only===true&&input.original_job_log_reads_forbidden===true&&input.actual_payload_reads_forbidden===true&&input.native_Torch_CPython_execution_forbidden===true&&input.refs_writes_forbidden===true,"explicit SOURCE-only capabilities");
need(input.whole_aggregate_GET_forbidden===true&&input.max_individual_source_GET_bytes===2000000&&input.parallel_independent_source_reads===4,"fixed bounded SOURCE GET policy");
need(typeof readPinRaw==="function","explicit readonly raw-blob callback");
const plan=input.complete_read_plan;
need(plan.length===96&&new Set(plan.map(p=>p.blob_sha)).size===96,"all96 unique whole source reads fixed before I/O");
for(let i=0;i<plan.length;i++){
 const p=plan[i];
 need(p.index===i&&p.bytes>0&&p.bytes<=2000000&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Array.isArray(p.roles)&&p.roles.length>0,"whole read descriptor "+i);
}
for(let at=0;at<plan.length;at+=4){
 const group=plan.slice(at,at+4);
 const settled=await Promise.allSettled(group.map(async p=>{
  const raw=await readPinRaw(strip(p));
  if(typeof raw!=="string")throw Error("entire raw SOURCE string required "+p.blob_sha);
  const actual=ident(raw);
  if(!equal(actual,strip(p)))throw Error("whole SOURCE identity mismatch "+p.blob_sha);
  return{raw,actual};
 }));
 const failed=[];
 for(let j=0;j<settled.length;j++){
  const p=group[j],q=settled[j];
  if(q.status!=="fulfilled")failed.push({index:p.index,pin:strip(p),reason:q.reason});
  else{raws.set(p.blob_sha,q.value.raw);readRoster[p.index]={index:p.index,...q.value.actual,roles:p.roles};}
 }
 if(failed.length){const error=new Error("complete immutable SOURCE batch failed; no later batch dispatched");error.complete_batch_indices=group.map(p=>p.index);error.complete_failures=failed;throw error;}
 for(const p of group)need(readRoster[p.index]?.blob_sha===p.blob_sha,"full source transport/readback "+p.index);
}
const get=p=>{
 const raw=raws.get(p.blob_sha);
 need(typeof raw==="string","use only declared complete source object "+p.blob_sha);
 return raw;
};
const assemblies=new Map();
for(const spec of input.complete_storage_manifests){
 const m=JSON.parse(get(spec.manifest)),parts=m.parts||m.complete_parts;
 need(Array.isArray(parts)&&parts.length===spec.part_count&&parts.length>0,"complete piece census "+spec.key);
 const declaredWhole=m.whole||m.complete_identity;
 need(equal(strip(declaredWhole),spec.whole),"whole manifest identity "+spec.key);
 let byteAt=0,charAt=0,joined=[];
 for(let i=0;i<parts.length;i++){
  const p=parts[i],raw=get(p),bytes=U.identity(raw).bytes;
  need((p.ordinal??p.index)===i&&p.bytes===bytes&&bytes>0&&bytes<=800000,"entire fixed ordered piece "+spec.key+"/"+i);
  need((p.byte_offset??p.start)===byteAt,"exact original byte offset "+spec.key+"/"+i);
  if(spec.key==="candidate-plan"){
   need(!Object.prototype.hasOwnProperty.call(p,"character_offset")&&!Object.prototype.hasOwnProperty.call(p,"character_end")&&!/[^\x00-\x7f]/.test(raw)&&bytes===raw.length&&p.start===charAt,"original ASCII plan has only byte coordinates; no missing fields invented "+i);
  }else need(p.character_offset===charAt&&p.character_end===charAt+raw.length,"complete original character coordinates "+spec.key+"/"+i);
  if(p.end!==undefined)need(p.end===byteAt+bytes,"exact original byte end "+spec.key+"/"+i);
  joined.push(raw);byteAt+=bytes;charAt+=raw.length;
 }
 const whole=joined.join("");
 need(equal(ident(whole),spec.whole)&&byteAt===spec.whole.bytes,"complete joined SOURCE bytes hash Git EOF "+spec.key);
 assemblies.set(spec.key,whole);
}
function body(row){
 if(row.storage_manifest_key){
  const raw=assemblies.get(row.storage_manifest_key);
  need(typeof raw==="string","declared bounded assembly "+row.path);return raw;
 }
 return get(row.whole);
}
const candidate={},current={};
for(const row of input.complete_candidate_files)candidate[row.path]=body(row);
for(const row of input.complete_current_files)current[row.path]=body(row);
need(Object.keys(candidate).length===42&&Object.keys(current).length===5,"exact whole candidate/current input population");
const fixed=JSON.parse(get(input.bindings.fixed));
need(fixed.current_production_publication==="81b5a8adcfbc5e9a0457ffbf0e08ba74bf333305","real published five-file repair parent");
need(get(input.bindings.identity).length===2494&&get(input.bindings.git).length===1190,"complete unchanged identity helpers read");
const candidateReady=JSON.parse(get(input.bindings.candidate_ready));
const currentReady=JSON.parse(get(input.bindings.published_repair_ready));
need(candidateReady.production_files===42&&currentReady.schema.includes("autograd"),"entire predecessor Ready documents read and bound");
const src={candidate_roster:get(input.bindings.candidate_roster),candidate,current,control_template:get(input.bindings.control_template),fixed_readback_after:get(input.bindings.fixed_readback_after)};
const build=new Function("return ("+get(input.bindings.program)+");")();
const out=build(fixed,src,U,Git),resultRaw=JSON.stringify(out.result,null,2)+"\n";
const outputPin=ident(resultRaw);
if(capture)await capture(fixed.output_prefix+"/fresh-complete-result.json",resultRaw,outputPin);
need(resultRaw===get(input.bindings.expected_result),"entire517776 author result byte equality");
need(out.result.checks===input.expected_generator_checks&&out.result.explicit_NON_NATIVE_predicate_model.cases===input.expected_explicit_NON_NATIVE_cases,"all2459 checks and32 explicit NON_NATIVE cases unchanged");
const rosterRaw=JSON.stringify(out.result.production_roster,null,2)+"\n";
need(rosterRaw===get(input.bindings.expected_roster),"entire42 successor roster byte equality");
for(const row of input.complete_expected_files){
 const expected=body(row),actual=out.files[row.path];
 need(actual===expected,"entire generated/persisted production body "+row.path);
 if(capture)await capture(row.path,actual,strip(row.whole));
}
const manifestSpec=input.complete_storage_manifests.find(x=>x.key==="new-lineage");
need(out.storageFiles[out.result.complete_new_lineage_storage_manifest.path]===get(manifestSpec.manifest),"complete emitted new lineage manifest byte equality");
for(const p of out.result.complete_new_lineage_storage.parts){
 need(out.storageFiles[p.path]===get(p),"complete emitted/persisted bounded lineage piece "+p.ordinal);
}
const aggregate=JSON.parse(get(input.bindings.aggregate_creation));
need(aggregate.phase==="CREATE_RETURNED_EXACT_SHA"&&aggregate.complete_response.structuredContent.sha===manifestSpec.whole.blob_sha&&aggregate.whole_aggregate_GET_performed===false,"exact one immutable SOURCE aggregate response; no aggregate GET");
const history=JSON.parse(get(input.bindings.history));
need(history.complete_failures.length===2&&history.all_three_complete_source_corrections_forward_and_inverse_equal===true,"both original SOURCE false refusals and complete corrections retained");
const report={
 schema:"heptatorch.public.autograd.main3908-Exp42-dispatch-successor-fresh-source-replay.v1",
 status:"PASS_ALL_COMPLETE_INPUTS_DERIVATION_AND_DURABLE_AFTERIMAGES",
 complete_read_roster:readRoster,complete_read_count:readRoster.length,
 complete_read_bytes:readRoster.reduce((n,r)=>n+r.bytes,0),
 complete_generator_result:out.result,complete_result_identity:outputPin,
 entire_author_result_byte_equal:true,entire_production_roster_byte_equal:true,
 generated_production_files:5,unchanged_prior_candidate_files:37,
 complete_existing_current_beforeimages:fixed.current_beforeimages,
 complete_output_files:out.result.complete_derived_files,
 checks:checks.length,complete_checks:checks,
 actual_CPython_executed:false,actual_native_executed:false,actual_Torch_executed:false,
 actual_log_reads:0,actual_payload_reads:0,decoder_calls:0,START_created:false,refs_written:false,
 original_actual_failure_preserved:true,original_actual_first_failed_wire_frame:null,
 native_execution_enabled:false,current_native_image:null,full_frontend_qualified:false
};
if(capture)await capture(fixed.output_prefix+"/fresh-source-replay.json",JSON.stringify(report,null,2)+"\n",ident(JSON.stringify(report,null,2)+"\n"));
return report;
}