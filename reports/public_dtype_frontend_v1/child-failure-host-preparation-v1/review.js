async function reviewDtypeChildHostedSource(input,U){
 const checks=[];function need(v,name,detail){if(!v)throw Error(name);checks.push({name,...(detail===undefined?{}:{detail})});}
 function same(raw,pin,name){const x=U.identity(raw);need(x.bytes===pin.bytes&&x.sha256===pin.sha256,name,x);}
 const S=input.complete_sources,prod=input.complete_current_producer,T=S.transport,E=S.evidence,L=input.complete_entry;
 for(const[k,p]of Object.entries(input.sources))same(S[k],p,"full immutable host source "+k);
 same(prod,{bytes:34809,sha256:"8f6cfb41eee0398e749d0958cbfee96a2050d9f82f810b4bd2437ef6ed595310"},"entire original receiving producer");
 same(input.complete_workflow,{bytes:4559,sha256:"9a7fe51f30b8ff947dc9cb40fb3f13b90efb71018ca184039d5ac310d88ff9d0"},"entire original receiving workflow");
 const c=JSON.parse(S.contract),p=JSON.parse(S.actual_profile);
 need(p.run_id===50508787482&&p.head==="fa7fe761d3d97650f60f9d0c93e56336972533a4"&&p.workflow_id===460530598&&p.job_id===null&&p.enabled===true,"known actual receiving run, actual job deliberately unresolved");
 const names=[...input.complete_workflow.matchAll(/^\s{6}- name: (.*)$/gm)].map(x=>x[1]);
 need(JSON.stringify(names)===JSON.stringify(p.workflow_step_names)&&names.length===5,"all five exact producer steps");
 need(c.original.run_id===50498801739&&c.original.job_id===155817303115&&c.original.head==="c4f1a0488f6a2093b6b2c2ac7ac4f39620f1d280"&&c.artifact_id===17316177714,"fixed original failed source");
 need(c.zip.bytes===1476356046&&c.zip.sha256==="0229dd326b2bfcd796e670a19f539dc6a43060a0ee515a70d0c70e6b0c7ac79e"&&c.members===43838,"entire fixed ZIP/member source contract");
 const bindings=[
 [prod,'member = "dtype-child/" + relative + ".part-" + str(part)',T,'member="dtype-child/"+f.path+".part-"+i',"exact complete stream naming"],
 [prod,'role = "complete-public-dtype-original-and-receiver-bytes"',T,'p.role==="complete-public-dtype-original-and-receiver-bytes"',"exact original role"],
 [prod,'D.binary_chunks("dtype-child/complete-inventory.json", inventory_raw,',T,'const invMember="dtype-child/complete-inventory.json"',"whole inventory member"],
 [prod,'raw_part_bytes=limits["raw_part_bytes"]',T,'inv.raw_part_bytes===675000',"original raw intervals"],
 [prod,'offsets = list(range(0, len(raw), limits["raw_part_bytes"])) or [0]',T,'Math.max(1,Math.ceil(f.complete_identity.bytes/675000))',"empty original file retained"],
 [prod,'maximum = (limits["maximum_manifest_bytes"] if relative == "original-manifest.json"',T,'f.path==="original-manifest.json"?l.maximum_manifest_bytes:l.maximum_selected_total_bytes',"exact source file bounds"],
 [prod,'complete_raw_bytes_including_inventory=total_raw',T,'ex.complete_raw_bytes_including_inventory===rawTotal+invDecoded.bytes.length',"whole raw census includes inventory"],
 [prod,'complete_encoded_characters_including_inventory=total_encoded',T,'ex.complete_encoded_characters_including_inventory===encodedTotal',"whole encoded census includes inventory"],
 [prod,'all_selected_and_metadata_files_complete=True',T,'inv.all_selected_and_metadata_files_complete===true',"complete selected and metadata bytes"],
 [prod,'original_failure_reclassified=False',T,'inv.original_failure_reclassified===false',"original failure remains"],
 [prod,'original_run=contract["original"]',T,'eq(inv.original_run,c.original)',"complete original tuple"],
 [prod,'source_after(root, lock, source, output)',E,'eq(source.complete_inputs,after.complete_inputs)',"source physical before after"],
 [prod,'complete_official_before_after_equal=True',E,'eq(before.binding,later.binding)',"original full official before after"],
 [prod,'selected_original_members=selected',E,'Array.isArray(selected)&&new Set(selected).size===selected.length',"complete paths remain array"],
 [prod,'complete_original_record=record',E,'eq(d.complete_original_record,record)',"complete original process record"],
 [prod,'original_missing_files_preserved=True',E,'claim.present===!!f',"missing original files are not synthesized"]
 ];
 for(const[a,old,b,next,meaning]of bindings){need(a.includes(old),"whole producer API "+meaning);need(b.includes(next),"whole host API "+meaning);}
 for(const s of ['T.decodeChunks(invRows','T.decodeChunks(rows,member,p.role,p.raw_identity,format)','hash.update(decoded.bytes)','same(hash.finish(),f.complete_identity','whole encoded bound','no extra duplicate or unlisted original stream','global original binary emission order','canonical complete stored base64','complete reread whole file'])need(T.includes(s),"host complete transport invariant "+s);
 for(const value of [256,384,675000,900000,16384])need(T.includes(String(value)),"unchanged explicit bound "+value);
 const oldFields=['status_is_OWNED_PROCESS_COMPLETED','returncode_type_is_exact_int','returncode_equals_zero','cleanup_complete_is_True','exit_observed_before_deadline_is_True','supervisor_returncode_equals_zero'];
 for(const field of oldFields)need(prod.includes('"'+field+'"')&&E.includes(field+":"),"original complete first predicate clause "+field);
 need(E.includes('Number.isSafeInteger(actual.returncode)')&&E.includes('function pyZero(v){return v===0||v===false;}'),"Python exact int versus equality semantics distinguished");
 need(E.includes('original_owner_predicate_changed:false')&&E.includes('source_claimed_subsequent_observations:d.subsequent_original_identity_and_input_observations'),"no weakened Owner gate and later observations correctly labelled");
 need(E.includes('host_independent_ZIP_or_TAR_payload_decode:false')&&E.includes('full_original_manifest_member_table_independently_replayed_by_this_review:false'),"no host ZIP/TAR full decode claim");
 need(E.includes('all165_workflow_source_claims_received_but_nonselected_bodies_not_host_rehashed:true'),"nonselected source custody claim boundary");
 need(E.includes('try{const text=UTF8.decode(byteFiles[name])')&&E.includes('valid_UTF8:false')&&E.includes('complete_identity:facts[name].identity'),"binary process output not replaced by lossy text");
 need(E.includes('complete_text:text')&&!E.includes('text.slice('),"complete child text retained when exactly UTF8");
 need(L.includes('const profile={...p,job_id:j.jobs[0].id},saved=[];')&&!L.includes('new Map()')&&!L.includes('partStorage'),"no cache of all expanded original file bytes");
 need(L.includes('const readStored=async sha=>readBlob(sha);'),"semantic rereads durable complete part blobs");
 need(L.includes('FAILED_RECEIVER_COMPLETE_EXPORTED_BYTES_RETAINED')&&L.includes('semantic_review:null'),"terminal failed recovery remains failed");
 need(L.includes('error.partial_saved_original_parts=saved;throw error;'),"already saved exact parts survive host failure");
 for(const field of ["native_reexecuted:false","Torch_reexecuted:false","public_dtype_qualified:false"])need(T.includes(field)&&E.includes(field)&&L.includes(field),"unpromoted execution scope "+field);
 const entry=new Function("return ("+L+");")();let reads=0,writes=0,error="";
 try{await entry(input.receive_input,async()=>{reads++;throw Error("forbidden read");},async()=>{writes++;throw Error("forbidden write");});throw Error("pending accepted");}catch(e){error=e.message;}
 need(reads===0&&writes===0&&error==="PENDING_ACTUAL_FIXED_RECEIVER_INPUTS_NO_READS","actual pending gate makes no source or evidence reads");
 for(const delta of [input.complete_entry_memory_delta,input.complete_evidence_delta]){
 let x=delta.complete_before;for(const ed of delta.complete_edits){need(x.split(ed.before).length===2,"unique exact draft edit");x=x.replace(ed.before,ed.after);}
 need(x===delta.complete_after,"entire draft forward");for(const ed of delta.complete_edits.slice().reverse()){need(x.split(ed.after).length===2,"unique inverse draft edit");x=x.replace(ed.after,ed.before);}need(x===delta.complete_before,"entire draft inverse");
 }
 need(input.complete_entry_memory_delta.complete_after===L&&input.complete_evidence_delta.complete_after===E,"final reviewed bytes are exact derived bytes");
 const controls=input.complete_control_result;
 need(controls.status==="PASS_BOUNDED_SYNTHETIC_TRANSPORT_CONTROLS_ONLY"&&controls.synthetic_storage_memory_only===true&&controls.actual_receiver_or_original_child_received===false,"bounded control evidence expressly synthetic");
 need(controls.complete_readbacks.length===3&&controls.complete_readbacks.every(x=>x.equal&&x.received.bytes===x.expected.bytes&&x.received.sha256===x.expected.sha256),"all empty/binary/boundary complete fixture bytes");
 need(controls.complete_refusals.length===6&&controls.complete_refusals.every(x=>x.rejected===true),"six specific new population/role/census refusals");
 need(JSON.stringify(input.receive_input.sources)===JSON.stringify(input.sources)&&input.receive_input.actual===null,"portable production entry awaits whole actual input map");
 return{schema:"heptatorch.public.dtype-child-host.source-review.v1",status:"PASS_COMPLETE_HOST_SOURCE_AND_BOUNDED_SYNTHETIC_CONTROLS_ONLY",checks_passed:checks.length,complete_checks:checks,complete_sources:Object.fromEntries(Object.entries(S).map(([k,v])=>[k,U.identity(v)])),complete_original_producer:U.identity(prod),complete_original_workflow:U.identity(input.complete_workflow),complete_entry:U.identity(L),complete_control_result_identity:U.identity(JSON.stringify(controls,null,2)+"\n"),pending_actual_guard:{reads,writes,complete_error:error},actual_receiving_profile:p,actual_receiver_or_child_bytes_received:false,wholeZIP_decoded_by_host:false,native_or_Torch_executed:false,public_dtype_qualified:false,original_failure_reclassified:false};
}