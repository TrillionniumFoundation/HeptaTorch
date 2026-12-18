function runCurrent3434F32DagLegacyActiveBindingCase(input){
 const {definitions,engineCode,sessionCode,case_,identity,delta,reference,captureTensor,observeEmptyOwner,wholeSourceIdentity,mode}=input;
 const need=(v,m)=>{if(!v)throw Error(case_.name+": "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join(""),fromHex=h=>Uint8Array.from(h.match(/../g)||[],x=>parseInt(x,16)),empty=new Uint8Array(0);
 need(mode==="candidate","only complete current3434 candidate execution is supported");
 need(input.completeBoundSources&&input.completeBoundSources.proof.status==="COMPLETE_SOURCE_ONLY_NATIVE_PENDING","entire current3434 construction proof required");
 const fixedParent={bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},fixedCandidate={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
 need(eq(input.completeBoundSources.proof.parent,fixedParent)&&eq(input.completeBoundSources.proof.candidate,fixedCandidate),"exact immutable complete current3424/current3434 identities");
 const admittedRaw=mode==="parent"?input.completeBoundSources.parent:input.completeBoundSources.source,requiredSource=mode==="parent"?fixedParent:fixedCandidate;
 need(eq(identity(admittedRaw),requiredSource)&&eq(wholeSourceIdentity,requiredSource),"entire exact current source at execution");
 need(typeof input.sourceParserCode==="string"&&eq(identity(input.sourceParserCode),{bytes:8296,sha256:"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"}),"entire immutable source parser");
 const parsedSource=eval("("+input.sourceParserCode+")")(identity).strictSource(admittedRaw),admittedDefs=parsedSource.definitions;
 need(parsedSource.functions===(mode==="parent"?3424:3434)&&eq(Object.keys(definitions),Object.keys(admittedDefs))&&Object.keys(definitions).every(n=>definitions[n]===admittedDefs[n]),"every executed complete function bound directly to exact whole current source, no injected helper");

 need(case_.active_nonleaf_retains_grad_without_enable_expected===0,"explicit current nonretaining fixture profile");

 need(case_.initial_slots===64&&case_.initial_pool===131072,"original native initialization geometry");
 const VM=eval("("+engineCode+")"),Session=eval("("+sessionCode+")"),tracked=Object.keys(definitions).filter(n=>/^ranknlegacy202_|^ranknf32dag_|^ranknf64partial|^partial_(push|pop|parent|edges)$|^ranknretain_v1_|^ranknshared3230_|^ua2019_dtype_original_gradient_audit$|^ranknf64(double|prefix|suffix)|^ranknmmad3128_|^graph_saved|^so_saved|^gradient_|^retained_|^u1524_rankn_fill/.test(n)||["entry","ua2019_entry","command","command_argument","matmul","backward_command","finish_command","release_backward_saved_body","bump_version","so_audit"].includes(n));
 const bootstrap=VM(definitions,tracked),initial=new Uint8Array(Number(139264n+bootstrap.run("so_state_size",[64n,131072n])));
 need(bootstrap.run("init_state",[initial,64n,131072n])===1n,"whole received source init_state");
 const initialId=identity(initial),states={},entryAttempts=[],phases=[],observations=[],tokens={},live=[],baselineRefusals=[],nativeFrames=[];
 let session=Session(definitions,engineCode,initial,identity,tracked),stage="initial";
 const legacyInlineRoutes={};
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
 function recognizeLegacyInlineF32MatmulWork(raw,capture){
 const d=capture.complete_descriptor_words.map(BigInt),TAG=1n<<63n,B=139264;
 if(capture.dtype!==0||capture.rank<0||capture.rank>4||capture.requires_grad!=="1"||d[5]!==25n||d[20]===0n||d[32]===0n)return null;
 const need=(v,m)=>{if(!v)throw Error("legacy inline F32 matmul protocol: "+m);},q=at=>{at=Number(at);need(Number.isSafeInteger(at)&&at>=0&&at+8<=raw.length,"whole u64 extent");let v=0n;for(let j=7;j>=0;j--)v=v*256n+BigInt(raw[at+j]);return v;};
 need(d.length===84&&capture.rank===Number(d[0])&&d[4]===1n&&d[72]===0n&&String(d[24])===capture.handle,"complete captured descriptor family");
 for(let i=0;i<84;i++)need(q(capture.descriptor_offset+8*i)===d[i],"captured descriptor equals actual memory");
 const slots=Number(q(B+16)),pool=Number(q(B+24)),base=B+144+552*slots;
 need(slots>=4&&slots<=65536&&base+pool===raw.length,"whole original Owner layout");
 const row=(kind,token)=>{const slot=Number(token&0xffffffn);need((token>>24n&255n)===BigInt(kind)&&slot>=1&&slot<=slots,"exact typed private token");const at=B+128+((kind-1)*slots+slot-1)*64,words=Array.from({length:8},(_,i)=>q(at+8*i));need(words[0]===token>>32n&&words[1]===1n,"whole live generation");return{at,words};};
 const hold=row(6,d[32]),storage=row(2,hold.words[2]),bytes=d[1]*4n,sw=storage.words;
 need(hold.words[3]===1n&&sw[3]===bytes,"original private_hold unique count and exact length");
 need(sw[3]<=sw[4]&&sw[2]%4n===0n&&BigInt(base)+sw[2]+sw[4]<=BigInt(raw.length)&&sw[5]>0n&&sw[7]===0n,"whole work Storage allocation");
 need(d[20]===TAG+sw[2]&&hold.words[2]!==d[27],"exact separately owned F32 gradient-work pointer");
 return{family:"legacy-inline-F32-matmul-private-work",handle:capture.handle,node:capture.node,rank:capture.rank,work_pointer:String(d[20]),work_hold:String(d[32]),complete_work_Hold_row:hold.words.map(String),work_storage:String(hold.words[2]),complete_work_Storage_row:sw.map(String),work_bytes:String(bytes),query_opcode:147,read_opcode:147,release_opcode:147,release_action:5};
}
 function tensor(handle,label,expected){
  const before=identity(session.state),capture=captureTensor(session.state,handle);
  const legacyInline=legacyInlineRoutes[String(handle)]||recognizeLegacyInlineF32MatmulWork(session.state,capture);
  const queryOpcode=legacyInline?147:(capture.requires_grad==="1"||BigInt(capture.complete_descriptor_words[50])>1n||(capture.dtype===4&&capture.complete_descriptor_words[50]!=="0")?202:147);
  const query=call([queryOpcode,1,2,handle],label+":query"),read=call([queryOpcode,1,3,handle],label+":read");
  need(eq(identity(session.state),before),"complete public tensor read leaves all Owner bytes unchanged");
  const qb=fromHex(query.response_hex),rb=fromHex(read.response_hex);
  need(qb.length===64+8*capture.complete_expected_public_query.length,"complete query extent");
  const qv=Array.from({length:(qb.length-64)/8},(_,i)=>String(session.get(qb,64+8*i)));
  need(eq(qv,capture.complete_expected_public_query),"all complete public query fields match complete memory");
  need(rb.length===64+capture.logical_hex.length/2&&hex(rb.slice(64))===capture.logical_hex,"entire public logical data matches independent full storage gather");
  if(expected){need(capture.dtype===case_.dtype&&eq(capture.shape,expected.shape)&&capture.logical_hex===expected.logical_hex,"all independently expected dtype/shape/value bits "+label);}
  if(legacyInline)legacyInlineRoutes[String(handle)]=legacyInline;
  observations.push({label,state:identity(session.state),public_protocol_opcode:queryOpcode,legacy_inline_work:legacyInline||null,tensor:capture});return capture;
 }
 const valueProjection=v=>({dtype:v.dtype,shape:v.shape,strides:v.strides,offset_bytes:v.offset_bytes,physical_hex:v.physical_hex,logical_hex:v.logical_hex,storage:v.complete_descriptor_words[27],version_handle:v.complete_descriptor_words[28],version:v.complete_Version_row[2]});
 function observeActiveLeafBindings(round,baselineInputs){
  for(const[name,row]of Object.entries(case_.inputs)){
   if(!row.requires)continue;
   const start=session.history.length,got=tensor(tokens[name],round+"-active-binding:"+name),actual=session.history.slice(start);
   need(actual.length===2,"exactly one original query/read pair for active leaf "+round+":"+name);
   need(eq(actual[0].request_words[0],["202","1","2",tokens[name],"0","0","0","0"])&&eq(actual[1].request_words[0],["202","1","3",tokens[name],"0","0","0","0"]),"active leaf uses original202 query/read words "+round+":"+name);
   need(eq(actual[0].before,actual[0].after)&&eq(actual[1].before,actual[1].after),"each active query and each active read independently preserves every Owner byte");
   need(got.dtype===0&&got.requires_grad==="1"&&got.complete_descriptor_words[5]==="0","original constructor-created owning F32 leaf");
   need(got.complete_descriptor_words[45]==="1"&&BigInt(got.complete_descriptor_words[48])>0n&&BigInt(got.complete_descriptor_words[49])>0n,"actual published internal gradient binding exists before clear");
   need(eq(valueProjection(baselineInputs[name]),valueProjection(got)),"active binding observation preserves complete original leaf values/geometry/Storage/Version "+round+":"+name);
  }
 }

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
 let cycles=[],mutated=null,wrongSeed=null,retentionDefault=null;
 if(completed){
  root=tokens[case_.operations.at(-1).name];
  retentionDefault=call([94,root],"current-nonleaf-retention-remains-disabled",0);
  need(retentionDefault.value==="0"&&eq(retentionDefault.before,retentionDefault.after),"public94 reports disabled retention and leaves every Owner byte unchanged");
  if(case_.wrong_seed){
   const wh=create("wrong-seed",case_.wrong_seed);wrongSeed=call([57,root,wh,1],"wrong-seed-atomic-refusal",case_.wrong_seed_expected_error);
  }
  if(case_.pre_backward_mutation){
   const mut=case_.pre_backward_mutation,h=tokens[mut.input],before=tensor(h,"before-Saved-Version-mutation"),b=new ArrayBuffer(8),v=new DataView(b);
   if(case_.dtype===0)v.setFloat32(0,mut.value,true);else v.setFloat64(0,mut.value,true);
   const word=case_.dtype===0?BigInt(v.getUint32(0,true)):v.getBigUint64(0,true);
   const fill=call([201,1,1,h,word,mut.no_grad,0,0],"public-inplace-no-grad-fill");
   const after=tensor(h,"after-Saved-Version-mutation");
   need(BigInt(after.complete_Version_row[2])===BigInt(before.complete_Version_row[2])+1n,"actual original in-place leaf Version increments once");
   need(after.complete_descriptor_words[27]===before.complete_descriptor_words[27]&&after.complete_descriptor_words[28]===before.complete_descriptor_words[28],"in-place mutation preserves complete Storage/Version identity");
   mutated={input:mut.input,before,after,fill_status:fill.status};
  }
  const expectedError=case_.backward_expected_error??0;
  const first=call([57,root,seedHandle,1],"backward-first-retained",expectedError);
  if(expectedError===0){
   need(first.value==="1","complete original ordinary57 success value");
   observeActiveLeafBindings("first",inputTensors);
   const held={},firstGrads={};
   for(const[name,row]of Object.entries(case_.inputs)){
    if(!row.requires)continue;const r=call([91,tokens[name]],"first-get-gradient:"+name);need(r.value&&r.value!=="0","required leaf gradient is published "+name);
    live.push(r.value);held[name]=r.value;firstGrads[name]=tensor(r.value,"first-gradient:"+name,reference.leaf_gradients[name]);
    need(firstGrads[name].requires_grad==="0","gradient tensor has no autograd history");
   }
   audit("Owner-first-backward-all-gradients");
   for(const[name,row]of Object.entries(case_.inputs))if(row.requires)need(call([92,tokens[name],0],"clear-first-binding:"+name).value==="1","first binding cleared");
   audit("Owner-first-clear-with-held-public-gradients");
   const heldAfterClear={};for(const[name,h]of Object.entries(held)){heldAfterClear[name]=tensor(h,"held-first-after-clear:"+name,reference.leaf_gradients[name]);need(eq(valueProjection(firstGrads[name]),valueProjection(heldAfterClear[name])),"held first gradient complete value/geometry/version preserved");}
   cycles.push({retain_graph:1,backward_status:first.status,leaf_gradients:firstGrads,held_after_clear:heldAfterClear});
   const second=call([57,root,seedHandle,0],"backward-second-freeing");need(second.value==="1","freeing second backward succeeds");
   observeActiveLeafBindings("second",inputTensors);
   const secondGrads={};for(const[name,row]of Object.entries(case_.inputs)){
    if(!row.requires)continue;const r=call([91,tokens[name]],"second-get-gradient:"+name);need(r.value&&r.value!=="0","second gradient published");
    need(r.value!==held[name],"held first gradient object was not recycled");
    live.push(r.value);secondGrads[name]=tensor(r.value,"second-gradient:"+name,reference.leaf_gradients[name]);
   }
   const heldAfterSecond={};for(const[name,h]of Object.entries(held)){heldAfterSecond[name]=tensor(h,"held-first-after-second:"+name,reference.leaf_gradients[name]);need(eq(valueProjection(firstGrads[name]),valueProjection(heldAfterSecond[name])),"second cycle preserves every held first-gradient value bit and geometry");}
   for(const[name,row]of Object.entries(case_.inputs))if(row.requires)need(call([92,tokens[name],0],"clear-second-binding:"+name).value==="1","second binding cleared");
   audit("Owner-second-clear");
   const freed=call([57,root,seedHandle,0],"after-freed-ordinary57",case_.freed_backward_expected_error);
   cycles.push({retain_graph:0,backward_status:second.status,leaf_gradients:secondGrads,first_held_after_second:heldAfterSecond,freed_graph_status:freed.status,freed_graph_complete_Owner_unchanged:eq(freed.before,freed.after)});
  }else{
   need(eq(first.before,first.after),"failed backward discards whole trial");
   for(const[name,row]of Object.entries(case_.inputs))if(row.requires)need(call([91,tokens[name]],"refused-backward-zero-gradient:"+name).value==="0","failed backward commits no leaf gradient");
   cycles.push({expected_error:expectedError,observed_status:first.status,whole_Owner_atomic_refusal:true});
  }
 }else{
  for(const[name,row]of Object.entries(case_.inputs))if(row.requires)need(call([91,tokens[name]],"refused-forward-zero-gradient:"+name).value==="0","failed forward leaves no gradient");
 }
 const seedAfter=tensor(seedHandle,"seed-after-all-graph-actions",reference.seed);need(eq(valueProjection(seedBefore),valueProjection(seedAfter)),"all complete seed values/geometry/version unchanged");
 for(const[name,before]of Object.entries(inputTensors)){
  const after=tensor(tokens[name],"input-final-before-release:"+name);
  if(case_.pre_backward_mutation?.input!==name)need(eq(valueProjection(before),valueProjection(after)),"all original leaf input values/geometry/version preserved");
 }
 for(const h of [...live].reverse()){
  need(live.includes(h),"one actual owned public reference");call(legacyInlineRoutes[h]?[147,1,5,h]:[202,1,4,h],"release-public:"+h);live.splice(live.lastIndexOf(h),1);
  call([147,1,2,h],"released-public-handle-refusal:"+h,1);
 }
 need(live.length===0,"all public references released");audit("final-complete-Owner-audit");
 const finalOwner=observeEmptyOwner(session.state,[]),final=retainState(session.state,"all-public-objects-reclaimed");
 const coverage=Object.fromEntries(Object.entries(session.vm.coverage).map(([k,s])=>[k,[...s].sort()]));
 need(session.history.length===122&&entryAttempts.length===123&&observations.length===29,"complete active-binding122 command/123 entry/29 capture profile");
 need(coverage.blocks.includes("ranknlegacy202_leaf_lifecycle.nonempty")&&coverage.blocks.includes("ranknlegacy202_leaf_lifecycle.bound"),"original compiled3434 active-binding branch actually executed");
 return{schema:"heptatorch.current3434-matmul-nonretaining.legacy-inline-active-binding-public-source-case.v1",status:"PASS_COMPLETE_FINITE_CURRENT3434_ACTIVE_BINDING_PUBLIC_SOURCE_MODEL",case:case_,mode,public_protocol_profile:"legacy-inline-f32-matmul-v1",legacy_inline_public_protocol_routes:legacyInlineRoutes,source:wholeSourceIdentity,original_initial:initialId,complete_original_initial_state_hex:hex(initial),public_source_histories:session.history,complete_original_entry_attempts:entryAttempts,complete_states:states,phases,complete_tensor_observations:observations,expected_finite_reference:reference,forward_completed:completed,actual_forward_refusals:baselineRefusals,nonleaf_retention_default_query:retentionDefault&&{status:retentionDefault.status,value:retentionDefault.value,whole_Owner_unchanged:eq(retentionDefault.before,retentionDefault.after),enabled:false,setter93_called:false},wrong_seed_refusal:wrongSeed&&{status:wrongSeed.status,whole_rollback:eq(wrongSeed.before,wrongSeed.after)},actual_Version_mutation:mutated,cycles,complete_final_empty_Owner:finalOwner,final,complete_native_replay_frames:nativeFrames,coverage,scope:{actual_received_whole_HIA_source_model:true,actual_python:false,actual_native:false,actual_Torch:false,source_has_retained_nonleaf_component:true,active_nonleaf_retention_enabled_in_this_case:false,whole_current3434:true,production_qualification:"HOLD"}};
 }catch(error){
  const committed=retainState(session.state,"failure-complete-committed");
  const trial=session.last_trial?retainState(session.last_trial,"failure-complete-last-trial"):null;
  return{schema:"heptatorch.current3434-matmul-nonretaining.legacy-inline-active-binding-public-source-case.v1",status:"FAIL_COMPLETE_FINITE_CURRENT3434_ACTIVE_BINDING_PUBLIC_SOURCE_MODEL",case:case_,mode,public_protocol_profile:"legacy-inline-f32-matmul-v1",legacy_inline_public_protocol_routes:legacyInlineRoutes,source:wholeSourceIdentity,failed_stage:stage,error:{name:error.name,message:error.message,stack:error.stack},original_initial:initialId,complete_original_initial_state_hex:hex(initial),public_source_histories:session.history,complete_original_entry_attempts:entryAttempts,complete_states:states,phases,complete_tensor_observations:observations,complete_native_replay_frames:nativeFrames,actual_committed:committed,last_trial:trial,scope:{actual_received_whole_HIA_source_model:true,whole_current3434:true,active_nonleaf_retention_enabled_in_this_case:false,actual_python:false,actual_native:false,actual_Torch:false,production_qualification:"HOLD"}};
 }
}