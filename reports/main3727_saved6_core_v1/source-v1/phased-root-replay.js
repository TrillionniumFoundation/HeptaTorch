function createMainSaved6PhasedReplay(U) {
"use strict";
const PACKET={blob:"7016a89ef0746ab71f8338756fc2cae92f4d73ce",bytes:777775,sha256:"1b15e4e94b91eadba5226d7fce837e5ab0cc50539db454cc0a8abf2238ae2173"};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(v,m){if(!v)throw Error("main3777 phased replay: "+m);}
function id(raw){need(typeof raw==="string","complete UTF-8 raw string");return U.identity(raw);}
function pin(raw,p,label){need(equal(id(raw),{bytes:p.bytes,sha256:p.sha256}),"complete bytes/SHA "+label);return raw;}
function admitPacket(raw){
 pin(raw,PACKET,"immutable packet");const packet=JSON.parse(raw),files=packet.complete_files;
 need(packet.schema==="heptatorch.main3727-saved6.complete-reproduction-packet.v1","packet schema");
 need(Object.keys(files).sort().join("\n")===packet.production_roster.map(x=>x.name).sort().join("\n"),"nine production files");
 for(const row of packet.production_roster)pin(files[row.name],row,"production "+row.name);
 const small=JSON.parse(files["source-inputs.json"]),lock=JSON.parse(files["source-lock.json"]);
 need(files["owners.hepta"]===small.complete_Owner,"complete Owner literal");
 return {packet,files,small,lock};
}
async function save(raw,name,saveBlob,fetchBlob){
 const identity=id(raw),result=await saveBlob(name,raw);
 const blob=typeof result==="string"?result:result&&result.blob;
 need(typeof blob==="string"&&/^[0-9a-f]{40}$/.test(blob),"actual saved blob "+name);
 if(result&&typeof result==="object"){
  if(Object.hasOwn(result,"bytes"))need(result.bytes===identity.bytes,"saved byte count "+name);
  if(Object.hasOwn(result,"sha256"))need(result.sha256===identity.sha256,"saved SHA "+name);
 }
 const readback=await fetchBlob(blob);
 need(readback===raw,"complete saved raw readback "+name);
 pin(readback,identity,"saved "+name);
 return {blob,...identity};
}
async function loadParts(spec,fetchBlob,label){
 const pieces=[];let offset=0;
 for(let i=0;i<spec.parts.length;i++){
  const row=spec.parts[i];need(row.ordinal===i&&row.offset===offset&&row.bytes>0&&row.bytes<=3000000,label+" bounded contiguous parts");
  const raw=pin(await fetchBlob(row.blob),row,label+" part "+i);
  need(/^[\x00-\x7f]*$/.test(raw),label+" exact ASCII source part");
  pieces.push(raw);offset+=row.bytes;
 }
 need(offset===spec.source.bytes,label+" complete byte intervals");
 return pin(pieces.join(""),spec.source,label+" whole");
}
async function composePhase(args){
 const {packet,files,small,lock}=admitPacket(args.packetRaw),parents=args.parents;
 need(typeof args.saveBlob==="function"&&typeof args.fetchBlob==="function","full durable save/readback callbacks");
 pin(parents.main_source,lock.main.source,"main parent");
 pin(parents.donor_source,lock.donor.source,"donor parent");
 const input={main_source:parents.main_source,donor_source:parents.donor_source,Owner:small.complete_Owner,rng:small.complete_rng,helpers:small.complete_helpers,scoped_parser:small.complete_original_scoped_reviewer};
 const built=new Function(files["compose.js"])()(input,U);
 const reportRaw=JSON.stringify(built.report,null,2)+"\n";
 pin(reportRaw,packet.expected.complete_composition_report,"actual full composition report");
 pin(built.source,lock.candidate,"actual complete composed source");
 need(built.fragment===files["added-functions.hepta"],"all fifty complete emitted bodies");
 const scope=Object.fromEntries(built.report.complete_exclusion63_mapping.map(x=>[x.name,x.target]));
 const current=Object.fromEntries(built.report.complete31_active_correspondences.map(x=>[x.old,x.current]));
 need(equal(scope,built.scope_mapping)&&equal(current,built.current_mapping),"full report exactly preserves both actual maps");
 if(args.onProgress)args.onProgress({stage:"source-composed-before-persistence",source:id(built.source),scoped_review_executed:false});
 const composition=await save(reportRaw,"composition-report.json",args.saveBlob,args.fetchBlob);
 if(args.onProgress)args.onProgress({stage:"complete-composition-report-durable",identity:composition,scoped_review_executed:false});
 const parts=[];let offset=0;
 need(/^[\x00-\x7f]*$/.test(built.source),"complete candidate is ASCII for exact byte slicing");
 for(const expected of packet.complete_source_index.parts){
  need(expected.ordinal===parts.length&&expected.offset===offset,"fixed candidate part order");
  const raw=built.source.slice(offset,offset+expected.bytes);pin(raw,expected,"actual candidate part "+expected.ordinal);
  const stored=await save(raw,"aggregate.part-"+expected.ordinal+".hepta",args.saveBlob,args.fetchBlob);
  parts.push({ordinal:expected.ordinal,offset,...stored});offset+=expected.bytes;
  if(args.onProgress)args.onProgress({stage:"candidate-part-durable",part:parts[parts.length-1],scoped_review_executed:false});
 }
 need(offset===lock.candidate.bytes&&offset===built.source.length,"all source bytes durably covered");
 const stage={schema:"heptatorch.main3727-saved6.root-compose-checkpoint.v1",
  status:"COMPLETE_COMPOSITION_DURABLE_SCOPED_REVIEW_NOT_EXECUTED",
  packet:PACKET,source:lock.candidate,functions:3777,parts,
  complete_composition_report:composition,Owner:id(small.complete_Owner),rng:id(small.complete_rng),
  parents:{main:lock.main.source,donor:lock.donor.source},
  actual_composer_invocations:1,scoped_review_executed:false,
  original_composer_source:id(files["compose.js"]),original_reviewer_source:id(files["source-review.js"]),
  Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 const raw=JSON.stringify(stage,null,2)+"\n",stored=await save(raw,"compose-checkpoint.json",args.saveBlob,args.fetchBlob);
 return {checkpoint:stored,complete_checkpoint:stage,
  next:"Release parents, loader result and all whole source/build values. In a separate exec, reviewPhase loads only main + candidate + the durable full composition report; donor is not loaded."};
}
async function reviewPhase(args){
 const {packet,files,small,lock}=admitPacket(args.packetRaw);
 need(typeof args.saveBlob==="function"&&typeof args.fetchBlob==="function","full durable save/readback callbacks");
 const checkpointRaw=pin(await args.fetchBlob(args.checkpoint.blob),args.checkpoint,"actual composition checkpoint"),stage=JSON.parse(checkpointRaw);
 need(stage.schema==="heptatorch.main3727-saved6.root-compose-checkpoint.v1"&&stage.status==="COMPLETE_COMPOSITION_DURABLE_SCOPED_REVIEW_NOT_EXECUTED","actual distinct composition stage");
 need(equal(stage.packet,PACKET)&&equal(stage.source,lock.candidate)&&stage.functions===3777,"stage packet/current source");
 need(equal(stage.parents,{main:lock.main.source,donor:lock.donor.source})&&stage.actual_composer_invocations===1&&stage.scoped_review_executed===false,"exact earlier source-only stage");
 need(equal(stage.Owner,id(small.complete_Owner))&&equal(stage.rng,id(small.complete_rng)),"stage Owner and RNG");
 need(equal(stage.original_composer_source,id(files["compose.js"]))&&equal(stage.original_reviewer_source,id(files["source-review.js"])),"original unchanged programs");
 need(stage.parts.length===packet.complete_source_index.parts.length,"all durable candidate parts");
 for(let i=0;i<stage.parts.length;i++){
  const a=stage.parts[i],b=packet.complete_source_index.parts[i];
  need(a.ordinal===b.ordinal&&a.offset===b.offset&&a.bytes===b.bytes&&a.sha256===b.sha256,"fixed complete candidate interval "+i);
 }
 const reportRaw=pin(await args.fetchBlob(stage.complete_composition_report.blob),stage.complete_composition_report,"durable actual full composition report");
 pin(reportRaw,packet.expected.complete_composition_report,"expected complete composition report");
 const report=JSON.parse(reportRaw);
 const mainSpec=packet.external_source_parents.main;
 const main_source=await loadParts({source:mainSpec.source,parts:mainSpec.parts.map((r,i)=>({...r,offset:mainSpec.parts.slice(0,i).reduce((n,p)=>n+p.bytes,0)}))},args.fetchBlob,"main parent");
 if(args.onProgress)args.onProgress({stage:"review-main-read",source:id(main_source),donor_loaded:false});
 const source=await loadParts({source:stage.source,parts:stage.parts},args.fetchBlob,"actual durable candidate");
 if(args.onProgress)args.onProgress({stage:"review-candidate-read",source:id(source),donor_loaded:false});
 const input={main_source,Owner:small.complete_Owner,rng:small.complete_rng,helpers:small.complete_helpers,scoped_parser:small.complete_original_scoped_reviewer};
 const built={source,report,
  scope_mapping:Object.fromEntries(report.complete_exclusion63_mapping.map(x=>[x.name,x.target])),
  current_mapping:Object.fromEntries(report.complete31_active_correspondences.map(x=>[x.old,x.current]))};
 const review=new Function(files["source-review.js"])()(input,built,U);
 const reviewRaw=JSON.stringify(review,null,2)+"\n";
 pin(reviewRaw,packet.expected.complete_source_review,"actual complete original scoped review output");
 need(review.counts.explicit_checks===502325&&review.counts.aggregate_functions===3777&&review.counts.Owner_imports===21,"complete original review population");
 need(/^[\x00-\x7f]*$/.test(reviewRaw),"exact ASCII review byte slicing");
 if(args.onProgress)args.onProgress({stage:"complete-scoped-review-returned",source:stage.source,review:id(reviewRaw),checks:review.counts.explicit_checks});
 const parts=[];let offset=0;
 for(const expected of packet.complete_source_index.source_review_ordered_parts){
  need(expected.ordinal===parts.length&&expected.offset===offset,"fixed review interval order");
  const raw=reviewRaw.slice(offset,offset+expected.bytes);pin(raw,expected,"actual review part "+expected.ordinal);
  const stored=await save(raw,"source-review.part-"+expected.ordinal+".json",args.saveBlob,args.fetchBlob);
  parts.push({ordinal:expected.ordinal,offset,...stored});offset+=expected.bytes;
  if(args.onProgress)args.onProgress({stage:"review-part-durable",part:parts[parts.length-1]});
 }
 need(offset===id(reviewRaw).bytes,"entire review output persisted");
 const receipt={schema:"heptatorch.main3727-saved6.phased-root-reproduction-receipt.v1",
  status:"PASS_EXACT_SOURCE_COMPOSITION_AND_SCOPED_REVIEW_ONLY",packet:PACKET,
  composition_checkpoint:args.checkpoint,source:stage.source,Owner:stage.Owner,
  complete_composition_report:stage.complete_composition_report,
  complete_source_review:{...id(reviewRaw),parts},source_check_count:review.counts.explicit_checks,
  source_call_sites:review.counts.call_sites,original_composer_invocations_in_prior_stage:1,
  original_reviewer_invocations_in_this_stage:1,donor_loaded_in_review:false,
  Python_executed:false,HIA_VM_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 const raw=JSON.stringify(receipt,null,2)+"\n",stored=await save(raw,"complete-replay-receipt.json",args.saveBlob,args.fetchBlob);
 return {receipt:stored,complete_receipt:receipt};
}
return {composePhase,reviewPhase};
}
return createMainSaved6PhasedReplay;