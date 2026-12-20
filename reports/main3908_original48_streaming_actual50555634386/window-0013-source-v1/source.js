function createMain3908Window13Source(U,UTF8,Git,parseJSON){
"use strict";
const pin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),id=p=>({bytes:p.bytes,sha256:p.sha256});
const tuple={run:50555634386,head:"a7453c6b8938297a9565c2a8e888c967635c18e2",workflow:460868530,attempt:1};
function context(read){
 const checks=[],reads=[],cache=new Map();function need(v,m){if(!v)throw Error("W13 SOURCE: "+m);checks.push(m);}
 async function get(p,role){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=3145728&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded SOURCE or metadata pin "+role);if(cache.has(p.blob_sha)){const old=cache.get(p.blob_sha);need(old.pin.bytes===p.bytes&&old.pin.sha256===p.sha256,"one complete identity "+role);return old.raw;}const raw=await read(p);need(typeof raw==="string"&&U.identity(raw).bytes===p.bytes&&U.identity(raw).sha256===p.sha256&&Git.gitBlob(UTF8.encode(raw))===p.blob_sha,"whole exact text "+role);cache.set(p.blob_sha,{raw,pin:pin(p)});reads.push({role,...pin(p)});return raw;}
 function value(raw,role){const p=parseJSON(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless metadata "+role);return p.value;}
 return{need,get,value,checks,reads};
}
function metadataChecker(windowRaw,eq,need){
 const prefix=windowRaw.indexOf('const jobsByWindow='),endPrefix=windowRaw.indexOf(";\n",prefix),start=windowRaw.indexOf(' need(run.id===50555634386'),end=windowRaw.indexOf(' const all=transport.records(log)',start);
 need(prefix>=0&&endPrefix>prefix&&start===1555&&end===3820,"exact original metadata-only source boundaries");
 const declaration=windowRaw.slice(prefix,endPrefix+1),body=windowRaw.slice(start,end);
 need(body.length===2265&&!body.includes("decodeChunks")&&!body.includes("transport.records"),"no original log or codec expression in exact metadata block");
 const original=new Function("run","jobs","artifacts","n","eq","need",declaration+"\n"+body+"\nreturn {job,artifact};");
 function check(run,jobs,artifacts,n){
  const r=original(run,jobs,artifacts,n,eq,need);
  need(run.head_branch==="hia/continuation-20261215"&&new Set(jobs.jobs.map(x=>x.id)).size===jobs.jobs.length&&new Set(artifacts.artifacts.map(x=>x.id)).size===artifacts.artifacts.length,"complete unique original metadata and branch "+n);
  const expected=n===13?{id:17367759212,bytes:55743,sha256:"e87158f61afa954aedc233265ec0b7a34fc0c31847213087f6abcbfb0cd3fce4"}:{id:17368063640,bytes:55515,sha256:"4b9170eeaf0e1ee438d8a46d23219f9f04d570b59e35baa390cdd3eab4e5782d"};
  need(n===12||n===13,"only fixed W12 or W13 producer metadata");
  const found=artifacts.artifacts.filter(a=>a.id===expected.id);need(found.length===1,"one actual fixed window artifact "+n);const a=found[0];
  need(a.name==="hia-main3908-original48-streaming-window-"+n+"-50555634386-1"&&a.size_in_bytes===expected.bytes&&a.digest==="sha256:"+expected.sha256&&a.expired===false&&a.workflow_run.id===tuple.run&&a.workflow_run.head_sha===tuple.head&&a.workflow_run.head_branch===run.head_branch,"complete fixed output artifact "+n);
  return{complete_job:r.job,complete_handoff:r.artifact,complete_window_artifact:a,run_status:run.status,run_conclusion:run.conclusion,total_jobs:jobs.total_count,total_artifacts:artifacts.total_count};
 }
 return{check,complete_original_metadata_block:{character_start:start,character_end:end,complete_body:body,complete_jobs_declaration:declaration,whole_source_identity:U.identity(windowRaw)}};
}
function executorBare(raw,eq,need){
 let calls=0;const deny=()=>{calls++;throw Error("SOURCE-only capabilities must not execute");};
 const E=new Function(raw+";return createMain3908Fixed1071ActualExecutor;")()(U,parseJSON,{equal:eq,data:deny},{receiveWindow:deny,finalizeFile:deny},{read:deny,publish:deny,snapshot:deny},deny,deny);
 return{bare:E.bare,noActual:()=>need(calls===0,"only original pure bare() was called")};
}
function editField(raw,oldText,newText,label,eq,need){
 const at=raw.indexOf(oldText);need(at>=0&&raw.indexOf(oldText,at+1)<0,"one exact full edit "+label);
 const after=raw.slice(0,at)+newText+raw.slice(at+oldText.length),reverse=after.slice(0,at)+oldText+after.slice(at+newText.length);
 need(reverse===raw,"complete reverse "+label);
 return{after,edit:{label,character_offset:at,before:oldText,after:newText,complete_before:U.identity(raw),complete_after:U.identity(after),whole_forward_reverse_equal:true}};
}
function partMatches(r,p,eq,need,label){
 for(const k of ["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(eq(r[k],p[k]),label+"/"+k);
 const t=r.complete_original_transport;need(t&&t.member===p.member&&t.role===p.role&&eq(t.complete_identity,p.raw_identity)&&eq(t.compressed_identity,p.compressed_identity)&&t.chunks===p.chunk_count&&t.original_chunk_characters===16384&&t.complete_original_chunk_fields_verified===true&&t.whole_compressed_and_raw_SHA256_verified===true,label+" complete original transport metadata");
 need(r.complete_canonical_base64_blob&&r.complete_canonical_base64_identity&&eq(id(r.complete_canonical_base64_blob),r.complete_canonical_base64_identity)&&r.complete_canonical_base64_identity.bytes===4*Math.ceil(p.raw_identity.bytes/3)&&r.complete_canonical_base64_identity.bytes<=900000,label+" canonical saved identity metadata, no body read");
}
async function prepare(input,readBlobRaw){
 const C=context(readBlobRaw),{need,get,value,checks,reads}=C;
 need(input.schema==="heptatorch.main3908.fixed1071.window13.source-input.v1"&&input.source_only===true&&input.W12_parent===null,"initial W12 parent is explicitly absent");
 const sources={};for(const[k,p]of Object.entries(input.original_sources))sources[k]=await get(p,"unchanged-source-"+k);
 const Plan=new Function(sources.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON),eq=Plan.equal;
 const plan=value(await get(input.original_plan,"original-Plan"),"Plan"),profile=value(await get(input.original_profile,"original-profile"),"profile"),table=value(await get(input.fixed_table,"fixed-window-table"),"table");
 need(Object.keys(input.original_sources).length===12&&eq(profile.complete_sources,input.original_sources)&&eq(table.all12_original_sources,input.original_sources)&&eq(profile.limits,table.unchanged_limits)&&eq(pin(input.original_loader),pin(table.complete_unchanged_loader)),"all12 original source identities, loader and every limit unchanged");
 await get(input.original_loader,"unchanged-loader-text-never-called");
 need(eq(pin(input.original_plan),pin(table.complete_original_plan))&&eq(pin(input.original_collection),pin(table.complete_original_collection)),"fixed complete original Plan and collection");
 need(plan.complete_original_files===1071&&plan.complete_current_proof_files===15&&plan.complete_parts.length===1333&&plan.complete_windows.length===16&&plan.original16MiB_global_predicate_passed===false&&plan.original64MiB_global_selected_predicate_passed===false&&plan.runtime_or_application_qualified===false,"original census and global refusals preserved");
 const row=table.complete_windows.find(r=>r.window===13),w=plan.complete_windows[13],parts=w.complete_part_ordinals.map(o=>plan.complete_parts[o]),finishes=w.file_ordinals.filter(o=>Math.max(...plan.complete_files[o].complete_parts.map(p=>p.window))===13),prior=[...new Set(finishes.flatMap(o=>plan.complete_files[o].complete_parts.filter(p=>p.window<13).map(p=>p.ordinal)))].sort((a,b)=>a-b);
 need(eq(row.complete_window_plan,w)&&eq(w.complete_part_ordinals,Array.from({length:108},(_,i)=>1037+i))&&eq(prior,[1032,1033,1034,1035,1036])&&eq(finishes,Array.from({length:91},(_,i)=>843+i)),"fixed108 new parts, five prior intervals and91 whole finishes");
 need(eq(row.required_prior_pins_by_original_producer_window,{"11":[1032,1033],"12":[1034,1035,1036]})&&eq(row.new_outgoing_part_ordinals,[1144]),"two independent real parent windows and one outgoing part");
 let rawBytes=0,chunks=0,encoded=0;
 for(const p of parts){need(p.window===13&&eq(p,plan.complete_files[p.file_ordinal].complete_parts[p.part_index])&&p.start===p.part_index*675000&&p.end_exclusive-p.start===p.raw_identity.bytes&&p.raw_identity.bytes<=675000&&p.chunk_count===Math.ceil(p.encoded_characters/16384)&&p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3)&&p.encoded_characters<=3145728,"whole original part descriptor "+p.ordinal);rawBytes+=p.raw_identity.bytes;chunks+=p.chunk_count;encoded+=p.encoded_characters;}
 need(rawBytes===15024155&&w.raw_part_bytes===rawBytes&&chunks===274&&w.complete_chunk_count===chunks&&encoded===3128140&&w.data_encoded_characters===encoded,"exact new raw/encoded/chunk census");
 need(finishes.reduce((n,o)=>n+plan.complete_files[o].complete_identity.bytes,0)===17724155&&eq(row.complete_planned_file_finishes.map(f=>f.ordinal),finishes),"complete original finished-byte population");
 for(const f of row.complete_planned_file_finishes){const p=plan.complete_files[f.ordinal];need(f.path===p.path&&f.kind===p.kind&&eq(f.complete_identity,p.complete_identity)&&eq(f.complete_part_ordinals,p.complete_parts.map(x=>x.ordinal)),"fixed whole-file obligation "+f.ordinal);}
 need(w.file_ordinals.length===92&&w.complete_file_bytes_referenced===20114998&&encoded+2*524288<=4194304&&rawBytes+2*1048576<=67108864&&w.complete_file_bytes_referenced+2*1048576<=67108864&&w.file_ordinals.length+2<=256,"both metadata streams remain inside all original caps");
 const cw=row.complete_prepared_window;
 need(cw.window===13&&cw.complete_index.bytes===117136&&cw.complete_EOF.complete_data_part_count===108&&cw.complete_EOF.complete_chunk_count===276&&cw.complete_EOF.complete_encoded_characters===3150108&&cw.complete_EOF.index_encoded_characters===21968&&eq(cw.complete_EOF.whole_data_plan,id(input.original_plan))&&eq(cw.complete_EOF.complete_index,cw.complete_index),"complete original prepared EOF and index identity");
 const official={};for(const role of ["run","jobs","artifacts"]){const p=input.official[role],raw=await get(p.raw,"fresh-official-"+role),response=value(await get(p.complete_API_response,"fresh-complete-API-response-"+role),"response-"+role);need(response.schema==="heptatorch.main3908.dptr-inline.lossless-capture-envelope.v1"&&response.all_binary_bytes_preserved===true&&response.unsafe_integer_lexemes_coerced_to_Number===false&&eq(response.binary_fields,[])&&eq(response.scalar_fields,[])&&response.complete_value?.isError===false&&response.complete_value?.structuredContent?.content===raw,"complete exact lossless tool-response envelope binds original official raw "+role);official[role]=value(raw,"official-"+role);}
 const checker=metadataChecker(sources.window,eq,need),observed=checker.check(official.run,official.jobs,official.artifacts,13);
 need(observed.total_jobs===17&&observed.total_artifacts===16,"fixed Root fresh complete17-job16-artifact snapshot");
 const W11=value(await get(input.W11_parent.complete_terminal,"actual-W11-terminal"),"W11-terminal");
 need(input.W11_parent.publication==="0a34742476b974c305c07cd7269753beae9cd132"&&W11.window===11,"real published W11 parent fixed");
 const W11program=await get(input.existing_W11_binder,"existing-pure-W11-metadata-binder"),W11old=value(await get(input.existing_W11_binder_input,"existing-W11-binder-input"),"W11-binder-input");
 need(W11old.W11_parent===null&&W11old.source_only===true,"original null parent input retained as history");
 const W11invoke={...W11old,W11_parent:input.W11_parent};
 const parent=await new Function("return ("+W11program+");")()(W11invoke,async p=>{need(p.blob_sha!==W11.complete_official_originals.log.blob_sha,"no parent original log body read");return get(p,"existing-W11-SOURCE-or-saved-metadata");});
 need(parent.status==="PASS_W11_SAVED_BYTE_METADATA_BOUND_W12_PRODUCER_AND_ROOT_AUTHORIZATION_HOLD"&&parent.original_executor_run_called===false&&parent.original_loader_called===false&&parent.original_log_blob_reads===0&&parent.canonical_part_body_reads===0&&parent.codec_calls===0&&parent.actual_GO_or_START_created===false,"reuse existing complete W11 metadata checker only");
 const priorPins={...parent.W11_carry_to_preserve_for_W13,"1034":null,"1035":null,"1036":null};
 need(eq(Object.keys(priorPins).map(Number),prior)&&priorPins["1032"]!==null&&priorPins["1033"]!==null,"W11 two real priors, W12 three absent priors");
 const before=await get(input.previous_W12_loader_template,"unchanged-W12-SOURCE-template"),old=value(before,"old-template");
 need(old.window_input.window===12&&eq(old.window_input.prior_part_receipt_pins,{})&&old.window_input.complete_official_pins.log===null&&!Object.hasOwn(old.window_input,"execution_start")&&eq(pin(old.complete_profile),pin(input.original_profile)),"complete original pending W12 template");
 const officialPins={run:pin(input.official.run.raw),jobs:pin(input.official.jobs.raw),artifacts:pin(input.official.artifacts.raw),log:null},edits=[];let after=before;
 function replace(oldText,newText,label){const x=editField(after,oldText,newText,label,eq,need);after=x.after;edits.push(x.edit);}
 replace('"window": 12','"window": 13',"next fixed original window");
 const a=after.indexOf('    "complete_official_pins": '),b=after.indexOf('    "prior_part_receipt_pins": ',a);
 need(a>=0&&b>a,"entire official pin field");replace(after.slice(a,b),'    "complete_official_pins": '+JSON.stringify(officialPins,null,2).replace(/\n/g,"\n    ")+',\n',"complete new official snapshot; log remains null");
 replace('    "prior_part_receipt_pins": {},\n','    "prior_part_receipt_pins": '+JSON.stringify(priorPins,null,2).replace(/\n/g,"\n    ")+',\n',"exact five priors, only real W11 currently present");
 const template=value(after,"future-template");
 need(eq(template.complete_profile,old.complete_profile)&&eq(template.window_input.complete_host_profile,old.window_input.complete_host_profile)&&eq(template.window_input.complete_official_pins,officialPins)&&eq(template.window_input.prior_part_receipt_pins,priorPins)&&template.window_input.window===13&&!Object.hasOwn(template.window_input,"execution_start"),"only three intended template fields changed");
 const E=executorBare(sources.executor,eq,need),inputIdentity=U.identity(JSON.stringify(E.bare(template.window_input))+"\n");E.noActual();
 return{schema:"heptatorch.main3908.fixed1071.window13.complete-source-preparation.v1",status:"SOURCE_READY_W13_PRODUCER_SUCCESS_ACTUAL_W12_PARENT_AND_ROOT_EXECUTION_HOLD",complete_fixed_input:input,complete_source_input_identity:U.identity(JSON.stringify(input,null,2)+"\n"),all12_original_sources:input.original_sources,unchanged_original_limits:profile.limits,complete_window_plan:w,complete_prepared_window:cw,complete_new_parts:parts,complete_planned_file_finishes:row.complete_planned_file_finishes,planned_counts:row.planned_counts,required_prior_part_ordinals:prior,actual_prior_part_receipt_pins:priorPins,W12_parent:null,complete_W11_binding_input:W11invoke,complete_existing_W11_metadata_binding:parent,complete_current_official:observed,complete_original_metadata_check_source:checker.complete_original_metadata_block,complete_future_loader_input_raw:after,complete_template_derivation:{complete_before:pin(input.previous_W12_loader_template),complete_before_raw:before,complete_after:{blob_sha:Git.gitBlob(UTF8.encode(after)),...U.identity(after)},complete_after_raw:after,complete_edits:edits,whole_forward_reverse_equal:true},pending_bare_input_identity:inputIdentity,original_Log_pin:null,actual_GO:null,actual_START:null,source_checks:checks.length,complete_checks:checks,complete_read_ledger:reads,original_Plan_admit_calls:0,original_loader_calls:0,actual_executor_calls:0,original_log_API_calls:0,original_log_blob_reads:0,canonical_part_body_reads:0,codec_calls:0,refs_written:false};
}
async function bindPublishedW12(input,readBlobRaw){
 if(!input||input.schema!=="heptatorch.main3908.fixed1071.window13.late-parent-input.v1"||input.source_only!==true)throw Error("W13 late parent: exact SOURCE input required");
 if(input.W12_parent===null)return{schema:"heptatorch.main3908.fixed1071.window13.parent-pending.v1",status:"HOLD_REAL_PUBLISHED_W12_TERMINAL_REQUIRED",W12_parent:null,metadata_reads:0,future_actual_loader_input:null,original_log_pin:null,actual_GO_or_START_created:false,payload_reads:0,codec_calls:0,refs_written:false};
 const C=context(readBlobRaw),{need,get,value,checks,reads}=C,p=input.W12_parent;
 need(Object.keys(p).sort().join(",")==="complete_terminal,publication"&&typeof p.publication==="string"&&/^[0-9a-f]{40}$/.test(p.publication),"exact real published W12 terminal reference");
 const fixed=value(await get(input.fixed_source_input,"fixed-W13-source-input"),"fixed-input"),prepared=value(await get(input.complete_source_preparation,"whole-W13-source-preparation"),"prepared");
 const Plan=new Function((await get(fixed.original_sources.plan_admission,"original-equality-source"))+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON),eq=Plan.equal;
 need(fixed.W12_parent===null&&fixed.source_only===true&&prepared.status==="SOURCE_READY_W13_PRODUCER_SUCCESS_ACTUAL_W12_PARENT_AND_ROOT_EXECUTION_HOLD"&&prepared.W12_parent===null&&eq(prepared.complete_fixed_input,fixed),"original pending source history is immutable");
 need(prepared.original_Plan_admit_calls===0&&prepared.original_loader_calls===0&&prepared.actual_executor_calls===0&&prepared.original_log_blob_reads===0&&prepared.canonical_part_body_reads===0&&prepared.codec_calls===0,"preparation has no actual capability use");
 const plan=value(await get(fixed.original_plan,"original-Plan"),"Plan"),profile=value(await get(fixed.original_profile,"original-profile"),"profile"),table=value(await get(fixed.fixed_table,"fixed-table"),"table");
 need(eq(profile.complete_sources,fixed.original_sources)&&eq(profile.limits,prepared.unchanged_original_limits)&&eq(table.all12_original_sources,fixed.original_sources),"all original sources and limits unchanged");
 const windowRaw=await get(fixed.original_sources.window,"original-window-metadata-checker"),executorRaw=await get(fixed.original_sources.executor,"original-pure-bare-source");
 const t=value(await get(p.complete_terminal,"real-W12-terminal"),"W12-terminal"),w=plan.complete_windows[12],cw=table.complete_windows.find(x=>x.window===12).complete_prepared_window;
 need(t.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===12&&t.original_part_count===3&&t.finished_whole_file_count===0&&eq(t.complete_data_plan,id(fixed.original_plan)),"complete actual W12 byte-only terminal");
 need(eq(t.complete_part_indexes.map(r=>r.ordinal),[1034,1035,1036])&&eq(w.complete_part_ordinals,[1034,1035,1036])&&eq(t.complete_finished_files,[]),"all three W12 parts and no invented whole-file finish");
 for(const key of ["originalZIP_or_TAR_redecoded","native_or_Torch_executed","numerical_semantics_checked","full_application_qualified"])need(t[key]===false,"W12 byte-only scope "+key);
 need(eq(Object.keys(t.complete_official_originals).sort(),["artifacts","jobs","log","run"]),"full four actual parent official identities");
 const log=t.complete_official_originals.log;need(log&&/^[0-9a-f]{40}$/.test(log.blob_sha)&&Number.isSafeInteger(log.bytes)&&log.bytes>0&&log.bytes<=profile.limits.maximum_log_bytes&&/^[0-9a-f]{64}$/.test(log.sha256),"parent log identity only; body remains unread");
 const official={};for(const role of ["run","jobs","artifacts"])official[role]=value(await get(t.complete_official_originals[role],"W12-own-official-"+role),"W12-own-official-"+role);
 const checker=metadataChecker(windowRaw,eq,need),observed=checker.check(official.run,official.jobs,official.artifacts,12);
 const oldTemplate=value(await get(fixed.previous_W12_loader_template,"complete-original-W12-source-template"),"W12-source-template");
 need(oldTemplate.window_input.window===12&&eq(oldTemplate.window_input.prior_part_receipt_pins,{})&&eq(pin(oldTemplate.complete_profile),pin(fixed.original_profile)),"W12 exact empty-prior original template");
 const E=executorBare(executorRaw,eq,need),actualInput={...oldTemplate.window_input,complete_official_pins:t.complete_official_originals},expectedInput=U.identity(JSON.stringify(E.bare(actualInput))+"\n");
 const start=value(await get(t.complete_start,"actual-W12-START-metadata"),"W12-START");
 need(eq(t.complete_input_identity,expectedInput)&&start.schema==="heptatorch.main3908.fixed1071.actual-window-START.v1"&&start.status==="START"&&start.window===12&&start.actual_run===tuple.run&&eq(start.complete_input_identity,expectedInput)&&eq(start.complete_host_profile,oldTemplate.window_input.complete_host_profile)&&start.one_original_decoding_attempt_only===true&&start.originalZIP_received_again===false&&start.native_or_Torch_executed===false,"parent binds its own exact complete official snapshot, input and START");
 E.noActual();
 const output=value(await get(t.complete_window_result,"actual-W12-complete-window-metadata"),"W12-window");
 need(output.schema==="heptatorch.main3908.fixed1071.actual-window-host.v1"&&output.status==="PASS_COMPLETE_WINDOW_ORIGINAL_PART_BYTES_ONLY"&&output.window===12&&output.actual_job===155998394797&&output.all_parts_persisted===true&&output.complete_parts.length===3&&eq(output.complete_parts.map(r=>r.ordinal),w.complete_part_ordinals),"complete original W12 window producer metadata");
 need(eq(output.complete_official_input_identities,Object.fromEntries(Object.entries(t.complete_official_originals).map(([k,v])=>[k,id(v)])))&&eq(output.complete_original_prepared_EOF,cw.complete_EOF)&&eq(output.complete_prepared_log_identity,cw.complete_log),"entire parent official identities and exact prepared EOF");
 need(output.original_ZIP_or_TAR_received_here===false&&output.original16MiB_global_predicate_passed===false&&output.original_failure_reclassified===false&&output.native_or_Torch_executed===false&&output.application_qualified===false&&output.complete_encoded_characters<=4194304&&output.complete_raw_bytes_including_index_and_proof<=67108864,"all original actual metadata limits and refusals");
 const received=new Map(output.complete_parts.map(r=>[r.ordinal,r])),newPins={};
 for(const row of t.complete_part_indexes){
  const original=plan.complete_parts[row.ordinal],part=received.get(row.ordinal);partMatches(part,original,eq,need,"W12 part "+row.ordinal);
  const index=value(await get(row.complete_index,"saved-W12-index-"+row.ordinal),"W12-index-"+row.ordinal);
  need(row.file_ordinal===843&&row.part_index===row.ordinal-1032&&index.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&index.original_run===tuple.run&&eq(index.complete_data_plan,id(fixed.original_plan))&&eq(index.complete_start,t.complete_start)&&eq(index.complete_part,part)&&index.all_original_byte_hashes_and_roundtrip_verified===true&&index.native_or_application_qualified===false,"whole actual W12 carry index "+row.ordinal);
  newPins[String(row.ordinal)]=row.complete_index;
 }
 const before=prepared.complete_future_loader_input_raw,old=value(before,"pending-W13-template"),oldPrior=old.window_input.prior_part_receipt_pins;
 need(eq(Object.keys(oldPrior).map(Number),[1032,1033,1034,1035,1036])&&oldPrior["1034"]===null&&oldPrior["1035"]===null&&oldPrior["1036"]===null,"exact three absent W12 values before late binding");
 const W11=prepared.complete_existing_W11_metadata_binding;
 need(W11.complete_parent_binding.publication===fixed.W11_parent.publication&&eq(W11.complete_parent_binding.complete_terminal,pin(fixed.W11_parent.complete_terminal))&&eq(oldPrior["1032"],W11.W11_carry_to_preserve_for_W13["1032"])&&eq(oldPrior["1033"],W11.W11_carry_to_preserve_for_W13["1033"]),"two real W11 priors retain their independent original START provenance");
 const finalPrior={"1032":oldPrior["1032"],"1033":oldPrior["1033"],"1034":newPins["1034"],"1035":newPins["1035"],"1036":newPins["1036"]};
 const begin=before.indexOf('    "prior_part_receipt_pins": '),end=before.indexOf('    "complete_host_profile": ',begin);need(begin>=0&&end>begin,"whole prior field bounds");
 const changed=editField(before,before.slice(begin,end),'    "prior_part_receipt_pins": '+JSON.stringify(finalPrior,null,2).replace(/\n/g,"\n    ")+',\n',"only three real W12 carry pins replace null",eq,need);
 const after=value(changed.after,"bound-W13-template");
 need(after.window_input.window===13&&after.window_input.complete_official_pins.log===null&&!Object.hasOwn(after.window_input,"execution_start")&&eq(after.complete_profile,old.complete_profile)&&eq(after.window_input.complete_host_profile,old.window_input.complete_host_profile)&&eq(after.window_input.complete_official_pins,old.window_input.complete_official_pins)&&eq(after.window_input.prior_part_receipt_pins,finalPrior),"only prior map changes; W13 log and START still absent");
 const fields=["run","jobs","artifacts"],sameSnapshots=fields.every(k=>eq(pin(t.complete_official_originals[k]),pin(fixed.official[k].raw)));
 return{schema:"heptatorch.main3908.fixed1071.window13.published-parent-source-binding.v1",status:"PASS_REAL_W11_W12_PRIORS_BOUND_W13_LOG_AND_ROOT_GO_START_HOLD",complete_W11_parent:fixed.W11_parent,complete_W12_parent:{publication:p.publication,complete_terminal:pin(p.complete_terminal),complete_start:pin(t.complete_start),complete_window:pin(t.complete_window_result),complete_official_originals:t.complete_official_originals,complete_bare_input_identity:expectedInput},complete_W12_official_metadata:observed,complete_prior_part_receipt_pins:finalPrior,parents_have_independent_own_START_and_input_bindings:true,W12_and_current_W13_official_snapshot_pins_identical:sameSnapshots,official_snapshot_pin_equality_not_required:true,common_original_tuple:tuple,complete_future_loader_input_raw:changed.after,complete_template_derivation:{complete_before_raw:before,complete_after_raw:changed.after,complete_edits:[changed.edit],whole_forward_reverse_equal:true},W13_log_pin:null,W13_actual_GO:null,W13_actual_START:null,W13_actual_result:null,source_metadata_checks:checks.length,complete_checks:checks,complete_read_ledger:reads,original_Plan_admit_calls:0,original_loader_calls:0,actual_executor_calls:0,original_log_API_calls:0,original_log_blob_reads:0,canonical_part_body_reads:0,codec_calls:0,refs_written:false};
}
return Object.freeze({prepare,bindPublishedW12});
}
