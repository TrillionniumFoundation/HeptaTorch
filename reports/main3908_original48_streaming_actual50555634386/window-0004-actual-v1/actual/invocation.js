async function invokeAuthorizedFixed1071Window4Once(){
 const U=new Function(load("ag:identity"))(),UTF8=new Function(load("f1071:utf8_raw")+";return createStrictUtf8();")();
 const G=new Function(load("f1071:original_publisher_raw")+";return createMain3908MetadataPublisher;")()(U,UTF8,tools,load,store);
 const state=load("W4ACT:ONCE"),bundle=load("W4ACT:bundle"),source=load("W4WRAP:wrapper_raw");
 if(!state||state.status!=="START_INPUT_BUNDLE_COMPLETE_WHOLE_READBACK_NO_LOADER_YET"||load("W4ACT:INVOCATION")||load("R1071:WINDOW4_OUTER_ONCE")||load("FIXED1071_ACTUAL_WINDOW:4"))throw Error("unique actual W4 invocation guard");
 if(G.gitBlobSha(source)!=="0161e0dc68fb26e578cf66c7ba4a7dbecaf1b73b"||U.identity(source).sha256!=="aee59157fb641aaf221a985f077cacd90f494834c732624ddc1544fef4e4fc7c")throw Error("whole Root-approved wrapper");
 store("W4ACT:INVOCATION",{status:"DISPATCHED_ONCE",complete_ROOT_GO:load("W4ACT:GO_pin"),complete_bundle:state.complete_bundle,complete_wrapper:bundle.complete_wrapper,actual_invocations:1});
 store("W4ACT:ONCE",{...state,status:"ACTUAL_DISPATCHED_ONCE",actual_loader_invoked:true});
 const observeStore=(key,value)=>{
  store(key,value);
  if(/^R1071:PART:(?:85[4-9]|86[0-7])$/.test(key)&&value)notify({W4:"complete_part_index_frozen",ordinal:Number(key.split(":").at(-1)),pin:value.complete_index});
  if(/^R1071:WHOLE_FILE:81[4-6]$/.test(key)&&value)notify({W4:"complete_whole_file_frozen",ordinal:Number(key.split(":").at(-1)),pin:value.complete_receipt});
 };
 try{
  const result=await new Function("return ("+source+");")()(bundle,{identity:U,gitBlobSha:G.gitBlobSha,tools,load,store:observeStore,publish:G.publish});
  store("W4ACT:RETURN",result);
  store("W4ACT:INVOCATION",{...load("W4ACT:INVOCATION"),status:"RETURNED_ONCE",complete_return:result});
  store("W4ACT:ONCE",{...state,status:"RETURNED_ONCE",actual_loader_invoked:true,complete_return:result});
  return result;
 }catch(error){
  const failure={name:error.name||null,message:String(error),stack:error.stack||null,complete_outer_pending:load("R1071:WINDOW4_OUTER_ONCE:COMPLETE_OUTER")||null,complete_outer_guard:load("R1071:WINDOW4_OUTER_ONCE")||null,complete_executor_guard:load("FIXED1071_ACTUAL_WINDOW:4")||null,complete_failure:load("R1071:WINDOW_FAILURE_PENDING:4")||null,complete_failure_export_error:load("R1071:WINDOW_FAILURE_EXPORT_ERROR:4")||null,no_retry:true};
  store("W4ACT:CALL_FAILURE",failure);store("W4ACT:INVOCATION",{...load("W4ACT:INVOCATION"),status:"THREW_STOP_NO_RETRY",complete_failure:failure});
  return{status:"STOP_UNKNOWN_OR_FAILURE_NO_RETRY",complete_failure:failure};
 }
}