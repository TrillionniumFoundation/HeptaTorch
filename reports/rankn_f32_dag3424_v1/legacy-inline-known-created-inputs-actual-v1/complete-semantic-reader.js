function reviewCompleteKnownCreatedLeafRank2(input) {
 "use strict";
 const p=input.packet,U=new Function(p.complete_identity_utility)(),id=U.identity,ev=s=>new Function("return ("+s+"\n);")();
 const need=(v,m)=>{if(!v)throw Error("known-created rank2 semantic data: "+m);};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),same=(a,b,m)=>need(equal(a,b),m);
 const packetPin={bytes:1499539,sha256:"bc13ad5126241adc7adb50ca3e339c5bc8a2aefd653c8676cd5a6f05a3d3f445"};
 const reportPin={bytes:2841766,sha256:"7e90bcc31c241071a2e8610e5ac7c3f4536732ab94bc145b860288543ce026c1"};
 const decoderPin={bytes:18013,sha256:"6ef7182862b57a0dfbc026ab33d4706e566a5240d3cdde412c0a88cf3880e2a1"};
 same(id(input.complete_packet_raw),packetPin,"entire immutable d263 packet");
 same(JSON.parse(input.complete_packet_raw),p,"entire raw/parsed packet");
 same(id(input.raw),reportPin,"entire immutable d3b2 returned report");
 same(id(input.complete_decoder),decoderPin,"entire independently derived original data decoder");
 for(const[k,pin]of Object.entries(p.fixed_code_identities))same(id(p[k]),pin,"complete executable source "+k);
 const D=ev(input.complete_decoder)(id,U.digest),r=D.strictJSON(input.raw),expected={...reportPin,id:3,commands:110,attempts:111,states:58,tensors:23};
 const decoded=D.audit(input.raw,expected);
 same(r.case,p.complete_case,"entire original named fixture");
 same(id(JSON.stringify(r.case)),{bytes:1480,sha256:"f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f"},"whole unchanged fixture");
 const reference=ev(p.complete_reverse_reference)(p.complete_case);
 same(reference,p.complete_reference,"entire independently recomputed finite reference");
 same(r.expected_finite_reference,reference,"reported finite reference");
 need(r.case.dtype===0&&r.case.initial_slots===64&&r.case.initial_pool===131072&&r.case.freed_backward_expected_error===10,"exact original inline-F32 legacy protocol case");
 same(Object.keys(r.case.inputs),["a","b","c"],"exact original input order");
 same(r.case.operations,[{name:"m",kind:"matmul",a:"a",b:"b"},{name:"y",kind:"matmul",a:"m",b:"c"},{name:"third",kind:"matmul",a:"y",b:"c"}],"entire original three-matmul graph");
 need(r.public_protocol_profile==="legacy-inline-f32-created-leaf-and-matmul-v2"&&r.original202_post_legacy_backward_interoperability==="OPEN_SEPARATE_PRESERVED_FAILURE","separate exact protocol profile retains original202 failure");
 need(r.coverage_case_index===3&&r.complete_execution_input.blob==="d2632ddcea9375ff48a26e760e7ffc0f8b2d4b25","exact executed input locator");
 same({bytes:r.complete_execution_input.bytes,sha256:r.complete_execution_input.sha256},packetPin,"entire execution input identity");
 const initial=D.hex(r.complete_original_initial_state_hex,"original initial"),cache=new Map(),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 function state(pin){if(pin.sha256===D.initialPin.sha256)return initial;if(cache.has(pin.sha256))return cache.get(pin.sha256);const row=r.complete_states[pin.sha256];need(row,"whole referenced state");same(row.identity,pin,"whole state pin");const bytes=D.decodeRow(initial,D.initialPin,pin.sha256,row).bytes;cache.set(pin.sha256,bytes);if(cache.size>2)cache.delete(cache.keys().next().value);return bytes;}
 const get=(b,o)=>D.get(b,o,"semantic complete u64"),capture=ev(p.complete_tensor_capture),knownReader=ev(p.complete_known_created_inline_leaf_reader),workReader=ev(p.complete_legacy_inline_work_reader);
 function put(b,at,value){let v=BigInt(value);need(v>=0n&&v<1n<<64n,"canonical u64 to encode");for(let i=0;i<8;i++){b[at+i]=Number(v&255n);v>>=8n;}}
 function wordsBytes(words){const b=new Uint8Array(words.length*8);words.forEach((v,i)=>put(b,8*i,v));return b;}
 function request(words,payload=new Uint8Array()){const padded=[...words.map(String)];while(padded.length<8)padded.push("0");need(padded.length===8,"one whole public request");const b=new Uint8Array(96+payload.length);[3688527548797375560n,1n,BigInt(b.length),0n,...padded.map(BigInt)].forEach((v,i)=>put(b,8*i,v));b.set(payload,96);return{words:padded,bytes:b};}
 function response(op,value,payload=new Uint8Array()){const b=new Uint8Array(64+payload.length);b.set(D.hex("48544f5253503033","reply magic"));[3n,1n,0n,BigInt(op),0n,BigInt(value),BigInt(payload.length)].forEach((v,i)=>put(b,8+8*i,v));b.set(payload,64);return b;}
 let cursor=0,obsCursor=0,current=r.original_initial;
 const framePlan=[],tensorChecks=[],refusals=[],births={},routes={},tokens={},live=[],createdCaptures={},first={},second={},heldAfterClear={},heldAfterSecond={},bindingChecks=[],clearChecks=[],heldChecks=[],releaseChecks=[],Saved=[];
 function take(label,words,status=0,value=undefined,payload=new Uint8Array(),variableReply=false){
  const h=r.public_source_histories[cursor],wire=request(words,payload);
  need(h&&h.label===label,"exact independently prescribed event "+cursor+" "+label);
  same(h.request_words,[wire.words],"all prescribed request words "+label);need(h.request_hex===hex(wire.bytes),"entire independently encoded request and payload "+label);
  need(h.status===String(status),"independently expected public status "+label);same(h.before,current,"semantic sequence before "+label);
  if(value!==undefined)need(h.value===String(value),"independently expected response value "+label);
  if(status===0&&!variableReply)need(h.response_hex===hex(response(wire.words[0],h.value)),"entire fixed-size successful response "+label);
  if(status!==0){need(D.equalBytes(state(h.before),state(h.after)),"all rejected Owner bytes "+label);refusals.push({index:cursor,label,status:h.status,before:h.before,after:h.after,full_bytes_compared:h.before.bytes,complete_discarded_trials:h.attempts.map(x=>x.complete_trial_state)});}
  framePlan.push({index:cursor,label,independent_words:wire.words,independent_payload: id(payload),expected_status:String(status),expected_value:value===undefined?"ACTUAL_FRESH_TYPED_HANDLE_VERIFIED_IN_FULL_OWNER":String(value),request:h.request,response:h.response,before:h.before,after:h.after});
  cursor++;current=h.after;return h;
 }
 function audit(label){const h=take(label,[53],0,1);need(D.equalBytes(state(h.before),state(h.after)),"whole readonly original53 "+label);}
 function cap(pin,handle){const c=capture(state(pin),String(handle));need(c.handle===String(handle),"full-generation typed tensor capture");return c;}
 function ownTypedRow(pin,kind,token){const b=state(pin),B=139264,slots=Number(get(b,B+16)),t=BigInt(token),slot=Number(t&0xffffffn);need((t>>24n&255n)===BigInt(kind)&&slot>=1&&slot<=slots,"entire typed slot index");const at=B+128+((kind-1)*slots+slot-1)*64;return Array.from({length:8},(_,i)=>get(b,at+8*i).toString());}
 function freshHandle(h){need(typeof h==="string"&&BigInt(h)>0n&&(BigInt(h)>>24n&255n)===1n&&!live.includes(h),"new full-generation public Tensor handle");live.push(h);return h;}
 function literalBits(row){const b=new Uint8Array(4*row.logical_values.length),v=new DataView(b.buffer);row.logical_values.forEach((n,i)=>v.setFloat32(4*i,n,true));return hex(b);}
 function create(name,row){
  const geo=wordsBytes([row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides]),physical=D.hex(row.physical_hex,"entire literal data"),payload=new Uint8Array(geo.length+physical.length);payload.set(geo);payload.set(physical,geo.length);
  const made=take("create:"+name,[147,1,1,96,geo.length,96+geo.length,physical.length,0],0,undefined,payload),handle=freshHandle(made.value);tokens[name]=handle;
  let enabled=null;if(row.requires)enabled=take("enable-required:"+name,[202,1,1,handle],0,handle);
  const c=cap(current,handle);same(c.shape,row.shape,"whole original created shape");same(c.strides,row.strides,"whole original created strides");need(c.physical_hex===row.physical_hex&&c.logical_hex===literalBits(row)&&c.offset_bytes===String(row.offset*4)&&c.dtype===0&&c.requires_grad===String(row.requires),"every literal original input field");
  createdCaptures[name]=c;
  if(Object.prototype.hasOwnProperty.call(r.case.inputs,name)){
   const birth={schema:"heptatorch.current3424.original147-created-inline-leaf.v1",source:r.source,case_identity:id(JSON.stringify(r.case)),name,handle,node:c.node,literal:row,create_history:made,enable_history:enabled,complete_creation_capture:c,creation_capture_identity:id(JSON.stringify(c))};
   same(r.complete_original147_created_leaf_provenance[handle],birth,"complete actual factory create-enable provenance");
   const classified=knownReader(state(current),c,birth,id);need(classified&&classified.family==="original147-created-F32-inline-required-leaf","strict actual source-family classification");births[handle]=birth;
  }
  return handle;
 }
 const projection=c=>({dtype:c.dtype,shape:c.shape,strides:c.strides,offset_bytes:c.offset_bytes,physical_hex:c.physical_hex,logical_hex:c.logical_hex,storage:c.complete_descriptor_words[27],version_handle:c.complete_descriptor_words[28],version:c.complete_Version_row[2]});
 function tensor(handle,label,math){
  const before=current,c=cap(before,handle),o=r.complete_tensor_observations[obsCursor];
  need(o&&o.label===label&&o.public_protocol_opcode===147,"each independently planned original147 observation");
  same(o.state,before,"capture state before query");same(o.tensor,c,"all original tensor capture fields recomputed from full Owner");
  let classified=null;
  if(births[handle])classified=knownReader(state(before),c,births[handle],id);
  else if(label.startsWith("forward-result:")){classified=workReader(state(before),c);need(classified&&classified.family==="legacy-inline-F32-matmul-private-work","exact original op25 work ownership");}
  same(o.legacy_inline_work,classified,"complete exact protocol-classification metadata");if(classified)routes[handle]=classified;
  const q=take(label+":query",[147,1,2,handle],0,handle,new Uint8Array(),true);
  const z=take(label+":read",[147,1,3,handle],0,handle,new Uint8Array(),true);
  const qp=wordsBytes(c.complete_expected_public_query),rp=D.hex(c.logical_hex,"all logical tensor bytes");
  need(q.response_hex===hex(response(147,handle,qp)),"all public query envelope and every payload word");
  need(z.response_hex===hex(response(147,handle,rp)),"all public read envelope and every logical byte");
  need(D.equalBytes(state(q.before),state(q.after))&&D.equalBytes(state(z.before),state(z.after))&&D.equalBytes(state(before),state(current)),"each query and read leaves every Owner byte unchanged");
  if(math){same(c.shape,math.shape,"independent mathematical shape "+label);need(c.dtype===0&&c.logical_hex===math.logical_hex,"all independently computed value bits "+label);}
  tensorChecks.push({index:obsCursor,label,handle,state:before,complete_recomputed_capture:c,complete_protocol_classification:classified,query_frame:cursor-2,read_frame:cursor-1,query_payload_words:c.complete_expected_public_query.length,read_payload_bytes:rp.length,all_query_and_read_response_bytes_checked:true,each_whole_Owner_unchanged:true});
  obsCursor++;return c;
 }
 function captureSaved(label,released){
  const rows=[];for(const op of r.case.operations){const c=cap(current,tokens[op.name]),d=c.complete_descriptor_words,saved=d.slice(35,38);need(d[5]==="25"&&c.requires_grad==="1","unchanged original legacy matmul object");same(projection(c),projection(forwardCaps[op.name]),"all forward values/Storage/Version unchanged at "+label);
   if(released){need(saved.every(x=>x==="0")&&d[41]==="1"&&d[20]==="0"&&d[32]==="0","complete legacy Saved/work release after retain0");}
   else{need(saved[0]!=="0"&&saved[1]!=="0"&&saved[2]==="0"&&d[41]==="0","complete retained original two Saved tokens and live flag");
    if(label==="after-three-forward")need(d[20]!=="0"&&d[32]!=="0","original forward temporary work pointer and Hold are allocated");
    else{need(label==="after-first-retained-backward","exact known retained Saved observation boundary");need(d[20]==="0"&&d[32]==="0","original successful backward always releases temporary work even when Saved is retained");}
   }
   const liveRows=saved.filter(x=>x!=="0").map(token=>{const row=ownTypedRow(current,5,token);need(row[0]===(BigInt(token)>>32n).toString()&&row[1]==="1","complete live Saved generation");return{token,complete_row:row};});
   rows.push({name:op.name,handle:tokens[op.name],complete_capture:c,saved_tokens:saved,complete_live_Saved_rows:liveRows,released});
  }
  if(!released&&Saved.length)for(let i=0;i<rows.length;i++){same(rows[i].saved_tokens,Saved[0].rows[i].saved_tokens,"retained Saved token identity");same(rows[i].complete_live_Saved_rows,Saved[0].rows[i].complete_live_Saved_rows,"retained complete Saved rows");}
  if(released&&Saved.length)for(const old of Saved[0].rows)for(const token of old.saved_tokens.filter(x=>x!=="0")){const row=ownTypedRow(current,5,token);need(row[1]!=="1"||row[0]!==String(BigInt(token)>>32n),"old Saved generation retired");}
  Saved.push({label,state:current,rows});
 }
 function binding(name,grad,cycle){const owner=cap(current,tokens[name]),d=owner.complete_descriptor_words,g=grad.complete_descriptor_words;need(d[45]==="1"&&d[48]===grad.node&&d[49]===g[40]&&g[50]==="1"&&g[26]==="1"&&grad.requires_grad==="0","all leaf-gradient private binding fields");bindingChecks.push({cycle,name,state:current,complete_owner:owner,complete_gradient:grad});}
 function clear(name,grad,label){const before=cap(current,tokens[name]);take(label,[92,tokens[name],0],0,1);const after=cap(current,tokens[name]),held=cap(current,grad.handle),d=after.complete_descriptor_words;need(d[45]==="0"&&d[48]==="0"&&d[49]==="0"&&held.complete_descriptor_words[50]==="0"&&held.complete_descriptor_words[26]==="0","private binding completely cleared while held public gradient lives");same(projection(held),projection(grad),"held gradient data/version unchanged on clear");same(projection(after),projection(before),"owner data/version unchanged on clear");clearChecks.push({label,state:current,complete_owner_before:before,complete_owner_after:after,complete_held_gradient:held});}
 audit("initial-complete-Owner-audit");
 const inputInitial={};for(const[name,row]of Object.entries(r.case.inputs)){const h=create(name,row);inputInitial[name]=tensor(h,"input:"+name,{shape:row.shape,logical_hex:literalBits(row)});}
 const seed=create("seed",r.case.seed),seedBefore=tensor(seed,"seed-before",reference.seed),forwardCaps={};
 for(const op of r.case.operations){const h=take("forward:"+op.name,[32,tokens[op.a],tokens[op.b]]);tokens[op.name]=freshHandle(h.value);forwardCaps[op.name]=tensor(h.value,"forward-result:"+op.name,reference.forward[op.name]);need(forwardCaps[op.name].requires_grad==="1","every complete original graph result is differentiable");audit("Owner-after-forward:"+op.name);}
 captureSaved("after-three-forward",false);
 const root=tokens.third,retainedDefault=take("current-nonleaf-retention-remains-disabled",[94,root],0,0);need(D.equalBytes(state(retainedDefault.before),state(retainedDefault.after)),"default94 all bytes unchanged");
 const wrong=create("wrong-seed",r.case.wrong_seed);take("wrong-seed-atomic-refusal",[57,root,wrong,1],r.case.wrong_seed_expected_error);
 take("backward-first-retained",[57,root,seed,1],0,1);captureSaved("after-first-retained-backward",false);
 for(const name of Object.keys(r.case.inputs)){const h=take("first-get-gradient:"+name,[91,tokens[name]]);freshHandle(h.value);first[name]=tensor(h.value,"first-gradient:"+name,reference.leaf_gradients[name]);binding(name,first[name],1);}
 audit("Owner-first-backward-all-gradients");
 for(const name of Object.keys(r.case.inputs))clear(name,first[name],"clear-first-binding:"+name);
 audit("Owner-first-clear-with-held-public-gradients");
 for(const name of Object.keys(r.case.inputs)){heldAfterClear[name]=tensor(first[name].handle,"held-first-after-clear:"+name,reference.leaf_gradients[name]);same(projection(heldAfterClear[name]),projection(first[name]),"entire first held gradient preserved");heldChecks.push({phase:"after-first-clear",name,complete_capture:heldAfterClear[name]});}
 take("backward-second-freeing",[57,root,seed,0],0,1);captureSaved("after-second-freeing-backward",true);
 for(const name of Object.keys(r.case.inputs)){const h=take("second-get-gradient:"+name,[91,tokens[name]]);freshHandle(h.value);second[name]=tensor(h.value,"second-gradient:"+name,reference.leaf_gradients[name]);need(second[name].handle!==first[name].handle&&second[name].complete_descriptor_words[27]!==first[name].complete_descriptor_words[27]&&second[name].complete_descriptor_words[28]!==first[name].complete_descriptor_words[28],"fresh second leaf gradient has independent full Tensor/Storage/Version identities");binding(name,second[name],2);}
 for(const name of Object.keys(r.case.inputs)){heldAfterSecond[name]=tensor(first[name].handle,"held-first-after-second:"+name,reference.leaf_gradients[name]);same(heldAfterSecond[name],heldAfterClear[name],"all held first-gradient capture fields unchanged after second backward");heldChecks.push({phase:"after-second-backward",name,complete_capture:heldAfterSecond[name]});}
 for(const name of Object.keys(r.case.inputs))clear(name,second[name],"clear-second-binding:"+name);
 audit("Owner-second-clear");take("after-freed-ordinary57",[57,root,seed,0],10);
 const seedAfter=tensor(seed,"seed-after-all-graph-actions",reference.seed);same(projection(seedAfter),projection(seedBefore),"entire seed data/geometry/Version stable");
 for(const name of Object.keys(r.case.inputs)){const c=tensor(tokens[name],"input-final-before-release:"+name,{shape:r.case.inputs[name].shape,logical_hex:literalBits(r.case.inputs[name])});same(projection(c),projection(inputInitial[name]),"all input data/geometry/Version stable");}
 same(r.legacy_inline_public_protocol_routes,routes,"complete six original protocol-route certificates");
 same(r.complete_original147_created_leaf_provenance,births,"complete three actual factory provenances");
 for(const handle of [...live].reverse()){
  const before=cap(current,handle),isKnown=Boolean(routes[handle]);need(before.complete_descriptor_words[25]==="1","one actual remaining public reference for this nonduplicated fixture");
  let certificate=null;if(births[handle]){certificate=knownReader(state(current),before,births[handle],id);need(certificate&&certificate.family==="original147-created-F32-inline-required-leaf","revalidate complete original147 factory provenance at release");}
  const h=take("release-public:"+handle,isKnown?[147,1,5,handle]:[202,1,4,handle],0,1),row=ownTypedRow(current,1,handle);need(row[1]!=="1"||row[0]!==String(BigInt(handle)>>32n),"released actual public Tensor generation no longer live");
  take("released-public-handle-refusal:"+handle,[147,1,2,handle],1);
  releaseChecks.push({handle,opcode:isKnown?147:202,action:isKnown?5:4,complete_before_capture:before,complete_known_leaf_release_certificate:certificate,after:h.after,complete_post_release_Tensor_row:row});
 }
 audit("final-complete-Owner-audit");
 need(cursor===110&&cursor===r.public_source_histories.length&&obsCursor===23&&obsCursor===r.complete_tensor_observations.length,"all independently prescribed frames and observations consumed");
 same(current,r.final,"final original complete state");
 const empty=ev(p.complete_original_final_empty_Owner_reader)(state(current),[]);same(empty,r.complete_final_empty_Owner,"all original final-empty Owner fields reexecuted");
 same(r.cycles,[{retain_graph:1,backward_status:"0",leaf_gradients:first,held_after_clear:heldAfterClear},{retain_graph:0,backward_status:"0",leaf_gradients:second,first_held_after_second:heldAfterSecond,freed_graph_status:"10",freed_graph_complete_Owner_unchanged:true}],"all complete cycle metadata and full captures");
 same(r.nonleaf_retention_default_query,{status:"0",value:"0",whole_Owner_unchanged:true,enabled:false,setter93_called:false},"default retention metadata");
 same(r.wrong_seed_refusal,{status:"2",whole_rollback:true},"wrong-seed complete rollback metadata");
 need(r.forward_completed===true&&r.actual_Version_mutation===null,"all intended forwards and no extra input mutation");same(r.actual_forward_refusals,[],"no forward refusal relabeled");
 need(r.scope.active_nonleaf_retention_enabled_in_this_case===false&&r.scope.actual_python===false&&r.scope.actual_native===false&&r.scope.actual_Torch===false&&r.scope.production_qualification==="HOLD","honest exact source-only scope");
 return{schema:"heptatorch.current3424.known-created-inline-leaf-complete-semantic-data-review.v1",status:"PASS_COMPLETE_RANK2_KNOWN_CREATED_LEAF_SOURCE_DATA_ONLY",source_report:reportPin,source:r.source,input_packet:packetPin,complete_original_data_decode:decoded,complete_independent_event_plan:framePlan,complete_tensor_capture_reexecutions:tensorChecks,complete_factory_provenance:births,complete_original_protocol_routes:routes,complete_Saved_lifecycle:Saved,complete_leaf_gradient_binding_checks:bindingChecks,complete_binding_clear_checks:clearChecks,complete_held_gradient_preservation:heldChecks,complete_public_refusals_and_atomicity:refusals,complete_release_checks:releaseChecks,complete_final_empty_Owner:empty,all110_frames_111_entries_58_states_23_captures_bound:true,all3_forward_and_two_cycle_gradient_bits_checked:true,freed10_original_contract_and_whole_rollback_checked:true,original202_post_legacy_backward_interoperability:"OPEN_SEPARATE_PRESERVED_FAILURE",original_initial_reexecuted:false,HIA_VM_reexecuted:false,Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}