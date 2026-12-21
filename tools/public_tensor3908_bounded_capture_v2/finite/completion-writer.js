function createTensor188FiniteCompletionWriter(deps,environment,context){
"use strict";
const{U,UTF8,Git,J,C,S,IO,Publisher,Boundary,Extractor,Graph}=deps,need=(v,m)=>{if(!v)throw Error("Tensor188 finite completion writer: "+m);};
const eq=S.eq,pin=S.pin,id=raw=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)}),render=v=>JSON.stringify(v)+"\n";
const boundary=Boundary(deps,environment,context.coordinator_scope+"-member-"+context.member_ordinal),state={get:k=>k==="identityCode"?deps.identityRaw:boundary.state.get(k),set:(k,v)=>boundary.state.set(k,v)};
const io=IO(U,raw=>Git.gitBlob(UTF8.encode(raw)),boundary.tools,state,"Tensor188FiniteIO:"+context.coordinator_scope+":"+context.member_ordinal);
const directory="reports/public_tensor3908_finite_coordinator_actual_v2/"+context.coordinator_scope+"/member-"+String(context.member_ordinal).padStart(3,"0");
const local={schema:"heptatorch.public.tensor3908.finite-completion-writer-local.v1",context,stage:"PREPARED",started:false,finished:false,complete_original_driver_return:null,complete_primary_return:{present:false,value:undefined},complete_primary_throw:{present:false,value:undefined},complete_publications:[],complete_texts:[],secondary:[]};let head=null,tree=null,blocked=false;
async function read(p,label){need(!blocked,"no IO after writer failure");const raw=await io.read(pin(p),label);need(eq(id(raw),pin(p)),"whole original metadata or saved capture read");return raw;}
async function put(path,raw){need(!blocked,"no IO after writer failure");const p=id(raw),r=await io.publish(path,raw,p);need(r.complete_remote_readback_verified===true&&eq(pin(r),p),"entire new scoped capture readback");return{path,...p};}
function endAt(raw,start,maximum){let end=start,bytes=0;while(end<raw.length){const cp=raw.codePointAt(end),b=cp<128?1:cp<2048?2:cp<65536?3:4;if(bytes+b>maximum)break;bytes+=b;end+=cp>65535?2:1;}need(end>start,"whole UTF8 scalar fragment");return end;}
async function text(label,raw){
 const whole=id(raw);need(whole.bytes<=268435456,"bounded whole new control capture; no original member cap is increased");
 const parts=[],rows=[],fragments=[];let at=0,offset=0;
 do{
  need(parts.length<2048,"bounded independent capture storage parts");
  let end=raw.length?endAt(raw,at,262144):0,body,fragment;
  while(true){
   fragment=raw.slice(at,end);body=render({schema:"heptatorch.public.tensor3908.finite-scoped-capture-part.v1",coordinator_scope:context.coordinator_scope,member_ordinal:context.member_ordinal,complete_new_GO:context.complete_GO,complete_new_START:context.complete_START,label,index:parts.length,complete_original_capture:whole,character_start:at,character_end_exclusive:end,byte_offset:offset,fragment_identity:id(fragment),exact_complete_fragment:fragment,old_execution_status:"UNKNOWN"});
   if(U.identity(body).bytes<=675000)break;
   need(end-at>1,"finite capture part fits unchanged small-object transport");end=at+Math.floor((end-at)/2);if(end>at&&/[\uD800-\uDBFF]/.test(raw[end-1])&&/[\uDC00-\uDFFF]/.test(raw[end]))end--;
  }
  const row=await put(directory+"/"+label+"/part-"+String(parts.length).padStart(4,"0")+".json",body);
  const back=await read(row,"complete finite capture part/"+label+"/"+parts.length),parsed=J(back);
  need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected&&parsed.stats.all_unsafe_numeric_lexemes_preserved,"complete stored capture JSON");
  const p=parsed.value;need(p.coordinator_scope===context.coordinator_scope&&p.member_ordinal===context.member_ordinal&&p.label===label&&p.index===parts.length&&p.character_start===at&&p.character_end_exclusive===end&&p.byte_offset===offset&&eq(p.complete_original_capture,whole)&&p.exact_complete_fragment===fragment&&eq(p.fragment_identity,id(fragment))&&eq(p.complete_new_GO,context.complete_GO)&&eq(p.complete_new_START,context.complete_START),"all actual returned scoped fields and complete fragment exact");
  rows.push(row);parts.push({index:parts.length,container:pin(row),character_start:at,character_end_exclusive:end,byte_offset:offset,fragment:pin(p.fragment_identity)});fragments.push(p.exact_complete_fragment);offset+=p.fragment_identity.bytes;at=end;
 }while(at<raw.length);
 need(offset===whole.bytes&&at===raw.length&&fragments.join("")===raw&&eq(id(fragments.join("")),whole),"whole actual readback reconstruction and EOF");
 const manifest={schema:"heptatorch.public.tensor3908.finite-scoped-capture-manifest.v1",coordinator_scope:context.coordinator_scope,member_ordinal:context.member_ordinal,complete_new_GO:context.complete_GO,complete_new_START:context.complete_START,label,complete_original_capture:whole,complete_character_count:raw.length,parts,all_complete_parts_remote_readback:true,old_execution_status:"UNKNOWN"};
 const manifestRaw=render(manifest);need(U.identity(manifestRaw).bytes<=900000,"whole bounded capture manifest");
 const manifestRow=await put(directory+"/"+label+"/manifest.json",manifestRaw);rows.push(manifestRow);
 const value={manifest,manifest_raw:manifestRaw,manifest_pin:pin(manifestRow),rows};local.complete_texts.push({label,manifest:pin(manifestRow),whole});return value;
}

