function runExplicitRetain3424PublicCase(input){
 const {definitions,engineCode,sessionCode,case_,identity,delta,reference,captureTensor,observeEmptyOwner,wholeSourceIdentity,mode}=input;
 const need=(v,m)=>{if(!v)throw Error(case_.name+": "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),fromHex=h=>Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16)),empty=new Uint8Array(0);
 const publicCount=function decodeOriginalPublicCount(raw){
 if(typeof raw!=="string"||!/^(0|[1-9][0-9]*)$/.test(raw))throw Error("original public-count codec requires a canonical u64 word");
 const word=BigInt(raw);if(word>18446744073709551615n)throw Error("original public-count codec requires a u64 word");
 if(word===1n)return 1n;
 const low=word&4294967295n;
 return (word>>32n)===1n&&low>=2n?low:0n;
};
 need(mode==="explicit-retain","only exact current3424 explicit-retain execution is supported");
 need(input.completeBoundSources&&input.completeBoundSources.proof.status==="PASS_EXACT_HIA_WHOLE_SOURCE_ONLY","entire current3424 construction proof required");
 const fixedParent={bytes:11128797,sha256:"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},fixedCandidate={bytes:11231760,sha256:"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"};
 need(eq(input.completeBoundSources.proof.parent,fixedParent)&&eq(input.completeBoundSources.proof.candidate,fixedCandidate),"exact immutable complete current3394/current3424 identities");
 const admittedRaw=mode==="parent"?input.completeBoundSources.parent:input.completeBoundSources.source,requiredSource=mode==="parent"?fixedParent:fixedCandidate;
 need(eq(identity(admittedRaw),requiredSource)&&eq(wholeSourceIdentity,requiredSource),"entire exact current source at execution");
 need(typeof input.sourceParserCode==="string"&&eq(identity(input.sourceParserCode),{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"}),"entire immutable source parser");
 const parsedSource=eval("("+input.sourceParserCode+")")(identity).strictSource(admittedRaw),admittedDefs=parsedSource.definitions;
 need(parsedSource.functions===(mode==="parent"?3394:3424)&&eq(Object.keys(definitions),Object.keys(admittedDefs))&&Object.keys(definitions).every(n=>definitions[n]===admittedDefs[n]),"every executed complete function bound directly to exact whole current source, no injected helper");

 need(case_.active_nonleaf_retains_grad_without_enable_expected===0&&case_.explicit_nonleaf_retain===true&&case_.clear_leaf_bindings_after_first===true&&case_.clear_all_bindings_after_second===true&&case_.retained_second_cycle===true&&case_.freeing_third_cycle===true&&eq(case_.expected_backward_retention,[1,1,0])&&!case_.forward_refusal&&!case_.pre_backward_mutation&&!case_.backward_expected_error,"exact explicit-retain three-cycle fixture profile");

 need(case_.initial_slots===64&&case_.initial_pool===131072,"original native initialization geometry");
 const VM=eval("("+engineCode+")"),Session=eval("("+sessionCode+")"),tracked=Object.keys(definitions).filter(n=>/^ranknf32dag_|^ranknf64partial|^partial_(push|pop|parent|edges)$|^ranknretain_v1_|^ranknshared3230_|^ua2019_dtype_original_gradient_audit$|^ranknf64(double|prefix|suffix)|^ranknmmad3128_|^graph_saved|^so_saved|^gradient_|^retained_|^u1524_rankn_fill/.test(n)||["entry","ua2019_entry","command","command_argument","matmul","backward_command","finish_command","release_backward_saved_body","bump_version","so_audit"].includes(n));
 const bootstrap=VM(definitions,tracked),initial=new Uint8Array(Number(139264n+bootstrap.run("so_state_size",[64n,131072n])));
 need(bootstrap.run("init_state",[initial,64n,131072n])===1n,"whole received source init_state");
 const initialId=identity(initial),states={},entryAttempts=[],phases=[],observations=[],tokens={},live=[],baselineRefusals=[],nativeFrames=[];
 const retentionFlags={};
 let session=Session(definitions,engineCode,initial,identity,tracked),stage="initial";
 function retainState(raw,role){
  const id=identity(raw),key=id.sha256;let row=states[key];
  if(row){need(eq(row.identity,id),"whole state hash and length");if(!row.roles.includes(role))row.roles.push(role);}
  else states[key]={identity:id,roles:[role],complete_delta_from_initial:delta(initial,raw,identity)};
  return id;
 }
 retainState(initial,"complete-original-initial");
 const originalRun=session.vm.run.bind(session.vm);
 session.vm.run=function(name,args,cap){
  if(name!=="entry")return originalRun(name,args,cap);
  const cloned=retainState(args[2],stage+":cloned-committed"),request=identity(args[0]),request_hex=hex(args[0]);
  const returned=originalRun(name,args,cap),instructions=session.vm.steps;
  const trial=retainState(args[2],stage+":complete-entry-trial"),reply=args[1].slice(0,Number(returned));
  entryAttempts.push({stage,entry:"entry",source:wholeSourceIdentity,request,request_hex,complete_cloned_state:cloned,complete_trial_state:trial,entry_return:String(returned),complete_entry_response:identity(reply),complete_entry_response_hex:hex(reply),source_instructions:instructions});
  return returned;
 };
 function call(words,label,expected=0,payload=empty){
  need(words.length<=8,"literal public command width");stage=label;const before=retainState(session.state,label+":before"),padded=[...words,...Array(8-words.length).fill(0)],row=session.enter(padded,payload,label,expected);
  const after=retainState(session.state,label+":committed-after");need(eq(before,row.before)&&eq(after,row.after),"all request/commit endpoint identities");
  if(row.status!=="0")need(eq(before,after),"whole Owner refused command atomicity");
  phases.push({label,before,after,history_index:session.history.length-1});
  nativeFrames.push({label,request_hex:row.request_hex,expected_response_hex:row.response_hex,expected_status:row.status,expected_committed_state:after});
  if(input.onProgress&&phases.length%8===0)input.onProgress({phase:label,commands:phases.length,trials:entryAttempts.length,states:Object.keys(states).length});
  return row;
 }
 function create(name,row){
  stage="create:"+name;const before=retainState(session.state,stage+":before"),r=session.create(row,stage);need(r.value&&r.value!=="0","public created handle");
  retainState(session.state,stage+":committed-after");phases.push({label:stage,before,after:identity(session.state),history_index:session.history.length-1});
  nativeFrames.push({label:stage,request_hex:r.request_hex,expected_response_hex:r.response_hex,expected_status:r.status,expected_committed_state:identity(session.state)});
  tokens[name]=r.value;live.push(r.value);
  if(input.onProgress&&phases.length%8===0)input.onProgress({phase:stage,commands:phases.length,trials:entryAttempts.length,states:Object.keys(states).length});
  if(row.requires){const enabled=call([202,1,1,r.value],"enable-required:"+name);need(enabled.value===r.value,"enable preserves actual public handle");}
  return r.value;
 }
 function audit(label){need(call([53],label).value==="1","complete original public53 Owner audit "+label);}
 function tensor(handle,label,expected){
  const before=identity(session.state),capture=captureTensor(session.state,handle,retentionFlags[String(handle)]??0);
  const querySpec=input.queryPlan(capture);
  const query=call(querySpec.query_words(handle),label+":query"),read=call(querySpec.read_words(handle),label+":read");
  need(eq(query.before,query.after)&&eq(read.before,read.after),"each complete public query and read leaves all Owner bytes unchanged");
  need(eq(identity(session.state),before),"complete public tensor read leaves all Owner bytes unchanged");
  const qb=fromHex(query.response_hex),rb=fromHex(read.response_hex);
  need(qb.length===64+8*querySpec.query_fields.length,"complete query extent");
  const qv=Array.from({length:(qb.length-64)/8},(_,i)=>String(session.get(qb,64+8*i)));
  need(eq(qv,querySpec.query_fields),"all complete public query fields match complete memory");
  need(rb.length===64+capture.logical_hex.length/2&&hex(rb.slice(64))===capture.logical_hex,"entire public logical data matches independent full storage gather");
  if(expected){need(capture.dtype===case_.dtype&&eq(capture.shape,expected.shape)&&capture.logical_hex===expected.logical_hex,"all independently expected dtype/shape/value bits "+label);}
  observations.push({label,state:identity(session.state),tensor:capture});return capture;
 }
 const valueProjection=v=>({dtype:v.dtype,shape:v.shape,strides:v.strides,offset_bytes:v.offset_bytes,physical_hex:v.physical_hex,logical_hex:v.logical_hex,storage:v.complete_descriptor_words[27],version_handle:v.complete_descriptor_words[28],version:v.complete_Version_row[2]});
 try {
 audit("initial-complete-Owner-audit");
 const inputTensors={};
 for(const[name,row]of Object.entries(case_.inputs)){
  const h=create(name,row),snapshot=tensor(h,"input:"+name);
  need(snapshot.requires_grad===String(row.requires)&&eq(snapshot.shape,row.shape)&&eq(snapshot.strides,row.strides)&&snapshot.offset_bytes===String(row.offset*snapshot.width)&&snapshot.physical_hex===row.physical_hex,"entire literal input geometry and physical data "+name);
  inputTensors[name]=snapshot;
 }
 const seedHandle=create("seed",case_.seed),seedBefore=tensor(seedHandle,"seed-before",reference.seed);
 const specByName=Object.fromEntries(case_.operations.map(op=>[op.name,op]));
 let completed=true,root=null;
 for(const op of case_.operations){
  const oldDtypeRefusal=mode==="parent"&&case_.dtype===0&&(specByName[op.a]||specByName[op.b]);
  const expected=oldDtypeRefusal?7:case_.forward_refusal?.name===op.name?case_.forward_refusal.error:0;
  const row=call([32,tokens[op.a],tokens[op.b]],"forward:"+op.name,expected);
  if(row.status!=="0"){completed=false;baselineRefusals.push({operation:op.name,status:row.status,whole_committed_state_unchanged:eq(row.before,row.after)});break;}
  need(row.value&&row.value!=="0","full public matmul handle");tokens[op.name]=row.value;live.push(row.value);root=row.value;
  const got=tensor(root,"forward-result:"+op.name,reference.forward[op.name]);
  need(got.requires_grad==="1","every admitted fixture graph result requires grad");
  audit("Owner-after-forward:"+op.name);
 }
 let cycles=[],mutated=null,wrongSeed=null,retentionDefault=[],retentionEnabled=[],bindingChecks=[],bindingClears=[],heldChecks=[],freed=null;
 const graphSavedSnapshots=[],gradientStorageVersionChecks=[];
 const held=[],duplicateHolds=[],leafNames=Object.keys(case_.inputs).filter(n=>case_.inputs[n].requires),nonleafNames=case_.retain_nonleaf_names,targets=[...leafNames,...nonleafNames];
 need(completed&&eq(nonleafNames,case_.operations.map(o=>o.name))&&targets.length===new Set(targets).size,"entire retained graph completed with unique targets");
 need(Array.isArray(input.expectedGradientCycles)&&input.expectedGradientCycles.length===3&&input.expectedGradientCycles.every(x=>eq(Object.keys(x),targets)),"all exact cycle expectations");
 root=tokens[case_.operations.at(-1).name];
 function direct(handle,label){
  const state=identity(session.state),t=captureTensor(session.state,handle,retentionFlags[String(handle)]??0);
  need(eq(identity(session.state),state),"strict full retained capture is read-only");
  observations.push({label,state,tensor:t});return t;
 }
 function graphSavedBoundary(phase){
  need(["first.before","first.after","second.after","third.after"].includes(phase),"fixed Saved lifecycle boundary");
  const rows=[];
  for(const name of nonleafNames){
   const t=direct(tokens[name],"Saved-"+phase+":"+name),d=t.complete_descriptor_words;
   need(t.retained_enabled===1,"retain flag survives every backward boundary");
   if(phase==="third.after")need(d[35]==="0"&&d[36]==="0"&&d[41]==="1","freeing third backward releases both Saved tokens and marks graph freed");
   else{
    need(BigInt(d[35])>0n&&BigInt(d[36])>0n&&d[41]==="0","both Saved identities live before/after retained backward");
    if(phase!=="first.before"){const original=graphSavedSnapshots[0].complete_targets.find(x=>x.name===name).tensor.complete_descriptor_words;need(d[35]===original[35]&&d[36]===original[36],"both original Saved identities retained exactly");}
   }
   rows.push({name,handle:tokens[name],observation_index:observations.length-1,tensor:t});
  }
  graphSavedSnapshots.push({phase,state:identity(session.state),complete_targets:rows});
 }
 function binding(name,gradient,label){
  const t=direct(tokens[name],label+":target:"+name),d=t.complete_descriptor_words;
  if(gradient)need(d[45]==="1"&&d[48]===gradient.node&&d[49]===gradient.complete_descriptor_words[40]&&BigInt(gradient.complete_descriptor_words[50])>=1n,"full binding node/UID/private-owner relation "+name);
  else need(d[45]==="0"&&d[48]==="0"&&d[49]==="0","all empty binding words "+name);
  bindingChecks.push({label,name,state:identity(session.state),target_handle:tokens[name],target_observation_index:observations.length-1,gradient_handle:gradient?gradient.handle:null,gradient_node:gradient?gradient.node:null,gradient_uid:gradient?gradient.complete_descriptor_words[40]:null});
 }
 function publish(cycle){
  const captured={};
  for(const name of targets){
   const r=call([91,tokens[name]],"cycle"+cycle+"-get-gradient:"+name);need(r.value&&r.value!=="0","entire published gradient "+name);
   need(!held.some(x=>x.handle===r.value),"new binding cannot recycle any held gradient");
   live.push(r.value);const t=tensor(r.value,"cycle"+cycle+"-gradient:"+name,input.expectedGradientCycles[cycle-1][name]);
   need(t.requires_grad==="0"&&t.retained_enabled===0,"published gradient is unretained and history-free");
   for(const previous of held.filter(x=>x.name===name)){
    need(t.complete_descriptor_words[27]!==previous.tensor.complete_descriptor_words[27]&&t.complete_descriptor_words[28]!==previous.tensor.complete_descriptor_words[28],"new gradient uses different Storage and Version from every held prior round");
    gradientStorageVersionChecks.push({name,previous_cycle:previous.cycle,cycle,previous_observation_index:previous.observation_index,current_observation_index:observations.length-1,previous_storage:previous.tensor.complete_descriptor_words[27],current_storage:t.complete_descriptor_words[27],previous_version:previous.tensor.complete_descriptor_words[28],current_version:t.complete_descriptor_words[28],both_distinct:true});
   }
   const row={cycle,name,handle:r.value,observation_index:observations.length-1,tensor:t};held.push(row);captured[name]=t;binding(name,t,"cycle"+cycle+"-binding");
   if(cycle===1&&name===case_.duplicate_public_gradient_target){
    const beforeCount=publicCount(t.complete_descriptor_words[25]),duplicate=call([91,tokens[name]],"cycle1-duplicate-public-gradient:"+name);
    need(duplicate.value===r.value,"second getter acquires the same public gradient");
    live.push(duplicate.value);const after=direct(r.value,"cycle1-duplicate-public-owner:"+name);
    need(beforeCount>0n&&publicCount(after.complete_descriptor_words[25])===beforeCount+1n&&eq(valueProjection(t),valueProjection(after)),"duplicate getter adds one actual public reference without changing values");
    duplicateHolds.push({cycle,name,handle:r.value,first_observation_index:row.observation_index,after_observation_index:observations.length-1,public_references_added:1});
   }
  }
  return captured;
 }
 function checkHeld(label){
  for(const h of held){
   const t=tensor(h.handle,label+":cycle"+h.cycle+":"+h.name,input.expectedGradientCycles[h.cycle-1][h.name]);
   need(eq(valueProjection(h.tensor),valueProjection(t)),"all held bytes/geometry/Storage/Version unchanged "+label+":"+h.name);
   heldChecks.push({label,cycle:h.cycle,name:h.name,handle:h.handle,original_observation_index:h.observation_index,current_observation_index:observations.length-1,all_value_geometry_and_version_fields_equal:true});
  }
 }
 function clear(names,label){
  for(const name of names){const r=call([92,tokens[name],0],label+":clear:"+name);need(r.value==="1","clear returns1 "+name);
   const empty=call([91,tokens[name]],label+":query-empty:"+name);need(empty.value==="0","cleared public binding is empty");binding(name,null,label);
   if(nonleafNames.includes(name)){const q=call([94,tokens[name]],label+":retain-still-enabled:"+name);need(q.value==="1"&&eq(q.before,q.after),"clearing binding preserves retained flag and all Owner bytes");}
   bindingClears.push({label,name,clear_history_index:phases.findIndex(p=>p.label===label+":clear:"+name),state:identity(session.state)});
  }
  audit(label+":complete-Owner-audit");
 }
 for(const name of nonleafNames){
  const h=tokens[name],q=call([94,h],"retain-default:"+name);need(q.value==="0"&&eq(q.before,q.after),"initial retained flag disabled");
  retentionDefault.push({name,history_index:phases.length-1,status:q.status,value:q.value,before:q.before,after:q.after});
  need(call([91,h],"retain-initial-gradient-empty:"+name).value==="0","initial nonleaf gradient empty");
  binding(name,null,"retain-before-enable");
  const e=call([93,h],"retain-enable:"+name);need(e.value==="1","explicit retained enable succeeds");retentionFlags[String(h)]=1;
  const after=direct(h,"retain-enabled-descriptor:"+name),check=call([94,h],"retain-enabled-query:"+name);
  need(after.retained_enabled===1&&check.value==="1"&&eq(check.before,check.after),"strict descriptor and public flag both enabled");
  const again=call([93,h],"retain-enable-again:"+name);need(again.value==="1"&&eq(again.before,again.after),"repeat retained enable is whole-state idempotent");
  retentionEnabled.push({name,handle:h,first_status:e.status,first_value:e.value,repeated_status:again.status,repeated_value:again.value,repeat_whole_Owner_unchanged:eq(again.before,again.after)});
 }
 audit("retention-enabled-complete-Owner-audit");
 need(case_.wrong_seed&&case_.wrong_seed_expected_error===2,"fixed wrong seed control");
 const wh=create("wrong-seed",case_.wrong_seed);wrongSeed=call([57,root,wh,1],"wrong-seed-atomic-refusal",2);
 for(const name of targets){need(call([91,tokens[name]],"wrong-seed-empty-gradient:"+name).value==="0","wrong seed commits no gradient");binding(name,null,"wrong-seed-empty");}
 graphSavedBoundary("first.before");
 const first=call([57,root,seedHandle,1],"backward-first-retained");need(first.value==="1","first retained backward succeeds");
 graphSavedBoundary("first.after");
 const firstGrads=publish(1);cycles.push({cycle:1,retain_graph:1,backward_status:first.status,gradients:firstGrads});
 audit("cycle1-complete-Owner-audit");
 clear(leafNames,"after-cycle1-leaves-only");checkHeld("held-after-cycle1-leaf-clear");
 for(const name of nonleafNames)binding(name,firstGrads[name],"after-cycle1-nonleaf-binding-retained");
 const second=call([57,root,seedHandle,1],"backward-second-retained");need(second.value==="1","second retained backward succeeds");
 graphSavedBoundary("second.after");
 const secondGrads=publish(2);cycles.push({cycle:2,retain_graph:1,backward_status:second.status,gradients:secondGrads,leaf_scale:1,nonleaf_scale:2});
 audit("cycle2-complete-Owner-audit");checkHeld("held-after-cycle2");
 clear(targets,"after-cycle2-all-bindings");checkHeld("held-after-cycle2-all-clear");
 const third=call([57,root,seedHandle,0],"backward-third-freeing");need(third.value==="1","third freeing backward succeeds");
 graphSavedBoundary("third.after");
 const thirdGrads=publish(3);cycles.push({cycle:3,retain_graph:0,backward_status:third.status,gradients:thirdGrads,leaf_scale:1,nonleaf_scale:1});
 audit("cycle3-complete-Owner-audit");checkHeld("held-after-cycle3");
 freed=call([57,root,seedHandle,0],"after-freed-ordinary57",7);
 need(eq(freed.before,freed.after),"freed graph rejects with entire Owner unchanged including all retained bindings and held gradients");
 cycles[2].freed_graph_status=freed.status;cycles[2].freed_graph_complete_Owner_unchanged=true;
 clear(targets,"after-cycle3-final-bindings");checkHeld("held-after-final-clear");
 const seedAfter=tensor(seedHandle,"seed-after-all-graph-actions",reference.seed);need(eq(valueProjection(seedBefore),valueProjection(seedAfter)),"all complete seed values/geometry/version unchanged");
 for(const[name,before]of Object.entries(inputTensors)){
  const after=tensor(tokens[name],"input-final-before-release:"+name);
  if(case_.pre_backward_mutation?.input!==name)need(eq(valueProjection(before),valueProjection(after)),"all original leaf input values/geometry/version preserved");
 }
 const publicReleaseRecords=[];
 for(const h of [...live].reverse()){
  const beforeReferences=live.filter(x=>x===h).length;need(beforeReferences>0,"one actually acquired public reference");
  need(publicCount(captureTensor(session.state,h,retentionFlags[String(h)]??0).complete_descriptor_words[25])===BigInt(beforeReferences),"complete decoded public count before each actual release");
  const release=call([202,1,4,h],"release-public:"+h+":reference:"+beforeReferences);live.splice(live.lastIndexOf(h),1);
  const remaining=live.filter(x=>x===h).length;
  if(remaining>0){const original=held.find(x=>x.handle===h);need(original,"duplicate public hold only belongs to a recorded gradient");
   const t=tensor(h,"remaining-held-public-reference:"+h+":"+remaining,input.expectedGradientCycles[original.cycle-1][original.name]);
   need(eq(valueProjection(original.tensor),valueProjection(t)),"other public reference remains valid and byte-for-byte unchanged");
   need(publicCount(t.complete_descriptor_words[25])===BigInt(remaining),"complete actual remaining public reference count");
  }else call([147,1,2,h],"released-public-handle-refusal:"+h,1);
  publicReleaseRecords.push({handle:h,before_references:beforeReferences,remaining_references:remaining,release_status:release.status,stale_public_query_expected:remaining===0});
 }
 need(live.length===0,"all public references released");audit("final-complete-Owner-audit");
 const finalOwner=observeEmptyOwner(session.state,[]),final=retainState(session.state,"all-public-objects-reclaimed");
 const coverage=Object.fromEntries(Object.entries(session.vm.coverage).map(([k,s])=>[k,[...s].sort()]));
 return{schema:"heptatorch.current3424-matmul-explicit-retain.complete-public-source-case.v1",status:"PASS_COMPLETE_FINITE_CURRENT3424_EXPLICIT_RETAIN_PUBLIC_SOURCE_MODEL",case:case_,mode,source:wholeSourceIdentity,original_initial:initialId,complete_original_initial_state_hex:hex(initial),public_source_histories:session.history,complete_original_entry_attempts:entryAttempts,complete_states:states,phases,complete_tensor_observations:observations,expected_finite_reference:reference,forward_completed:completed,actual_forward_refusals:baselineRefusals,nonleaf_retention_default_queries:retentionDefault,nonleaf_retention_enable_records:retentionEnabled,complete_graph_Saved_lifecycle:graphSavedSnapshots,complete_gradient_storage_version_checks:gradientStorageVersionChecks,complete_binding_checks:bindingChecks,complete_binding_clears:bindingClears,complete_held_gradient_checks:heldChecks,complete_held_gradients:held,complete_duplicate_public_holds:duplicateHolds,expected_gradient_cycles:input.expectedGradientCycles,public_reference_release_records:publicReleaseRecords,freed_graph_refusal:{status:freed.status,whole_rollback:eq(freed.before,freed.after)},wrong_seed_refusal:wrongSeed&&{status:wrongSeed.status,whole_rollback:eq(wrongSeed.before,wrongSeed.after)},actual_Version_mutation:mutated,cycles,complete_final_empty_Owner:finalOwner,final,complete_native_replay_frames:nativeFrames,coverage,scope:{actual_received_whole_HIA_source_model:true,actual_python:false,actual_native:false,actual_Torch:false,source_has_retained_nonleaf_component:true,active_nonleaf_retention_enabled_in_this_case:Object.values(retentionFlags).some(x=>x===1),retention_setter93_attempted:session.history.some(x=>x.request_words[0][0]==="93"),whole_current3424:true,production_qualification:"HOLD"}};
 }catch(error){
  const committed=retainState(session.state,"failure-complete-committed");
  const trial=session.last_trial?retainState(session.last_trial,"failure-complete-last-trial"):null;
  return{schema:"heptatorch.current3424-matmul-explicit-retain.complete-public-source-case.v1",status:"FAIL_COMPLETE_FINITE_CURRENT3424_EXPLICIT_RETAIN_PUBLIC_SOURCE_MODEL",case:case_,mode,source:wholeSourceIdentity,failed_stage:stage,error:{name:error.name,message:error.message,stack:error.stack},original_initial:initialId,complete_original_initial_state_hex:hex(initial),public_source_histories:session.history,complete_original_entry_attempts:entryAttempts,complete_states:states,phases,complete_tensor_observations:observations,complete_native_replay_frames:nativeFrames,actual_committed:committed,last_trial:trial,scope:{actual_received_whole_HIA_source_model:true,whole_current3424:true,active_nonleaf_retention_enabled_in_this_case:Object.values(retentionFlags).some(x=>x===1),retention_setter93_attempted:session.history.some(x=>x.request_words[0][0]==="93"),actual_python:false,actual_native:false,actual_Torch:false,production_qualification:"HOLD"}};
 }
}