async function reviewFixed1071ReadFailureCapture(before,after,executor,U,gitBlob){
"use strict";
const checks=[],controls=[],need=(v,s)=>{if(!v)throw Error("read-capture control: "+s);checks.push(s);},pin=raw=>({blob_sha:gitBlob(raw),...U.identity(raw),complete_remote_readback_verified:true});
const oldFactory=new Function(before+";return createMain3908Fixed1071BoundedPublication;")(),newFactory=new Function(after+";return createMain3908Fixed1071BoundedPublication;")();
function setup(factory,response,error,git){
 const state=new Map(),saved=[];let fetches=0,creates=0;
 const tools={async mcp__codex_apps__github_fetch_blob(a){fetches++;need(a.repository_full_name==="TrillionniumFoundation/HeptaTorch","fixed repository");if(error)throw error;return response;},async mcp__codex_apps__github_create_blob(){creates++;throw Error("real mutation forbidden");}};
 const Original={gitBlobSha:git||gitBlob,async publish(raw,label){saved.push({raw,label});return pin(raw);}};
 return {p:factory(U,null,tools,k=>state.get(k),(k,v)=>state.set(k,v),Original),get:()=>({fetches,creates,saved})};
}
for(const raw of ["","ASCII whole bytes\n","\u03b8\u4e2d\ud83d\ude00\n"]){
 const response={isError:false,content:[{type:"text",text:raw}],structuredContent:{content:raw}},a=setup(oldFactory,response),b=setup(newFactory,response),p=pin(raw);
 need(await a.p.read(p)===raw&&await b.p.read(p)===raw,"whole valid byte result "+p.bytes);
 need(JSON.stringify(a.p.snapshot())===JSON.stringify(b.p.snapshot()),"successful journal unchanged "+p.bytes);
 need(a.get().fetches===1&&b.get().fetches===1&&a.get().creates===0&&b.get().creates===0,"one read zero writes "+p.bytes);
 controls.push({explicit_non_native:true,kind:"valid",pin:p,complete_journal:b.p.snapshot()});
}
const target=pin("expected content\n"),bad=[
 {name:"tool-error",response:{isError:true,content:[{type:"text",text:"EXPLICIT_NONNATIVE_TOOL_ERROR"}],structuredContent:{control:"missing"}}},
 {name:"null-content",response:{isError:false,content:[{type:"text",text:"EXPLICIT_NONNATIVE_NULL_BODY"}],structuredContent:{content:null}}},
 {name:"SHA-length",response:{isError:false,content:[{type:"text",text:"changed"}],structuredContent:{content:"changed"}}},
 {name:"Git-identity",response:{isError:false,structuredContent:{content:"expected content\n"}},git:()=>"0".repeat(40)}
];
for(const c of bad){
 const a=setup(oldFactory,c.response,null,c.git),b=setup(newFactory,c.response,null,c.git);let ea,eb;
 try{await a.p.read(target);}catch(e){ea=String(e);}try{await b.p.read(target);}catch(e){eb=String(e);}
 need(typeof ea==="string"&&ea===eb,"original refusal preserved "+c.name);
 const rows=b.p.snapshot();need(rows.length===1&&rows[0].status==="FAILED_READBACK"&&rows[0].error===eb,"explicit read failure "+c.name);
 need(JSON.stringify(rows[0].complete_tool_response)===JSON.stringify(c.response),"entire tool response retained "+c.name);
 need(b.get().fetches===1&&b.get().creates===0&&b.get().saved.length===0,"no retry or mutation "+c.name);
 rows[0].complete_tool_response.detached_control=true;need(!b.p.snapshot()[0].complete_tool_response.detached_control,"snapshot detached "+c.name);
 controls.push({explicit_non_native:true,kind:c.name,original_error:ea,current_error:eb,complete_original_tool_response:c.response,complete_current_journal:b.p.snapshot()});
}
const error=new Error("EXPLICIT_NONNATIVE_TOOL_THROW"),a=setup(oldFactory,null,error),b=setup(newFactory,null,error);let ea,eb;
try{await a.p.read(target);}catch(e){ea=e;}try{await b.p.read(target);}catch(e){eb=e;}
need(ea===error&&eb===error,"exact thrown tool error preserved");need(JSON.stringify(a.p.snapshot())===JSON.stringify(b.p.snapshot()),"no-response tool-throw journal unchanged");
const badPin={...target,bytes:16777217},x=setup(oldFactory,null),y=setup(newFactory,null);let ex,ey;
try{await x.p.read(badPin);}catch(e){ex=String(e);}try{await y.p.read(badPin);}catch(e){ey=String(e);}
need(ex===ey&&ey==="Error: fixed1071 bounded publication: fixed whole bounded blob","original16MiB bound unchanged");need(x.get().fetches===0&&y.get().fetches===0&&y.p.snapshot().length===0,"invalid pin rejected before I/O");
const matchingFlag={isError:true,structuredContent:{content:"expected content\n"}},f=setup(oldFactory,matchingFlag),g=setup(newFactory,matchingFlag);
need(await f.p.read(target)===await g.p.read(target)&&JSON.stringify(f.p.snapshot())===JSON.stringify(g.p.snapshot()),"original complete-body predicate unchanged independent of unrelated tool flag");
need(before.slice(before.indexOf("async function publish("))===after.slice(after.indexOf("async function publish(")),"entire publication and unknown-outcome code unchanged");
const official={run:"run\n",jobs:"jobs\n",artifacts:"artifacts\n",log:"log\n"},pins=Object.fromEntries(Object.entries(official).map(([k,r])=>[k,pin(r)]));
const host=pin("EXPLICIT_NONNATIVE_PROFILE\n"),input={window:1,complete_official_pins:pins,prior_part_receipt_pins:{},complete_host_profile:host};
const start=JSON.stringify({schema:"heptatorch.main3908.fixed1071.actual-window-START.v1",status:"START",window:1,actual_run:50555634386,complete_input_identity:U.identity(JSON.stringify(input)+"\n"),complete_host_profile:host,one_original_decoding_attempt_only:true,originalZIP_received_again:false,native_or_Torch_executed:false})+"\n";input.execution_start=pin(start);
const payloads=new Map([[input.execution_start.blob_sha,start],...Object.entries(official).map(([k,r])=>[pins[k].blob_sha,r])]),failureResponse={isError:true,content:[{type:"text",text:"EXPLICIT_NONNATIVE_EXECUTOR_RESPONSE"}],structuredContent:{error:"complete original body absent"}};
const state=new Map(),saved=[];let reads=0,decodes=0,finalizes=0;
const tools={async mcp__codex_apps__github_fetch_blob(q){reads++;if(q.blob_sha===pins.run.blob_sha)return failureResponse;need(payloads.has(q.blob_sha),"fixed synthetic metadata request");return {isError:false,structuredContent:{content:payloads.get(q.blob_sha)}};}};
const original={gitBlobSha:gitBlob,async publish(raw,label){saved.push({raw,label});return pin(raw);}};
const publisher=newFactory(U,null,tools,k=>state.get(k),(k,v)=>state.set(k,v),original);
const Plan={equal:(a,b)=>JSON.stringify(a)===JSON.stringify(b),data:()=>({plan:{complete_windows:[null,{file_ordinals:[]}],complete_files:[]},pins:{plan:{bytes:1,sha256:"0".repeat(64)}}})},Window={async receiveWindow(){decodes++;throw Error("synthetic decoder forbidden");},async finalizeFile(){finalizes++;throw Error("synthetic raw finalization forbidden");}};
const E=new Function(executor+";return createMain3908Fixed1071ActualExecutor;")()(U,s=>({value:JSON.parse(s)}),Plan,Window,publisher,k=>state.get(k),(k,v)=>state.set(k,v));
const failure=await E.runWindow({},input,{execute_actual_window_bytes:true});
need(failure.status==="FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"&&failure.window===1,"unmodified executor preserves original failure");
need(reads===5&&decodes===0&&finalizes===0&&saved.length===1,"five synthetic reads and one mock failure save; decoder never invoked");
const event=failure.complete_IO_before_failure_export.find(z=>z.pin?.blob_sha===pins.run.blob_sha),persisted=JSON.parse(saved[0].raw),persistedEvent=persisted.complete_IO_before_failure_export.find(z=>z.pin?.blob_sha===pins.run.blob_sha);
need(event?.status==="FAILED_READBACK"&&JSON.stringify(event.complete_tool_response)===JSON.stringify(failureResponse),"entire response reaches executor failure snapshot");
need(persisted.status===failure.status&&JSON.stringify(persistedEvent.complete_tool_response)===JSON.stringify(failureResponse),"entire response reaches unmodified failure-publication payload");
need(failure.no_decoder_or_mutation_retried===true&&failure.originalZIP_or_TAR_redecoded===false&&failure.native_or_Torch_executed===false,"original failure boundaries retained");
controls.push({explicit_non_native:true,kind:"existing_executor_failure_publication",synthetic_read_calls:reads,mock_failure_publications:saved.length,decoder_calls:decodes,finalizer_calls:finalizes,complete_returned_failure:failure,complete_saved_failure_payload:saved[0],actual_Git_requests:0,actual_Git_writes:0,actual_original_window_started:false});
return {schema:"heptatorch.main3908.fixed1071.read-response-capture-controls.v1",status:"PASS_FINITE_FAILURE_RESPONSE_PRESERVATION_AND_UNCHANGED_EXPORT_ONLY",before:U.identity(before),after:U.identity(after),executor:U.identity(executor),checks:checks.length,complete_checks:checks,complete_controls:controls,complete_synthetic_runtime_stacks_retained:true,whole_control_runtime_stack_byte_stability_claimed:false,actual_Git_requests:0,actual_Git_writes:0,actual_original_windows:0,actual_native_or_Torch_executed:false,original_failure_reclassified:false};
}