const verifiedTexts=new Map();let retainedDriverPrimary=null,retainedDriverSnapshot=null,latestExtractor=null;
function remember(raw,p){need(eq(id(raw),pin(p)),"entire immutable text before capture reference");const old=verifiedTexts.get(raw);need(!old||eq(old,pin(p)),"same whole text has one identity");verifiedTexts.set(raw,pin(p));Graph.rememberVerified(raw,pin(p),{complete_remote_readback_verified:true,coordinator_scope:context.coordinator_scope,member_ordinal:context.member_ordinal,source:"FINITE_WRITER_COMPLETE_POSITIVE_IO"});}
function learn(snapshot){
 const events=snapshot?.complete_boundary_local?.complete_tool_events;
 need(Array.isArray(events),"owned driver boundary events");
 function data(v,key){
  if(v===null||(typeof v!=="object"&&typeof v!=="function"))return undefined;
  const d=Object.getOwnPropertyDescriptor(v,key);
  need(!d||Object.prototype.hasOwnProperty.call(d,"value"),"original SDK accessor refused before immutable-text reuse");
  return d?.value;
 }
 for(const e of events){
  if(e.kind!=="mcp__codex_apps__github_fetch_blob"||e.called!==true||e.return_present!==true||e.throw_present!==false)continue;
  const r=e.complete_original_return,p=e.complete_original_arguments;
  if(data(r,"isError"))continue;
  const raw=data(data(r,"structuredContent"),"content"),sha=data(p,"blob_sha");
  if(typeof raw==="string"&&/^[0-9a-f]{40}$/.test(sha)){
   const v=id(raw);need(v.blob_sha===sha,"successful source-return whole Git object before reuse");remember(raw,v);
  }
 }
}
function encode(primary,snapshot,label){
 latestExtractor=Extractor(deps);const complete=latestExtractor.render(primary,snapshot);
 Graph.verifyRoot(complete.complete_capture_raw,complete.complete_capture_identity);
 return{raw:complete.complete_capture_raw,pin:complete.complete_capture_identity,complete_original_typed_capture:null,complete_capture_representation:complete.complete_capture_representation};
}
function controlCapture(label){
 const b=boundary.snapshot();learn({complete_boundary_local:b});
 const value={schema:"heptatorch.public.tensor3908.finite-complete-control-observation.v1",context,label,complete_writer_local:local,complete_tool_events:b.complete_tool_events.map(e=>({ordinal:e.ordinal,kind:e.kind,complete_original_arguments:e.complete_original_arguments,called:e.called,return_present:e.return_present,throw_present:e.throw_present,complete_original_return:e.complete_original_return,complete_original_throw:e.complete_original_throw,secondary:e.secondary})),complete_state_events:b.complete_state_events,complete_state_values:b.complete_state_values,complete_operation_locals:b.complete_operation_locals,complete_IO:io.audit(),complete_publications:local.complete_publications,original_raw_values_preserved:true,successful_redundant_per_event_encodings_not_repeated:true,complete_failed_capture_attempts:b.complete_capture_attempts.filter(x=>x.primary_capture_error?.present||x.throw_present).map(x=>{const out={};for(const k of Object.keys(x))if(k!=="instance")out[k]=x[k];return out;}),old_execution_status:"UNKNOWN"};
 const attempt={complete_original_value:value,complete_portable:null,complete_raw:null,complete_throw:{present:false,value:undefined}};local.last_control_capture_status={label,status:"CAPTURING"};local.last_control_capture_attempt=attempt;
 try{
  const captured=Graph.capture(value,"Root.finite.complete-control.v2/"+label);attempt.complete_portable=captured.complete_capture_representation;attempt.complete_raw=captured.raw;
  local.last_control_capture_attempt=null;local.last_control_capture_status={label,status:"COMPLETE",complete_capture_representation:captured.complete_capture_representation,old_complete_capture_identity:null};return captured;
 }catch(e){attempt.complete_throw={present:true,value:e};local.last_control_capture_status={label,status:"FAILED_ORIGINALS_RETAINED"};throw e;}
}
async function commit(label,rows){
 need(!blocked&&rows.length>0&&new Set(rows.map(r=>r.path)).size===rows.length,"one exact unique durable roster");
 const request={capture_namespace:context.coordinator_scope+":member:"+context.member_ordinal+":"+label,parent:head,parent_tree:tree,branch:"hia/continuation-20261215",message:"Tensor188 finite member "+context.member_ordinal+" "+label,files:rows,require_all_paths_new:true};
 const proof=await boundary.operation("finite.bounded-publisher."+label,request,()=>Publisher(request,boundary.tools,state,U,raw=>Git.gitBlob(UTF8.encode(raw))));
 need(proof.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&proof.parent===head&&proof.parent_tree===tree&&eq(proof.complete_roster,rows),"complete real bounded publisher, parent and every path");
 local.complete_publications.push(proof);head=proof.commit;tree=proof.tree;return proof;
}
async function begin(expectedRef,previousFrontier=null){
 need(!local.started&&!blocked,"one writer begin");local.started=true;
 need(/^[0-9a-f]{40}$/.test(expectedRef?.head)&&/^[0-9a-f]{40}$/.test(expectedRef?.tree),"exact current expected ref");
 head=expectedRef.head;tree=expectedRef.tree;local.stage="CONTROL_BEGUN";
 try{
  if(previousFrontier!==null){
   need(previousFrontier.member_ordinal===context.member_ordinal-1&&typeof previousFrontier.raw==="string"&&eq(id(previousFrontier.raw),pin(previousFrontier.pin)),"only preceding complete control frontier");
   local.pending_previous_frontier=previousFrontier;
   Graph.verifyRoot(previousFrontier.raw,previousFrontier.pin);const graphSaved=await Graph.persist(previousFrontier,directory+"/preceding-member-control-frontier-v2",put,read),saved=await text("preceding-member-control-frontier",previousFrontier.raw);saved.rows.unshift(...graphSaved.rows);
   const proof=await commit("preceding-control-frontier",saved.rows);
   Graph.confirmPublication(graphSaved,proof);
   local.complete_previous_frontier={member_ordinal:previousFrontier.member_ordinal,whole:pin(previousFrontier.pin),manifest:saved.manifest_pin,publication:proof.commit};
   local.pending_previous_frontier=null;
  }
  return{head,tree};
 }catch(e){blocked=true;local.stage="STOPPED_NO_RETRY";local.complete_primary_throw={present:true,value:e};throw e;}
}
async function parentRaws(spec){
 need(local.started&&!blocked,"writer begun before parent reads");
 const out={};for(const key of ["checkpoint","member_index","post_ref_proof"])out[key]=await read(spec[key],"complete-published-parent/"+key);
 local.complete_next_parent_read_pins={checkpoint:pin(spec.checkpoint),member_index:pin(spec.member_index),post_ref_proof:pin(spec.post_ref_proof)};return out;
}
async function finish(primary,snapshot,originalResult,joinedParent,sourcePreparation){
 need(local.started&&!local.finished&&!blocked,"one writer finish");
 retainedDriverPrimary=primary;retainedDriverSnapshot=snapshot;local.complete_original_driver_return=originalResult;
 try{
  need(primary.return_present===true&&primary.throw_present===false&&primary.complete_original_return===originalResult,"exact original driver primary return before rendering");
  need(/^[0-9a-f]{40}$/.test(originalResult.final_branch_head)&&/^[0-9a-f]{40}$/.test(originalResult.final_branch_tree),"original driver's final ref");
  head=originalResult.final_branch_head;tree=originalResult.final_branch_tree;
  local.stage="CAPTURE_ORIGINAL_DRIVER";local.complete_source_preparation=sourcePreparation;learn(snapshot);
  const driver=encode(primary,snapshot,"complete-original-driver-return-and-data");
  const graphSaved=await Graph.persist(driver,directory+"/complete-original-driver-return-and-data-v2",put,read),saved=await text("complete-original-driver-return-and-data",driver.raw);saved.rows.unshift(...graphSaved.rows);
  const driverProof=await commit("complete-original-driver-return-and-data",saved.rows);
  Graph.confirmPublication(graphSaved,driverProof);
  local.complete_saved_driver_data={complete_original_typed_capture:null,complete_capture_representation:driver.complete_capture_representation,complete_graph_storage:graphSaved,whole:driver.pin,manifest:saved.manifest_pin,publication:driverProof.commit};
  local.complete_original_driver_return=null;retainedDriverPrimary=null;retainedDriverSnapshot=null;
  local.original_driver_data_released_only_after_complete_readback_and_commit=true;
  local.complete_next_parent=originalResult.complete_next_parent;
  local.complete_original_parent_binding=joinedParent;
  local.stage="CAPTURE_CONTROL_THROUGH_DRIVER_COMMIT";
  const captured=controlCapture("complete-control-through-driver-commit"),controlGraph=await Graph.persist(captured,directory+"/complete-control-through-driver-commit-v2",put,read),control=await text("complete-control-through-driver-commit",captured.raw);control.rows.unshift(...controlGraph.rows);
  const receipt={schema:"heptatorch.public.tensor3908.finite-member-completion.v1",status:"PASS_ORIGINAL_MEMBER_AND_COMPLETE_DRIVER_RETURN_DURABLE",coordinator_scope:context.coordinator_scope,member_ordinal:context.member_ordinal,complete_new_GO:context.complete_GO,complete_new_START:context.complete_START,complete_next_parent:originalResult.complete_next_parent,complete_saved_driver_data:local.complete_saved_driver_data,complete_saved_control:{whole:captured.pin,complete_original_typed_capture:null,complete_capture_representation:captured.complete_capture_representation,complete_graph_storage:controlGraph,manifest:control.manifest_pin},original_checkpoint_confirmed:true,original_member_released:true,automatic_retry:false,automatic_resume:false,old_execution_status:"UNKNOWN",control_tail_after_this_commit_is_a_separate_explicit_frontier:true};
  const receiptRow=await put(directory+"/completion.json",render(receipt)),proof=await commit("completion-and-control",[...control.rows,receiptRow]);
  Graph.confirmPublication(controlGraph,proof);
  local.complete_completion={receipt:pin(receiptRow),publication:proof.commit,tree:proof.tree};local.stage="FINISHED_CAPTURE_TAIL";local.finished=true;
  const frontier=controlCapture("complete-control-after-final-commit");
  local.returned_frontier={whole:frontier.pin,complete_original_typed_capture:frontier.complete_original_typed_capture,not_yet_durable:true};
  return{status:"PASS_COMPLETE_MEMBER_AND_DRIVER_CAPTURE_COMMITTED",member_ordinal:context.member_ordinal,final_branch_head:head,final_branch_tree:tree,complete_next_parent:originalResult.complete_next_parent,completion:pin(receiptRow),completion_publication:proof.commit,complete_saved_driver_data:local.complete_saved_driver_data,complete_frontier:{member_ordinal:context.member_ordinal,raw:frontier.raw,pin:frontier.pin,complete_original_typed_capture:null,complete_capture_representation:frontier.complete_capture_representation},old_execution_status:"UNKNOWN"};
 }catch(e){blocked=true;local.stage="STOPPED_NO_RETRY";local.complete_primary_throw={present:true,value:e};throw e;}
}
function snapshot(){return{complete_writer_local:local,complete_boundary_local:boundary.snapshot(),complete_IO:io.audit(),retained_original_driver_primary:retainedDriverPrimary,retained_original_driver_snapshot:retainedDriverSnapshot,latest_extraction:latestExtractor?.getLastExtraction()??null,head,tree,blocked};}
return Object.freeze({begin,read,parentRaws,finish,snapshot,getHead:()=>({head,tree}),get state(){return boundary.state;},captureControl:controlCapture});
}
