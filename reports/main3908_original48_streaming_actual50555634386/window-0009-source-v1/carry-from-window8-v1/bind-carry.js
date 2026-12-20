async function bindMain3908Window9Carry(fixed,readBlobRawString){
 "use strict";
 const checks=[],reads=[],cache=new Map();
 function need(value,label){checks.push({label,passed:!!value});if(!value)throw Error("W9 SOURCE carry: "+label);}
 function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canonical).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
 const equal=(a,b)=>canonical(a)===canonical(b),identityOf=p=>({bytes:p.bytes,sha256:p.sha256});
 const cleanPin=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function pin(p,label){need(!!p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete pin "+label);return p;}
 need(fixed.schema==="heptatorch.main3908.fixed1071.window9.carry-source-input.v1"&&fixed.source_only===true&&fixed.window===9&&fixed.previous_window===8&&fixed.original_run===50555634386&&fixed.original_job===155998393490&&fixed.original_attempt===1&&fixed.original_head==="a7453c6b8938297a9565c2a8e888c967635c18e2","fixed W8 to W9 SOURCE tuple");
 need(fixed.execute_actual_window_bytes===false&&fixed.actual_W9_START===null&&equal(fixed.actual_W9_official_pins,{run:null,jobs:null,artifacts:null,log:null}),"actual W9 official inputs and START remain absent");
 need(Array.isArray(fixed.complete_W8_carry_indexes)&&equal(fixed.complete_W8_carry_indexes.map(r=>r.ordinal),Array.from({length:15},(_,i)=>945+i)),"only exact15 required W8 index ordinals");
 need(fixed.complete_W8_publication==="da9473ca89701e3a544d6c9527ec5feb6ab2c66c","exact Root published actual W8 receipt commit");
 const permitted=[fixed.complete_identity,fixed.complete_utf8,fixed.complete_git_identity,fixed.complete_lossless_json,fixed.complete_pending_ready,fixed.complete_pending_template,fixed.complete_source_plan,fixed.complete_W8_terminal,fixed.complete_W8_published_ready,...fixed.complete_W8_carry_indexes.map(r=>r.complete_index)];
 const declared=new Map();for(const p of permitted){pin(p,"read declaration");need(!declared.has(p.blob_sha),"unique complete source or index pin");declared.set(p.blob_sha,p);}
 let U=null,UTF8=null,G=null;
 async function read(p,label){
  need(declared.has(p.blob_sha)&&equal(cleanPin(declared.get(p.blob_sha)),cleanPin(p)),"read limited to declared metadata "+label);
  if(cache.has(p.blob_sha))return cache.get(p.blob_sha);
  const raw=await readBlobRawString(p.blob_sha);need(typeof raw==="string","whole raw string "+label);
  if(U)need(equal(U.identity(raw),identityOf(p)),"whole bytes and SHA256 "+label);
  if(G)need(G.gitBlob(UTF8.encode(raw))===p.blob_sha,"whole Git identity "+label);
  cache.set(p.blob_sha,raw);reads.push({role:label,...cleanPin(p)});return raw;
 }
 const identityRaw=await read(fixed.complete_identity,"identity");
 U=new Function(identityRaw)();need(equal(U.identity(identityRaw),identityOf(fixed.complete_identity)),"whole trusted identity source");
 const utf8Raw=await read(fixed.complete_utf8,"strictUTF8");UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()();
 const gitRaw=await read(fixed.complete_git_identity,"Gitidentity");G=new Function("return ("+gitRaw+");")()(UTF8);
 for(const p of [fixed.complete_identity,fixed.complete_utf8,fixed.complete_git_identity])need(G.gitBlob(UTF8.encode(cache.get(p.blob_sha)))===p.blob_sha,"bootstrap complete Git identity "+p.blob_sha);
 const parse=new Function(await read(fixed.complete_lossless_json,"losslessJSON"))();
 function parsed(raw,label){const r=parse(raw);need(r.stats.complete_parse&&r.stats.all_unsafe_numeric_lexemes_preserved,"lossless complete parse "+label);return r.value;}
 const parent=parsed(await read(fixed.complete_pending_ready,"pendingReady"),"pendingReady");
 const before=await read(fixed.complete_pending_template,"pendingTemplate"),template=parsed(before,"pendingTemplate");
 const planRaw=await read(fixed.complete_source_plan,"sourcePlan"),plan=parsed(planRaw,"sourcePlan");
 need(parent.schema==="heptatorch.main3908.fixed1071.window9.source-ready.v1"&&parent.status==="READY_PENDING_SOURCE_ONLY_ACTUAL_HOLD"&&parent.production_receiver_changes===0,"complete unchanged source parent");
 need(equal(parent.complete_source_pins.template,fixed.complete_pending_template)&&equal(parent.complete_source_pins.plan,fixed.complete_source_plan),"parent exact template and plan source pins");
 need(plan.schema==="heptatorch.main3908.fixed1071.window9.source-plan.v1"&&plan.window===9&&plan.original_run===fixed.original_run&&plan.original_job===fixed.original_job&&plan.original_head===fixed.original_head&&plan.original_attempt===1,"full original source plan tuple");
 need(equal(plan.required_prior_part_ordinals,Array.from({length:15},(_,i)=>945+i))&&plan.required_prior_bytes===10125000,"source-derived incoming15 parts and complete raw bytes");
 need(plan.expected_new_part_count===32&&plan.expected_new_raw_bytes===16502464&&equal(plan.expected_new_parts.map(p=>p.ordinal),Array.from({length:32},(_,i)=>960+i)),"source-derived32 new W9 intervals");
 need(plan.planned_finished_file_count===9&&plan.planned_finished_whole_bytes===26627464&&equal(plan.planned_finished_files.map(f=>f.ordinal),Array.from({length:9},(_,i)=>831+i))&&plan.planned_outgoing_parts.length===0&&plan.planned_outgoing_bytes===0,"nine original complete files and no outgoing carry");
 need(template.schema==="heptatorch.main3908.fixed1071.host-loader-input.v1"&&template.window_input.window===9&&equal(template.complete_profile,plan.complete_unchanged_profile)&&equal(template.window_input.complete_host_profile,plan.complete_unchanged_profile),"unchanged exact host profile");
 need(equal(Object.keys(template.window_input).sort(),["complete_host_profile","complete_official_pins","prior_part_receipt_pins","window"])&&equal(template.window_input.complete_official_pins,{run:null,jobs:null,artifacts:null,log:null})&&equal(template.window_input.prior_part_receipt_pins,{}),"pending input has no actual START or original W9 data");
 const terminalRaw=await read(fixed.complete_W8_terminal,"W8terminal"),terminal=parsed(terminalRaw,"W8terminal");
 need(terminal.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&terminal.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&terminal.window===8,"real complete W8 terminal only");
 need(equal(terminal.complete_data_plan,identityOf(plan.source_metadata.plan)),"same full immutable1071 plan");
 need(terminal.original_part_count===22&&terminal.finished_whole_file_count===3&&terminal.complete_part_indexes.length===22&&terminal.complete_finished_files.length===3,"W8 exact terminal counts");
 need(equal(terminal.complete_part_indexes.map(p=>p.ordinal),Array.from({length:22},(_,i)=>938+i))&&equal(terminal.complete_finished_files.map(p=>p.ordinal),[828,829,830]),"complete W8 original interval and whole-file census");
 need(terminal.originalZIP_or_TAR_redecoded===false&&terminal.native_or_Torch_executed===false&&terminal.numerical_semantics_checked===false&&terminal.full_application_qualified===false,"W8 byte receipt never numeric qualification");
 pin(terminal.complete_start,"original W8 START reference only");
 need(typeof terminal.complete_start.path==="string"&&terminal.complete_start.path==="reports/main3908_original48_streaming_actual50555634386/window-0008-actual-v1/actual-START.json","original W8 START path only; no read or create");
 need(equal(identityOf(terminal.complete_official_originals.run),identityOf(plan.current_official_metadata_only.run))&&terminal.complete_official_originals.run.blob_sha===plan.current_official_metadata_only.run.blob_sha&&equal(identityOf(terminal.complete_official_originals.jobs),identityOf(plan.current_official_metadata_only.jobs))&&terminal.complete_official_originals.jobs.blob_sha===plan.current_official_metadata_only.jobs.blob_sha,"complete terminal official metadata matches original source snapshot");
 const published=parsed(await read(fixed.complete_W8_published_ready,"publishedW8Ready"),"publishedW8Ready");
 need(published.schema==="heptatorch.main3908.fixed1071.complete-actual-window-ready.v1"&&published.status===terminal.status&&published.original_run===50555634386&&published.original_head===fixed.original_head&&published.original_attempt===1&&published.window===8&&published.original_job===155998393470,"complete published W8 actual tuple");
 need(equal(cleanPin(published.complete_terminal),cleanPin(fixed.complete_W8_terminal))&&equal(published.complete_START,terminal.complete_start)&&equal(cleanPin(published.complete_data_plan),cleanPin(plan.source_metadata.plan)),"published whole terminal, START and full plan identities");
 need(equal(published.complete_new_part_indexes,terminal.complete_part_indexes)&&equal(published.complete_finished_whole_file_receipts,terminal.complete_finished_files)&&equal(published.complete_original_official_pins,terminal.complete_official_originals),"all original published terminal rows remain exact");
 need(equal(published.next_window_required_prior_parts,terminal.complete_part_indexes.filter(p=>p.ordinal>=945&&p.ordinal<=959))&&published.deferred_new_part_bytes===10125000&&published.deferred_whole_file_ordinal===831,"published complete W9 carry subset");
 need(published.unique_actual_calls===1&&published.unknown_create_outcomes===0&&published.actual_failure===null&&published.window9_started===false&&published.full_application_qualified===false&&published.native_Torch_or_numerical_semantics_executed===false,"published scope excludes W9 or numeric execution");
 const sourceByOrdinal=new Map(plan.expected_prior_parts.map(p=>[p.ordinal,p]));
 const terminalByOrdinal=new Map(terminal.complete_part_indexes.map(p=>[p.ordinal,p]));
 const records=[],prior={},payloadPins=[];let offset=0;
 for(const row of fixed.complete_W8_carry_indexes){
  const n=row.ordinal,p=row.complete_index,declaredRow=terminalByOrdinal.get(n),expected=sourceByOrdinal.get(n);
  need(!!declaredRow&&!!expected&&equal(cleanPin(declaredRow.complete_index),cleanPin(p))&&declaredRow.complete_index.complete_remote_readback_verified===true,"W8 terminal exact carry index "+n);
  const raw=await read(p,"W8index"+n),record=parsed(raw,"W8index"+n);
  need(record.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&record.original_run===50555634386&&record.all_original_byte_hashes_and_roundtrip_verified===true&&record.native_or_application_qualified===false,"complete original part index schema and scope "+n);
  need(equal(record.complete_start,terminal.complete_start)&&equal(record.complete_data_plan,terminal.complete_data_plan),"same original W8 START and data plan "+n);
  const part=record.complete_part;
  for(const key of ["ordinal","file_ordinal","part_index","window","start","end_exclusive","member","role","raw_identity"])need(equal(part[key],expected[key]),"complete source-owned part "+n+" "+key);
  need(part.file_ordinal===831&&part.part_index===n-945&&part.window===8&&part.start===offset&&part.end_exclusive===offset+part.raw_identity.bytes&&part.raw_identity.bytes===675000,"exact contiguous fixed raw interval "+n);
  need(declaredRow.file_ordinal===part.file_ordinal&&declaredRow.part_index===part.part_index,"original terminal ordinal joins "+n);
  const transport=part.complete_original_transport;
  need(transport.member===expected.member&&transport.role===expected.role&&equal(transport.complete_identity,expected.raw_identity)&&equal(transport.compressed_identity,expected.compressed_identity)&&transport.chunks===expected.chunk_count&&transport.original_chunk_characters===16384,"complete original transport metadata exact join "+n);
  for(const key of ["producer_chunk_text_hash_and_roundtrip_fields_present","complete_original_chunk_fields_verified","complete_base64_and_deflate_extent_verified","Adler32_verified","whole_compressed_and_raw_SHA256_verified"])need(transport[key]===true,"retained actual transport flag "+n+" "+key);
  const payload=pin(part.complete_canonical_base64_blob,"unread saved payload "+n);
  need(equal(identityOf(payload),part.complete_canonical_base64_identity)&&payload.bytes===4*Math.ceil(part.raw_identity.bytes/3)&&payload.bytes<=1048576&&payload.complete_remote_readback_verified===true,"saved complete payload identity reference "+n);
  need(!declared.has(payload.blob_sha),"payload not admitted to this metadata-only reader "+n);
  prior[String(n)]=cleanPin(p);payloadPins.push({ordinal:n,complete_payload_pin:cleanPin(payload),raw_identity:part.raw_identity,payload_read_by_this_program:false});records.push({ordinal:n,complete_index:cleanPin(p),complete_original_index:record});offset=part.end_exclusive;
 }
 need(offset===10125000&&equal(Object.keys(prior).map(Number),plan.required_prior_part_ordinals),"all15 complete carry indices precisely bound");
 const oldFragment='"prior_part_receipt_pins": {}';
 const newFragment='"prior_part_receipt_pins": '+JSON.stringify(prior,null,2).replace(/\n/g,"\n    ");
 const at=before.indexOf(oldFragment);need(at>=0&&before.indexOf(oldFragment,at+oldFragment.length)<0,"one exact carry map edit");
 const after=before.slice(0,at)+newFragment+before.slice(at+oldFragment.length);
 const reverse=after.slice(0,at)+oldFragment+after.slice(at+newFragment.length);
 need(reverse===before,"full template inverse byte equality");
 const view=parsed(after,"bound future template"),expectedTemplate=parsed(before,"before template comparison");
 expectedTemplate.window_input.prior_part_receipt_pins=prior;
 need(equal(view,expectedTemplate),"only carry pin map changed; all other complete fields preserved");
 need(equal(view.window_input.complete_official_pins,{run:null,jobs:null,artifacts:null,log:null})&&!Object.prototype.hasOwnProperty.call(view.window_input,"execution_start"),"future W9 actual remains explicitly inactive");
 const afterPin={blob_sha:G.gitBlob(UTF8.encode(after)),...U.identity(after)};
 return{
  schema:"heptatorch.main3908.fixed1071.window9.carry-source-result.v1",
  status:"PASS_REAL_W8_CARRY_METADATA_ONLY_W9_ACTUAL_HOLD",
  original_tuple:{run:50555634386,job:155998393490,head:fixed.original_head,attempt:1,window:9},
  complete_pending_ready:fixed.complete_pending_ready,complete_source_plan:fixed.complete_source_plan,
  complete_W8_publication:fixed.complete_W8_publication,complete_W8_published_ready_pin:fixed.complete_W8_published_ready,complete_W8_published_ready:published,
  complete_W8_terminal_pin:fixed.complete_W8_terminal,complete_W8_terminal:terminal,
  complete_actual_W8_carry_indexes:records,complete_unread_saved_payload_pins:payloadPins,
  complete_bound_future_template:{...afterPin,raw:after},
  complete_template_derivation:{character_offset:at,byte_offset:UTF8.encode(before.slice(0,at)).length,before_fragment:oldFragment,after_fragment:newFragment,complete_before_raw:before,complete_after_raw:after,complete_before:fixed.complete_pending_template,complete_after:afterPin,forward_exact:true,reverse_exact:true},
  complete_source_read_ledger:reads,checks:checks.length,complete_checks:checks,
  planned_work:{new_parts:32,new_part_range:[960,991],new_raw_bytes:16502464,verified_prior_indexes:15,prior_part_range:[945,959],prior_raw_bytes:10125000,finishing_files:9,finishing_file_range:[831,839],finishing_whole_bytes:26627464,outgoing_parts:0},
  actual_W9_official_pins:{run:null,jobs:null,artifacts:null,log:null},actual_W9_START:null,
  original_W8_log_reads:0,original_W9_log_reads:0,actual_log_API_calls:0,original_payload_reads:0,original_payload_decodes:0,
  loader_or_executor_invoked:false,original12_host_sources_modified:0,actual_publications_or_START_created:0,
  native_or_Torch_executed:false,numerical_semantics_checked:false,full_application_qualified:false,refs_written:0
 };
}