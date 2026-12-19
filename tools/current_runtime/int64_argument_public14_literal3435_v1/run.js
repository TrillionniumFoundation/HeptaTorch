async function runInt64Public14LiteralOwner(input){
"use strict";
const identity=new Function(input.identity_program)().identity;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error("Int64 public14: "+m);};
const zero=new Uint8Array(0),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
const unhex=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"payload hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));};
const q=(b,at)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=b.length,"whole word read");let n=0n;for(let i=7;i>=0;i--)n=n*256n+BigInt(b[at+i]);return n;};
const put=(b,at,value)=>{let n=BigInt(value);need(n>=0n&&n<(1n<<64n)&&at>=0&&at+8<=b.length,"whole word write");for(let i=0;i<8;i++){b[at+i]=Number(n&255n);n>>=8n;}};
const expected={"source":{"bytes":11276410,"sha256":"3fde9c0e479cd05307b0ee11f3d1242be93853f83237053b8741f80544858d7e"},"owner_source":{"bytes":19708,"sha256":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},"owner_interpreter":{"bytes":13637,"sha256":"8372910cb9a6fc1f2faa95bc37a596f94c83eafe84510a68ee0fcf8f547706c8"},"core_engine":{"bytes":7993,"sha256":"9a9237cd7d69b5d92a6d0a1e8016bb6d2be1c2cb66e89b59753a8a906749688e"},"capture":{"bytes":6145,"sha256":"6b45464b2dc63e158fcd5484cce47a389f51412482326d1cd9f9e0e5d8ffc9d2"},"empty_reader":{"bytes":6990,"sha256":"5d02a5e6925b105da421dc359062a24dc8137d61fdb7aed74578f9a934255de5"},"byte_delta":{"bytes":1295,"sha256":"bfcbbb37b9cfddea87b9f79a1fc0bfe8985f1f57e3c0fba878ac16182a7e2bb6"},"source_parser":{"bytes":8296,"sha256":"e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"},"identity_program":{"bytes":2494,"sha256":"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"},"plan_raw":{"bytes":153304,"sha256":"faa025ac5b396655f4617aa906aa8daf7bbe1e6be547dd3ae77c444234a7ec8f"}};

const states={},frames=[],observations=[],completed=[],external=[],viewAliases=[];
let engine=null,state=null,stage="preflight",activeCase=null,lastCommitted=null,delta=null,capture=null,empty=null;
function retain(raw,role){const p=identity(raw);if(!states[p.sha256])states[p.sha256]={identity:p,roles:[role],complete_delta_from_empty:delta(zero,raw,identity)};else{need(same(states[p.sha256].identity,p),"whole state identity");if(!states[p.sha256].roles.includes(role))states[p.sha256].roles.push(role);}return p;}
function report(status,error=null){return{
 schema:"heptatorch.int64-current3435.public14-literal-Owner-source.v1",status,source:expected.source,Owner_source:expected.owner_source,complete_input_identities:expected,stage,active_case:activeCase,first_failure:error,
 completed_cases:completed,complete_public_frames:frames,complete_Tensor_observations:observations,complete_Owner_states:states,complete_normal_view_aliases:viewAliases,complete_external_calls:external,
 complete_literal_Owner_instruction_mapping:engine?engine.complete_instruction_mapping:[],complete_literal_Owner_trace:engine?engine.trace:[],literal_Owner_statistics:engine?engine.statistics:null,
 complete_Owner_coverage:engine?Object.fromEntries(Object.entries(engine.coverage).map(([k,v])=>[k,[...v].sort()])):{},
 complete_tracked_core_coverage:engine?Object.fromEntries(Object.entries(engine.core.coverage).map(([k,v])=>[k,v instanceof Set?[...v].sort():v])):{},last_committed:lastCommitted,
 counts:{cases_completed:completed.length,public_frames:frames.length,refusal_frames:frames.filter(r=>r.status!=="0").length,observations:observations.length,whole_states:Object.keys(states).length},
 HIA_source_interpreted:!!engine&&engine.trace.some(e=>e.kind==="instruction"),Python_executed:false,native_executed:false,Torch_executed:false,owner_injected:false,manual_commit_or_retry_logic:false,
 original_mathematical_expectations_changed:false,original_case_plan_commands_changed:false,qualification:"FINITE_SOURCE_REGRESSION_ONLY",
 scope:"Original normal public commands on exact HIA source and original literal19-import Owner. Original numeric engine and limits. All14 Tensor fields, complete query/read bytes, raw descriptors, typed rows and whole Owner states. No native or Torch execution."
};}

