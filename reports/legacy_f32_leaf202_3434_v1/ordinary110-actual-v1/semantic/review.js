function review3434Legacy202OrdinaryPublicCase(input,identity){
"use strict";
 const need=(v,m)=>{if(!v)throw Error("root3434 ordinary legacy202: "+m)},canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v,same=(a,b,m)=>need(JSON.stringify(canon(a))===JSON.stringify(canon(b)),m),ev=s=>new Function("return ("+s+"\n);")();
 const sourcePin={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
 const rp={bytes:241003,sha256:"5af73203b6e03d334695d7444401175590d3c559c8e60ca25f45d457e1fc67f2"},oldp={bytes:1463245,sha256:"97831443bec17d8adc816fdde93f28c27383fb2b55149249a8fa69287dc7fb49"};
 same(identity(input.runnerRaw),rp,"whole actually executed e13 input");
 same(identity(input.originalInputRaw),oldp,"whole unchanged original aa35 input");
 same(identity(input.derivationRaw),{bytes:372554,sha256:"5d3af1c732763af21e8a7a021d2b9f8e2828bd9ded30281cddf616cacd3a0c10"},"whole frozen corrected derivation and actual execution wrapper");
 const n=JSON.parse(input.runnerRaw),old=JSON.parse(input.originalInputRaw),derivation=JSON.parse(input.derivationRaw),r=JSON.parse(input.raw);
 same(identity(input.actualIndexRaw),{bytes:input.actualIndexLocator.bytes,sha256:input.actualIndexLocator.sha256},"complete separately frozen actual report index");
 const execution=JSON.parse(input.actualIndexRaw);
 same(execution.input,{blob:"e13b0d24a18ae59ed531725d023c83961337cdfc",...rp},"actual exact fixed execution input");
 same(execution.source,sourcePin,"actual full new source");
 same(execution.source_index,{blob:"c93656438da858f44fb71cc407818cf5b6b782a1",bytes:2415,sha256:"b92803004e2f6c652584a658de80af3df4871b6dec8ef78c6579a121cd8b440f"},"actual original full source index");
 same(identity(input.raw),execution.whole,"every original actual report byte");
 same(identity(input.raw),{bytes:input.reportLocator.bytes,sha256:input.reportLocator.sha256},"complete report locator");
 need(execution.join==="part ordinal order without separator"&&Array.isArray(execution.parts)&&execution.parts.length>0,"complete actual report part sequence");
 let end=0;
 for(const [ordinal,part]of execution.parts.entries()){
  need(part.part===ordinal&&part.start===end&&part.end===end+part.bytes&&/^[0-9a-f]{40}$/.test(part.blob)&&part.complete_readback===true,"full actual report part coordinates");
  const section=input.raw.slice(part.start,part.end);same(identity(section),{bytes:part.bytes,sha256:part.sha256},"every complete report part");
  end=part.end;
 }
 need(end===input.raw.length&&execution.failed_stage===null&&execution.error===null,"whole successful report EOF and no failure record");
 need(execution.status===r.status&&r.status==="PASS_COMPLETE_FINITE_CURRENT3434_NONRETAINING_PUBLIC_SOURCE_MODEL"&&r.mode==="candidate","original finite execution success status");
 same(r.source,sourcePin,"source in complete original runner report");
 same(n.complete_source_index.source,sourcePin,"source in full executed input");
 same(n.complete_source_composition_report.candidate,sourcePin,"source in actual composition");
 same(identity(JSON.stringify(n.complete_source_index,null,2)+"\n"),{bytes:2415,sha256:"b92803004e2f6c652584a658de80af3df4871b6dec8ef78c6579a121cd8b440f"},"full original source index bytes");
 same(identity(JSON.stringify(n.complete_source_composition_report,null,2)+"\n"),{bytes:116710,sha256:"dede7a63392367d8cac3d6a4a0d416566e29964e9e4a11b197f80f6d9b424fd4"},"complete root composition report bytes");
 const rebuilt=ev(derivation.complete_derivation_program)(input.originalInputRaw,n.complete_source_index,n.complete_source_composition_report,identity);
 need(rebuilt.derived_raw===input.runnerRaw,"entire source-bound final execution input regenerated");
 same(rebuilt.report,derivation.complete_actual_derivation_report,"entire fixed input derivation output");
 same(n,derivation.complete_derived_input,"whole actual input equals reviewed final packet");
 const runnerProof={runner_edits:rebuilt.report.complete_runner_changes.edits.length,generator_edits:rebuilt.report.complete_generator_changes.edits.length,executor_edits:rebuilt.report.complete_executor_changes.edits.length,complete_input_forward_and_inverse:rebuilt.report.complete_input_structured_forward_inverse,all_protected_input_fields:rebuilt.report.complete_preserved_fields};
 const preserved=[];for(const k of ["complete_reverse_reference","complete_source_parser","complete_original_engine","complete_original_session","complete_original_byte_delta","complete_tensor_capture","complete_original_final_empty_Owner_reader","complete_legacy_inline_work_reader"]){same(n[k],old[k],"whole unchanged original implementation "+k);preserved.push({name:k,...identity(n[k])});}
 for(const[k,pin]of Object.entries(n.fixed_code_identities))same(identity(n[k]),pin,"every actual fixed code identity "+k);
 same(n.complete_case,old.complete_case,"all original literal inputs and command expectations");
 same(n.complete_reference,old.complete_reference,"all original mathematical expectations");
 same(identity(JSON.stringify(n.complete_case)),{bytes:1480,sha256:"f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f"},"complete immutable ordinary recipe");
 same(r.case,n.complete_case,"actual complete recipe");
 same(r.expected_finite_reference,n.complete_reference,"actual complete finite reference");
 same(ev(n.complete_reverse_reference)(r.case),n.complete_reference,"independent finite F32 forward and reverse arithmetic");
 const h=ev(input.wholeEditCode)(identity);
 same(identity(input.decoderCode),{bytes:17830,sha256:"b6bd7244ef593a485ad88b9d956fbeba9dacff07193eef994f75d41a6f096626"},"complete separately derived legacy data decoder");
 same(identity(input.decoderDerivation.complete_original),{bytes:17782,sha256:"74e8cd620e337ba956e46e3605aeae70d072be68fee215415cb66efbd20adf3f"},"complete original published decoder");
 const decoderProof=h.whole(input.decoderDerivation.complete_original,input.decoderCode,input.decoderDerivation.ledger);
 need(execution.qualification.native_executed===false&&execution.qualification.Torch_executed===false&&execution.qualification.original_failure_unchanged===true,"source-only actual execution boundary");
 const dec=ev(input.decoderCode)(identity,b=>identity(b).sha256),dataAudit=dec.audit(input.raw,{id:r.case.name,bytes:input.reportLocator.bytes,sha256:input.reportLocator.sha256,commands:110,attempts:111,states:Object.keys(r.complete_states).length,tensors:23});
 need(dataAudit.counts.growth_retries===1&&dataAudit.counts.rejected_public_frames===16,"one real growth retry and all16 public rejections");
 const initial=dec.hex(r.complete_original_initial_state_hex,"whole original initial"),cache=new Map(),state=pin=>{if(pin.sha256===r.original_initial.sha256)return initial;if(!cache.has(pin.sha256)){need(Object.hasOwn(r.complete_states,pin.sha256),"complete state present");cache.set(pin.sha256,dec.decodeRow(initial,r.original_initial,pin.sha256,r.complete_states[pin.sha256]).bytes);}const raw=cache.get(pin.sha256);same(identity(raw),pin,"entire reconstituted state");return raw;};
 const capture=ev(n.complete_tensor_capture),observeEmpty=ev(n.complete_original_final_empty_Owner_reader),history=new Map();for(const row of r.public_source_histories){need(!history.has(row.label),"unique public label");history.set(row.label,row);}
 const command=(label,opcode,status)=>{const q=history.get(label);need(q&&q.request_words.length===1&&q.request_words[0][0]===String(opcode)&&q.status===String(status),"complete public command "+label);return q;};
 const tensors=new Map(),observations=[],legacyRoutes={},recognizeLegacy=ev(n.complete_legacy_inline_work_reader);

 const padded=a=>[...a.map(String),...Array(8-a.length).fill("0")];
 for(const [index,x]of r.complete_tensor_observations.entries()){
  const actual=capture(state(x.state),x.tensor.handle);same(actual,x.tensor,"all complete tensor/storage/Version/geometry fields "+x.label);need(!tensors.has(x.label),"unique tensor observation label");tensors.set(x.label,actual);
  const legacy=recognizeLegacy(state(x.state),actual);
  same(x.legacy_inline_work,legacy,"entire original private-work family evidence "+x.label);
  const opcode=legacy?147:(actual.requires_grad==="1"||BigInt(actual.complete_descriptor_words[50])>1n||(actual.dtype===4&&actual.complete_descriptor_words[50]!=="0")?202:147);
  need(x.public_protocol_opcode===opcode,"actual selected original public protocol "+x.label);
  if(legacy)legacyRoutes[actual.handle]=legacy;
  const query=command(x.label+":query",opcode,0),read=command(x.label+":read",opcode,0);
  same(query.request_words[0],padded([opcode,1,2,actual.handle]),"whole exact query request");same(read.request_words[0],padded([opcode,1,3,actual.handle]),"whole exact read request");
  same(query.before,query.after,"query entire Owner unchanged");same(read.before,read.after,"read entire Owner unchanged");same(read.before,query.after,"query-read complete chain");same(x.state,read.after,"observed exact complete state");
  const qb=dec.hex(query.response_hex,"complete query response"),rb=dec.hex(read.response_hex,"complete data response");need(qb.length===64+8*actual.complete_expected_public_query.length,"entire query response extent");
  same(Array.from({length:(qb.length-64)/8},(_,i)=>dec.get(qb,64+8*i,"complete query field").toString()),actual.complete_expected_public_query,"every public query word");
  need(rb.length===64+actual.logical_hex.length/2&&dec.equalBytes(rb.slice(64),dec.hex(actual.logical_hex,"complete gathered logical data")),"every public logical response byte");
  observations.push({index,label:x.label,state:x.state,complete_tensor_identity:identity(JSON.stringify(actual)),descriptor_words:84,complete_query_words:actual.complete_expected_public_query.length,logical_bytes:actual.logical_hex.length/2,read_only_complete_Owner:true});
 }
 const projection=v=>({dtype:v.dtype,shape:v.shape,strides:v.strides,offset_bytes:v.offset_bytes,physical_hex:v.physical_hex,logical_hex:v.logical_hex,storage:v.complete_descriptor_words[27],version_handle:v.complete_descriptor_words[28],version:v.complete_Version_row[2]});
 const handles={};for(const row of r.public_source_histories){if(row.label.startsWith("create:"))handles[row.label.slice(7)]=row.value;else if(row.label.startsWith("forward:"))handles[row.label.slice(8)]=row.value;else if(row.label.startsWith("first-get-gradient:"))handles["first-gradient:"+row.label.slice(19)]=row.value;else if(row.label.startsWith("second-get-gradient:"))handles["second-gradient:"+row.label.slice(20)]=row.value;}
 same(identity(input.planCode),{bytes:4874,sha256:"f1fc6312ce52e39d63e40c5b1612cc4e2871bd04982c4bae5a5409bf33823b54"},"whole independently prepared ordinary event planner");
 const plan=ev(input.planCode)(r.case);
 same(identity(JSON.stringify(plan,null,2)+"\n"),{bytes:43790,sha256:"6c43dce71194f36b5f0d2d8d75924d42cc24c0b2da6c0f4c29e6382aae919c2d"},"complete prospective ordinary110 plan");
 same(r.complete_tensor_observations.map(x=>x.label),plan.complete_observation_roles.map(x=>x.label),"all23 planned observations in order");
 const protocolByRole={};for(const item of plan.complete_observation_roles){
  const t=tensors.get(item.label);need(t&&t.handle===handles[item.role],"full planned observation role");
  const obs=r.complete_tensor_observations[item.ordinal];
  if(Object.hasOwn(protocolByRole,item.role))need(protocolByRole[item.role]===obs.public_protocol_opcode,"same ordinary family across observations");
  protocolByRole[item.role]=obs.public_protocol_opcode;
 }
 const independentlyAcquired={},eventChecks=[];
 for(const [k,p]of plan.complete_events.entries()){
  const a=r.public_source_histories[k],label=p.label.replace(/\$\{([^}]+)\}/g,(_,role)=>{need(handles[role],"original acquired handle for role "+role);return handles[role];});
  need(a.label===label&&a.status===String(p.expected_status),"all110 original planned event labels and statuses");
  const words=p.complete_words.map(x=>typeof x==="string"?x:Object.hasOwn(x,"handle")?handles[x.handle]:String(protocolByRole[x.tensor_protocol]));
  need(words.every(x=>typeof x==="string"&&/^(0|[1-9][0-9]*)$/.test(x)),"all planned concrete u64 arguments");
  same(a.request_words[0],words,"all eight exact planned request words "+k);
  const request=dec.hex(a.request_hex,"whole planned request");
  need(dec.equalBytes(request.slice(96),dec.hex(p.payload_hex,"whole original literal payload")),"every create geometry/storage payload or exact empty payload");
  if(p.acquire_role){need(a.value===handles[p.acquire_role]&&a.value!=="0"&&!Object.values(independentlyAcquired).includes(a.value),"distinct ordinary acquired public role");independentlyAcquired[p.acquire_role]=a.value;}
  eventChecks.push({ordinal:k,label:a.label,complete_request:a.request,status:a.status,acquire_role:p.acquire_role,all_eight_words_and_payload_equal:true});
 }
 need(Object.keys(independentlyAcquired).length===14&&Object.keys(legacyRoutes).length===3,"all14 public roles and exactly3 original private-work matmuls");
 same(r.legacy_inline_public_protocol_routes,legacyRoutes,"entire actual legacy public route map");
 same(execution.counts,{public_commands:110,entry_trials:111,complete_states:dataAudit.counts.states,tensor_observations:23},"all actual counts bound to full data decoding");

 for(const [name,row]of Object.entries(r.case.inputs)){const a=tensors.get("input:"+name),b=tensors.get("input-final-before-release:"+name);need(a&&b&&a.requires_grad===String(row.requires)&&a.physical_hex===row.physical_hex,"complete original input "+name);same(a.shape,row.shape,"original input shape");same(a.strides,row.strides,"original input strides");need(a.offset_bytes===String(row.offset*a.width),"original input offset");same(projection(a),projection(b),"input data/geometry/token/Version unchanged "+name);}
 const seedBefore=tensors.get("seed-before"),seedAfter=tensors.get("seed-after-all-graph-actions");same(projection(seedBefore),projection(seedAfter),"entire seed unchanged");need(seedBefore.logical_hex===r.expected_finite_reference.seed.logical_hex,"full independent seed");
 const forward=[];for(const op of r.case.operations){const a=tensors.get("forward-result:"+op.name),ref=r.expected_finite_reference.forward[op.name],cmd=command("forward:"+op.name,32,0);need(a&&ref&&a.logical_hex===ref.logical_hex&&a.dtype===r.case.dtype&&cmd.value===a.handle,"all forward values and returned handle "+op.name);same(a.shape,ref.shape,"forward full shape");same(cmd.request_words[0],padded([32,handles[op.a],handles[op.b]]),"original full forward operand handles");forward.push({name:op.name,handle:a.handle,logical_hex:a.logical_hex,shape:a.shape});}
 need(r.forward_completed===true&&r.actual_forward_refusals.length===0,"all three forwards completed");
 same(r.nonleaf_retention_default_query,{status:"0",value:"0",whole_Owner_unchanged:true,enabled:false,setter93_called:false},"disabled nonleaf retention result");const disabled=command("current-nonleaf-retention-remains-disabled",94,0);need(disabled.value==="0","94 result");same(disabled.before,disabled.after,"94 complete readonly Owner");need(!r.public_source_histories.some(x=>x.request_words[0][0]==="93"),"retention setter absent");
 const calls57=r.public_source_histories.filter(x=>x.request_words[0][0]==="57");same(calls57.map(x=>[x.label,x.status]),[["wrong-seed-atomic-refusal","2"],["backward-first-retained","0"],["backward-second-freeing","0"],["after-freed-ordinary57","10"]],"four exact57 commands with two successful cycles");
 const wrong=command("wrong-seed-atomic-refusal",57,2),first=command("backward-first-retained",57,0),second=command("backward-second-freeing",57,0),freed=command("after-freed-ordinary57",57,10),root=handles.third;
 same(wrong.request_words[0],padded([57,root,handles["wrong-seed"],1]),"whole wrong-seed request");same(first.request_words[0],padded([57,root,handles.seed,1]),"whole retained request");same(second.request_words[0],padded([57,root,handles.seed,0]),"whole freeing request");same(freed.request_words[0],padded([57,root,handles.seed,0]),"whole freed request");
 same(wrong.before,wrong.after,"wrong seed complete public rollback");same(freed.before,freed.after,"freed complete public rollback");need(first.value==="1"&&second.value==="1","two actual successful backward return values");
 need(r.cycles.length===2&&r.cycles[0].retain_graph===1&&r.cycles[1].retain_graph===0&&r.cycles.every(x=>x.backward_status==="0"),"two success-cycle records");
 const gradients=[];
 for(const name of Object.keys(r.case.inputs)){
  const firstTensor=tensors.get("first-gradient:"+name),heldClear=tensors.get("held-first-after-clear:"+name),secondTensor=tensors.get("second-gradient:"+name),heldSecond=tensors.get("held-first-after-second:"+name),ref=r.expected_finite_reference.leaf_gradients[name];
  need(firstTensor&&heldClear&&secondTensor&&heldSecond&&firstTensor.logical_hex===ref.logical_hex&&secondTensor.logical_hex===ref.logical_hex,"all independent gradients before and after binding clear "+name);
  same(firstTensor.shape,ref.shape,"first gradient shape");same(secondTensor.shape,ref.shape,"second gradient shape");same(projection(firstTensor),projection(heldClear),"entire held first after clear "+name);same(projection(firstTensor),projection(heldSecond),"entire held first after second backward "+name);
  need(firstTensor.handle===heldClear.handle&&firstTensor.handle===heldSecond.handle&&firstTensor.handle!==secondTensor.handle,"held original object and distinct new object "+name);
  need(firstTensor.complete_descriptor_words[27]!==secondTensor.complete_descriptor_words[27]&&firstTensor.complete_descriptor_words[28]!==secondTensor.complete_descriptor_words[28],"held first Storage/Version not reused "+name);
  same(r.cycles[0].leaf_gradients[name],firstTensor,"complete reported first gradient");same(r.cycles[0].held_after_clear[name],heldClear,"complete reported held-after-clear");same(r.cycles[1].leaf_gradients[name],secondTensor,"complete reported second gradient");same(r.cycles[1].first_held_after_second[name],heldSecond,"complete reported held-after-second");
  for(const cycle of ["first","second"]){const clear=command("clear-"+cycle+"-binding:"+name,92,0);same(clear.request_words[0],padded([92,handles[name],0]),"whole clear-binding request");need(clear.value==="1","clear returns1");const leaf=capture(state(clear.after),handles[name]);need(leaf.complete_descriptor_words[48]==="0","complete leaf binding actually cleared");}
  const a=capture(state(first.after),handles[name]),b=capture(state(second.after),handles[name]);need(a.complete_descriptor_words[48]===firstTensor.node&&b.complete_descriptor_words[48]===secondTensor.node,"actual per-cycle leaf binding");
  gradients.push({name,first_handle:firstTensor.handle,first_storage:firstTensor.complete_descriptor_words[27],first_version:firstTensor.complete_descriptor_words[28],second_handle:secondTensor.handle,second_storage:secondTensor.complete_descriptor_words[27],second_version:secondTensor.complete_descriptor_words[28],logical_hex:ref.logical_hex,held_full_value_projection_unchanged:true,second_object_distinct:true});
 }

 const saved=[];for(const op of r.case.operations){const handle=handles[op.name],a=capture(state(first.before),handle),b=capture(state(first.after),handle),c=capture(state(second.after),handle);
 need(a.complete_descriptor_words[35]!=="0"&&a.complete_descriptor_words[36]!=="0"&&a.complete_descriptor_words[41]==="0","both original Saved values live before first "+op.name);
 need(a.complete_descriptor_words[35]===b.complete_descriptor_words[35]&&a.complete_descriptor_words[36]===b.complete_descriptor_words[36]&&b.complete_descriptor_words[41]==="0","retained graph keeps Saved identities "+op.name);
 need(c.complete_descriptor_words[35]==="0"&&c.complete_descriptor_words[36]==="0"&&c.complete_descriptor_words[41]==="1","freeing backward actually releases both Saved values "+op.name);
 need(b.complete_descriptor_words[48]==="0"&&c.complete_descriptor_words[48]==="0","nonretained graph gradient binding absent "+op.name);
 saved.push({name:op.name,handle,before_first:a,after_retained:b,after_freeing:c});}
 const completeLegacySavedAndBindings=(()=>{
 const tokens=handles,forwardCaps=Object.fromEntries(r.case.operations.map(op=>[op.name,tensors.get("forward-result:"+op.name)])),Saved=[],bindingChecks=[],clearChecks=[];
 let current;
 const get=(b,o)=>dec.get(b,o,"semantic complete u64");
 function cap(pin,handle){const c=capture(state(pin),String(handle));need(c.handle===String(handle),"full-generation typed tensor capture");return c;}
 function ownTypedRow(pin,kind,token){const b=state(pin),B=139264,slots=Number(get(b,B+16)),t=BigInt(token),slot=Number(t&0xffffffn);need((t>>24n&255n)===BigInt(kind)&&slot>=1&&slot<=slots,"entire typed slot index");const at=B+128+((kind-1)*slots+slot-1)*64;return Array.from({length:8},(_,i)=>get(b,at+8*i).toString());}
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

 function take(label,words,status,value){
  const h=command(label,Number(words[0]),status);
  same(h.before,current,"exact existing clear event boundary");
  same(h.request_words[0],padded(words),"complete original clear-binding public request");
  need(h.value===String(value),"complete original clear-binding returned value");
  current=h.after;return h;
 }

 for(const name of Object.keys(r.case.inputs)){
  for(const [cycle,label,role]of [[1,"first","first-gradient:"],[2,"second","second-gradient:"]]){
   const getter=command(label+"-get-gradient:"+name,91,0),grad=tensors.get(role+name);
   need(grad&&getter.value===grad.handle,"complete original gradient getter identity");
   current=getter.after;
   same(cap(current,grad.handle),grad,"complete gradient capture at its existing getter boundary");
   binding(name,grad,cycle);
   const clearLabel="clear-"+label+"-binding:"+name;
   current=command(clearLabel,92,0).before;
   clear(name,grad,clearLabel);
  }
 }

 need(r.case.operations.length===3&&Object.keys(r.case.inputs).length===3,"fixed original three operations and three leaves");
 current=command("Owner-after-forward:"+r.case.operations[r.case.operations.length-1].name,53,0).after;
 captureSaved("after-three-forward",false);
 current=first.after;captureSaved("after-first-retained-backward",false);
 current=second.after;captureSaved("after-second-freeing-backward",true);
 const completeRetiredSavedRows=Saved[0].rows.flatMap(old=>old.saved_tokens.filter(token=>token!=="0").map(token=>({name:old.name,token,state:second.after,complete_row:ownTypedRow(second.after,5,token)})));
 need(Saved.length===3&&Saved.every(x=>x.rows.length===3)&&completeRetiredSavedRows.length===6&&bindingChecks.length===6&&clearChecks.length===6,"complete original legacy Saved and two-sided binding census");

 return {complete_Saved_lifecycle:Saved,complete_retired_Saved_rows:completeRetiredSavedRows,complete_leaf_gradient_binding_checks:bindingChecks,complete_binding_clear_checks:clearChecks,complete_original_donor_functions_preserved:5,complete_original_forward_projection_preserved:true,legacy_private_work_checked_before_and_after_both_successful_backwards:true,public_event_sequence_changed:false,HIA_VM_executed:false};
 })();
 const releases=r.public_source_histories.filter(x=>x.label.startsWith("release-public:"));need(releases.length===14,"fourteen complete live public references released");
 for(const q of releases){const handle=q.label.slice("release-public:".length);const legacy=legacyRoutes[handle];same(q.request_words[0],padded([legacy?147:202,1,legacy?5:4,handle]),"full original family-specific public release request");const stale=command("released-public-handle-refusal:"+handle,147,1);same(stale.request_words[0],padded([147,1,2,handle]),"whole stale-handle request");same(stale.before,stale.after,"every released handle rejection rolls back whole Owner");}
 const finalEmpty=observeEmpty(state(r.final),[]);same(finalEmpty,r.complete_final_empty_Owner,"every field from original complete empty Owner reader");need(finalEmpty.live_nodes.length===0&&Object.keys(finalEmpty.seen).length===0,"no live final tensors or retained owned references");
 need(command("initial-complete-Owner-audit",53,0).value==="1"&&command("final-complete-Owner-audit",53,0).value==="1","both real public53 audits succeed");
 function review3434LegacyCoverage(coverage){
 const need=(value,label)=>{if(!value)throw Error("3434 complete actual coverage: "+label);};
 need(coverage&&typeof coverage==="object"&&!Array.isArray(coverage),"coverage object");
 const fields=["blocks","edges","calls"];
 for(const key of fields)need(Array.isArray(coverage[key])&&coverage[key].every(x=>typeof x==="string")&&new Set(coverage[key]).size===coverage[key].length,"complete unique "+key+" array");
 const required={
  blocks:["ranknlegacy202_query_lookup.legacy_audit","ranknlegacy202_query_lookup.legacy_restored","ranknlegacy202_query_lookup.done","ranknlegacy202_leaf_lifecycle.empty","ranknlegacy202_leaf_lifecycle.empty_ok"],
  edges:["ranknlegacy202_query_lookup.legacy_audit>legacy_restored","ranknlegacy202_query_lookup.legacy_restored>done","ranknlegacy202_leaf_lifecycle.select>empty","ranknlegacy202_leaf_lifecycle.empty>empty_ok"],
  calls:["ranknlegacy202_query_lookup.legacy_audit:0:so_audit","ranknlegacy202_query_lookup.legacy_restored:0:ranknlegacy202_work_zero","ranknmmad3128_query_lookup.previous:0:ranknlegacy202_query_lookup"]
 };
 for(const key of fields)for(const value of required[key])need(coverage[key].includes(value),"required "+key+" "+value);
 const selected={};for(const key of fields)selected[key]=coverage[key].filter(x=>x.startsWith("ranknlegacy202_")||key==="calls"&&/:ranknlegacy202_/.test(x));
 return {complete_new_blocks:selected.blocks,complete_new_edges:selected.edges,complete_new_calls:selected.calls,required_actual_paths:required,all_required_actual_paths_observed:true,legacy_audit_and_normal_restoration_observed:true,empty_leaf_lifecycle_observed:true,active_nonempty_branch_observed:selected.blocks.includes("ranknlegacy202_leaf_lifecycle.nonempty"),table_count_branch_observed:selected.blocks.some(x=>x.startsWith("ranknlegacy202_table_count.")),active_nonempty_gradient_binding_qualification:"OPEN_NOT_ESTABLISHED_BY_ORDINARY110",coverage_is_taken_from_actual_blocks_edges_calls:true,HIA_VM_reexecuted:false};
}
 const legacyCoverage=review3434LegacyCoverage(r.coverage);
 need(r.scope.actual_received_whole_HIA_source_model===true&&r.scope.actual_python===false&&r.scope.actual_native===false&&r.scope.actual_Torch===false&&r.scope.whole_current3434===true&&r.scope.production_qualification==="HOLD","exact execution boundary");
 return{schema:"heptatorch3434.legacy202.ordinary110-complete-root-review.v1",status:"PASS_COMPLETE_ORDINARY110_SOURCE_TRAJECTORY_STATE_AND_VALUE_REVIEW",qualification:"HOLD",case_name:r.case.name,source:r.source,actual_report:input.reportLocator,actual_report_index:input.actualIndexLocator,complete_execution_input:{blob:"e13b0d24a18ae59ed531725d023c83961337cdfc",...rp},original_execution_input:{blob:"aa35bb9b033fb90a66bcb7d94feb66b4d7867148",...oldp},original_failed_report_preserved:true,complete_preserved_programs:preserved,complete_new_input_derivation:runnerProof,whole_decoder_source_binding_review:decoderProof,complete_data_audit:dataAudit,complete_recomputed_tensor_and_wire_observations:observations,complete_independently_planned_events:eventChecks,complete_observation_roles:plan.complete_observation_roles,complete_legacy_private_work_routes:legacyRoutes,complete_forward_values:forward,complete_leaf_gradient_lifecycle:gradients,complete_saved_lifecycle:saved,complete_legacy_saved_and_gradient_binding_lifecycle:completeLegacySavedAndBindings,all_three_original_inputs_and_seed_values_geometry_Version_unchanged:true,two_successful_ordinary57_cycles:true,wrong_seed2_and_freed10_complete_public_rollback:true,public_references_released:14,all_stale_public_handles_refused_atomically:true,complete_final_empty_Owner:finalEmpty,source_entry_attempts:111,public_commands:110,growth_retries:1,whole_states_reconstructed:dataAudit.counts.states,new_legacy_query_lookup_coverage:legacyCoverage.complete_new_blocks.filter(x=>x.startsWith("ranknlegacy202_query_lookup.")),complete_legacy202_coverage:legacyCoverage,source_model_reexecuted_by_reader:false,native_initializer_executed:false,native_executed:false,Torch_executed:false,full_pytorch_rewrite_complete:false};
}