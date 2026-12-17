function verify_resource_case(r,recipe,identity) {
 const need=(ok,why)=>{if(!ok)throw Error("resource source readback "+recipe.index+": "+why);};
 const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
 const same=(a,b)=>canonical(a)===canonical(b),U=1n<<64n,TAG=1n<<63n,B=139264;
 const bytes=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"canonical whole hex");const a=new Uint8Array(s.length/2);for(let i=0;i<a.length;i++)a[i]=parseInt(s.slice(2*i,2*i+2),16);return a;};
 const hex=a=>Array.from(a,x=>x.toString(16).padStart(2,"0")).join("");
 const size=x=>{x=BigInt(x);need(x>=0n&&x<=BigInt(Number.MAX_SAFE_INTEGER),"bounded whole extent");return Number(x);};
 const q=(a,o)=>{need(Number.isSafeInteger(o)&&o>=0&&o+8<=a.length,"whole word bound");return new DataView(a.buffer,a.byteOffset,a.byteLength).getBigUint64(o,true);};
 const fact=x=>({bytes:x.bytes,sha256:x.sha256});
 const bind=(a,f)=>need(same(identity(a),f),"whole bytes/SHA256 binding");
 const words=(a,o,n)=>Array.from({length:n},(_,i)=>String(q(a,o+i*8)));
 function response(raw,requests,status,publicReply) {
  need(raw.length>=32&&q(raw,0)===3688536413609874504n&&q(raw,8)===3n&&q(raw,24)===BigInt(status),"complete response header");
  let at=32,success=0,errors=0;const rows=[];
  while(at<raw.length){need(at+32<=raw.length&&rows.length<requests.length,"complete reply record");const opcode=q(raw,at),error=q(raw,at+8),value=q(raw,at+16),length=size(q(raw,at+24));need(opcode===BigInt(requests[rows.length][0]),"reply opcode order");at+=32;need(at+length<=raw.length,"whole reply payload");rows.push({opcode:String(opcode),error:String(error),value:String(value),payload_hex:hex(raw.slice(at,at+length))});at+=length;if(error===0n)success++;else{errors++;need(error===BigInt(status)&&at===raw.length,"one final matching failed record");}}
  need(at===raw.length&&q(raw,16)===BigInt(success)&&errors<=1,"whole response EOF/success count");
  if(status==="0")need(rows.length===requests.length&&errors===0,"all successful replies");
  if(publicReply&&status!=="0")need(raw.length===32&&success===0&&rows.length===0,"original atomic public refusal");
  return{rows,success,errors};
 }
 need(same(r.recipe,recipe)&&[1417,1429,1435,2857,2869,2875].includes(recipe.index),"whole original recipe");
 need(r.schema==="heptatorch.scoped-main-typed-triangle.original-resource-source-model.v1"&&r.status==="PASS_COMPLETE_FINITE_SOURCE_INTERPRETER_RESOURCE_CASE_ONLY","strict complete source result");
 need([20971520,134217728].includes(r.address_limit),"unchanged original address-space limit");
 const scope=r.scope;
 for(const k of ["native_executed","Torch_executed","Python_executed","native_Owner_pointer_qualified","original_Python_comparator_executed","actual_RLIMIT_observed"])need(scope[k]===false,"not claimed "+k);
 for(const k of ["source_only","original_actual_Torch_reference_still_required","successful_below_limit_allocations_assumed","original_native_resource_gate_still_required"])need(scope[k]===true,"explicit scope "+k);
 const cas=r.complete_owner_state_archive;
 need(cas.schema==="heptatorch.source-owner-complete-state-cas.v1"&&cas.block_size===16384&&cas.all_complete_owner_and_trial_bytes_retained===true&&cas.native_pointer_or_live_witness_observed===false,"complete CAS scope");
 const blockBytes=new Map(),usedBlocks=new Set(),usedStates=new Set();let uniqueBytes=0,allStateBytes=0;
 for(const [sha,b]of Object.entries(cas.blocks)){const a=bytes(b.hex);need(sha===b.sha256&&a.length>0&&a.length<=16384,"complete block key/length");bind(a,fact(b));blockBytes.set(sha,a);uniqueBytes+=a.length;}
 function reconstruct(m) {const a=new Uint8Array(m.bytes);let at=0;for(const b of m.blocks){const raw=blockBytes.get(b.sha256);need(raw&&b.offset===at&&b.bytes===raw.length&&b.bytes===Math.min(16384,m.bytes-at),"complete sequential block extent");a.set(raw,at);at+=raw.length;usedBlocks.add(b.sha256);}need(at===m.bytes,"whole state block EOF");return a;}
 for(const [sha,m]of Object.entries(cas.manifests)){need(sha===m.sha256&&m.block_size===16384&&Number.isSafeInteger(m.bytes)&&m.bytes>0,"complete state manifest");const raw=reconstruct(m);bind(raw,fact(m));allStateBytes+=raw.length;}
 need(usedBlocks.size===blockBytes.size,"entire block census");
 const state=f=>{const m=cas.manifests[f.sha256];need(m&&same(fact(m),f),"state fact resolves entire manifest");usedStates.add(f.sha256);return reconstruct(m);};
 const events=[],capture=f=>{need(cas.manifests[f.sha256]&&same(fact(cas.manifests[f.sha256]),f),"all capture events resolve");usedStates.add(f.sha256);events.push({ordinal:events.length,...f});};
 const init=r.complete_original_initialization,initial=state(init.after_owner),ir=bytes(init.request_hex),io=bytes(init.response_hex);
 bind(ir,init.request);bind(io,init.response);bind(new Uint8Array(0),init.before_owner);
 need(init.label==="initialize"&&ir.length===32&&same(words(ir,0,4),["3688527548797375560","0","32","0"]),"full original initialization request");
 response(io,[],"0",true);need(io.length===32&&init.source_initial_slots===64&&init.source_initial_pool===131072&&init.actual_native_pointer_or_live_observed===false&&init.successful_initial_OS_allocation_is_model_assumption===true,"original initialization scope");
 const fixed=new Uint8Array(305808),fv=new DataView(fixed.buffer);
 for(const [o,v]of [[8,1n],[64,3616483195992888392n],[139264,3616476577615795272n],[139272,2n],[139280,64n],[139288,131072n],[139296,1n],[139312,1n],[172168,131072n]])fv.setBigUint64(o,v,true);
 need(initial.length===fixed.length&&initial.every((v,i)=>v===fixed[i]),"all305808 original initial bytes, exact nine nonzero words");capture(init.after_owner);
 const leaf=recipe.kind==="leaf",history=r.complete_requests_and_replies,statuses={},labels=new Map(),parsed=new Map(),inventory=[];
 need(history.length===(leaf?84:99),"all original nonempty frames");
 let previous=init.after_owner,attempts=0,executed=0,retries=0,allocation=0,instructions=0,late=0,stale=0,requestRecords=0,publicRecords=0;
 for(let i=0;i<history.length;i++){
  const row=history[i],request=bytes(row.request_hex),reply=bytes(row.response_hex),commands=row.request_words;
  need(row.label.startsWith(recipe.id+":")&&!labels.has(row.label),"all distinct original labels");labels.set(row.label,row);
  bind(request,row.request);bind(reply,row.response);
  need(request.length>=96&&commands.length>0&&same(words(request,0,4),["3688527548797375560",String(commands.length),String(request.length),"0"])&&32+64*commands.length<=request.length,"complete request envelope/record extent");
  for(let j=0;j<commands.length;j++){need(commands[j].length===8,"eight full command words");for(let k=0;k<8;k++){const value=commands[j][k];need(typeof value==="string"&&/^(0|[1-9][0-9]*)$/.test(value)&&BigInt(value)<U&&q(request,32+j*64+k*8)===BigInt(value),"every unsigned input word");}}
  need(same(row.before,previous)&&same(row.before,row.before_owner_cas)&&same(row.after,row.after_owner_cas),"whole committed state chain/CAS");
  const before=state(row.before),after=state(row.after);
  need(q(before,0)===0n&&q(after,0)===0n&&row.error==="0"&&row.family==="225"&&q(after,4088)===225n&&q(before,4088)===(i===0?0n:225n),"source state mode/error, no native pointer claim");
  capture(row.before);let slots=q(before,B+16),pool=q(before,B+24);
  need(row.attempts.length>0&&row.attempts.length<=8,"complete bounded original retry loop");
  for(let j=0;j<row.attempts.length;j++){
   const a=row.attempts[j];attempts++;need(a.ordinal===j&&BigInt(a.slots)===slots&&BigInt(a.pool)===pool,"exact retry slot/pool selection");
   const capacity=BigInt(B+144)+552n*slots+pool;
   if(a.entry_executed===false){
    need(j>0&&j===row.attempts.length-1&&BigInt(a.requested_complete_object_bytes)===capacity&&capacity>BigInt(r.address_limit)&&a.address_limit===String(r.address_limit),"complete requested allocation greater than original limit");
    need(a.original_make_trial_status==="3"&&a.discarded_trial===true&&a.original_committed_state_retained===true&&a.actual_OS_allocation_observed===false&&row.status==="3"&&same(row.before,row.after)&&!("entry_source_instructions"in a)&&!("entry_response"in a),"original allocator failure branch, no invented native/entry execution");allocation++;continue;
   }
   need(BigInt(a.complete_trial_state.bytes)===capacity&&capacity<=BigInt(r.address_limit)&&same(a.complete_trial_state,a.complete_trial_owner_cas),"full attempted trial extent/CAS and conditional successful allocation");
   const trial=state(a.complete_trial_state);capture(a.complete_trial_state);
   need(q(trial,B+16)===slots&&q(trial,B+24)===pool&&String(q(trial,48))===a.hint_slots&&String(q(trial,56))===a.hint_pool,"entire actual trial capacity and HIA hints");
   if(slots===q(before,B+16)&&pool===q(before,B+24))need(same(a.cloned,row.before),"whole same-capacity clone byte identity");
   const inner=bytes(a.entry_response_hex);bind(inner,a.entry_response);
   need(BigInt(a.entry_returned)===BigInt(inner.length)&&a.semantic_error_commit==="0","whole entry extent/original semantic error branch");
   need(Number.isSafeInteger(a.entry_source_instructions)&&a.entry_source_instructions>0&&a.entry_source_instructions<=1000000000,"original full entry model budget");instructions+=a.entry_source_instructions;executed++;response(inner,commands,a.entry_status,false);
   if(j+1<row.attempts.length){need(a.entry_status==="3"&&a.discarded_trial_retry_from_original_committed===true&&(BigInt(a.hint_slots)>slots||BigInt(a.hint_pool)>pool),"only original failed-trial capacity growth");slots=BigInt(a.hint_slots)>slots?BigInt(a.hint_slots):slots;pool=BigInt(a.hint_pool)>pool?BigInt(a.hint_pool):pool;retries++;}
   else{need(a.entry_status===row.status,"last actual attempted/public status");if(row.status==="0")need(a.committed===true&&same(a.complete_trial_state,row.after)&&same(a.entry_response,row.response),"whole successful trial and reply committed");else need(a.discarded_trial===true&&same(row.before,row.after),"whole failed trial discarded");}
  }
  capture(row.after);const out=response(reply,commands,row.status,true);parsed.set(row.label,out);
  need(row.value===(row.status==="0"&&out.rows.length?out.rows[0].value:null),"complete first public result");requestRecords+=commands.length;publicRecords+=out.rows.length;statuses[row.status]=(statuses[row.status]||0)+1;
  if(row.label.endsWith(":late-invalid")){need(row.status==="7"&&same(row.before,row.after)&&same(commands.at(-1),["221","3","99","0","0","0","0","0"]),"original late status7 and whole rollback");late++;}
  if(row.label.endsWith(":released-permission")){need(row.status==="1"&&same(row.before,row.after),"original stale status1");stale++;}
  inventory.push({ordinal:i,label:row.label,request:row.request,response:row.response,before:row.before,after:row.after,status:row.status,requests:commands.length,public_response_records:out.rows.length,attempts:row.attempts.length});previous=row.after;
 }
 need(same(events,cas.events)&&usedStates.size===Object.keys(cas.manifests).length,"entire exact Owner/trial capture event order and manifest census");
 need(same(statuses,leaf?{"0":45,"1":8,"3":8,"7":23}:{"0":51,"1":11,"3":8,"7":29}),"all original success/refusal frame counts");
 need(attempts===history.length+10&&executed===history.length+2&&retries===10&&allocation===8,"two root growth attempts and eight resource retries/allocator refusals");
 need(same(history[0].request_words,[["60028","1","1","225","0","0","0","0"]])&&history[0].status==="0","separate explicit225 activation");
 need(r.complete_resource_controls.length===8,"whole original eight resource prefixes");
 for(let n=0;n<8;n++){
  const c=r.complete_resource_controls[n],p=labels.get(recipe.id+":resource-prefix-"+n),b=labels.get(recipe.id+":backward-"+n),l=labels.get(recipe.id+":backward-"+n+":late-invalid");
  need(c.index===n&&p&&b&&l&&p.status==="3"&&b.status==="0"&&same(c.request,p.request)&&same(c.response,p.response)&&same(c.entry_attempts,p.attempts),"complete recorded prefix/recovery wire");
  need(c.original_backward_opcode===recipe.backward_opcodes[n]&&c.original_backward_version===recipe.backward_versions[n]&&c.expected_allocation_status===3&&c.failed_frame_published_no_response===true&&c.same_source_session_original_backward_recovered===true,"unchanged original resource expectation/recovery");
  need(same(c.complete_before_owner,p.before)&&same(c.complete_after_owner,p.after)&&same(p.before,p.after)&&same(p.after,l.before)&&same(l.after,b.before),"all exact rollback and recovery committed bytes");
  need(p.request_words.length===3&&same(p.request_words[0],b.request_words[0])&&same(p.request_words[1],["147","1","1","224","1056","1280","8","0"])&&same(p.request_words[2],["60010","1","1","4261412866","9223372036854775807","0","0","0"]),"whole unchanged three original resource commands");
  need(same(b.request_words[0].slice(0,3),[String(recipe.backward_opcodes[n]),String(recipe.backward_versions[n]),"1"])&&b.request_words[0][5]==="1"&&same(b.request_words[0].slice(6),["0","0"]),"exact keep1 original backward");
  const request=bytes(p.request_hex);need(request.length===1288&&same(words(request,224,132),["4","64","0","1",...Array(62).fill("1"),"4096","4096",...Array(64).fill("0")])&&hex(request.slice(1280))==="000000000000f03f","all original giant_operand geometry/F64 bytes");
  need(p.attempts.length===2&&p.attempts[0].hint_slots==="64"&&p.attempts[0].hint_pool==="268435456"&&p.attempts[1].requested_complete_object_bytes==="268610192","whole source-computed original capacity request");
  const out=parsed.get(b.label);need(out.rows.length===1&&out.rows[0].value==="1"&&out.rows[0].payload_hex==="","original successful recovery acknowledgement");
 }
 const final=bytes(r.complete_final_state_hex);bind(final,r.complete_final_state);need(same(previous,r.complete_final_state)&&final.length===699024&&q(final,0)===0n&&q(final,4088)===225n,"entire final source state");
 need(state(r.complete_final_state).every((v,i)=>v===final[i]),"whole final CAS and retained raw hex equal");
 function phase(p) {
  const raw=state(p.state),slots=size(q(raw,B+16)),pool=size(q(raw,B+24)),start=B+144+552*slots;
  need(slots===64&&start+pool===raw.length,"complete raw table/pool extent");
  function row(kind,token){const t=BigInt(token),slot=size(t&0xffffffn);need((t>>24n&255n)===BigInt(kind)&&slot>0&&slot<=slots,"typed original table reference");const x=words(raw,B+128+((kind-1)*slots+slot-1)*64,8);need(x[0]===String(t>>32n)&&x[1]==="1","whole slot generation/live");return x;}
  const tables={};for(let kind=1;kind<=8;kind++){const set={};for(let slot=1;slot<=slots;slot++){const x=words(raw,B+128+((kind-1)*slots+slot-1)*64,8);need(x[1]==="0"||x[1]==="1","all original liveness rows");if(x[1]==="1")set[String((BigInt(x[0])<<32n)|(BigInt(kind)<<24n)|BigInt(slot))]=x;}tables[kind]=set;}
  need(same(tables,p.complete_reverse_ownership.all_eight_tables),"entire eight raw ownership tables");
  need(same(p.public_roles,p.public_roles.slice().sort())&&p.public_roles.every(k=>k in p.complete_observations),"whole public role census");
  let logicalBytes=0;
  for(const [name,v]of Object.entries(p.complete_observations)){
   const node=BigInt(v.node),page=q(raw,4096+size(node>>8n)*8);need((page&TAG)!==0n,"complete descriptor page tag");const offset=start+size(page&(TAG-1n))+size(node&255n)*672;
   need(same(words(raw,offset,84),v.descriptor)&&v.descriptor[24]===v.token&&v.descriptor[40]===v.incarnation,"all84 actual descriptor words");
   need(same(row(1,v.token),v.tensor_row)&&same(row(2,v.storage),v.data_row)&&same(row(3,v.version_handle),v.version_row)&&same(row(6,v.geometry_hold),v.geometry_row)&&same(row(2,v.geometry_row[2]),v.geometry_storage),"full Tensor/Storage/Version/geometry records");
   const begin=start+size(v.data_row[2]),length=size(v.data_row[3]);need(begin+length<=raw.length,"entire data extent");const data=raw.slice(begin,begin+length);
   need(v.storage_bytes===data.length&&v.physical_hex===hex(data)&&v.version===v.version_row[2]&&v.dtype===recipe.dtype&&v.width===2&&v.rank===64,"all physical raw16 bytes and scalar metadata");
   const geo=start+size(v.geometry_storage[2]);need(v.geometry_bytes===1088&&same(words(raw,geo,8),["5931051888428470065","1","64",v.node,v.incarnation,String(v.numel),"1088","0"])&&same(words(raw,geo+64,128),[...v.shape,...v.strides].map(String)),"all geometry header/dimensions/strides");
   const logical=[];for(let n=0;n<v.numel;n++){let rest=n,index=v.offset;for(let d=v.rank-1;d>=0;d--){index+=(rest%v.shape[d])*v.strides[d];rest=Math.floor(rest/v.shape[d]);}need(index>=0&&index*2+2<=data.length,"all logical data bounds");logical.push(data[index*2],data[index*2+1]);}
   need(v.logical_hex===hex(Uint8Array.from(logical)),"every reconstructed logical raw element");logicalBytes+=logical.length;
   if(v.metadata){const hold=row(6,v.metadata.hold),storage=row(2,v.metadata.storage);need(hold[2]===v.metadata.storage&&same(words(raw,start+size(storage[2]),8),v.metadata.words),"full provenance metadata");}
   need(v.requires_grad===(v.descriptor[4]==="1")&&v.is_view===(v.descriptor[51]==="1"),"actual requires_grad/view flags");
  }
  return{label:p.label,state:p.state,roles:Object.keys(p.complete_observations).length,public_roles:p.public_roles.length,logical_bytes:logicalBytes,full_table_rows:Object.values(tables).reduce((n,t)=>n+Object.keys(t).length,0)};
 }
 need(r.complete_lifetime_phases.length===16&&new Set(r.complete_lifetime_phases.map(p=>p.label)).size===16,"all16 original lifetime phases");
 const phases=r.complete_lifetime_phases.map(p=>{need(history.some(h=>same(h.after,p.state)),"phase represented in whole wire trajectory");return phase(p);});
 const own=r.complete_final_ownership;need(own.owned_roles.length===0&&own.live_nodes.length===0&&own.permanent_pages.storages.length===1&&own.permanent_pages.holds.length===1,"whole final user graph reclaimed; permanent allocator page retained");
 phase({state:r.complete_final_state,public_roles:[],complete_observations:{},complete_reverse_ownership:own});
 need(r.counts.backwards===8&&r.counts.typed_backwards===6&&r.counts.original221_backwards===2&&r.counts.phase_count===16&&r.counts.separate_activation_calls===1&&r.counts.late_rollbacks===late&&r.counts.released_permission_refusals===stale,"full original population counters");
 for(const n of Object.values(r.counts))need(Number.isSafeInteger(n)&&n>=0,"finite exact counters");
 for(const key of ["blocks","edges","calls"])need(same(r.coverage[key],[...new Set(r.coverage[key])].sort()),"entire ordered observed source coverage");
 return{schema:"heptatorch.scoped-main-typed-triangle.resource-case-finite-readback.v1",status:"PASS_COMPLETE_SINGLE_SOURCE_REPORT_BYTE_READBACK_ONLY",recipe:recipe.index,address_limit:r.address_limit,counts:r.counts,frames_including_initialize:history.length+1,request_records:requestRecords,public_response_records:publicRecords,frame_status_counts:statuses,source_entry_attempts:executed,all_attempt_records:attempts,capacity_retries:retries,conditional_allocator_refusals:allocation,source_entry_instructions:instructions,complete_owner_accounting:{events:events.length,cumulative_raw_bytes:events.reduce((n,e)=>n+e.bytes,0),unique_states:Object.keys(cas.manifests).length,unique_state_bytes:allStateBytes,unique_blocks:blockBytes.size,unique_block_bytes:uniqueBytes},complete_frame_inventory:inventory,complete_phase_inventory:phases,final_state:r.complete_final_state,complete_selected_observed_source_coverage:r.coverage,scope:{finite_saved_source_record_verification_only:true,reexecutes_HIA:false,native_executed:false,actual_RLIMIT:false,Torch_executed:false,original_native_resource_gate_still_required:true}};
}