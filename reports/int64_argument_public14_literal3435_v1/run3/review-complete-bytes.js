async function reviewInt64Public14CompleteBytes(result,planRaw,captureCode,emptyCode,identity,onProgress){
 "use strict";
 let assertions=0;const need=(v,m)=>{assertions++;if(!v)throw Error("Int64 complete byte receipt: "+m);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const unhex=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"complete hex");return Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16));};
 const word=(b,at)=>{need(at>=0&&at+8<=b.length,"whole u64");let n=0n;for(let i=7;i>=0;i--)n=n*256n+BigInt(b[at+i]);return n;};
 const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 need(same(identity(planRaw),{bytes:153304,sha256:"faa025ac5b396655f4617aa906aa8daf7bbe1e6be547dd3ae77c444234a7ec8f"}),"whole unchanged original14 plan");
 need(same(identity(captureCode),{bytes:6145,sha256:"1323b3a5719c21bc1a0c89942720487f30ea4dc5bc158b1e58b039078777d8d2"}),"whole corrected capture");
 need(same(identity(emptyCode),{bytes:6990,sha256:"5d02a5e6925b105da421dc359062a24dc8137d61fdb7aed74578f9a934255de5"}),"whole original empty Owner reader");
 const plan=JSON.parse(planRaw),capture=new Function("return ("+captureCode+");")(),empty=new Function("return ("+emptyCode+");")();
 need(result.status==="PASS_FINITE_ORIGINAL_INT64_PUBLIC14_LITERAL_OWNER_SOURCE"&&result.first_failure===null,"actual completed pass");
 need(same(result.source,{bytes:11276410,sha256:"3fde9c0e479cd05307b0ee11f3d1242be93853f83237053b8741f80544858d7e"}),"exact whole source");
 need(same(result.counts,{cases_completed:14,public_frames:245,refusal_frames:5,observations:148,whole_states:79}),"whole population");
 need(result.HIA_source_interpreted===true&&result.final_original_close_passed===true&&result.literal_Owner_statistics.current_live_bytes===0,"actual source interpretation and final original close");
 for(const k of ["Python_executed","native_executed","Torch_executed","owner_injected","manual_commit_or_retry_logic","original_mathematical_expectations_changed","original_case_plan_commands_changed"])need(result[k]===false,"exact execution scope "+k);
 const frames=result.complete_public_frames,observations=result.complete_Tensor_observations,states=result.complete_Owner_states;
 need(frames.length===245&&observations.length===148&&Object.keys(states).length===79&&result.completed_cases.length===14,"all complete result arrays");
 const bound=new Set(),cases=[],frameByKey=new Map();let at=0;
 for(const row of plan.rows){
  const bindings={},start=at;
  for(const event of row.planned_events){
   const f=frames[at++];need(f.case===row.name&&f.event_ordinal===event.ordinal&&same(f.original_event,event),"exact original case/event order");
   const request=unhex(f.request_hex),response=unhex(f.response_hex);
   need(same(identity(request),f.request)&&same(identity(response),f.response)&&response.length===Number(f.returned),"whole request response identities");
   need(request.length>=96&&word(request,0)===3688527548797375560n&&word(request,8)===1n&&word(request,16)===BigInt(request.length)&&word(request,24)===0n,"complete original public request envelope");
   let payloadAt=96;
   for(let i=0;i<8;i++){const w=event.words[i],actual=word(request,32+8*i);need(String(actual)===f.actual_wire_words[i],"whole wire word record");
    if(typeof w==="number")need(actual===BigInt(w),"unchanged literal public command word");
    else if(Object.hasOwn(w,"handle"))need(Object.hasOwn(bindings,w.handle)&&String(actual)===bindings[w.handle],"actual prior public binding");
    else{const payload=unhex(w.hex);need(actual===BigInt(payloadAt)&&hex(request.slice(payloadAt,payloadAt+payload.length))===w.hex,"whole original explicit payload");payloadAt+=payload.length;}
   }
   need(payloadAt===request.length,"no omitted or extra public request bytes");
   need(word(response,24)===BigInt(event.expected_status)&&String(event.expected_status)===f.status,"whole original expected public status");
   if(f.status==="0")need(f.value===String(word(response,48)),"actual returned value");
   else need(f.value===null,"refusal has no fabricated return token");
   if(event.expected_value!==undefined)need(f.value===event.expected_value,"original explicit result value");
   if(event.expect_owner_unchanged||f.status!=="0")need(same(f.before,f.after),"read or refusal whole Owner atomicity");
   for(const pin of [f.before,f.after]){need(states[pin.sha256]&&same(states[pin.sha256].identity,pin),"complete actual Owner exists");bound.add(pin.sha256);}
   if(event.bind_return){need(!Object.hasOwn(bindings,event.bind_return)&&f.status==="0","one new successful binding");bindings[event.bind_return]=f.value;}
   if(event.release_public_handle){need(Object.hasOwn(bindings,event.release_public_handle),"release existing binding");delete bindings[event.release_public_handle];}
   const key=f.case+"/"+f.label;need(!frameByKey.has(key),"unique normal public frame label");frameByKey.set(key,f);
  }
  need(Object.keys(bindings).length===0,"all original public handles released");
  cases.push({name:row.name,public_frames:at-start,expected_status:row.fixture.expected_status});
 }

 need(at===frames.length&&frames.filter(f=>f.status!=="0").length===5,"complete public frame and refusal populations");
 const observedByState=new Map(),finalByState=new Map(),aliasesByState=new Map(),planByName=new Map(plan.rows.map(x=>[x.name,x]));
 const add=(m,k,v)=>{if(!m.has(k))m.set(k,[]);m.get(k).push(v);};
 for(const o of observations){const f=frameByKey.get(o.case+"/"+o.label);need(f&&same(f.after,o.Owner)&&f.status==="0","observation bound to exact successful public frame");need(o.symbol===f.original_event.words[3].handle,"observation bound to original public handle");need(o.complete_capture.handle===f.actual_wire_words[3],"capture uses actual public handle");add(observedByState,o.Owner.sha256,o);}
 for(let i=0;i<result.completed_cases.length;i++){const c=result.completed_cases[i],p=plan.rows[i];need(c.name===p.name&&c.original_ordinal===p.original_case_ordinal&&c.expected_status===p.fixture.expected_status&&c.all_original_events_completed===true,"exact complete original case");need(c.public_frames===p.planned_events.length&&c.observations===observations.filter(o=>o.case===c.name).length,"complete case counts");const f=frameByKey.get(c.name+"/owner-audit");need(f&&same(f.after,c.final_Owner),"original final audit Owner binding");add(finalByState,c.final_Owner.sha256,c);}
 for(const a of result.complete_normal_view_aliases){const f=frames.find(f=>f.case===a.case&&f.label.startsWith("view:")&&f.original_event.bind_return===a.view);need(f&&f.original_event.words[3].handle===a.source&&f.actual_wire_words[3]===a.complete_base.handle&&f.value===a.complete_view.handle,"whole normal view alias actual public frame");add(aliasesByState,f.after.sha256,a);}
 let seenObservations=0,seenCases=0,seenAliases=0,totalBytes=0;const stateReceipts=[],initialInputs=new Map();
 for(const [sha,s]of Object.entries(states)){
  const d=s.complete_delta_from_empty;
  need(s.identity.sha256===sha&&same(d.base,{bytes:0,sha256:"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"})&&same(d.result,s.identity),"whole zero-baseline state identity");
  need(Number.isSafeInteger(d.result_length)&&d.result_length>=0&&d.result_length===s.identity.bytes&&d.full_bytes_compared===d.result_length,"all Owner bytes represented");
  need(d.base_normalization==="truncate or extend with zero bytes to result_length before applying every recorded difference"&&d.truncated_base_tail_hex==="","exact complete zero-baseline delta semantics");
  const raw=new Uint8Array(d.result_length);let end=0;
  for(const diff of d.complete_byte_differences){const before=unhex(diff.before_hex),after=unhex(diff.after_hex);need(Number.isSafeInteger(diff.offset)&&diff.offset>=end&&after.length>0&&diff.offset+after.length<=raw.length&&before.length===after.length,"ordered entire delta extent");need(before.every(x=>x===0),"exact original zero baseline");raw.set(after,diff.offset);end=diff.offset+after.length;}
  need(same(identity(raw),s.identity)&&bound.has(sha),"whole reconstructed actual Owner sha256 and public binding");
  if(raw.length)need(word(raw,0)===0n,"committed Owner error header clear");
  for(const o of observedByState.get(sha)||[]){
   const c=capture(raw,BigInt(o.complete_capture.handle),0);need(same(c,o.complete_capture),"entire capture from actual complete Owner");
   const spec=o.symbol==="result"?planByName.get(o.case).independent_reference.tensor:planByName.get(o.case).input_observations[o.symbol];
   const actual={dtype:c.dtype,element_size:c.width,shape:c.shape,strides:c.strides,numel:Number(c.numel),storage_bytes:c.physical_hex.length/2,storage_offset:Number(c.offset_bytes)/c.width,version:Number(c.complete_Version_row[2]),requires_grad:c.requires_grad==="1",is_leaf:c.requires_grad==="0",is_view:BigInt(c.complete_descriptor_words[51])===1n,retains_grad:c.retained_enabled===1,logical_hex:c.logical_hex,storage_hex:c.physical_hex};
   need(c.requires_grad==="0"&&Object.keys(spec).length===14&&same(o.expected,spec)&&same(o.actual,actual),"unchanged complete mathematical observation");
   for(const key of Object.keys(spec))need(same(actual[key],spec[key]),"original expected Tensor field "+o.case+"/"+o.label+"/"+key);
   const f=frameByKey.get(o.case+"/"+o.label),response=unhex(f.response_hex);
   if(o.label.endsWith(":query")){need(response.length===64+8*c.complete_expected_public_query.length,"entire actual query length");for(let i=0;i<c.complete_expected_public_query.length;i++)need(String(word(response,64+8*i))===c.complete_expected_public_query[i],"every exact public query word");}
   else need(o.label.endsWith(":read")&&response.length===64+c.logical_hex.length/2&&hex(response.slice(64))===c.logical_hex,"whole actual logical read bytes");
   if(o.symbol==="a"||o.symbol==="b"){const key=o.case+"/"+o.symbol,now={descriptor:c.complete_descriptor_words,Tensor:c.complete_tensor_row,Storage:c.complete_storage_row,Version:c.complete_Version_row,geometry:c.geometry};if(initialInputs.has(key))need(same(initialInputs.get(key),now),"complete unchanged original input state");else initialInputs.set(key,now);}
   seenObservations++;
  }
  for(const a of aliasesByState.get(sha)||[]){const base=capture(raw,BigInt(a.complete_base.handle),0),view=capture(raw,BigInt(a.complete_view.handle),0);need(same(base,a.complete_base)&&same(view,a.complete_view),"both complete normal view captures");need(base.complete_descriptor_words[27]===view.complete_descriptor_words[27]&&base.complete_descriptor_words[28]===view.complete_descriptor_words[28]&&base.physical_hex===view.physical_hex&&view.complete_expected_public_query[11]===base.handle,"exact normal view shared Storage Version physical bytes and base handle");seenAliases++;}
  for(const c of finalByState.get(sha)||[]){need(same(empty(raw,[]),c.complete_final_empty_Owner),"original whole empty Owner reader exact result");seenCases++;}
  totalBytes+=raw.length;stateReceipts.push({identity:s.identity,complete_differences:d.complete_byte_differences.length,observations:(observedByState.get(sha)||[]).length,final_cases:(finalByState.get(sha)||[]).length,view_aliases:(aliasesByState.get(sha)||[]).length,whole_bytes_and_sha256_verified:true});
  if(onProgress&&stateReceipts.length%10===0){onProgress({states:stateReceipts.length,observations:seenObservations,assertions});await new Promise(resolve=>setTimeout(resolve,0));}
 }
 need(seenObservations===148&&seenCases===14&&seenAliases===result.complete_normal_view_aliases.length&&seenAliases===2&&bound.size===79,"all exact complete Owner dependent populations checked");
 for(const f of frames){need(Number.isSafeInteger(f.trace_start)&&Number.isSafeInteger(f.trace_end)&&f.trace_start<=f.trace_end&&f.trace_end<=result.complete_literal_Owner_trace.length,"complete literal Owner trace extent");need(Number.isSafeInteger(f.external_start)&&Number.isSafeInteger(f.external_end)&&f.external_start<=f.external_end&&f.external_end<=result.complete_external_calls.length,"complete external trace extent");}
 return {schema:"heptatorch.int64.public14.complete_byte_review.v1",status:"PASS",assertions,cases,public_frames:frames.length,refusal_frames:5,complete_Tensor_observations:seenObservations,complete_Owner_states:stateReceipts.length,complete_Owner_bytes_reconstructed_and_hashed:totalBytes,complete_normal_view_aliases:seenAliases,complete_final_empty_Owner_checks:seenCases,final_original_close_passed:result.final_original_close_passed,final_host_live_bytes:result.literal_Owner_statistics.current_live_bytes,complete_state_receipts:stateReceipts,original_plan:identity(planRaw),capture:identity(captureCode),empty_reader:identity(emptyCode),HIA_interpreter_reexecuted:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"FINITE_SOURCE_REGRESSION_ONLY",scope:"Independent full-byte review of the actual completed source-interpreted public14 execution. Reconstructs and hashes every complete Owner state, checks all original public requests/responses, recaptures all148 observations and both normal views, and invokes the original empty Owner reader for every completed case. Does not claim native, Torch, main/default, or whole-project acceptance."};
}