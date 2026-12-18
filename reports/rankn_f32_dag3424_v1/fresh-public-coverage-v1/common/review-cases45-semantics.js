function reviewDag3424Coverage45Semantics(raw,inputRaw,caseIndex,support,genericRaw){
 "use strict";
 const U=new Function(support.complete_identity_utility)(),id=U.identity,checks=[],need=(v,m)=>{if(!v)throw Error("coverage"+caseIndex+" semantic: "+m);checks.push(m);};
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v,same=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b)),equal=(a,b,m)=>need(same(a,b),m);
 const specs={
  4:{report:{bytes:1832391,sha256:"deab85c594e984e1f0cbbecb50c6d638c710ea8f8111800866e0896e121c4da3"},input:{bytes:1444881,sha256:"14889451b39c8df29c9956dd635e0e1c007b7dfc0deaefff41366503e5eb9120"},generic:{bytes:300819,sha256:"4bad48d3597a393a34524834cf2d8256e2b16c27b229d49ee552e6db2823e7e6"},commands:65,attempts:66,states:33,tensors:13},
  5:{report:{bytes:2330997,sha256:"cdedd0cf6717e927017cd3515473c331b043ea689d4230a02bb8ca06563af4f1"},input:{bytes:1443186,sha256:"a65939a0b65d2482ffba10c650f2d8a93c73c1783beda2cf6a0346264b3527a0"},generic:{bytes:352994,sha256:"917f70fd2ab059483224e079bbf2eab3cfce84dfc63232dcfcda8b698c159d60"},commands:76,attempts:77,states:39,tensors:16}};
 need(Number.isSafeInteger(caseIndex)&&[4,5].includes(caseIndex),"fixed two actual case profiles");
 const spec=specs[caseIndex];equal(id(raw),spec.report,"whole immutable actual report");equal(id(inputRaw),spec.input,"whole immutable actual execution input");
 equal(id(support.complete_state_decoder),{bytes:17782,sha256:"4941f6470a0adfc6238c00c1609d6286f5bbcc5d80ab88d74304a3cae25fbe57"},"unchanged original complete data decoder");
 const B=eval("("+support.complete_state_decoder+")")(id,U.digest),input=B.strictJSON(inputRaw),r=B.strictJSON(raw);
 for(const[field,pin]of Object.entries(input.fixed_code_identities))equal(id(input[field]),pin,"entire original executed code "+field);
 equal(input.complete_identity_utility,support.complete_identity_utility,"same exact original identity utility");
 const derive=eval("("+input.complete_runner_generator+")"),runner=derive({identityCode:input.complete_identity_utility,complete_original:input.complete_runner_derivation.complete_original,edits:input.complete_runner_derivation.edits});
 need(runner===input.complete_runner&&runner===input.complete_runner_derivation.complete_derived,"complete original runner derivation and both inverses");
 equal(id(runner),{bytes:17713,sha256:"6d4029d4980e8486aa636c155a4ba94590ab545f54d634ae812177c95ade4e5c"},"old17 and six-case runner unchanged");
 equal(id(input.complete_tensor_capture),{bytes:4649,sha256:"5f2eb4198fa376f3cf531ea508f76b9b0363cb72d984a6b4cbeb4f139108fa96"},"whole original nonretained capture");
 equal(id(input.complete_original_final_empty_Owner_reader),{bytes:6990,sha256:"5d02a5e6925b105da421dc359062a24dc8137d61fdb7aed74578f9a934255de5"},"whole original empty-Owner reader");
 equal(id(support.complete_six_fixture_packet_raw),{bytes:223114,sha256:"0b21ae61c4ac5624e589b9c1365c10478e2ee4fd0eb5f592cb4e8df5e872d10a"},"complete finite fixture source");
 const six=B.strictJSON(support.complete_six_fixture_packet_raw),regenerated=eval("("+six.complete_generator+")")(six.complete_original_inputs,six.complete_positive_source,id);
 equal(regenerated,six.complete_derived,"complete six-case finite mathematics and all derivations");
 const c=input.complete_case,reference=eval("("+input.complete_reverse_reference+")")(c);
 equal(c,regenerated.cases[caseIndex],"whole exact mathematical fixture");equal(reference,input.complete_reference,"entire independent finite reference");
 equal(reference,regenerated.references.find(x=>x.name===c.name).reference,"whole derived reference");
 equal(id(JSON.stringify(c)),input.fixture_identity,"whole finite fixture identity");equal(id(JSON.stringify(reference)),input.reference_identity,"whole finite reference identity");
 equal(r.case,c,"entire actual fixture");equal(r.expected_finite_reference,reference,"entire actual reference");
 if(caseIndex===5)equal(c,six.complete_original_inputs.complete_cases[16],"entire F64 original17 case16 unchanged");
 equal(r.source,B.sourcePin,"entire exact3424 source");equal(r.original_initial,B.initialPin,"original64slots131072pool initialization");
 equal(input.complete_source_composition_report.candidate,B.sourcePin,"actual execution input targets exact3424");
 need(r.schema==="heptatorch.current3424-matmul-nonretaining.complete-public-source-case.v1"&&r.status==="PASS_COMPLETE_FINITE_CURRENT3424_NONRETAINING_PUBLIC_SOURCE_MODEL"&&r.mode==="candidate","original actual schema/status/mode");
 equal(id(genericRaw),spec.generic,"entire immutable previously completed root generic audit");
 const generic=B.strictJSON(genericRaw);need(generic.status==="PASS_COMPLETE_FIXED_SOURCE_REPORT_DECODE_AND_BINDINGS_ONLY","existing generic entire-state/entry/frame binding status");
 equal(generic.source_report,spec.report,"generic bound to exact whole actual report");equal(generic.source,r.source,"generic exact source");equal(generic.original_initial,r.original_initial,"generic exact original initial");
 for(const[k,v]of Object.entries({public_frames:spec.commands,source_attempts:spec.attempts,states:spec.states,phases:spec.commands,tensors:spec.tensors,descriptor_words:84*spec.tensors}))need(generic.counts[k]===v,"complete generic count "+k);
 equal(generic.complete_original_entry_attempts,r.complete_original_entry_attempts,"all original internal entry receipts exactly bound");
 const auditedStates=new Set;for(const a of generic.complete_state_reconstruction_audit){need(!auditedStates.has(a.state_key)&&r.complete_states[a.state_key],"unique complete previously decoded state");auditedStates.add(a.state_key);equal(a.identity,r.complete_states[a.state_key].identity,"full generic state identity");need(a.full_bytes_compared===a.identity.bytes&&a.all_before_bytes_and_result_checked===true,"generic whole-state byte audit");}
 need(auditedStates.size===spec.states&&Object.keys(r.complete_states).length===spec.states,"all actual source states covered by pinned generic audit");
 need(generic.complete_public_frame_audit.length===spec.commands,"all generic public-frame receipts");for(const a of generic.complete_public_frame_audit){const h=r.public_source_histories[a.index];need(h&&h.label===a.label,"generic frame order");for(const k of ["request","response","before","after","status","value"])equal(a[k],h[k],"generic full frame binding "+a.index+" "+k);}
 const initial=B.hex(r.complete_original_initial_state_hex,"whole original initial"),cache=new Map;
 equal(id(initial),r.original_initial,"all complete fixed initial bytes");
 function state(pin){if(pin.sha256===r.original_initial.sha256){equal(pin,r.original_initial,"initial state identity");return initial;}if(cache.has(pin.sha256))return cache.get(pin.sha256);const row=r.complete_states[pin.sha256];need(row,"complete semantic state exists");equal(pin,row.identity,"semantic state full identity");const b=B.decodeRow(initial,r.original_initial,pin.sha256,row).bytes;cache.set(pin.sha256,b);while(cache.size>2)cache.delete(cache.keys().next().value);return b;}
 const capture=eval("("+input.complete_tensor_capture+")"),emptyOwner=eval("("+input.complete_original_final_empty_Owner_reader+")"),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
 const get=(b,at)=>B.get(b,at,"complete semantic u64"),put=(b,at,n)=>{need(Number.isSafeInteger(at)&&at>=0&&at+8<=b.length,"semantic expected u64 extent");new DataView(b.buffer,b.byteOffset,b.byteLength).setBigUint64(at,BigInt(n),true);};
 let cursor=0,observation=0,current=r.original_initial;const tokens={},live=[],inputTensors={},captures=[],frames=[],bindings=[],savedSnapshots=[],mutations=[],heldChecks=[],releaseAudit=[],cycles=[];
 const projection=t=>({dtype:t.dtype,shape:t.shape,strides:t.strides,offset_bytes:t.offset_bytes,physical_hex:t.physical_hex,logical_hex:t.logical_hex,storage:t.complete_descriptor_words[27],version_handle:t.complete_descriptor_words[28],version:t.complete_Version_row[2]});
 function take(label,words,status=0,value=undefined,requestHex=null){
  need(cursor<r.public_source_histories.length,"complete next public command "+label);const h=r.public_source_histories[cursor],index=cursor++;
  need(h.label===label,"exact public command order "+label);equal(h.request_words,[[...words,...Array(8-words.length).fill(0)].map(String)],"entire public command words "+label);
  need(h.status===String(status),"exact public status "+label);if(value!==undefined)need(h.value===String(value),"exact public result "+label);
  equal(h.before,current,"complete previous committed endpoint "+label);
  if(requestHex===null)need(h.request.bytes===96,"no unadmitted payload "+label);else need(h.request_hex===requestHex,"entire literal request and physical input "+label);
  if(status!==0){equal(h.before,h.after,"public refusal commits no Owner byte "+label);need(B.equalBytes(state(h.before),state(h.after)),"every Owner byte on public refusal "+label);}
  current=h.after;frames.push({index,label,status:h.status,value:h.value,before:h.before,after:h.after,entire_words_and_payload_checked:true});return h;
 }
 function ownerAudit(label){const h=take(label,[53],0,1);equal(h.before,h.after,"read-only whole public53 Owner audit "+label);}
 function direct(handle,pin=current){return capture(state(pin),handle);}
 function tensor(handle,label,expected){
  need(observation<r.complete_tensor_observations.length,"next entire tensor observation "+label);const o=r.complete_tensor_observations[observation],index=observation++,before=current;
  need(o.label===label,"complete tensor observation order "+label);equal(o.state,before,"exact complete observation state "+label);
  const t=direct(handle);equal(t,o.tensor,"all84 words/Tensor/Storage/Version/geometry/physical/logical bytes "+label);
  const opcode=t.requires_grad==="1"||BigInt(t.complete_descriptor_words[50])>1n||(t.dtype===4&&t.complete_descriptor_words[50]!=="0")?202:147;
  const query=take(label+":query",[opcode,1,2,handle]),read=take(label+":read",[opcode,1,3,handle]);
  equal(query.before,query.after,"individual complete public query is read-only "+label);equal(read.before,read.after,"individual complete public read is read-only "+label);equal(current,before,"entire public observation is read-only "+label);
  const qb=B.hex(query.response_hex,"complete query response"),rb=B.hex(read.response_hex,"complete read response");
  need(qb.length===64+8*t.complete_expected_public_query.length,"entire query response extent "+label);equal(Array.from({length:t.complete_expected_public_query.length},(_,i)=>String(get(qb,64+8*i))),t.complete_expected_public_query,"every query field "+label);
  need(rb.length===64+t.logical_hex.length/2&&hex(rb.subarray(64))===t.logical_hex,"all logical read bytes from actual physical stride gather "+label);
  if(expected){need(t.dtype===c.dtype,"fixed dtype "+label);equal(t.shape,expected.shape,"whole expected shape "+label);need(t.logical_hex===expected.logical_hex,"every independently expected logical bit "+label);}
  captures.push({index,label,state:before,handle:String(handle),descriptor_offset:t.descriptor_offset,identity:id(JSON.stringify(t)),complete_capture_reexecuted:true,all_query_and_read_fields_checked:true});return t;
 }
 function create(name,row){
  const geometry=[row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides],body=B.hex(row.physical_hex,"whole fixture input"),geoBytes=geometry.length*8,request=new Uint8Array(96+geoBytes+body.length),words=[147,1,1,96,geoBytes,96+geoBytes,body.length,0],header=[3688527548797375560n,1n,BigInt(request.length),0n,...words.map(BigInt),...geometry.map(BigInt)];
  header.forEach((n,i)=>put(request,8*i,n));request.set(body,96+geoBytes);
  const h=take("create:"+name,words,0,undefined,hex(request));need(h.value&&h.value!=="0"&&!live.includes(h.value),"new original public generation handle "+name);tokens[name]=h.value;live.push(h.value);
  if(row.requires)take("enable-required:"+name,[202,1,1,h.value],0,h.value);
  return h.value;
 }
 function ownerRow(raw,kind,token,requireLive=true){
  const t=B.uint(String(token),"complete typed Owner token"),slots=Number(get(raw,139280)),slot=Number(t&0xffffffn);
  need((t>>24n&255n)===BigInt(kind)&&slot>=1&&slot<=slots,"exact typed Owner slot");
  const at=139264+128+((kind-1)*slots+slot-1)*64,words=Array.from({length:8},(_,i)=>String(get(raw,at+8*i)));
  if(requireLive)need(words[0]===String(t>>32n)&&words[1]==="1","complete live Owner generation");
  return{at,words,token:String(token),kind};
 }
 function binding(name,gradient,label){
  const t=direct(tokens[name]),d=t.complete_descriptor_words;
  if(gradient)need(d[45]==="1"&&d[48]===gradient.node&&d[49]===gradient.complete_descriptor_words[40]&&BigInt(gradient.complete_descriptor_words[50])>=1n,"complete actual private leaf-gradient binding "+label+" "+name);
  else need(d[45]==="0"&&d[48]==="0"&&d[49]==="0","all cleared or absent private leaf-gradient fields "+label+" "+name);
  bindings.push({label,name,state:current,target:t,expected_gradient:gradient?{handle:gradient.handle,node:gradient.node,uid:gradient.complete_descriptor_words[40]}:null});
 }
 function graphSnapshot(label,original=null,freed=false){
  const rawState=state(current),rows=[],stale=[];
  for(const op of c.operations){
   const t=direct(tokens[op.name]),d=t.complete_descriptor_words,pa=direct(tokens[op.a]),pb=direct(tokens[op.b]);
   need(t.dtype===c.dtype&&t.requires_grad==="1"&&d[5]==="25","complete original op25 graph dtype "+label+" "+op.name);
   if(!freed)need(d[6]===pa.node&&d[7]===pb.node,"complete unfreed original parent-node graph relation "+label+" "+op.name);
   need(t.complete_tensor_row[7]==="0","original nonleaf retain flag stays disabled "+label+" "+op.name);
   const old=original&&original.targets.find(x=>x.name===op.name);
   if(freed){
    need(old&&d[35]==="0"&&d[36]==="0"&&d[41]==="1","both Saved identities cleared and graph marked freed "+op.name);
    for(const s of old.saved){const dead=ownerRow(rawState,5,s.token,false);need(dead.words[0]!==String(BigInt(s.token)>>32n)||dead.words[1]==="0","original Saved token is no longer live "+op.name+" "+s.field);}
    rows.push({name:op.name,handle:t.handle,tensor:t,saved:[],freed:true});continue;
   }
   need(d[41]==="0"&&d[35]!=="0"&&d[36]!=="0","both Saved slots and unfreed graph "+label+" "+op.name);
   const saved=[];
   for(const[field,parentName,parent]of [[35,op.a,pa],[36,op.b,pb]]){
    const token=d[field],row=ownerRow(rawState,5,token),words=row.words,storage=ownerRow(rawState,2,words[2]),version=ownerRow(rawState,3,words[3]),pd=parent.complete_descriptor_words;
    need(words[2]===pd[27]&&words[3]===pd[28]&&words[5]===pd[29]&&words[7]==="0","whole Saved Storage/Version/offset/private fields "+label+" "+op.name+" "+field);
    equal(storage.words,parent.complete_storage_row,"Saved binds exact complete parent Storage row");equal(version.words,parent.complete_Version_row,"Saved binds exact complete parent Version row");
    const available=BigInt(storage.words[3])>=BigInt(pd[29])?BigInt(storage.words[3])-BigInt(pd[29]):0n;need(words[6]===String(available),"complete original Saved byte extent");
    if(old){const previous=old.saved.find(x=>x.field===field);need(previous&&previous.token===token,"original Saved generation identity preserved");equal(words,previous.complete_row,"all original Saved words preserved");}
    else need(words[4]===version.words[2],"Saved initially captures current parent Version");
    const item={field,token,parent:parentName,complete_row:words,complete_Storage_row:storage.words,complete_Version_row:version.words,expected_version:words[4],live_version:version.words[2],stale:words[4]!==version.words[2]};
    if(item.stale)stale.push({operation:op.name,field,parent:parentName,token,expected:words[4],actual:version.words[2]});saved.push(item);
   }
   rows.push({name:op.name,handle:t.handle,tensor:t,saved,freed:false});
  }
  const result={label,state:current,targets:rows,stale};savedSnapshots.push(result);return result;
 }
 function clear(names,label){
  for(const name of names){take(label+":"+name,[92,tokens[name],0],0,1);binding(name,null,label);}
 }
 function publicCount(raw){const w=B.uint(raw,"raw original public-count word");if(w===1n)return 1n;const low=w&4294967295n;return(w>>32n)===1n&&low>=2n?low:0n;}
 const leafNames=Object.keys(c.inputs).filter(name=>c.inputs[name].requires);
 ownerAudit("initial-complete-Owner-audit");
 for(const[name,row]of Object.entries(c.inputs)){
  const h=create(name,row),t=tensor(h,"input:"+name);
  need(t.requires_grad===String(row.requires)&&t.dtype===row.dtype&&t.physical_hex===row.physical_hex&&t.offset_bytes===String(row.offset*t.width),"all literal input data/dtype/offset/required flags "+name);
  equal(t.shape,row.shape,"all literal input dimensions "+name);equal(t.strides,row.strides,"all literal input physical strides "+name);inputTensors[name]=t;
 }
 const seed=create("seed",c.seed),seedBefore=tensor(seed,"seed-before",reference.seed);
 for(const op of c.operations){
  need(op.kind==="matmul","fixed original operation kind");const h=take("forward:"+op.name,[32,tokens[op.a],tokens[op.b]]);
  need(h.value&&h.value!=="0"&&!live.includes(h.value),"complete distinct forward public handle "+op.name);tokens[op.name]=h.value;live.push(h.value);
  const t=tensor(h.value,"forward-result:"+op.name,reference.forward[op.name]);need(t.requires_grad==="1","forward graph requires gradient "+op.name);ownerAudit("Owner-after-forward:"+op.name);
 }
 const root=tokens[c.operations.at(-1).name],defaultRetention=take("current-nonleaf-retention-remains-disabled",[94,root],0,0);
 equal(defaultRetention.before,defaultRetention.after,"public94 has no Owner mutation");
 const initialSaved=graphSnapshot("all-forward-before-any-mutation");need(initialSaved.stale.length===0,"all original graph Saved references initially fresh");
 for(const name of leafNames)binding(name,null,"before-any-backward");
 let wrongSeed=null,mutation=null;
 if(c.wrong_seed){need(caseIndex===4&&c.wrong_seed_expected_error===2,"exact deep-Saved wrong-seed profile");const bad=create("wrong-seed",c.wrong_seed);wrongSeed=take("wrong-seed-atomic-refusal",[57,root,bad,1],2);}
 if(caseIndex===4){
  need(c.dtype===0&&c.backward_expected_error===6&&c.no_gradient_committed_on_refusal===true&&c.pre_backward_mutation.input==="a"&&c.pre_backward_mutation.public_opcode===201&&c.pre_backward_mutation.no_grad===1&&c.pre_backward_mutation.value===0.25,"exact deep-Saved mutation fixture");
  const mut=c.pre_backward_mutation,h=tokens[mut.input],beforeTensor=tensor(h,"before-Saved-Version-mutation"),beforePin=current,beforeBytes=state(beforePin);
  const scalar=new Uint8Array(4);new DataView(scalar.buffer).setFloat32(0,mut.value,true);const word=BigInt(new DataView(scalar.buffer).getUint32(0,true));
  const fill=take("public-inplace-no-grad-fill",[201,1,1,h,word,1,0,0]),afterPin=current,afterTensor=tensor(h,"after-Saved-Version-mutation"),afterBytes=state(afterPin),expected=Uint8Array.from(beforeBytes);
  need(beforeTensor.complete_descriptor_words[27]===afterTensor.complete_descriptor_words[27]&&beforeTensor.complete_descriptor_words[28]===afterTensor.complete_descriptor_words[28],"in-place mutation preserves exact original Storage and Version identities");
  const slots=Number(get(beforeBytes,139280)),dataBase=139264+144+552*slots,physicalBase=dataBase+Number(BigInt(beforeTensor.complete_storage_row[2])),width=beforeTensor.width,positions=[];
  need(width===4,"F32 mutation width");
  for(let i=0;i<Number(beforeTensor.numel);i++){let n=BigInt(i),at=BigInt(beforeTensor.offset_bytes);for(let axis=beforeTensor.rank-1;axis>=0;axis--){const dim=BigInt(beforeTensor.shape[axis]);at+=(n%dim)*BigInt(beforeTensor.strides[axis])*4n;n/=dim;}need(n===0n,"complete strided mutation index");const absolute=physicalBase+Number(at);need(absolute>=physicalBase&&absolute+4<=physicalBase+beforeTensor.physical_hex.length/2,"actual physical mutation bounds");expected.set(scalar,absolute);positions.push({logical_index:i,absolute_offset:absolute,exact_scalar_hex:hex(scalar)});}
  const version=ownerRow(beforeBytes,3,beforeTensor.complete_descriptor_words[28]),versionBefore=BigInt(version.words[2]);need(versionBefore<18446744073709551615n,"version increment does not wrap");put(expected,version.at+16,versionBefore+1n);
  need(B.equalBytes(expected,afterBytes),"every Owner byte equals only exact strided scalar writes and one Version increment");
  equal(id(expected),afterPin,"full expected mutation result identity");
  const byteChanges=[];for(let i=0;i<beforeBytes.length;i++)if(beforeBytes[i]!==afterBytes[i])byteChanges.push({offset:i,before:beforeBytes[i],after:afterBytes[i]});
  need(afterTensor.complete_Version_row[2]===String(versionBefore+1n),"actual Version increments exactly once");
  const expectedLogical=Array(Number(afterTensor.numel)).fill(hex(scalar)).join("");need(afterTensor.logical_hex===expectedLogical,"all six actual F32 logical values become exact quarter");
  mutation={input:mut.input,before:beforeTensor,after:afterTensor,fill_status:fill.status};equal(r.actual_Version_mutation,mutation,"complete recorded before/after mutation captures");
  mutations.push({before:beforePin,after:afterPin,full_bytes_compared:beforeBytes.length,exact_physical_writes:positions,Version_token:beforeTensor.complete_descriptor_words[28],Version_row_offset:version.at,Version_before:String(versionBefore),Version_after:String(versionBefore+1n),complete_byte_differences:byteChanges,all_other_Owner_bytes_unchanged:true});
  const mutatedSaved=graphSnapshot("after-public201-before-backward",initialSaved);need(mutatedSaved.stale.length===1,"exactly one original deep Saved Version is stale");const stale=mutatedSaved.stale[0];need(stale.operation==="m"&&stale.field===35&&stale.parent==="a"&&stale.expected===String(versionBefore)&&stale.actual===String(versionBefore+1n),"stale Saved is the deepest m left parent a");
  const refusedBefore=current,first=take("backward-first-retained",[57,root,seed,1],6);equal(current,refusedBefore,"full deep-Saved6 committed Owner atomicity");
  const afterRefusal=graphSnapshot("after-deep-Saved6",initialSaved);equal(afterRefusal.stale,mutatedSaved.stale,"failed backward preserves exact Saved mismatch");
  for(const name of leafNames){binding(name,null,"after-deep-Saved6");const zero=take("refused-backward-zero-gradient:"+name,[91,tokens[name]],0,0);equal(zero.before,zero.after,"zero-gradient getter does not mutate Owner "+name);}
  cycles.push({expected_error:6,observed_status:first.status,whole_Owner_atomic_refusal:true});
 }else{
  need(c.dtype===4&&!c.pre_backward_mutation&&!c.backward_expected_error&&!c.wrong_seed&&c.freed_backward_expected_error===7,"unchanged original F64 two-round fixture");
  const first=take("backward-first-retained",[57,root,seed,1],0,1),firstSaved=graphSnapshot("first-retained-after",initialSaved);need(firstSaved.stale.length===0,"all F64 retained Saved references remain fresh");
  const held={},firstGradients={};
  for(const name of leafNames){
   const got=take("first-get-gradient:"+name,[91,tokens[name]]);need(got.value&&got.value!=="0"&&!live.includes(got.value),"new first gradient public handle "+name);held[name]=got.value;live.push(got.value);
   const t=tensor(got.value,"first-gradient:"+name,reference.leaf_gradients[name]);need(t.requires_grad==="0","first F64 gradient has no autograd history");firstGradients[name]=t;binding(name,t,"first-gradient");
  }
  ownerAudit("Owner-first-backward-all-gradients");clear(leafNames,"clear-first-binding");ownerAudit("Owner-first-clear-with-held-public-gradients");
  const heldAfterClear={};for(const name of leafNames){const t=tensor(held[name],"held-first-after-clear:"+name,reference.leaf_gradients[name]);equal(projection(t),projection(firstGradients[name]),"every first held value/geometry/Storage/Version bit after clear "+name);heldAfterClear[name]=t;heldChecks.push({phase:"first-clear",name,old:projection(firstGradients[name]),actual:projection(t),equal:true});}
  cycles.push({retain_graph:1,backward_status:first.status,leaf_gradients:firstGradients,held_after_clear:heldAfterClear});
  const second=take("backward-second-freeing",[57,root,seed,0],0,1);graphSnapshot("second-freeing-after",initialSaved,true);
  const secondGradients={};
  for(const name of leafNames){
   const got=take("second-get-gradient:"+name,[91,tokens[name]]);need(got.value&&got.value!=="0"&&!live.includes(got.value)&&got.value!==held[name],"new second gradient public handle "+name);live.push(got.value);
   const t=tensor(got.value,"second-gradient:"+name,reference.leaf_gradients[name]);need(t.requires_grad==="0","second F64 gradient has no autograd history");
   need(t.complete_descriptor_words[27]!==firstGradients[name].complete_descriptor_words[27]&&t.complete_descriptor_words[28]!==firstGradients[name].complete_descriptor_words[28],"new gradient has distinct Storage and Version while original is held "+name);
   secondGradients[name]=t;binding(name,t,"second-gradient");
  }
  const heldAfterSecond={};for(const name of leafNames){const t=tensor(held[name],"held-first-after-second:"+name,reference.leaf_gradients[name]);equal(projection(t),projection(firstGradients[name]),"every old held value/geometry/Storage/Version after second backward "+name);heldAfterSecond[name]=t;heldChecks.push({phase:"second-backward",name,old:projection(firstGradients[name]),actual:projection(t),equal:true});}
  clear(leafNames,"clear-second-binding");ownerAudit("Owner-second-clear");
  const freedBefore=current,freed=take("after-freed-ordinary57",[57,root,seed,0],7);equal(current,freedBefore,"freed7 entire committed Owner unchanged");
  for(const name of leafNames){binding(name,null,"after-freed7");equal(projection(direct(held[name])),projection(firstGradients[name]),"old held first gradient survives freed7 "+name);equal(projection(direct(secondGradients[name].handle)),projection(secondGradients[name]),"held second gradient survives freed7 "+name);}
  cycles.push({retain_graph:0,backward_status:second.status,leaf_gradients:secondGradients,first_held_after_second:heldAfterSecond,freed_graph_status:freed.status,freed_graph_complete_Owner_unchanged:true});
  need(r.actual_Version_mutation===null,"original F64 fixture has no mutation");
 }
 const seedAfter=tensor(seed,"seed-after-all-graph-actions",reference.seed);equal(projection(seedAfter),projection(seedBefore),"all seed physical/logical/geometry/Storage/Version values preserved");
 for(const[name,before]of Object.entries(inputTensors)){
  const after=tensor(tokens[name],"input-final-before-release:"+name);
  equal(projection(after),projection(caseIndex===4&&c.pre_backward_mutation.input===name?mutation.after:before),"all final leaf physical/logical/geometry/Storage/Version values "+name);
 }
 for(const h of [...live].reverse()){
  need(live.filter(x=>x===h).length===1,"one real acquired public reference in original case");const before=direct(h);need(publicCount(before.complete_descriptor_words[25])===1n,"one actual decoded public reference before release");
  const released=take("release-public:"+h,[202,1,4,h]);live.splice(live.lastIndexOf(h),1);const stale=take("released-public-handle-refusal:"+h,[147,1,2,h],1);
  releaseAudit.push({handle:h,release_status:released.status,release_before:released.before,release_after:released.after,stale_query_status:stale.status,complete_stale_query_rollback:true});
 }
 need(live.length===0,"every actual acquired public handle released once");ownerAudit("final-complete-Owner-audit");
 need(cursor===spec.commands&&cursor===r.public_source_histories.length&&observation===spec.tensors&&observation===r.complete_tensor_observations.length,"every ordered public frame and complete tensor observation consumed exactly");
 equal(r.cycles,cycles,"entire correct branch-specific backward record; deep-Saved refusal is not a two-success trajectory");
 equal(r.nonleaf_retention_default_query,{status:"0",value:"0",whole_Owner_unchanged:true,enabled:false,setter93_called:false},"entire original default-retention observation");
 equal(r.wrong_seed_refusal,wrongSeed?{status:"2",whole_rollback:true}:null,"complete expected wrong-seed refusal record");
 need(r.forward_completed===true&&r.actual_forward_refusals.length===0,"all declared forward operations completed");
 equal(r.final,current,"entire final committed identity");equal(generic.final,current,"original generic final identity");
 const finalOwner=emptyOwner(state(current),[]);equal(finalOwner,r.complete_final_empty_Owner,"all original final empty Owner tables/pages/retired nodes reexecuted");equal(finalOwner,generic.complete_final_empty_Owner,"same exact final empty Owner already bound by original generic audit");
 need(r.scope.actual_python===false&&r.scope.actual_native===false&&r.scope.actual_Torch===false&&r.scope.active_nonleaf_retention_enabled_in_this_case===false&&r.scope.whole_current3424===true,"original source-only qualification preserved");
 const result={schema:"heptatorch3424.coverage45-independent-complete-semantics-review.v1",status:"PASS_COMPLETE_FIXED_SOURCE_TRAJECTORY_SEMANTICS",case_index:caseIndex,case_name:c.name,source:r.source,complete_actual_report:spec.report,complete_actual_execution_input:spec.input,complete_existing_root_generic_audit:spec.generic,complete_existing_root_generic_counts:generic.counts,complete_fixture_reference:{fixture:input.fixture_identity,reference:input.reference_identity,whole_six_fixture_reconstruction_equal:true,exact_math_report:regenerated.exact_report,original17_case16_unchanged:caseIndex===5},complete_original_runner_and_code_pins:input.fixed_code_identities,complete_semantic_checks:checks,complete_public_frame_semantics:frames,complete_tensor_semantics:captures,complete_leaf_gradient_bindings:bindings,complete_graph_Saved_lifecycle:savedSnapshots,complete_physical_mutation_and_all_Owner_byte_proof:mutations,complete_held_gradient_preservation:heldChecks,complete_public_release_semantics:releaseAudit,complete_branch_specific_cycles:cycles,complete_original_final_empty_Owner:finalOwner,final:current,scope:{pure_data_reviewer_executed:true,existing_pinned_generic_full_state_and_entry_audit_reused:true,generic_full_state_audit_reexecuted:false,complete_semantic_state_reconstruction_cache_entries:2,every_original_public_frame_consumed:true,every_original_tensor_capture_reexecuted:true,whole_physical_strides_and_exact_logical_values_verified:true,whole_error_committed_Owner_atomicity_verified:true,original_empty_Owner_reader_reexecuted:true,HIA_source_reexecuted:false,new_HIA_VM_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,native_qualification:"HOLD"}};
 cache.clear();return result;
}