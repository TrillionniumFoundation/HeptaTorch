async function executeRetainedFreed57LiteralOwnerRegression(input) {
 const p=input.packet,id=new Function(p.complete_identity_utility)().identity,need=(x,m)=>{if(!x)throw Error("retained57 source execution binding: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),evaluate=code=>new Function("return ("+code+");")();
 need(p.schema==="retainedfreed57.literal-Owner-public-regression.preparation3439Int64.v1"&&p.status==="SOURCE_PREPARATION_COMPLETE_EXECUTION_PENDING","exact frozen preparation schema");
 for(const[k,pin]of Object.entries(p.whole_code_identities))need(same(id(p[k]),pin),"whole fixed code "+k);
 need(same(id(JSON.stringify(p.complete_fixture)),p.fixture_identity),"whole fixed fixture");
 need(same(evaluate(p.complete_reverse_reference)(p.complete_fixture.case),p.complete_fixture.reference),"unchanged complete mathematical reference");
 const ix=p.complete_candidate_source_index;
 need(ix.function_count===3439&&ix.original_function_count===3435&&ix.parts.length===4,"exact candidate census");
 const received=[],parts=[];
 for(let ordinal=0;ordinal<4;ordinal++){
  const part=ix.parts[ordinal];need(part.part===ordinal,"ordered complete source parts");
  const raw=await input.readBlobRawString(part.blob);need(typeof raw==="string"&&same(id(raw),{bytes:part.bytes,sha256:part.sha256}),"complete immutable source part"+ordinal);
  received.push({part:ordinal,blob:part.blob,bytes:part.bytes,sha256:part.sha256,whole_bytes_received:true});parts.push(raw);
 }
 let whole=parts.join("");parts.length=0;need(same(id(whole),ix.source),"complete candidate3439 source SHA");
 const parser=evaluate(p.complete_source_parser)(id),parsed=parser.strictSource(whole),names=Object.keys(parsed.definitions);
 need(parsed.functions===3439&&names.length===3439,"entire candidate parse");
 need(same(names.slice(0,3435),ix.complete_unchanged_original_names)&&same(names.slice(3435),ix.new_functions),"original whole function order and exact four helpers");
 const originalPrefix=whole.slice(0,ix.parent.bytes);need(same(id(originalPrefix),ix.parent)&&same(id(whole.slice(ix.parent.bytes)),ix.helper_identity),"exact append-only original inverse");
 const start={schema:"retainedfreed57.literal-Owner-source-execution.start.v1",status:"START_NOT_RESULT",source:ix.source,Owner_source:id(p.complete_candidate_Owner),preparation:input.preparation_locator,execution_wrapper:input.wrapper_locator,received_complete_source_parts:received,parsed_functions:parsed.functions,original_whole_prefix_inverse:ix.parent,core_engine:id(p.complete_original_core_engine),owner_interpreter:id(p.complete_owner_interpreter),runner:id(p.complete_runner),fixture:p.fixture_identity,source_native_boundary:"Literal candidate Owner and aggregate HIA interpreted in hosted JS; no Python, native or Torch; no Owner injection; normal public construction only.",started_UTC:new Date().toISOString()};
 const startLocator=await input.freezeRaw(JSON.stringify(start,null,2)+"\n","start");
 if(input.notifyProgress)input.notifyProgress({start:startLocator,source:ix.source});
 const started=Date.now(),checkpoints=[];
 let rawResult;
 try{
  const report=await evaluate(p.complete_runner)({definitions:parsed.definitions,source_identity:ix.source,owner_source:p.complete_candidate_Owner,engine_code:p.complete_original_core_engine,owner_interpreter_code:p.complete_owner_interpreter,identity:id,delta:evaluate(p.complete_byte_delta),capture_tensor:evaluate(p.complete_tensor_capture),query_plan:evaluate(p.complete_query_plan),empty_owner_reader:evaluate(p.complete_final_empty_Owner_reader),fixture:p.complete_fixture,onProgress:input.notifyProgress,onCheckpoint:async data=>{
   const locator=await input.freezeRaw(JSON.stringify({schema:"retainedfreed57.complete-in-progress-source-capture.v1",start:startLocator,label:data.label,elapsed_ms:Date.now()-started,complete_partial_report:data.partial_report},null,2)+"\n","checkpoint:"+data.label);
   checkpoints.push({label:data.label,locator});if(input.notifyProgress)input.notifyProgress({checkpoint:data.label,locator,public_frames:data.public_frames,states:data.states});
  }});
  rawResult=JSON.stringify({schema:"retainedfreed57.complete-literal-Owner-source-execution.v1",start:startLocator,preparation:input.preparation_locator,wrapper:input.wrapper_locator,elapsed_ms:Date.now()-started,complete_checkpoint_locators:checkpoints,complete_report:report},null,2)+"\n";
 }catch(error){
  rawResult=JSON.stringify({schema:"retainedfreed57.complete-literal-Owner-source-execution.v1",status:"EXECUTION_WRAPPER_FAILED_NO_PASS",start:startLocator,preparation:input.preparation_locator,wrapper:input.wrapper_locator,elapsed_ms:Date.now()-started,complete_checkpoint_locators:checkpoints,error:{name:error.name,message:error.message,stack:error.stack},native:false,Torch:false},null,2)+"\n";
 }
 const resultLocator=await input.freezeRaw(rawResult,"final");
 whole=null;
 return{start:startLocator,result:resultLocator,complete_checkpoint_locators:checkpoints,elapsed_ms:Date.now()-started,report_raw_identity:id(rawResult)};
}