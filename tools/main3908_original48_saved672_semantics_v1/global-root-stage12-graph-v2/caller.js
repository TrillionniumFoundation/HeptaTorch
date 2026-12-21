async function createMain3908GlobalStage12GraphRoot(B,D){
"use strict";
const {U,UTF8,Git,P,C,identitySource,createCapture,createState,createGraph,createIO,prepareOriginal,publishRoot,readSourceRaw,tools,state}=D;
const SP=createState(U,P,UTF8,raw=>Git.gitBlob(U.utf8(raw))), graph=createGraph();let journal=createCapture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
const schema="heptatorch.main3908.global1071.stage12-Root-graph.v1",repo="TrillionniumFoundation/HeptaTorch";
const own=(v,k)=>Object.prototype.hasOwnProperty.call(v,k), sha=v=>typeof v==="string"&&/^[0-9a-f]{40}$/.test(v);
function need(v,m){if(!v)throw Error("Global12 bounded Root caller: "+m);}
function pin(p){need(p&&sha(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete immutable pin");return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
const same=(a,b)=>SP.stringify(a)===SP.stringify(b);
function rawPin(raw){return{blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)};}
function ownData(v,k){const d=v&&typeof v==="object"?Object.getOwnPropertyDescriptor(v,k):null;return d&&own(d,"value")?d.value:undefined;}
function errorTag(v){return{present:true,type:v===null?"null":typeof v};}
need(B&&B.schema==="heptatorch.main3908.global1071.stage12-graph-binding.v1","fixed complete binding");
need(B.profile.schema==="heptatorch.main3908.global1071.stage12-graph-source-profile.v1"&&B.profile.execution_enabled===false,"separate SOURCE-only caller profile");
need(B.stage.index===12&&B.stage.phase==="reference"&&B.stage.profile==="f32step16"&&B.stage.first_original_read===82&&B.stage.next_original_read===94&&B.stage.requires_prior_timeout_reaccess===true,"one exact original stage12");
need(same(B.stage,B.complete_stage_plan.complete_stages[12])&&B.complete_stage_plan.stages===301,"whole original stage plan, no replacement plan");
need(B.previous_terminal.schema==="heptatorch.main3908.global1071.segment-completion.v1"&&B.previous_terminal.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY"&&B.previous_terminal.stage_index===11&&B.previous_terminal.next_stage_index===12&&B.previous_terminal.next_phase==="reference"&&B.previous_terminal.logical_complete_originals===82,"actual complete stage11 boundary");
need(same(pin(B.previous_terminal_pin),pin(B.profile.complete_previous_stage11_terminal))&&same(pin(B.original_profile_pin),pin(B.profile.complete_original_recovery_profile)),"whole immutable previous stage and original profile");
need(B.previous_terminal.old_failed_return.blob_sha===B.profile.complete_old_failed_return.blob_sha&&B.previous_terminal.global_qualification==="HOLD","old failed original remains separate");
const config=B.configuration;
need(config&&config.schema==="heptatorch.main3908.global1071.stage12-graph-input.v1"&&typeof config.execution_id==="string"&&/^global12-graph-[a-z0-9][a-z0-9._-]{0,47}$/.test(config.execution_id),"new bounded Root scope");
need(typeof config.execute_actual_saved_original_bytes==="boolean"&&typeof config.permit_new_scope_read_of_old_timeout819==="boolean","two explicit actual decisions");
need(config.caller_source_publication===null||sha(config.caller_source_publication),"real caller publication or pending null");
need(config.original_source_publication==="8d9486cfb21edd6d8b4e7666db134d591ce4ebac"&&same(pin(config.previous_terminal),pin(B.previous_terminal_pin)),"same published original recovery source and exact predecessor");
need(state&&typeof state.get==="function"&&typeof state.set==="function","Root synchronous state interface");
need(typeof tools.mcp__codex_apps__github_fetch_blob==="function"&&typeof tools.mcp__codex_apps__github_create_blob==="function","complete immutable tool interfaces");
const ns="global12-graph:"+config.execution_id, directory=B.profile.actual_report_prefix+"/"+config.execution_id;
const originalInput={schema:"heptatorch.main3908.global1071.segment-input.v1",stage_index:12,execution_id:config.execution_id,source_profile:pin(B.original_profile_pin),source_publication:config.original_source_publication,original_failure_publication:B.profile.original_failure_publication,previous_terminal:pin(config.previous_terminal),permit_new_scope_read_of_old_timeout819:config.permit_new_scope_read_of_old_timeout819,execute_actual_saved_original_bytes:config.execute_actual_saved_original_bytes};
const localState=new Map(),stateFailures=[],stateCounts={get:0,set:0},observations=[],toolsJournal=[],secondary=[];
let prepared=null,phase="SOURCE_PREPARATION",used=false,capturePublicationUsed=false,postPublicationUsed=false,released=false,stopped=false;
let rootIO=null,evidenceIO=null,outerSTART=null,rootGo=null,controllerCalls=0,primary={return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined};
let controllerReturn={present:false,value:undefined},controllerThrow={present:false,value:undefined},controllerSnapshot={return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined};
let completeCapture=null,completeTail=null,captureDurable=null,captureProof=null,postDurable=null,postProof=null,rootReturn=null;
const publicationFailures=[];
need(typeof identitySource==="string"&&same(rawPin(identitySource),pin(B.profile.complete_programs.U)),"original publisher identityCode is the complete fixed SOURCE, not an ambient store assumption");
function observe(kind,value){
 const row={ordinal:observations.length,kind,complete_original_value:value,capture_return_present:false,capture_throw_present:false,complete_capture_return:null,complete_capture_throw:undefined};observations.push(row);
 try{const r=journal.record(kind,value);if(r.capture_failed)throw journal.captureErrorOriginal(r.ordinal).value;row.capture_return_present=true;row.complete_capture_return={journal_ordinal:r.ordinal};return row.complete_capture_return;}
 catch(e){row.capture_throw_present=true;row.complete_capture_throw=e;stopped=true;throw e;}
}
function rememberSecondary(stage,value){secondary.push({stage,complete_original_thrown_value:value});}
function safeBoundaryError(label,original,encoding){
 const e=new Error(label+"; complete original value retained before encoding");Object.defineProperty(e,"boundary_record",{value:{original:errorTag(original),encoding:errorTag(encoding),original_value_is_local_not_this_wrapper:true},enumerable:true});return e;
}
function recordStateFailure(operation,key,value,original){
 const row={ordinal:stateFailures.length,operation,key,value_present:operation==="set",complete_original_value:value,original_throw_present:true,complete_original_throw:original};stateFailures.push(row);
 try{observe("state-failure",row);}catch(encoding){rememberSecondary("state-failure-encoding",encoding);throw safeBoundaryError("state callback and capture failed",original,encoding);}throw original;
}
const wrappedState={
 get(key){stateCounts.get++;if(localState.has(key))return localState.get(key);try{return state.get(key);}catch(e){return recordStateFailure("get",key,undefined,e);}},
 set(key,value){stateCounts.set++;localState.set(key,value);try{const r=state.set(key,value);need(!(r&&typeof r.then==="function"),"state callback remains synchronous");return r;}catch(e){return recordStateFailure("set",key,value,e);}}
};
const publisherState={get:key=>key==="identityCode"?identitySource:wrappedState.get(key),set:(key,value)=>wrappedState.set(key,value)};
function savePrimary(){localState.set(ns+":complete-primary-before-encoding",primary);try{wrappedState.set(ns+":complete-primary-before-encoding",primary);}catch(e){rememberSecondary("primary-external-state",e);}}
async function tracked(name,args,channel){
 need(phase!=="SOURCE_PREPARATION"&&phase!=="SOURCE_READY"&&!released,"no actual tools during SOURCE construction or after release");
 need(toolsJournal.length<4096,"original4096 tool-event bound not enlarged");
 if(stopped&&channel==="original-stage")throw Error("capture failure stops subsequent original tools");
 const row={ordinal:toolsJournal.length,channel,tool:name,complete_original_request:args,request_capture:null,return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined,outcome_capture:null};toolsJournal.push(row);
 row.request_capture=observe("tool-request",{ordinal:row.ordinal,channel,tool:name,complete_original_request:args});
 let value,thrown=false;
 try{value=await tools[name](args);row.return_present=true;row.complete_original_return=value;}
 catch(e){thrown=true;value=e;row.throw_present=true;row.complete_original_throw=e;}
 try{row.outcome_capture=observe("tool-outcome",{ordinal:row.ordinal,channel,tool:name,return_present:row.return_present,throw_present:row.throw_present,complete_original_return:row.complete_original_return,complete_original_throw:row.complete_original_throw});}
 catch(encoding){rememberSecondary("tool-outcome-encoding",encoding);throw safeBoundaryError("tool value capture refused",value,encoding);}
 if(thrown)throw value;return value;
}
function toolSet(channel,names){return Object.fromEntries(names.map(name=>[name,args=>tracked(name,args,channel)]));}
const immutableNames=["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob"];
const publicationNames=["mcp__codex_apps__github_fetch","mcp__codex_apps__github_create_tree","mcp__codex_apps__github_create_commit","mcp__codex_apps__github_update_ref"];
function sourceRead(p,label){return readSourceRaw(p,label);}
prepared=await prepareOriginal(pin(B.original_profile_pin),{...originalInput,execute_actual_saved_original_bytes:false},sourceRead,toolSet("original-stage",immutableNames),wrappedState);
need(prepared&&typeof prepared.execute==="function"&&typeof prepared.snapshot==="function"&&typeof prepared.expectedGO==="function"&&typeof prepared.originalReturned==="function"&&typeof prepared.originalThrown==="function","unchanged real original loader interface");
need(prepared.SOURCE?.status==="PASS_COMPLETE_SOURCE_SAVED_CONTEXT_AND_PENDING_ONLY"&&prepared.SOURCE.new_actual_data_reads===0&&prepared.SOURCE.new_STARTs===0,"original complete SOURCE preparation remains pending");
need(toolsJournal.length===0&&stateCounts.set===0,"SOURCE preparation called no actual tool or state write");
phase="SOURCE_READY";
function expectedGO(){
 need(sha(config.caller_source_publication),"new caller source must really be published");
 need(originalInput.execute_actual_saved_original_bytes===true&&originalInput.permit_new_scope_read_of_old_timeout819===true,"new Root explicitly authorizes this stage12, including819");
 const expected=prepared.expectedGO(originalInput),raw=SP.stringify(expected);
 return{schema:schema+".Root-GO",status:"GO_ONE_NEW_STAGE12_BOUNDED_GRAPH_CALL_ONLY",execution_id:config.execution_id,caller_source_publication:config.caller_source_publication,complete_caller_profile:pin(B.caller_profile_pin),complete_original_recovery_profile:pin(B.original_profile_pin),complete_original_loader:pin(B.profile.complete_programs.original_loader),complete_graph_source:pin(B.profile.complete_programs.graph),complete_Root_publisher:pin(B.profile.complete_programs.publisher),complete_original_input:rawPin(SP.stringify(originalInput)),complete_original_GO:rawPin(raw),complete_original_expected_GO:expected,complete_stage:B.stage,complete_previous_terminal:pin(B.previous_terminal_pin),original_failure_publication:B.profile.original_failure_publication,old_root01_status:"FAIL_COMPLETE_GLOBAL_RESULT_STORAGE",old_interrupted_scopes_remain_UNKNOWN:true,original_controller_engine_state_readers_unchanged:true,original_limits:B.profile.original_limits,original_state_storage_limits:B.profile.original_state_storage_limits,complete_capture_bounds:graph.bounds,new819_read_authorized_only_in_this_explicit_scope:true,automatic_retry:false,old_executor_restarted:false,native_or_Torch_allowed:false,global_qualification:"HOLD"};
}
function captureRows(){return observations.map(r=>({ordinal:r.ordinal,kind:r.kind,capture_return_present:r.capture_return_present,capture_throw_present:r.capture_throw_present,complete_journal_ordinal:r.capture_return_present?r.complete_capture_return.journal_ordinal:null,failed_original_value_retained_locally:r.capture_throw_present}));}
function toolRows(first=0){return toolsJournal.slice(first).map(r=>({ordinal:r.ordinal,channel:r.channel,tool:r.tool,request_journal_ordinal:r.request_capture?.journal_ordinal??null,return_present:r.return_present,throw_present:r.throw_present,outcome_pending:!r.return_present&&!r.throw_present,outcome_journal_ordinal:r.outcome_capture?.journal_ordinal??null}));}
function seal(kind,extra){
 need(observations.every(r=>!r.capture_throw_present),"no partial typed capture can be declared complete");
 return graph.capture({schema:schema+".complete-capture",kind,execution_id:config.execution_id,complete_caller_profile:pin(B.caller_profile_pin),complete_stage_index:12,original_failure_publication:B.profile.original_failure_publication,complete_observations:captureRows(),complete_tool_sequence:toolRows(),complete_original_typed_journal:journal.snapshot(),complete_original_primary:primary,complete_original_controller_primary:{returned:controllerReturn,thrown:controllerThrow},complete_original_controller_snapshot:controllerSnapshot,complete_extra:extra,old_interrupted_scopes_remain_UNKNOWN:true,original_readers_unchanged:true,logical_whole_capture_identity:null,global_qualification:"HOLD"},ns+"/"+kind);
}
async function runStageOnce(goPin){
 need(!used&&!released&&phase==="SOURCE_READY","one new stage invocation; no retry/resume");used=true;phase="ROOT_AUTHORIZATION";
 try{
  need(config.execute_actual_saved_original_bytes===true&&config.permit_new_scope_read_of_old_timeout819===true,"SOURCE pending cannot execute");const expected=expectedGO();
  const guard=ns+":Root-stage12-once";need(wrappedState.get(guard)===undefined,"this new Root scope has not run");
  wrappedState.set(guard,{status:"CLAIMED_BEFORE_ANY_TOOL",execution_id:config.execution_id,original_scope_restarted:false});
  rootIO=createIO(U,raw=>Git.gitBlob(U.utf8(raw)),toolSet("original-stage",immutableNames),wrappedState,ns+":authorization");
  const raw=await rootIO.read(pin(goPin),"complete-new-Root-graph-GO");rootGo={pin:pin(goPin),complete_raw:raw};
  need(SP.stringify(P.parse(raw,"complete new Graph Root GO").value)===SP.stringify(expected),"all new source, stage, previous boundary and819 authorization fields");
  const start={schema:schema+".START",status:"STARTED_NEW_EXPLICIT_SCOPE",execution_id:config.execution_id,complete_Root_GO:pin(goPin),complete_caller_profile:pin(B.caller_profile_pin),complete_original_GO:expected.complete_original_GO,complete_previous_terminal:pin(B.previous_terminal_pin),stage_index:12,old_scopes_restarted:false,global_qualification:"HOLD"};
  const startRaw=SP.stringify(start);observe("Root-START-before-write",{complete_raw:startRaw,expected:rawPin(startRaw)});
  outerSTART=await rootIO.publish("Root-stage12-START",startRaw,rawPin(startRaw));
  need(outerSTART.complete_remote_readback_verified===true&&outerSTART.existed_before===false&&outerSTART.creation_status==="CREATED_AND_VERIFIED","fresh complete START; preexisting START refuses old runtime restart");
  phase="ONE_ORIGINAL_STAGE_CALL";controllerCalls++;
  const result=await prepared.execute(originalInput,expected.complete_original_GO);
  primary.return_present=true;primary.complete_original_return=result;savePrimary();
 }catch(e){primary.throw_present=true;primary.complete_original_throw=e;savePrimary();}
 phase="CAPTURE_COMPLETE_ORIGINAL_OUTCOME";
 try{controllerReturn=prepared.originalReturned();}catch(e){rememberSecondary("original-return-accessor",e);}
 try{controllerThrow=prepared.originalThrown();}catch(e){rememberSecondary("original-throw-accessor",e);}
 try{const value=prepared.snapshot();controllerSnapshot.return_present=true;controllerSnapshot.complete_original_return=value;}catch(e){controllerSnapshot.throw_present=true;controllerSnapshot.complete_original_throw=e;rememberSecondary("original-snapshot",e);}
 localState.set(ns+":original-snapshot-before-encoding",controllerSnapshot);
 try{
  observe("complete-primary",primary);observe("original-controller-primary",{returned:controllerReturn,thrown:controllerThrow});
  observe("complete-original-controller-snapshot",controllerSnapshot);
  observe("complete-state-callback-failures",stateFailures);
  observe("complete-current-state",{counts:stateCounts,complete_latest_values:[...localState.entries()],full_cumulative_state_history_copied:false});
  observe("complete-secondary-errors",secondary);
  completeCapture=seal("stage-return-throw-and-tools",{controller_calls:controllerCalls,complete_ROOT_START:outerSTART,complete_ROOT_GO:rootGo?.pin??null,primary_return_present:primary.return_present,primary_throw_present:primary.throw_present,controller_snapshot_return_present:controllerSnapshot.return_present,controller_snapshot_throw_present:controllerSnapshot.throw_present});
 }catch(e){rememberSecondary("complete-capture-seal",e);stopped=true;}
 phase=completeCapture===null?"STOPPED_LOCAL_CAPTURE_INCOMPLETE":"CAPTURED_WAITING_ROOT_PUBLICATION";
 rootReturn={schema:schema+".local-outcome",status:completeCapture===null?"HOLD_LOCAL_CAPTURE_FAILURE":primary.throw_present?"ORIGINAL_THROW_COMPLETELY_CAPTURED_PENDING_PUBLICATION":"ORIGINAL_RETURN_COMPLETELY_CAPTURED_PENDING_PUBLICATION",execution_id:config.execution_id,stage_index:12,controller_calls:controllerCalls,return_present:primary.return_present,throw_present:primary.throw_present,complete_capture:completeCapture===null?null:{raw:completeCapture.raw,pin:completeCapture.pin},original_primary_value_retained:true,all_delivered_tool_values_captured_before_delivery:completeCapture!==null,complete_pending_tool_intents:toolRows().filter(r=>r.outcome_pending),pending_tool_outcomes_must_remain_UNKNOWN:true,remote_capture_publication_completed:false,old_scopes_restarted:false,global_qualification:"HOLD"};
 return rootReturn;
}
function checkPublication(proof,request){
 need(proof&&proof.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&sha(proof.commit)&&sha(proof.tree)&&proof.parent===request.parent&&proof.parent_tree===request.parent_tree&&proof.branch===request.branch&&same(proof.complete_roster,request.files),"complete exact original publisher proof");
 need(proof.complete_tree_review?.status==="PASS_EXACT_REQUESTED_TREE_DELTA"&&proof.all_unrelated_tree_branches_preserved===true&&proof.Root_head_advanced_after_full_ref_readback===true&&proof.automatic_retry_permitted===false,"whole tree delta and nonretry publication");
 const helper=proof.complete_original_helper_return;
 need(helper?.ref_verified===true&&helper.published===true&&helper.commit===proof.commit&&helper.tree===proof.tree&&helper.ref_response?.structuredContent?.success===true,"original complete helper and successful exact CAS");
 const post=helper.complete_post_ref_response;need(post&&!post.isError&&typeof post.structuredContent?.content==="string","whole original post-ref response");
 const value=P.parse(post.structuredContent.content,"whole post-ref").value;
 need(value.ref==="refs/heads/"+request.branch&&value.object?.sha===proof.commit&&value.object?.type==="commit","post-ref exact complete tuple");
 const updates=proof.complete_tool_calls.filter(r=>r.tool==="mcp__codex_apps__github_update_ref");
 need(updates.length===1&&updates[0].return_present===true&&updates[0].throw_present===false&&updates[0].complete_request.expected_sha===request.parent&&updates[0].complete_request.force===false&&updates[0].complete_request.sha===proof.commit,"one original nonforce expected-head CAS");
}
function publicationRequest(input,files,label,parent=null){
 need(input&&sha(input.parent)&&sha(input.parent_tree)&&typeof input.message==="string"&&input.message.length>0,"explicit Root expected head/tree and message");
 if(parent)need(input.parent===parent.commit&&input.parent_tree===parent.tree,"post-proof publication uses exact preceding newly committed head");
 for(const name of publicationNames)need(typeof tools[name]==="function","Root-only original publisher tool "+name);
 return{capture_namespace:ns+":"+label,parent:input.parent,parent_tree:input.parent_tree,branch:"hia/continuation-20261215",files,message:input.message,require_all_paths_new:false};
}
async function persistRoot(root,kind){
 evidenceIO=evidenceIO||createIO(U,raw=>Git.gitBlob(U.utf8(raw)),toolSet("evidence-storage",immutableNames),wrappedState,ns+":bounded-capture-objects");
 return await graph.persist(root,directory+"/"+kind,async(path,raw,p)=>{need(U.identity(raw).bytes<=675000,"unchanged paged-object cap");return await evidenceIO.publish(path,raw,p);},async(p,label)=>await evidenceIO.read(p,label));
}
async function publishCaptureOnce(input){
 need(!capturePublicationUsed&&completeCapture!==null&&phase==="CAPTURED_WAITING_ROOT_PUBLICATION"&&!released,"one explicit complete capture publication only");capturePublicationUsed=true;phase="PERSIST_COMPLETE_STAGE_GRAPH";
 try{
  captureDurable=await persistRoot(completeCapture,"capture");
  const request=publicationRequest(input,captureDurable.rows,"capture-publication");
  phase="ROOT_CAS_COMPLETE_STAGE_GRAPH";
  captureProof=await publishRoot(request,toolSet("Root-CAS",publicationNames),publisherState,U,raw=>Git.gitBlob(U.utf8(raw)));
  localState.set(ns+":complete-first-publication-before-encoding",captureProof);checkPublication(captureProof,request);
  observe("complete-first-storage",{complete_durable_graph:captureDurable,complete_original_IO:evidenceIO.audit()});
  observe("complete-first-Root-publication",captureProof);
  completeTail=seal("first-publication-postproof",{complete_stage_capture_raw:completeCapture.raw,complete_first_publication_commit:captureProof.commit,complete_first_publication_tree:captureProof.tree,original_primary_not_released:true});
  phase="CAPTURE_COMMITTED_POSTPROOF_PENDING";
  return{schema:schema+".capture-publication",status:"PASS_COMPLETE_STAGE_CAPTURE_COMMITTED_POSTPROOF_PENDING",complete_capture_root:completeCapture.pin,complete_publication:{commit:captureProof.commit,tree:captureProof.tree},complete_postproof_capture:{raw:completeTail.raw,pin:completeTail.pin},original_primary_released:false,full_postproof_needs_explicit_publication:true,global_qualification:"HOLD"};
 }catch(e){publicationFailures.push({phase,original_throw_present:true,complete_original_throw:e});rememberSecondary("first-publication",e);try{observe("publication-failure",publicationFailures[publicationFailures.length-1]);completeTail=seal("first-publication-failure",{complete_stage_capture_raw:completeCapture.raw,old_primary_unchanged:true});}catch(secondaryError){rememberSecondary("publication-failure-capture",secondaryError);}phase="STOPPED_PUBLICATION_FAILURE_NO_RETRY";throw e;}
}
async function publishPostProofOnce(input){
 need(!postPublicationUsed&&phase==="CAPTURE_COMMITTED_POSTPROOF_PENDING"&&completeTail!==null&&!released,"one explicit post-proof publication, no automatic retry");postPublicationUsed=true;phase="PERSIST_COMPLETE_POSTPROOF_GRAPH";
 try{
  const target=completeTail;postDurable=await persistRoot(target,"postproof");
  const request=publicationRequest(input,postDurable.rows,"postproof-publication",captureProof);
  phase="ROOT_CAS_COMPLETE_POSTPROOF_GRAPH";
  postProof=await publishRoot(request,toolSet("Root-CAS-postproof",publicationNames),publisherState,U,raw=>Git.gitBlob(U.utf8(raw)));
  localState.set(ns+":complete-second-publication-before-encoding",postProof);checkPublication(postProof,request);
  observe("complete-second-Root-publication",postProof);
  completeTail=seal("complete-final-Root-tail",{complete_stage_capture_raw:completeCapture.raw,complete_published_postproof_raw:target.raw,complete_second_publication_commit:postProof.commit,complete_second_publication_tree:postProof.tree,all_original_stage_values_committed:true,final_tail_storage_by_Root_pending:true});
  phase="BOTH_PUBLICATIONS_VERIFIED_RELEASE_PENDING";
  return{schema:schema+".postproof-publication",status:"PASS_STAGE_AND_FIRST_POSTPROOF_COMMITTED",complete_stage_capture:completeCapture.pin,complete_postproof:target.pin,complete_publication:{commit:postProof.commit,tree:postProof.tree},complete_final_Root_tail:{raw:completeTail.raw,pin:completeTail.pin},final_tail_remote_publication_claimed:false,original_primary_released:false,global_qualification:"HOLD"};
 }catch(e){publicationFailures.push({phase,original_throw_present:true,complete_original_throw:e});rememberSecondary("postproof-publication",e);try{observe("postproof-publication-failure",publicationFailures[publicationFailures.length-1]);completeTail=seal("postproof-publication-failure",{complete_stage_capture_raw:completeCapture.raw,old_primary_unchanged:true});}catch(secondaryError){rememberSecondary("postproof-failure-capture",secondaryError);}phase="STOPPED_POSTPROOF_FAILURE_NO_RETRY";throw e;}
}
function confirmCommittedCapture(){
 need(!released&&phase==="BOTH_PUBLICATIONS_VERIFIED_RELEASE_PENDING"&&postDurable!==null&&postProof!==null,"full remote readback plus original Root CAS before release");
 const confirmation=graph.confirmPublication(postDurable,postProof);
 const retained=primary;primary={return_present:retained.return_present,throw_present:retained.throw_present,complete_original_return:undefined,complete_original_throw:undefined,original_values_released_after_complete_readback_and_Root_CAS:true,complete_durable_capture:completeCapture.pin};
 controllerReturn={present:controllerReturn.present,value:undefined,released_after_complete_publication:true};controllerThrow={present:controllerThrow.present,value:undefined,released_after_complete_publication:true};controllerSnapshot={return_present:controllerSnapshot.return_present,throw_present:controllerSnapshot.throw_present,complete_original_return:undefined,complete_original_throw:undefined,released_after_complete_publication:true};prepared=null;
 for(const row of observations)if(row.capture_return_present){row.complete_original_value=undefined;}
 for(const row of toolsJournal){row.complete_original_request=undefined;row.complete_original_return=undefined;row.complete_original_throw=undefined;}
 localState.clear();journal=null;released=true;phase="COMPLETE_NEW_STAGE_CAPTURE_RELEASED";
 return{schema:schema+".release",status:"PASS_CAPTURE_RELEASE_ONLY_AFTER_COMPLETE_REMOTE_READBACK_AND_ROOT_CAS",complete_confirmation:confirmation,complete_final_Root_tail:{raw:completeTail.raw,pin:completeTail.pin},final_tail_remote_publication_claimed:false,external_state_or_original_guards_deleted:false,next_stage_started:false,old_scopes_remain_failed_or_UNKNOWN:true,global_qualification:"HOLD"};
}
function getLastInvocationCapture(){
 return{schema:schema+".local",phase,used,controller_calls:controllerCalls,complete_original_primary:primary,complete_original_controller_return:controllerReturn,complete_original_controller_throw:controllerThrow,complete_original_controller_snapshot:controllerSnapshot,complete_original_tool_journal:toolsJournal,complete_state_callback_failures:stateFailures,complete_current_local_state:[...localState.entries()],complete_secondary_errors:secondary,complete_publication_failures:publicationFailures,complete_observations:observations,complete_capture:completeCapture,complete_final_capture:completeTail,complete_first_publication:captureProof,complete_second_publication:postProof,retained_original_controller:prepared,capture_instance:graph,original_typed_journal:journal,complete_original_root_return:rootReturn,original_values_released:released,global_qualification:"HOLD"};
}
return Object.freeze({SOURCE:{schema:schema+".SOURCE",status:"PASS_FIXED_STAGE12_INTERFACE_SOURCE_ONLY",complete_original_preparation:prepared.SOURCE,complete_previous_stage11:pin(B.previous_terminal_pin),complete_fixed_stage:B.stage,complete_caller_profile:pin(B.caller_profile_pin),actual_original_reads:0,actual_STARTs:0,old819_reads:0,global_qualification:"HOLD"},expectedGO,runStageOnce,publishCaptureOnce,publishPostProofOnce,confirmCommittedCapture,getLastInvocationCapture,graphInterface:()=>graph});
}
