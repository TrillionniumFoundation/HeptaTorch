async function replayDtypePhase75HostSource(input,U){
 const checks=[];function need(x,m){if(!x)throw Error(m);checks.push(m);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const files={};
 for(const [name,item]of Object.entries(input.complete_derivations)){
  let value=item.complete_original;
  for(const e of item.edits){need(same(U.identity(value),e.whole_before),"entire host before "+name+" "+e.label);need(value.split(e.before).length-1===e.occurrences,"exact full host edit "+e.label);value=value.split(e.before).join(e.after);need(same(U.identity(value),e.whole_after),"entire host after "+e.label);}
  need(value===item.complete_current,"entire current host code "+name);files[name]=value;
  for(const e of item.edits.slice().reverse()){need(value.split(e.after).length-1===e.occurrences,"full host reverse occurrences "+e.label);value=value.split(e.after).join(e.before);}
  need(value===item.complete_original,"entire parent host recovered "+name);
 }
 const c=JSON.parse(input.complete_current_contract),lock=JSON.parse(input.complete_current_lock),p=input.complete_pending_profile;
 const oldSources=input.complete_parent_receive_inputs.sources;
 for(const[name,raw]of Object.entries(input.complete_unchanged_dependencies))need(same(U.identity(raw),{bytes:oldSources[name].bytes,sha256:oldSources[name].sha256}),"unchanged full codec dependency "+name);
 need(p.enabled===false&&p.run_id===null&&p.job_id===null&&p.head===null&&p.workflow_id===null,"actual profile remains fully pending");
 need(p.source_lock_sha256===U.identity(input.complete_current_lock).sha256&&p.contract_sha256===U.identity(input.complete_current_contract).sha256,"pending profile binds exact current lock/contract");
 need(p.workflow_path===input.producer_workflow_path&&p.workflow_step_names.length===5,"actual profile owns exact phase workflow and all five steps");
 need(input.complete_current_driver.includes('status="COMPLETE_PHASE75_FAILURE_BYTES_EXPORTED_ORIGINAL77_INCOMPLETE"'),"whole actual producer export status matches host");
 need(files["transport.js"].includes('ex.status==="COMPLETE_PHASE75_FAILURE_BYTES_EXPORTED_ORIGINAL77_INCOMPLETE"'),"host admits exact phase-only status");
 need(files["transport.js"].includes('keys(inv,["schema","phase_scope","original_run"')&&files["transport.js"].includes('keys(ex,["schema","status","phase_scope","inventory"'),"both full transport records admit exactly the added phase field");
 for(const token of ['maximumEncodedCharacters:4*MiB','maximumPayloadBytes:MiB','chunkCharacters:16384','raw_part_bytes===675000','maximum_export_files===256','maximum_selected_total_bytes===64*MiB','maximum_export_raw_bytes===384*MiB','T.decodeChunks(rows,member,p.role,p.raw_identity,format)','codec.decodeBase64(encoded)','hash.finish(),f.complete_identity','eqKeys(encountered,members)&&groups.size===members.length'])
  need(files["transport.js"].includes(token),"unchanged strict stream/byte budget and whole-file proof "+token);
 function between(s,a,b){const start=s.indexOf(a),end=s.indexOf(b,start);need(start>=0&&end>start,"full source interval "+a);return s.slice(start,end);}
 const beforeTransport=input.complete_derivations["transport.js"].complete_original;
 need(between(beforeTransport," async function readWholeFile("," return Object.freeze")===between(files["transport.js"]," async function readWholeFile("," return Object.freeze"),"entire unchanged immutable byte rereader");
 const oldEvidence=input.complete_derivations["evidence.js"].complete_original;
 need(between(oldEvidence," const observations=[];"," need(result.status")===between(files["evidence.js"]," const observations=[];"," need(result.status"),"entire original process-record/Owner/stdout/stderr review loop unchanged");
 for(const token of ["source.complete_inputs,after.complete_inputs","target.jobs.jobs[0],fixedJobs.jobs[0]","target.artifacts.artifacts[0],fixedArtifacts.artifacts[0]","fixedRun.id===50498801739","fixedJobs.jobs[0].steps.find(s=>s.conclusion===\"failure\").number===28"])
  need(files["evidence.js"].includes(token),"original complete source/official/failed-owner custody "+token);
 for(const token of ['!files.has("original-manifest.json")','eq(manifestReference.complete_prior_manifest_parts,phase.complete_prior_manifest_parts)','eq(manifestReference.prior_complete_host_receipt,phase.prior_host_receipt)','manifestReference.fresh_entire_manifest_readback===true','selected.length===75&&selectedBytes===6605222','originalRows.length===77','same(files.get("selected/"+name)?.complete_identity||{},pin','original77_scope_complete:false','two_complete_success_journals_received:false'])
  need(files["evidence.js"].includes(token),"strict phase75/prior-manifest interface "+token);
 const deps=input.complete_unchanged_dependencies,codec=new Function(deps.codec)(),json=new Function(deps.strictJSON)(),utf8=new Function("return ("+deps.strictUTF8+");")()(),sha=new Function("return ("+deps.streamSHA+");")()(),transportFactory=new Function("return ("+deps.old_transport+");")();
 const transport=new Function("return ("+files["transport.js"]+");")()(U,codec,json,utf8,transportFactory,sha);
 const loaded=transport.loadContract(input.complete_current_contract);
 need(loaded.schema==="heptatorch.public.dtype-child-failure-phase75-receive.v1"&&loaded.phase.phase_selected_count===75,"actual source-only fixed contract parser/load API");
 const q=loaded.phase,expected={phase_id:q.id,original_selected_count:77,original_selected_bytes:78922870,phase_selected_count:75,phase_selected_bytes:6605222,complete_deferred_original_scope:q.complete_deferred_original_scope,deferred_original_members_received:false,all_original_77_members_received:false,original_selection_limit_failure_preserved:true,prior_receiver:q.prior_receiver,original_manifest:q.manifest_identity,manifest_bytes_reemitted:false,public_dtype_qualified:false};
 need(same(transport.phaseScope(loaded),expected),"entire exact Python-export phase scope projection");
 for(const key of Object.keys(expected))need(input.complete_current_driver.includes(key+"="),"Python scope declares same field "+key);
 let oldRefused=null;try{transport.loadContract(input.complete_original_contract);}catch(e){oldRefused=String(e);}
 need(oldRefused!==null,"old full contract cannot be admitted as new phase profile");
 const entry=new Function("return ("+files["receive.js"]+");")();let reads=0,writes=0,pending=null;
 try{await entry({schema:"heptatorch.public.dtype-child-phase75-host.receive-inputs.v1",actual:null},()=>{reads++;throw Error("unexpected read");},()=>{writes++;throw Error("unexpected persist");});}catch(e){pending=String(e);}
 need(pending==="Error: PENDING_ACTUAL_FIXED_RECEIVER_INPUTS_NO_READS"&&reads===0&&writes===0,"pending actual guard performs zero input reads and zero byte persistence");
 return{schema:"heptatorch.public.dtype-child-phase75-host.source-replay.v1",status:"PASS_FULL_HOST_DERIVATION_AND_PENDING_INTERFACE_ONLY",checks:checks.length,complete_checks:checks,complete_current_code_identities:Object.fromEntries(Object.entries(files).map(([name,s])=>[name,U.identity(s)])),complete_phase_scope:expected,pending_guard:{complete_error:pending,reads,writes},original_contract_rejection:oldRefused,unchanged_dependency_identities:Object.fromEntries(Object.entries(deps).map(([name,s])=>[name,U.identity(s)])),all_three_full_forward_inverses:true,old_generic_codec_controls_repeated:false,actual_received:false,Python_executed:false,ZIP_or_TAR_decoded:false,native_executed:false,Torch_executed:false,original77_scope_complete:false,public_dtype_qualified:false};
}
