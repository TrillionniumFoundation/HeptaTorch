function createTensor3908WindowExecutor(deps,load,store){
"use strict";
const {B,token,U,parseJSON,IO,receive,hostSourcePins}=deps;
const p=B.data(token).profile,eq=B.equal;let called=false;
function need(v,s){if(!v)throw Error("Tensor3908 single window: "+s);}
function parse(raw){const v=parseJSON(raw);need(v.stats.complete_parse&&v.stats.duplicate_keys_rejected&&v.stats.all_unsafe_numeric_lexemes_preserved,"complete strict lossless input");return v.value;}
function sameId(raw,pin){need(eq(U.identity(raw),B.identity(pin))&&IO.gitBlobSha(raw)===pin.blob_sha,"entire immutable input identity");}
function plainPin(pin){return{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256};}
function pending(){return{schema:"heptatorch.public.tensor3908.two-window-host-pending.v1",status:"HOLD_ROOT_START_AND_COMPLETE_OFFICIAL_INPUTS_REQUIRED",fixed_profile:B.fixedProfile,producer_run:p.producer_run,producer_head:p.source_head,windows:p.jobs,complete_host_source_pins:hostSourcePins,actual_official_pins:null,actual_START:null,actual_original_logs_read:0,actual_window_streams_decoded:0,actual_ZIP_members_decoded:false,native_or_Torch_executed:false,public_tensor_qualified:false};}
async function execute(request){
 if(!request||request.mode==="pending")return pending();
 need(request.mode==="receive-fixed-window-once","explicit one-window actual mode");
 need(!called,"this executor instance cannot be reopened");called=true;
 need(request.window===0||request.window===1,"one fixed window");
 need(request.bare_input&&request.start&&request.root_go&&/^[0-9a-f]{40}$/.test(request.root_go_publication),"durable Root GO and START locators");
 const key="T3908TW:WINDOW:"+p.producer_run+":"+request.window;
 need(load(key)===undefined,"no earlier START, completed, failed or unknown outcome for this window");
 const bareRaw=await IO.read(request.bare_input);sameId(bareRaw,request.bare_input);const bare=parse(bareRaw);
 need(bare.schema==="heptatorch.public.tensor3908.two-window-actual-input.v1"&&bare.window===request.window&&eq(bare.fixed_profile,B.fixedProfile)&&eq(bare.complete_host_source_pins,hostSourcePins),"complete actual input binds all frozen host sources and fixed profile");
 need(eq(Object.keys(bare.official_pins).sort(),["artifacts","jobs","log","run"])&&Object.values(bare.official_pins).every(x=>x&&/^[0-9a-f]{40}$/.test(x.blob_sha)&&Number.isSafeInteger(x.bytes)&&x.bytes>0&&x.bytes<=p.host_limits.complete_log_bytes&&/^[0-9a-f]{64}$/.test(x.sha256)),"four complete fixed official pins, never pending");
 const goRaw=await IO.read(request.root_go);sameId(goRaw,request.root_go);const go=parse(goRaw);
 need(go.schema==="heptatorch.public.tensor3908.two-window-root-go.v1"&&go.status==="ROOT_GO_ONE_FIXED_WINDOW_BYTES_ONLY"&&go.window===request.window&&go.producer_run===p.producer_run&&go.producer_head===p.source_head&&eq(go.complete_bare_input,plainPin(request.bare_input))&&eq(go.complete_host_source_pins,hostSourcePins)&&eq(go.fixed_profile,B.fixedProfile),"whole Root authorization binds exact actual input and sources");
 const startRaw=await IO.read(request.start);sameId(startRaw,request.start);const start=parse(startRaw);
 need(start.schema==="heptatorch.public.tensor3908.two-window-durable-start.v1"&&start.status==="START"&&start.window===request.window&&start.producer_run===p.producer_run&&start.producer_job===p.jobs[request.window].id&&start.producer_head===p.source_head&&eq(start.complete_bare_input,plainPin(request.bare_input))&&eq(start.root_go,plainPin(request.root_go))&&start.root_go_publication===request.root_go_publication&&start.single_call_only===true&&start.actual_native_or_Torch_execution===false,"complete durable START and real Root GO publication");
 const output=[],base={schema:"heptatorch.public.tensor3908.two-window-host-execution.v1",window:request.window,producer_run:p.producer_run,producer_head:p.source_head,complete_bare_input:plainPin(request.bare_input),Root_GO:plainPin(request.root_go),Root_GO_publication:request.root_go_publication,START:plainPin(request.start),complete_host_source_pins:hostSourcePins};
 store(key,{...base,status:"STARTED",complete_output:[]});
 async function save(path,raw){need(typeof path==="string"&&path.length>0&&typeof raw==="string","whole typed output");const pin=await IO.publish(raw,"tensor3908/window-"+request.window+"/"+path);sameId(raw,pin);const row={path,...pin};output.push(row);store(key,{...base,status:"STARTED",complete_output:output.slice()});return pin;}
 try{
  const official={};for(const name of ["run","jobs","artifacts","log"]){official[name]=await IO.read(bare.official_pins[name]);sameId(official[name],bare.official_pins[name]);}
  const result=await receive({window:request.window,official,official_pins:bare.official_pins},deps,{save});
  const resultRaw=JSON.stringify(result,null,2)+"\n",resultPin=await save("complete-window-receipt.json",resultRaw);
  const snapshot=IO.snapshot(),ioPin=await save("complete-IO-before-terminal.json",JSON.stringify(snapshot,null,2)+"\n");
  const terminal={...base,status:"PASS_COMPLETE_FIXED_WINDOW_ORIGINAL_BYTES_ONLY",complete_window_receipt:resultPin,complete_IO_before_terminal:ioPin,complete_outputs_before_terminal:output.slice(),original_failure_reclassified:false,whole_ZIP_reassembled:false,host_ZIP_members_decoded:false,native_or_Torch_executed:false,public_tensor_qualified:false};
  const terminalPin=await save("terminal.json",JSON.stringify(terminal,null,2)+"\n");
  const finalIO=IO.snapshot(),finalIOPin=await save("complete-IO-through-terminal-readback.json",JSON.stringify(finalIO,null,2)+"\n");
  const outer={...terminal,terminal:terminalPin,complete_IO_through_terminal_readback:finalIOPin,complete_output:output.slice(),no_automatic_retry:true};
  const outerPin=await save("outer.json",JSON.stringify(outer,null,2)+"\n");
  const closed={...base,status:"PASS",terminal:terminalPin,outer:outerPin,complete_output:output.slice(),complete_final_IO:IO.snapshot()};store(key,closed);return closed;
 }catch(error){
  const failure={...base,status:"FAIL_OR_UNKNOWN_STOP_NO_RETRY",complete_error:{name:error?.name||"Error",message:String(error?.message??error),stack:typeof error?.stack==="string"?error.stack:null},complete_output:output.slice(),complete_IO:IO.snapshot(),original_failure_reclassified:false,host_ZIP_members_decoded:false,native_or_Torch_executed:false,public_tensor_qualified:false};
  const failureRaw=JSON.stringify(failure,null,2)+"\n";store(key,{...failure,complete_failure_raw:failureRaw});
  try{const pin=await IO.publish(failureRaw,"tensor3908/window-"+request.window+"/complete-failure.json");sameId(failureRaw,pin);store(key,{...failure,complete_failure:pin,complete_failure_raw:null,complete_final_IO:IO.snapshot()});}
  catch(publicationError){store(key,{...failure,complete_failure_raw:failureRaw,complete_failure_publication_error:{message:String(publicationError),stack:publicationError?.stack??null},complete_final_IO:IO.snapshot()});}
  throw error;
 }
}
return{pending,execute};
}