try{
 for(const[k,p]of Object.entries(expected))need(typeof input[k]==="string"&&same(identity(input[k]),p),"whole fixed input "+k);
 const plan=JSON.parse(input.plan_raw);need(plan.rows.length===14&&plan.rows.reduce((n,r)=>n+r.planned_events.length,0)===245,"original14/245 population");
 need(plan.rows.filter(r=>r.fixture.expected_status===0).length===9&&plan.rows.filter(r=>r.fixture.expected_status!==0).length===5,"original9/5 population");
 const primitives=new Function(input.source_parser+";return makeRetainProductionReviewPrimitives;")()(identity),parsed=primitives.strictSource(input.source);
 need(parsed.functions===3435,"complete exact source census");
 const declarations=[...input.owner_source.matchAll(/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) external\(\)$/gm)];
 need(declarations.length===19,"literal original19 imports");
 for(const d of declarations){const signature=[d[2]?d[2].split(",").map(x=>x.split(":")[1]):[],d[3]?d[3].split(","):[],d[4]?d[4].split(",").sort():[]];need(same(signature,parsed.signatures[d[1]]),"whole import ABI "+d[1]);}
 delta=new Function("return ("+input.byte_delta+");")();capture=new Function("return ("+input.capture+");")();empty=new Function("return ("+input.empty_reader+");")();
 const make=new Function("return ("+input.owner_interpreter+");")(),tracked=parsed.order.filter(n=>/ranknmm_restore_v1_|i64|^entry$|^so_audit$/.test(n));
 engine=make({owner_source:input.owner_source,core_definitions:parsed.definitions,core_engine_code:input.core_engine,identity,tracked_core:tracked,on_external:e=>{
  const row={stage,phase:e.phase,target:e.target,site:e.site,event:e.event.event_index};
  if(e.phase==="after"){row.returned=e.returned.map(v=>typeof v==="bigint"?String(v):v);row.source_instructions=e.event.core_source_instructions;}external.push(row);
 }});
 state=engine.empty_owner();lastCommitted=retain(engine.raw(state),"initial-actual-empty-Owner");
 for(let caseIndex=0;caseIndex<plan.rows.length;caseIndex++){
  const item=plan.rows[caseIndex],bindings={},queryCaptures={},initial={};activeCase=item.name;
  const beginFrame=frames.length,beginObservation=observations.length;
  function observe(symbol,label,spec){
   need(Object.hasOwn(bindings,symbol),"live actual binding "+symbol);const c=capture(engine.raw(state),bindings[symbol],0);
   const actual={dtype:c.dtype,element_size:c.width,shape:c.shape,strides:c.strides,numel:Number(c.numel),storage_bytes:c.physical_hex.length/2,storage_offset:Number(c.offset_bytes)/c.width,version:Number(c.complete_Version_row[2]),requires_grad:c.requires_grad==="1",is_leaf:c.requires_grad==="0",is_view:BigInt(c.complete_descriptor_words[51])===1n,retains_grad:c.retained_enabled===1,logical_hex:c.logical_hex,storage_hex:c.physical_hex};
   need(c.requires_grad==="0","unchanged fixture has no gradient history");need(spec&&Object.keys(spec).length===14,"complete14 expected fields");
   for(const key of Object.keys(spec))need(same(actual[key],spec[key]),"original field "+item.name+"/"+label+"/"+key);
   observations.push({case:item.name,label,symbol,actual,expected:spec,complete_capture:c,Owner:identity(engine.raw(state))});
   if(symbol==="a"||symbol==="b"){const now={descriptor:c.complete_descriptor_words,Tensor:c.complete_tensor_row,Storage:c.complete_storage_row,Version:c.complete_Version_row,geometry:c.geometry};
    if(!initial[symbol])initial[symbol]=now;else need(same(now,initial[symbol]),"whole input descriptor/typed/storage/Version/geometry unchanged "+symbol);
   }
   return c;
  }

  for(const event of item.planned_events){
   stage=item.name+"/"+event.label;need(event.ordinal===frames.length-beginFrame&&event.words.length===8,"original event order");
   const payloads=[],words=event.words.map(w=>{
    if(typeof w==="number"){need(Number.isSafeInteger(w)&&w>=0,"exact numeric word");return BigInt(w);}
    need(w&&typeof w==="object","one wire binding");
    if(Object.hasOwn(w,"handle")){need(Object.keys(w).length===1&&Object.hasOwn(bindings,w.handle),"actual public handle");return BigInt(bindings[w.handle]);}
    need(Object.keys(w).length===2&&typeof w.payload==="string"&&typeof w.hex==="string","complete explicit payload");
    const bytes=unhex(w.hex),offset=96+payloads.reduce((s,b)=>s+b.length,0);payloads.push(bytes);return BigInt(offset);
   });
   const request=new Uint8Array(96+payloads.reduce((s,b)=>s+b.length,0));
   [3688527548797375560n,1n,BigInt(request.length),0n,...words].forEach((w,i)=>put(request,i*8,w));
   let payloadAt=96;for(const raw of payloads){request.set(raw,payloadAt);payloadAt+=raw.length;}
   const before=retain(engine.raw(state),stage+":before"),output=new Uint8Array(1<<20),traceStart=engine.trace.length,externalStart=external.length;
   const executed=engine.run_step(request,output,state);state=executed.state;
   const returned=Number(executed.returned);need(Number.isSafeInteger(returned)&&returned>=32&&returned<=output.length,"whole actual response");
   const response=output.slice(0,returned),status=q(response,24),after=retain(engine.raw(state),stage+":after");lastCommitted=after;
   const frame={case:item.name,case_ordinal:caseIndex,event_ordinal:event.ordinal,label:event.label,original_event:event,actual_wire_words:words.map(String),request:identity(request),request_hex:hex(request),response:identity(response),response_hex:hex(response),returned:String(executed.returned),status:String(status),value:status===0n&&returned>=64?String(q(response,48)):null,before,after,trace_start:traceStart,trace_end:engine.trace.length,external_start:externalStart,external_end:external.length,owner_source_instructions:executed.owner_source_instructions,core_source_instructions:executed.external_source_instructions};
   frames.push(frame);need(status===BigInt(event.expected_status),"original status "+stage+" actual="+status+" expected="+event.expected_status);
   need(q(engine.raw(state),0)===0n,"committed header error clear");
   if(event.expect_owner_unchanged||status!==0n)need(same(before,after),"whole Owner atomic/read-only equality "+stage);
   if(event.expected_value!==undefined)need(frame.value===event.expected_value,"original result value "+stage);
   if(event.bind_return){need(status===0n&&frame.value!==null&&!Object.hasOwn(bindings,event.bind_return),"new actual binding");bindings[event.bind_return]=frame.value;}
   if(event.label.startsWith("view:")){
    const sourceName=event.words[3].handle,base=capture(engine.raw(state),bindings[sourceName],0),view=capture(engine.raw(state),bindings[event.bind_return],0);
    need(base.complete_descriptor_words[27]===view.complete_descriptor_words[27]&&base.complete_descriptor_words[28]===view.complete_descriptor_words[28]&&base.physical_hex===view.physical_hex&&view.complete_expected_public_query[11]===bindings[sourceName],"view shares actual Storage/Version/physical bytes and exact public base handle");
    viewAliases.push({case:item.name,source:sourceName,view:event.bind_return,complete_base:base,complete_view:view});
   }
   const m=/^(before|after|output|after-input-release):(a|b|result):(query|read)$/.exec(event.label);
   if(m){
    const spec=m[2]==="result"?item.independent_reference.tensor:item.input_observations[m[2]],c=observe(m[2],event.label,spec);
    if(m[3]==="query"){need(response.length>=64&&(response.length-64)%8===0,"whole query words");const actualWords=Array.from({length:(response.length-64)/8},(_,i)=>String(q(response,64+8*i)));
     need(response.length===64+8*c.complete_expected_public_query.length&&same(actualWords,c.complete_expected_public_query),"entire query words "+stage);queryCaptures[m[1]+":"+m[2]]=c;
    }else{need(response.length===64+c.logical_hex.length/2&&hex(response.slice(64))===c.logical_hex,"whole public read bits "+stage);need(queryCaptures[m[1]+":"+m[2]],"matching preceding query");}
   }
   if(event.release_public_handle){need(Object.hasOwn(bindings,event.release_public_handle),"release live handle");delete bindings[event.release_public_handle];}
   if(input.on_progress&&frames.length%8===0){input.on_progress({stage,public_frames:frames.length,cases_completed:completed.length,refusals:frames.filter(r=>r.status!=="0").length});await new Promise(resolve=>setTimeout(resolve,0));}
  }

  need(Object.keys(bindings).length===0,"every public binding released");
  const final=empty(engine.raw(state),[]),pin=retain(engine.raw(state),item.name+":complete-empty-Owner");
  completed.push({name:item.name,original_ordinal:item.original_case_ordinal,expected_status:item.fixture.expected_status,public_frames:frames.length-beginFrame,observations:observations.length-beginObservation,complete_final_empty_Owner:final,final_Owner:pin,all_original_events_completed:true});
  if(input.on_progress)input.on_progress({stage:item.name,case_completed:true,cases_completed:completed.length,public_frames:frames.length});
  if(input.on_checkpoint&&[3,7,13].includes(caseIndex))await input.on_checkpoint(report("PARTIAL_EXACT_ORIGINAL_PUBLIC_CASES_COMPLETED"));
 }
 need(frames.length===245&&completed.length===14&&frames.filter(r=>r.status!=="0").length===5,"whole original population completed");
 stage="final-original-close";engine.close(state);state=null;need(engine.statistics.current_live_bytes===0,"original close consumes all state");
 const result=report("PASS_FINITE_ORIGINAL_INT64_PUBLIC14_LITERAL_OWNER_SOURCE");result.final_original_close_passed=true;return result;
}catch(error){
 const failure={name:error.name,message:error.message,stack:error.stack};
 if(engine&&state){try{lastCommitted=retain(engine.raw(state),stage+":failure-whole-committed-state");}catch(e){failure.state_capture_error=String(e);}}
 return report("FAIL_FINITE_ORIGINAL_INT64_PUBLIC14_LITERAL_OWNER_SOURCE",failure);
}
}
