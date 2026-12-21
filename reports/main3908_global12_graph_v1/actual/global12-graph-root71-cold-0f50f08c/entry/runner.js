async function runGlobal12Root71(S){
"use strict";
const {tools,load,store,notify}=S,need=(v,m)=>{if(!v)throw Error("Global12 Root71 actual: "+m);},factory=s=>new Function("return ("+s+");")();
const U=new Function(load("identityCode"))(),UTF8=factory(load("StrictUtf8Code"))(),Git=factory(load("GitIdentityCode"))(UTF8),G=raw=>Git.gitBlob(UTF8.encode(raw)),J=new Function(load("LosslessJSON26:SourceRaw"))(),C=factory(load("CaptureCodec23:SourceRaw"))(U,J),P=factory(load("Global12:JsonTypesRaw"))(U),SP=factory(load("Global12:StateRaw"))(U,P,UTF8,G);
const createCapture=factory(load("Global12:CaptureFactoryRaw")),createIO=factory(load("globalIOFix23:SourceRaw")),prepareCaller=factory(load("Global12:program:loader")),preparePublication=factory(load("Global12:Root70:PreparationCode")),materialize=factory(load("RootTreeMaterializer67:Code")),publish=new Function(load("RootBoundedPublisher26:SourceRaw")+";return publishRootBounded26;")();
const cfg=load("Global12:Root71:Config"),decision=load("Global12:Root71:Decision"),intent=load("Global12:Root71:IntentPublication"),pin=raw=>({blob_sha:G(raw),...U.identity(raw)}),same=(a,b)=>SP.stringify(a)===SP.stringify(b);
need(load("Global12:Root71:ActualEntered")===undefined,"no previous invocation or automatic restart");
need(cfg&&cfg.execution_id==="global12-graph-root71-cold-0f50f08c"&&cfg.execute_actual_saved_original_bytes===true&&cfg.permit_new_scope_read_of_old_timeout819===true,"one explicit new scope");
need(decision?.authorization==="ROOT_REVIEWED_GLOBAL_STAGE12_BOUNDED_GRAPH_V2"&&decision.explicit_new_scope_819_authorized===true,"complete Root decision");
need(intent?.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&intent.parent===decision.intent_parent&&intent.parent_tree===decision.intent_parent_tree,"already published complete intent");
need(load("dev_head")===intent.commit&&load("dev_tree")===intent.tree,"current exact intent parent");
const ns="Global12:Root71:actual:"+cfg.execution_id,prefix="reports/main3908_global12_graph_v1/actual/"+cfg.execution_id,local=new Map(),state={get:key=>local.has(key)?local.get(key):load(key),set:(key,value)=>{local.set(key,value);}};
const journal=createCapture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096}),calls=[],knownRoots=[],preparations=[],publications=[];
let caller=null,graph=null,phase="ENTERED",lastPublication=null;
store("Global12:Root71:ActualEntered",{execution_id:cfg.execution_id,intent_commit:intent.commit,intent_tree:intent.tree,phase,automatic_retry:false});
function record(label,value){const r=journal.record(label,value);if(r.capture_failed)throw journal.captureErrorOriginal(r.ordinal).value;return r.ordinal;}
function progress(value){store("Global12:Root71:Progress",{phase,...value});notify({Global12_Root71:phase,...value});}
function saveHead(proof){need(proof?.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED","complete exact publication before Root head update");store("dev_head",proof.commit);store("dev_tree",proof.tree);lastPublication={commit:proof.commit,tree:proof.tree};store("Global12:Root71:LastPublication",lastPublication);}
const names=["mcp__codex_apps__github_fetch_blob","mcp__codex_apps__github_create_blob","mcp__codex_apps__github_fetch","mcp__codex_apps__github_create_tree","mcp__codex_apps__github_create_commit","mcp__codex_apps__github_update_ref"],wrapped={};
for(const name of names)wrapped[name]=async args=>{
 need(calls.length<4096,"unchanged outer tool count ceiling");
 const row={ordinal:calls.length,tool:name,complete_request:args,return_present:false,throw_present:false,complete_return:undefined,complete_throw:undefined,request_journal_ordinal:null,outcome_journal_ordinal:null};calls.push(row);
 row.request_retained_before_dispatch=true;
 let value,thrown=false;try{value=await tools[name](args);row.return_present=true;row.complete_return=value;}catch(error){value=error;thrown=true;row.throw_present=true;row.complete_throw=error;}
 row.outcome_journal_ordinal=record("Root71-complete-tool-value",{ordinal:row.ordinal,tool:name,complete_request:row.complete_request,request_retained_before_dispatch:row.request_retained_before_dispatch,return_present:row.return_present,throw_present:row.throw_present,complete_return:row.complete_return,complete_throw:row.complete_throw});row.request_journal_ordinal=row.outcome_journal_ordinal;
 if(calls.length%40===0)progress({completed_tool_values:calls.length});
 if(thrown)throw value;return value;
};
function remember(root,label){need(root&&typeof root.raw==="string"&&same(pin(root.raw),root.pin),"complete graph root "+label);knownRoots.push({label,root});return root;}
function source(p,label){
 need(!["1fad490edb97c22e8ef2a64b1567a27fa24910b1","c9524ed3a622ea546ef6f0f1388fa8bdac17e171","e7829f349ff1aa1c4ed24377e9afcbc27620d285","8f32be46bbfcb6ad42a15363959bf8fd1193297b"].includes(p.blob_sha),"no actual payload/failed aggregate through SOURCE");
 const raw=load("Recovery41:raw:TrillionniumFoundation/HeptaTorch:"+p.blob_sha);
 need(typeof raw==="string"&&same(pin(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"complete cold-restored SOURCE "+label);return Promise.resolve(raw);
}
try{
 phase="VERIFY_PUBLISHED_INTENT";
 const base="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch",ref=await wrapped.mcp__codex_apps__github_fetch({url:base+"/git/ref/heads/hia/continuation-20261215"}),commit=await wrapped.mcp__codex_apps__github_fetch({url:base+"/git/commits/"+intent.commit});
 need(!ref.isError&&!commit.isError,"whole intent ref and commit");
 const refData=JSON.parse(ref.structuredContent.content),commitData=JSON.parse(commit.structuredContent.content);
 need(refData.ref==="refs/heads/hia/continuation-20261215"&&refData.object?.sha===intent.commit&&commitData.sha===intent.commit&&commitData.tree?.sha===intent.tree,"fresh complete intent tuple");
 phase="RECONSTRUCT_ORIGINAL_CALLER";
 caller=await prepareCaller(load("Global12:Root71:ProfilePin"),cfg,source,wrapped,state);graph=caller.graphInterface();
 const expected=caller.expectedGO(),goRaw=load("Global12:Root71:RootGORaw"),originalGoRaw=load("Global12:Root71:OriginalGORaw");
 need(SP.stringify(expected)===goRaw&&same(pin(originalGoRaw),expected.complete_original_GO),"exact whole prepublished original and Root GO");
 const goFile=intent.complete_roster.find(r=>r.path===prefix+"/entry/Root-GO.json"),originalGoFile=intent.complete_roster.find(r=>r.path===prefix+"/entry/original-GO.json");
 need(goFile&&originalGoFile&&same(pin(goRaw),{blob_sha:goFile.blob_sha,bytes:goFile.bytes,sha256:goFile.sha256})&&same(pin(originalGoRaw),{blob_sha:originalGoFile.blob_sha,bytes:originalGoFile.bytes,sha256:originalGoFile.sha256}),"both exact GOs reachable in published intent");
 const io=createIO(U,G,wrapped,state,ns+":outer-graph-storage");
 await io.read(pin(originalGoRaw),"prepublished-exact-original-GO");await io.read(pin(goRaw),"prepublished-exact-Root-GO");
 phase="ONE_ORIGINAL_STAGE12";progress({original_stage_calls_before:0,fresh_original_ordinals:[815,816,817,818,819,820,821,822,823,824,825,826]});
 const stageOutcome=await caller.runStageOnce(pin(goRaw));let stageLocal=caller.getLastInvocationCapture();
 need(stageLocal.complete_capture!==null,"complete original outcome graph required before publication");
 const stageCapture=remember(stageLocal.complete_capture,"complete-stage-outcome"),stageCalls=stageLocal.controller_calls,stageReturned=stageLocal.complete_original_primary.return_present,stageThrew=stageLocal.complete_original_primary.throw_present;
 const originalResult=stageLocal.complete_original_primary?.return_present?stageLocal.complete_original_primary.complete_original_return:null;
 const terminal=originalResult?.complete_terminal_body??null,semanticPass=originalResult?.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY"&&terminal?.stage_index===12&&terminal?.next_stage_index===13&&terminal?.logical_complete_originals===94&&same(terminal?.complete_fresh_original_ordinals,[815,816,817,818,819,820,821,822,823,824,825,826])&&terminal?.global_qualification==="HOLD";
 if(originalResult?.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY")need(semanticPass,"all original stage12 semantic fields");
 const positive=new Map();
 for(const row of originalResult?.complete_IO?.complete_IO||[])if(row.operation==="GET_GIT_BLOB"&&row.status==="WHOLE_PUBLICATION_VERIFIED"){
  const p={blob_sha:row.blob_sha,...row.complete_body_identity};need((/^[0-9a-f]{40}$/).test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&(/^[0-9a-f]{64}$/).test(p.sha256),"complete positive original publication pin");positive.set(p.blob_sha,{path:prefix+"/original-publications/"+p.blob_sha+".txt",...p});
 }
 stageLocal=null;phase="PREPARE_FIRST_CAPTURE_PUBLICATION";progress({original_stage_calls:stageCalls,original_return:stageReturned,original_throw:stageThrew,semantic_stage_pass:semanticPass,physical_graph_objects:graph.closure(stageCapture).length});
 const prepareInput=(kind,root,parent,parent_tree)=>({schema:"heptatorch.Global12.Root70.publication-preparation-input.v1",execution_id:cfg.execution_id,kind,root,parent,parent_tree,namespace:ns+":preparation:"+kind,publisher_namespace:"global12-graph:"+cfg.execution_id+":"+(kind==="capture"?"capture-publication":"postproof-publication")});
 const p1=await preparePublication(prepareInput("capture",stageCapture,intent.commit,intent.tree),graph,io,materialize,wrapped,state,U,G);preparations.push(p1);
 phase="FIRST_ORIGINAL_CAPTURE_CAS";
 const first=await caller.publishCaptureOnce({parent:intent.commit,parent_tree:intent.tree,message:"Record Global12 stage12 complete original outcome graph"});
 let afterFirst=caller.getLastInvocationCapture();saveHead(afterFirst.complete_first_publication);publications.push(first);const postproofRoot=remember(afterFirst.complete_final_capture,"first-publication-postproof");afterFirst=null;
 phase="PREPARE_POSTPROOF_PUBLICATION";progress({first_commit:lastPublication.commit});
 const p2=await preparePublication(prepareInput("postproof",postproofRoot,lastPublication.commit,lastPublication.tree),graph,io,materialize,wrapped,state,U,G);preparations.push(p2);
 phase="SECOND_ORIGINAL_POSTPROOF_CAS";
 const second=await caller.publishPostProofOnce({parent:lastPublication.commit,parent_tree:lastPublication.tree,message:"Record Global12 stage12 first publication proof and full tool capture"});
 let afterSecond=caller.getLastInvocationCapture();saveHead(afterSecond.complete_second_publication);publications.push(second);const finalTail=remember(afterSecond.complete_final_capture,"complete-second-publication-tail");afterSecond=null;
 phase="CONFIRM_ORIGINAL_COMPLETE_PUBLICATION";
 const release=caller.confirmCommittedCapture();need(release.status==="PASS_CAPTURE_RELEASE_ONLY_AFTER_COMPLETE_REMOTE_READBACK_AND_ROOT_CAS"&&release.next_stage_started===false,"original release barrier only");
 const report={schema:"heptatorch.Global12.Root71.actual-complete-report.v1",execution_id:cfg.execution_id,status:semanticPass?"PASS_STAGE12_SEMANTICS_AND_COMPLETE_ORIGINAL_CAPTURE_PENDING_FINAL_ROOT_PUBLICATION":"COMPLETE_ORIGINAL_OUTCOME_CAPTURED_WITHOUT_SEMANTIC_PASS_PENDING_FINAL_ROOT_PUBLICATION",stage_index:12,complete_original_terminal:originalResult?.complete_terminal??null,logical_complete_originals:semanticPass?94:82,logical_count_basis:semanticPass?"complete original stage12 terminal":"last previously committed stage11; this stage not credited",complete_fresh_original_ordinals:semanticPass?[815,816,817,818,819,820,821,822,823,824,825,826]:[],complete_original_stage_capture:stageCapture.pin,complete_second_publication_tail:finalTail.pin,original_first_and_second_publications:publications.map(x=>x.complete_publication),original_programs_and_limits_unchanged:true,actual_native_or_Torch:false,old_UNKNOWN_scopes_reclassified:false,automatic_next_stage:false,global_qualification:"HOLD",Root_final_storage_calls_after_outer_snapshot_not_in_snapshot:true};
 phase="CAPTURE_COMPLETE_ROOT_TAIL";
 const outerRoot=remember(graph.capture({schema:"heptatorch.Global12.Root71.complete-outer-capture.v1",complete_report:report,complete_stage_call_return:stageOutcome,complete_GO:{Root:goRaw,original:originalGoRaw},complete_SOURCE:caller.SOURCE,complete_original_publication_preparations:preparations,complete_original_publication_returns:publications,complete_original_release:release,complete_original_second_publication_tail:finalTail,complete_outer_typed_tool_journal:journal.snapshot(),complete_outer_tool_sequence:calls.map(r=>({ordinal:r.ordinal,tool:r.tool,request_journal_ordinal:r.request_journal_ordinal,outcome_journal_ordinal:r.outcome_journal_ordinal,return_present:r.return_present,throw_present:r.throw_present})),complete_outer_IO_at_snapshot:io.audit(),complete_fresh_intent_read:{ref,commit},complete_original_intent_publication:intent,previous_runtime_reset:{old_Root70_actual_started:false,old_unpublished_Root70_source_publication_proof_not_recovered:true,current_source_commit_whole_remote_readback_verified:true},global_qualification:"HOLD"},ns+"/complete-Root-tail"),"complete-Root-tail");
 phase="PERSIST_COMPLETE_ROOT_TAIL";progress({second_commit:lastPublication.commit,Root_graph_objects:graph.closure(outerRoot).length});
 const durable=await graph.persist(outerRoot,prefix+"/final-tail",(path,raw,p)=>io.publish(path,raw,p),(p,label)=>io.read(p,label));
 need(durable.all_complete_objects_remote_readback===true&&durable.complete_logical_readback_reconstruction?.complete_logical_reconstruction===true,"complete final Root graph saved and reconstructed");
 const reportRaw=SP.stringify(report),reportPin=pin(reportRaw),savedReport=await io.publish("complete-actual-report",reportRaw,reportPin);need(savedReport.complete_remote_readback_verified===true,"whole final report");
 const files=[...durable.rows,...positive.values(),{path:prefix+"/complete-actual-report.json",...reportPin}];
 need(new Set(files.map(x=>x.path)).size===files.length,"final full graph and original output paths unique");
 const finalParent={...lastPublication},publisherNS=ns+":final-Root-publication";
 const tree=await materialize({namespace:ns+":final-exact-trees",parent:finalParent.commit,parent_tree:finalParent.tree,branch:"hia/continuation-20261215",files},wrapped,state,U,G);
 need(tree.status==="PASS_EXACT_KNOWN_DIRECTORIES_MATERIALIZED_AND_WHOLE_READ_BACK","full exact final directory materialization");
 for(const row of tree.complete_nodes)state.set(publisherNS+":nodes:node:"+row.sha,{raw:row.raw,data:row.data,pin:row.pin,request:row.request,response:row.response,source_read_origin:{kind:"complete immutable GET by exact directory materializer",namespace:ns+":final-exact-trees",original_request:row.request}});
 phase="FINAL_ROOT_TAIL_CAS";
 const proof=await publish({capture_namespace:publisherNS,parent:finalParent.commit,parent_tree:finalParent.tree,branch:"hia/continuation-20261215",files,message:"Publish Global12 stage12 complete second publication tail and Root receipt",require_all_paths_new:false},wrapped,state,U,G);saveHead(proof);
 const confirmed=graph.confirmPublication(durable,proof);
 need(confirmed,"complete Root graph publication confirmation");
 const proofRaw=C.render(C.pack({complete_final_publication:proof,complete_final_materialization:tree,complete_confirmation:confirmed,complete_outer_IO_after_final_publication:io.audit(),this_finite_final_publication_tail_not_claimed_in_earlier_graph:true}));
 store("Global12:Root71:FinalPublicationCarryRaw",proofRaw);
 const result={schema:"heptatorch.Global12.Root71.completed.v1",status:semanticPass?"PASS_COMPLETE_STAGE12_SAVED_REPORT_SEMANTICS_AND_CAPTURE":"COMPLETE_ORIGINAL_STAGE12_OUTCOME_PUBLISHED_WITHOUT_SEMANTIC_PASS",execution_id:cfg.execution_id,commit:proof.commit,tree:proof.tree,intent_commit:intent.commit,complete_root_capture:outerRoot.pin,complete_report:reportPin,complete_original_terminal:originalResult?.complete_terminal??null,logical_complete_originals:semanticPass?94:82,original_tool_calls:calls.length,first_and_second_publications:publications.map(x=>x.complete_publication),final_publication_carry:pin(proofRaw),next_stage_started:false,actual_native_or_Torch:false,global_qualification:"HOLD"};
 store("Global12:Root71:Completed",result);phase="COMPLETED";progress(result);return result;
}catch(error){
 const diagnostics={schema:"heptatorch.Global12.Root71.stopped.v1",execution_id:cfg.execution_id,phase,name:error?.name??null,message:error?.message??null,stack:error?.stack??null,last_complete_publication:lastPublication,original_tool_calls:calls.length,original_pending_tool_intents:calls.filter(r=>!r.return_present&&!r.throw_present).map(r=>({ordinal:r.ordinal,tool:r.tool})),no_automatic_retry:true,global_qualification:"HOLD",full_arbitrary_thrown_value_capture_claimed:false};
 store("Global12:Root71:Stopped",diagnostics);
 if(graph){
  try{const last=caller?.getLastInvocationCapture(),data=last?Object.fromEntries(Object.entries(last).filter(([k])=>!["retained_original_controller","capture_instance","original_typed_journal"].includes(k))):null,root=graph.capture({diagnostics,complete_original_thrown_value:error,complete_original_outer_calls:calls,complete_latest_caller_data:data,complete_outer_typed_tool_journal:journal.snapshot()},ns+"/stopped-complete-original");knownRoots.push({label:"stopped-complete-original",root});}
  catch(captureError){store("Global12:Root71:StoppedCaptureFailure",{name:captureError?.name??null,message:captureError?.message??null,stack:captureError?.stack??null});}
  const objects=new Map();for(const r of knownRoots)try{for(const object of graph.closure(r.root))objects.set(object.pin.blob_sha,object);}catch{}
  for(const [sha,object]of objects)store("Global12:Root71:RetainedObject:"+sha,object);
  store("Global12:Root71:RetainedRoots",knownRoots.map(r=>({label:r.label,root:r.root})));
  store("Global12:Root71:RetainedObjectPins",[...objects.values()].map(r=>r.pin));
 }
 notify(diagnostics);throw error;
}
}