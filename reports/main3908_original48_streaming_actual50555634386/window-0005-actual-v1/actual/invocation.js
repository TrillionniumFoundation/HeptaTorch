async function invokeAuthorizedFixed1071Window5Once(){
 const U=new Function(load("ag:identity"))(),UTF8=new Function(load("f1071:utf8_raw")+";return createStrictUtf8();")();
 const G=new Function(load("f1071:original_publisher_raw")+";return createMain3908MetadataPublisher;")()(U,UTF8,tools,load,store);
 const state=load("W5ACT:ONCE"),bundle=load("W5ACT:bundle"),source=load("W5SRC:wrapper_raw");
 if(!state||state.status!=="START_INPUT_BUNDLE_COMPLETE_WHOLE_READBACK_NO_LOADER_YET"||load("W5ACT:INVOCATION")||load("R1071:WINDOW5_OUTER_ONCE")||load("FIXED1071_ACTUAL_WINDOW:5"))throw Error("unique actual W5 invocation guard");
 if(G.gitBlobSha(source)!=="bcd7e7c7ca91f0e8d1be8a06f4f40a3678238be1"||U.identity(source).sha256!=="b213472b4bcaa1ee2290e42a90303ca50979ae5c4043bf64fe0125c6c8f3e80d")throw Error("whole Root-approved W5 wrapper");
 store("W5ACT:INVOCATION",{status:"DISPATCHED_ONCE",complete_ROOT_GO:load("W5ACT:GO_pin"),complete_bundle:state.complete_bundle,complete_wrapper:bundle.complete_wrapper,actual_invocations:1});
 store("W5ACT:ONCE",{...state,status:"ACTUAL_DISPATCHED_ONCE",actual_loader_invoked:true});
 const observeStore=(key,value)=>{
  store(key,value);
  if(/^R1071:PART:(?:86[8-9]|8[78][0-9]|89[0-2])$/.test(key)&&value)notify({W5:"complete_part_index_frozen",ordinal:Number(key.split(":").at(-1)),pin:value.complete_index});
  if(key==="R1071:WHOLE_FILE:817"&&value)notify({W5:"complete_whole_file_frozen",ordinal:817,pin:value.complete_receipt});
 };
 try{
  const result=await new Function("return ("+source+");")()(bundle,{identity:U,gitBlobSha:G.gitBlobSha,tools,load,store:observeStore,publish:G.publish});
  store("W5ACT:RETURN",result);
  store("W5ACT:INVOCATION",{...load("W5ACT:INVOCATION"),status:"RETURNED_ONCE",complete_return:result});
  store("W5ACT:ONCE",{...state,status:"RETURNED_ONCE",actual_loader_invoked:true,complete_return:result});
  return result;
 }catch(error){
  const failure={name:error.name||null,message:String(error),stack:error.stack||null,complete_outer_pending:load("R1071:WINDOW5_OUTER_ONCE:COMPLETE_OUTER")||null,complete_outer_guard:load("R1071:WINDOW5_OUTER_ONCE")||null,complete_executor_guard:load("FIXED1071_ACTUAL_WINDOW:5")||null,complete_failure:load("R1071:WINDOW_FAILURE_PENDING:5")||null,complete_failure_export_error:load("R1071:WINDOW_FAILURE_EXPORT_ERROR:5")||null,no_retry:true};
  store("W5ACT:CALL_FAILURE",failure);store("W5ACT:INVOCATION",{...load("W5ACT:INVOCATION"),status:"THREW_STOP_NO_RETRY",complete_failure:failure});
  return{status:"STOP_UNKNOWN_OR_FAILURE_NO_RETRY",complete_failure:failure};
 }
}