async function reviewDptrSavedOutputs(configRaw,readRaw,U,G){
"use strict";
const cfg=JSON.parse(configRaw),reads=[],rosterReads=[],groups=[],originalAudit=[],captureAudit=[],ioAudit=[];
let phase="configuration",counter=0,phaseStart=0;
function need(ok,label){counter++;if(!ok){const e=Error("Dptr saved-output peer: "+phase+": "+label);e.peer_state={checks:counter,groups:groups.slice(),phase,complete_reads:reads.slice(),complete_roster_reads:rosterReads.slice(),original_audit:originalAudit.slice(),capture_audit:captureAudit.slice(),IO_audit:ioAudit.slice()};throw e;}}
function stage(name){if(counter>phaseStart)groups.push({name:phase,checks:counter-phaseStart,status:"PASS"});phase=name;phaseStart=counter;}
const identity=x=>({bytes:x.bytes,sha256:x.sha256}),pin=x=>({blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256});
function sameIdentity(a,b,label){need(a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256,label);}
function validPin(p,label){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),label);}
function canonical(v){
 if(v===null)return"null";if(v===undefined)return'{"$undefined":true}';
 if(typeof v==="bigint")return'{"$bigint":'+JSON.stringify(v.toString())+"}";
 if(typeof v==="number"){need(Number.isSafeInteger(v),"no unsafe Number in comparisons");return Object.is(v,-0)?'{"$negative-zero":true}':String(v);}
 if(typeof v==="string"||typeof v==="boolean")return JSON.stringify(v);
 if(v instanceof Uint8Array)return'{"$bytes":'+JSON.stringify(U.identity(v))+"}";
 if(Array.isArray(v))return"["+v.map(canonical).join(",")+"]";
 need(v&&typeof v==="object","complete comparison value");return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
}
function equal(a,b,label){need(canonical(a)===canonical(b),label);}
function equalBytes(a,b,label){need(a instanceof Uint8Array&&b instanceof Uint8Array&&a.length===b.length,label+" complete size");let same=true;for(let i=0;i<a.length;i++)if(a[i]!==b[i]){same=false;break;}need(same,label+" every byte");}
function canonicalPath(s,label){need(typeof s==="string"&&s!==""&&!s.startsWith("/")&&!s.includes("\\")&&!s.includes("\0")&&s.split("/").every(x=>x!==""&&x!=="."&&x!==".."),label);}
async function read(p,label){validPin(p,label+" pin");need(p.blob_sha!==cfg.forbidden_original_log_blob,"original log is not an allowed saved-output read");const raw=await readRaw(p.blob_sha);need(typeof raw==="string",label+" entire text body");sameIdentity(U.identity(raw),p,label+" byte/SHA");need(G(raw,U)===p.blob_sha,label+" Git identity");reads.push({ordinal:reads.length,label,...pin(p),path:p.path??null,whole_body_verified:true});return raw;}
need(cfg.schema==="heptatorch.main3908.dptr-saved-output-independent-input.v1","fixed reviewer input schema");
need(cfg.original_log_API_reads_allowed===false&&cfg.actual_decoder_allowed===false&&cfg.actual_START_allowed===false,"read-only saved-output boundary");
const helperRaw={};for(const [role,p] of Object.entries(cfg.helpers))helperRaw[role]=await read(p,"helper/"+role);
const parseJSON=new Function(helperRaw.json)();
const C=new Function(helperRaw.capture+";return createDptrMetadataCaptureCodec;")()(U,parseJSON);
const UTF=new Function(helperRaw.utf8+";return createStrictUtf8;")()();
function parsed(raw,label){const p=parseJSON(raw);need(p.stats.complete_parse===true&&p.stats.duplicate_keys_rejected===true&&p.stats.all_unsafe_numeric_lexemes_preserved===true&&p.stats.exact_nonfinite_number_tokens===0,label+" full lossless parse");return p;}
const ready=parsed(await read(cfg.ready,"original-actual-ready"),"ready").value;
const rr=parsed(await read(ready.complete_publication_roster,"complete-publication-roster"),"roster").value;
need(rr.count===255&&rr.files.length===255&&rr.complete_bytes===26375921,"fixed 255 output paths and full byte sum");
const paths=new Map();for(const p of rr.files){canonicalPath(p.path,"roster path");need(p.path.startsWith(cfg.actual_prefix+"/")&&!paths.has(p.path),"unique fixed output path");validPin(p,"roster pin");paths.set(p.path,p);}
need(rr.files.reduce((n,p)=>n+p.bytes,0)===rr.complete_bytes,"complete roster byte sum");
need(new Set(rr.files.map(p=>p.blob_sha)).size===250,"250 unique objects across 255 original publication paths");
const seenPaths=new Set();
async function saved(p,label){need(paths.has(p.path),"saved path is in fixed roster "+label);equal(pin(paths.get(p.path)),pin(p),"roster full pin "+label);need(!seenPaths.has(p.path),"one whole read per saved path "+label);const raw=await read(p,label);seenPaths.add(p.path);rosterReads.push({path:p.path,...pin(p)});return raw;}
const pathPin=s=>{const p=paths.get(cfg.actual_prefix+"/"+s);need(!!p,"fixed saved path exists "+s);return p;};
const source=parsed(await read(ready.source_manifest,"actual-source-manifest"),"source manifest").value;
equal(pin(ready.source_manifest),pin(cfg.source_manifest),"fixed reviewed source manifest");
equal(source.programs.capture,cfg.helpers.capture,"unchanged capture codec pin");
const storage=parsed(await saved(ready.complete_original_return.manifest,"terminal-storage"),"terminal storage").value;
need(storage.whole_blob_created===false&&storage.parts.length===3,"terminal uses three saved parts");
let terminalRaw="",terminalOffset=0;for(const p of storage.parts){need(p.index===terminalOffset/675000&&p.bytes<=675000,"terminal part index and original bound");const path=cfg.actual_prefix+"/terminal/part-"+String(p.index).padStart(4,"0")+".jsonpart";const raw=await saved({...p,path},"terminal-part/"+p.index);need(raw.length===U.identity(raw).bytes,"terminal complete ASCII part");terminalRaw+=raw;terminalOffset+=p.bytes;}
sameIdentity(U.identity(terminalRaw),ready.complete_original_return.whole_identity,"entire terminal reassembly");need(G(terminalRaw,U)===ready.complete_original_return.whole_identity.blob_sha,"entire terminal Git identity");
const terminal=C.parse(terminalRaw),host=terminal.complete_original_host_result,sem=host.complete_semantic_result;
need(terminal.status==="PASS_COMPLETE_DURABLE_ORIGINAL_METADATA_ONLY"&&host.status==="PASS_COMPLETE22_ORIGINAL_METADATA_ONLY","actual metadata terminal statuses");
equal(terminal.source_manifest,ready.source_manifest,"terminal source manifest");
const bindings=parsed(await saved(ready.complete_output_bindings,"output-bindings"),"bindings").value;
const counts=parsed(await saved(ready.complete_counts,"actual-counts"),"counts").value;
equal(ready.counts,counts,"complete Ready counts equal standalone counts");
const capManifest=parsed(await saved(ready.complete_host_capture_index,"capture-manifest"),"capture manifest").value;
const caller=C.parse(await saved(ready.complete_caller_IO_prefix,"caller-IO-prefix"));
const control={};for(const role of ["host_start","root_authorization","runner_start"]){const p=ready.complete_control_pins[role];control[role]={pin:p,raw:await read(p,"saved-control/"+role)};control[role].value=parsed(control[role].raw,role).value;equal(terminal.complete_control_pins[role],p,"terminal control pin "+role);}
const intent=parsed(await read(ready.invocation_intent,"saved-invocation-intent"),"intent").value;
need(ready.source_publication===cfg.source_publication&&ready.invocation_intent_publication===cfg.intent_publication,"immutable actual source and intent commits");
stage("complete_saved_originals");
need(bindings.original_indices.length===48&&bindings.original_base64.length===26,"48 index files and 26 saved base64 files");
const indices=[],publicationBytes=new Map(),wholeFiles=new Map(),jsonFiles=new Map(),jsonStats=[];
const publicationRows=host.complete_publications;
need(publicationRows.length===48&&host.complete_original_file_receipts.length===22&&host.complete_raw_part_receipts.length===25,"whole host publication population");
for(let i=0;i<48;i++){
 const b=bindings.original_indices[i],raw=await saved(b.index,"original-index/"+i),ix=parsed(raw,"original index "+i).value;
 need(b.ordinal===i&&ix.ordinal===i&&ix.schema==="heptatorch.main3908.dptr-inline.durable-original-index.v1","complete index schema and ordinal "+i);
 need(ix.path===b.original_path&&ix.kind===b.kind&&ix.storage.kind===b.storage_kind,"full index path/kind "+i);
 sameIdentity(ix.identity,b.identity,"index expected bytes "+i);
 need(ix.native_or_Torch_executed_here===false&&ix.original_ZIP_or_TAR_decoded_here===false&&b.complete_remote_readback_verified===true,"index execution boundary "+i);
 equal(publicationRows[i].complete_publication,{schema:"heptatorch.main3908.dptr-inline.durable-original-receipt.v1",ordinal:i,path:ix.path,kind:ix.kind,identity:ix.identity,index:pin(b.index),storage_kind:ix.storage.kind,complete_remote_readback_verified:true},"nested original receipt "+i);
 need(publicationRows[i].path===ix.path&&publicationRows[i].full_remote_byte_readback_verified===true,"whole host publication path/readback "+i);
 sameIdentity(publicationRows[i].identity,ix.identity,"host publication full identity "+i);indices.push(ix);
}
const b64ByOrdinal=new Map(bindings.original_base64.map(r=>[r.ordinal,r]));
let base64Count=0;
for(let i=0;i<indices.length;i++){
 const ix=indices[i];if(ix.storage.kind!=="base64-raw")continue;
 const p=b64ByOrdinal.get(i);need(!!p,"base64 ordinal mapping "+i);equal(pin(ix.storage.blob),pin(p),"base64 complete pin "+i);
 need(ix.storage.canonical_base64===true&&ix.storage.raw_bytes===ix.identity.bytes&&p.raw_bytes===ix.identity.bytes,"canonical whole storage declaration "+i);
 need(ix.storage.empty_binary_original===(ix.identity.bytes===0)&&p.empty_binary_original===(ix.identity.bytes===0),"empty original is valid "+i);
 const raw=await saved(p,"original-base64/"+i);need(p.bytes<=1048576,"saved encoded blob bound "+i);
 const bytes=C.decodeBase64(raw,ix.identity);publicationBytes.set(i,bytes);base64Count++;
}
need(base64Count===26,"all 26 canonical-base64 stored values");
const inventoryIndex=indices[0],inventoryRaw=UTF.decode(publicationBytes.get(0)),inventory=parsed(inventoryRaw,"complete inventory").value;
equal(inventory,host.complete_inventory,"all inventory fields equal terminal");
need(inventory.file_count===22&&inventory.files.length===22&&inventory.raw_part_bytes===675000&&inventory.complete_raw_file_bytes===3156234,"fixed inventory full population/bounds");
equal(host.complete_inventory_receipt,publicationRows[0],"complete inventory publication receipt");
let fullBytes=0,rawParts=0,emptyFiles=0,unsafe=0;
for(const f of host.complete_original_file_receipts){
 const fi=inventory.files[f.ordinal];need(fi.ordinal===f.ordinal&&fi.path===f.path,"whole original order "+f.ordinal);sameIdentity(fi.complete_identity,f.identity,"whole original expected identity "+f.ordinal);equal(fi.current_physical,f.original_current_physical,"all seven physical fields preserved "+f.ordinal);
 const ordinal=f.receipt.complete_publication.ordinal,ix=indices[ordinal];
 need(ix.kind==="complete-original-file"&&ix.path===fi.path,"whole file index belongs to expected path "+fi.path);
 equal(ix.complete_original_details.original_inventory_file,fi,"complete inventory row bound "+fi.path);equal(ix.complete_original_details.complete_saved_parts,f.complete_saved_parts,"every nested saved-part receipt "+fi.path);equal(ix.complete_original_details.complete_transport_parts,f.complete_transport_parts,"every unchanged transport receipt "+fi.path);
 need(ix.storage.large_whole_blob_created===false&&ix.storage.parts.length===fi.complete_parts.length,"whole file consumes only saved parts "+fi.path);
 const bytes=new Uint8Array(fi.complete_identity.bytes);let offset=0;
 for(let j=0;j<ix.storage.parts.length;j++){
  const sp=ix.storage.parts[j],tr=fi.complete_parts[j],partIx=indices[sp.publication.ordinal],partBytes=publicationBytes.get(sp.publication.ordinal);
  need(sp.index===j&&tr.index===j&&sp.start===offset&&tr.start===offset,"contiguous saved part start "+fi.path+"/"+j);
  need(partIx.kind==="complete-original-raw-part"&&partIx.complete_original_details.file_ordinal===fi.ordinal&&partIx.complete_original_details.file_path===fi.path,"part full parent "+fi.path+"/"+j);
  equal(partIx.complete_original_details.part,tr,"entire original transport part descriptor "+fi.path+"/"+j);equal(sp.publication,publicationRows[sp.publication.ordinal].complete_publication,"precise nested complete_publication "+fi.path+"/"+j);
  sameIdentity(U.identity(partBytes),sp.identity,"every stored raw part identity "+fi.path+"/"+j);need(partBytes.length<=675000&&sp.end===offset+partBytes.length&&tr.end===sp.end,"675k part EOF "+fi.path+"/"+j);
  bytes.set(partBytes,offset);offset=sp.end;rawParts++;
 }
 need(offset===bytes.length,"full file EOF "+fi.path);sameIdentity(U.identity(bytes),fi.complete_identity,"complete reassembled file "+fi.path);publicationBytes.set(ordinal,bytes);wholeFiles.set(fi.path,{bytes,identity:fi.complete_identity,ordinal});fullBytes+=bytes.length;
 if(bytes.length===0){emptyFiles++;need(/\.std(?:out|err)$/.test(fi.path),"only fixed empty output members");}
 else{const raw=UTF.decode(bytes);equalBytes(UTF.encode(raw),bytes,"full UTF-8 roundtrip "+fi.path);const j=parsed(raw,"original JSON "+fi.path);jsonFiles.set(fi.path,j.value);jsonStats.push({path:fi.path,identity:fi.complete_identity,complete_parse_stats:j.stats});unsafe+=j.stats.exact_unsafe_integer_tokens;}
 originalAudit.push({ordinal:fi.ordinal,path:fi.path,...fi.complete_identity,part_count:fi.complete_parts.length,publication_ordinal:ordinal,all_bytes_and_EOF_verified:true,physical:fi.current_physical});
}
need(fullBytes===3156234&&rawParts===25&&emptyFiles===2&&jsonFiles.size===20,"all complete 22 originals/25 parts/two empty/20 JSON");
equal(jsonStats,sem.complete_JSON_parse_statistics,"full original JSON statistics and exact lexemes");need(unsafe===11370&&unsafe===sem.complete_unsafe_integer_tokens_preserved,"all unsafe original integer lexemes preserved");
equal(jsonFiles.get("result.json"),sem.complete_original_result,"entire actual original result object");
stage("metadata_identity_semantics");
function integerLexeme(v,label){if(Number.isSafeInteger(v)){need(v>=0,label+" nonnegative safe integer");return BigInt(v);}need(v&&Object.keys(v).join()==="exact_integer"&&/^(?:0|[1-9][0-9]*)$/.test(v.exact_integer),label+" preserved unsigned integer lexeme");return BigInt(v.exact_integer);}
function physical(v,bytes,label){
 equal(Object.keys(v).sort(),["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"].sort(),label+" all seven physical fields");
 for(const key of Object.keys(v))integerLexeme(v[key],label+"/"+key);
 need(integerLexeme(v.st_size,label+" size")===BigInt(bytes),"physical exact size "+label);
 need(integerLexeme(v.st_nlink,label+" link")===1n,"original recorded one-link regular file "+label);
 need((integerLexeme(v.st_mode,label+" mode")&61440n)===32768n,"original recorded regular mode "+label);
}
for(const f of inventory.files)physical(f.current_physical,f.complete_identity.bytes,"metadata/"+f.path);
const archive=jsonFiles.get("original-complete-archive.json"),plan=jsonFiles.get("original-complete-export-plan.json"),windows=jsonFiles.get("original-complete-window-collection.json"),result=jsonFiles.get("result.json");
need(archive.complete_files.length===4616&&archive.qualification==="HOLD"&&archive.runtime_qualified===false,"complete4616 roster is metadata with HOLD");
const archiveMap=new Map(),appGroups={};let declaredBytes=0;
for(const r of archive.complete_files){canonicalPath(r.path,"archive member canonical");need(!archiveMap.has(r.path),"unique complete archive member");archiveMap.set(r.path,r);sameIdentity(r.identity,{bytes:r.physical.st_size,sha256:r.identity.sha256},"archive member raw size");need(/^[0-9a-f]{64}$/.test(r.identity.sha256)&&Number.isSafeInteger(r.identity.bytes)&&r.identity.bytes>=0,"archive complete member identity");physical(r.physical,r.identity.bytes,"archive/"+r.path);need(r.mode===Number(integerLexeme(r.physical.st_mode,"archive mode")&4095n),"exact archive permission mode");declaredBytes+=r.identity.bytes;
 if(r.path.startsWith("applications/step16x2/")){const group=r.path.slice("applications/step16x2/".length).split("/")[0];if(!appGroups[group])appGroups[group]={files:0,declared_bytes:0};appGroups[group].files++;appGroups[group].declared_bytes+=r.identity.bytes;}
}
need(declaredBytes===885940956&&result.original_TAR_payload_bytes_declared===declaredBytes,"full declared TAR byte census, no payload read");
equal(appGroups,result.application_manifest_groups,"all application metadata groups derived from full roster");
need(Object.values(appGroups).reduce((n,x)=>n+x.files,0)===987&&result.application_manifest_count===987,"987 application paths remain metadata only");
need(plan.complete_files.length===85&&plan.complete_part_streams===121&&plan.whole_selected_bytes===41482763,"complete original native report plan");
need(plan.original_global_encoded_character_cap===4194304&&plan.original_raw_stream_cap===1048576&&plan.raw_part_bytes===900000,"original native export bounds unchanged");
let declaredParts=0,declaredEncoded=0,declaredSelected=0;const allPlanned=[];
for(let i=0;i<plan.complete_files.length;i++){
 const r=plan.complete_files[i],a=archiveMap.get(r.path);need(!!a,"every planned native report belongs to full manifest");sameIdentity(r.complete_identity,a.identity,"native plan entire identity "+i);equal(r.complete_original_physical,a.physical,"native plan all physical fields "+i);let off=0;
 for(let j=0;j<r.complete_parts.length;j++){const p=r.complete_parts[j];need(p.part_index===j&&p.start===off&&p.end_exclusive===off+p.complete_identity.bytes&&p.complete_identity.bytes<=900000,"complete original native part ranges "+i+"/"+j);need(p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3),"complete native encoded count from compressed length");allPlanned.push({file_index:i,ordinal:declaredParts,complete_part:p});off=p.end_exclusive;declaredParts++;declaredEncoded+=p.encoded_characters;}
 need(off===r.complete_identity.bytes,"native plan full member EOF "+i);declaredSelected+=off;
}
need(declaredParts===121&&declaredEncoded===7357768&&declaredSelected===41482763,"recomputed original report counts and totals");
equal(windows.complete_original_files,plan.complete_files.map(r=>({identity:r.complete_identity,path:r.path,physical:r.complete_original_physical})),"full window plan report identity list");
sameIdentity(windows.original_complete_plan,wholeFiles.get("original-complete-export-plan.json").identity,"window plan whole original identity");
need(windows.complete_windows.length===2&&windows.original_global_encoded_characters===7376856&&windows.original_global_encoded_cap===4194304&&windows.original_global_predicate_passed===false,"old global inline refusal retained");
const covered=[];
for(let w=0;w<2;w++){const wr=windows.complete_windows[w],path="original-windows__window-"+String(w).padStart(4,"0")+"-index.json",ix=jsonFiles.get(path);
 need(wr.window===w&&ix.window===w&&ix.windows===2,"exact window metadata ordinal");
 sameIdentity(wr.index_identity,wholeFiles.get(path).identity,"whole original window index identity");equal(ix.complete_streams,wr.data_stream_ordinals.map(i=>allPlanned[i]),"all exact native window stream descriptors");equal(ix.data_stream_ordinals,wr.data_stream_ordinals,"window stream ordinal order");covered.push(...ix.data_stream_ordinals);
 need(wr.complete_EOF.encoded_cap===4194304&&wr.complete_EOF.encoded_characters<=4194304&&wr.complete_EOF.all_indices_counted===true,"separate bounded windows preserve their index accounting");equal(wr.complete_EOF.data_stream_ordinals,ix.data_stream_ordinals,"window EOF ordinals");
}
equal(covered,Array.from({length:121},(_,i)=>i),"all121 declared streams assigned exactly once; none decoded here");
const failure=jsonFiles.get("original-original-inline-attempt.json");
need(failure.outcome==="FAIL"&&failure.exception_type==="ValueError"&&failure.exception_message==="unchanged complete global inline encoded cap; full archive remains"&&failure.original_failure_reclassified===false,"full original inline failure retained");
sameIdentity(failure.complete_stdout,wholeFiles.get("original-original-inline.stdout").identity,"empty original stdout whole identity");sameIdentity(failure.complete_stderr,wholeFiles.get("original-original-inline.stderr").identity,"empty original stderr whole identity");
const sb=jsonFiles.get("source-before.json"),sa=jsonFiles.get("source-after.json");
equal(sb.complete_source_lock,sa.complete_source_lock,"complete original source lock unchanged");equal(sb.complete_sources,sa.complete_sources,"all11 complete source identities and physical records unchanged");need(Object.keys(sb.complete_sources).length===11&&sb.original_helpers_unchanged===true&&sa.complete_source_bytes_unchanged===true,"complete source before/after boundaries");
for(const [name,row] of Object.entries(sb.complete_sources))physical(row.physical,row.identity.bytes,"source/"+name);
for(const name of ["run","jobs","artifacts","binding"]){equal(jsonFiles.get("before-"+name+".json"),jsonFiles.get("after-"+name+".json"),"original official before/after whole "+name);equalBytes(wholeFiles.get("before-"+name+".json").bytes,wholeFiles.get("after-"+name+".json").bytes,"original official bytes before/after "+name);}
const context=jsonFiles.get("workflow-context.json");
need(context.GITHUB_RUN_ID==="50577550262"&&context.GITHUB_RUN_ATTEMPT==="1"&&context.GITHUB_SHA==="94e298b5d6efc00c36fc47bdf9d2c2642de398ee"&&context.GITHUB_REPOSITORY==="TrillionniumFoundation/HeptaTorch","actual metadata workflow fixed official tuple");
need(sem.metadata_run.run_id===50577550262&&sem.metadata_run.job_id===156063223818&&sem.original_native_run.run_id===50565526262&&sem.original_native_run.job_id===156025504997,"metadata and original native run identities stay distinct");
equal(sem.complete_original_archive_and_plan_summary.application_manifest_groups,appGroups,"saved semantic application groups exact");
need(sem.complete_original_archive_and_plan_summary.complete_original_archive_manifest_files===4616&&sem.complete_original_archive_and_plan_summary.proposed_report_files===85,"saved semantics full manifest and native plan census");
stage("complete_saved_capture_records");
need(capManifest.record_count===153&&capManifest.complete_records.length===153&&capManifest.all_captured_records_preserved===true,"all153 original capture records");
equal(capManifest.complete_records,terminal.complete_capture_storage.complete_records,"entire terminal capture map equal published manifest");
sameIdentity(terminal.complete_capture_storage.index,ready.complete_host_capture_index,"terminal capture manifest exact pin");
const finalIO=terminal.complete_final_IO,capturedControls={};
let captureParts=0,captureBytes=0,captureBinaryBytes=0,storageBase64Fields=0;
for(let i=0;i<capManifest.complete_records.length;i++){
 const row=capManifest.complete_records[i];need(row.ordinal===i&&row.key===capManifest.namespace+":host-capture:"+String(i).padStart(4,"0")&&row.whole_blob_created===false,"fixed capture ordinal/key/no whole blob "+i);
 let raw="",offset=0;for(let j=0;j<row.parts.length;j++){const p=row.parts[j];need(p.index===j&&p.byte_offset===offset&&p.character_offset===offset&&p.bytes<=675000,"capture contiguous bounded part "+i+"/"+j);const rp=pathPin("host-captures/record-"+String(i).padStart(4,"0")+"-part-"+String(j).padStart(4,"0")+".jsonpart");equal(pin(rp),pin(p),"capture part exact roster pin");const part=await saved(rp,"capture/"+i+"/part/"+j);need(part.length===U.identity(part).bytes,"capture ASCII bytes/chars equality");raw+=part;offset+=part.length;captureParts++;}
 need(offset===row.identity.bytes,"complete capture EOF "+i);sameIdentity(U.identity(raw),row.identity,"complete capture whole SHA "+i);
 const envelope=parsed(raw,"capture envelope "+i).value,record=C.parse(raw);
 need(record.kind===row.kind&&envelope.binary_fields.length===row.binary_fields,"capture kind and typed binary population "+i);
 const binarySum=envelope.binary_fields.reduce((n,x)=>n+x.identity.bytes,0);need(binarySum===row.binary_bytes,"capture all binary bytes "+i);
 captureBytes+=row.identity.bytes;captureBinaryBytes+=binarySum;storageBase64Fields+=row.binary_fields;
 const stripped={ordinal:i,key:row.key,identity:row.identity,binary_fields:row.binary_fields,binary_bytes:row.binary_bytes,kind:row.kind};
 equal(finalIO.complete_capture_roster[i],stripped,"full final IO capture roster "+i);
 const rel=finalIO.complete_released_capture_references[i];need(rel.schema==="heptatorch.main3908.dptr-inline.released-capture-reference.v1"&&rel.key===row.key&&rel.all_parts_whole_remote_readback_verified===true&&rel.complete_raw_recoverable===true,"complete release backpointer "+i);
 sameIdentity(rel.identity,row.identity,"released capture whole identity "+i);equal(rel.complete_parts,row.parts,"released capture all original parts "+i);equal(rel.complete_capture_index,pin(ready.complete_host_capture_index),"released capture exact final index "+i);
 if(i<6){
  capturedControls[i]=record;
  if(i===0){equal(record.source_manifest,ready.source_manifest,"admission exact durable manifest");equal(record.complete_admission.complete_control_pins,terminal.complete_control_pins,"complete three control pins before receiver");need(record.complete_admission.original_log_reads===0&&record.complete_admission.actual_receiver_called===false,"admission precedes original receiver");}
  if(i===1){const inp=parsed(record.complete_input_raw,"captured exact input").value;equal(inp.execution_start,ready.complete_control_pins.host_start,"host input exact START");equal(inp.root_authorization,ready.complete_control_pins.root_authorization,"host input exact GO");equal(inp.profile,host.profile,"host input exact profile");const bare={...inp};delete bare.execution_start;delete bare.root_authorization;sameIdentity(U.identity(canonical(bare)+"\n"),host.bare_input_identity,"exact bare input computed without START/GO");equal(record.original_host_loader,source.programs.host_loader,"captured original loader source pin");}
  if(i===2||i===3){const key=i===2?"host_start":"root_authorization";equal(record.pin,control[key].pin,"capture complete control pin "+key);need(record.complete_raw===control[key].raw,"capture complete control bytes "+key);}
  if(i===4){sameIdentity(U.identity(record.complete_raw),host.whole_original_log,"previously captured log full identity only; no log parse/API");need(record.pin.blob_sha===cfg.forbidden_original_log_blob,"captured log fixed original identity");}
  if(i===5){equal(record.complete_start,control.host_start.value,"whole admitted START");equal(record.complete_authorization,control.root_authorization.value,"whole admitted Root GO");equal(record.profile,host.profile,"whole admitted host profile");equal(record.fixed_inputs,host.fixed_inputs,"whole admitted fixed source inputs");sameIdentity(record.bare_input_identity,host.bare_input_identity,"whole admitted input identity");}
 }else if(i<150){
  const n=Math.floor((i-6)/3),part=(i-6)%3,ix=indices[n],expectedKind=["complete-original-bytes-before-publication","complete-original-publication-return","complete-original-readback-return"][part];
  need(record.kind===expectedKind&&record.path===ix.path,"fixed publication capture ordering "+n+"/"+part);sameIdentity(record.identity,ix.identity,"capture exact publication identity "+n+"/"+part);
  if(part===0){equalBytes(record.complete_bytes,publicationBytes.get(n),"before-publication exact original bytes "+n);equal(record.complete_details,ix.complete_original_details,"before-publication entire original details "+n);}
  else if(part===1)equal(record.complete_response,publicationRows[n].complete_publication,"complete publication return "+n);
  else equalBytes(record.complete_response,publicationBytes.get(n),"whole original readback exact bytes "+n);
 }else{
  if(i===150){const before={...host};delete before.complete_source_preparation;delete before.complete_actual_codec_calls;equal(record.complete_result,before,"every field of pre-loader terminal preserved");}
  else equal(record.complete_result,host,"complete saved loader/root host result "+i);
 }
 captureAudit.push({ordinal:i,kind:row.kind,identity:row.identity,part_count:row.parts.length,binary_fields:row.binary_fields,binary_bytes:row.binary_bytes,whole_saved_envelope_verified:true,all_typed_binary_bytes_verified:true,complete_release_backpointer_verified:true});
}
need(captureParts===173&&captureBytes===20105722&&captureBinaryBytes===12657534&&storageBase64Fields===96,"all153 captures/173parts/fullbinary and serialized totals");
equal(terminal.complete_verified_capture_release,{released_record_count:153,released_serialized_bytes:20105722,all_released_records_have_complete_immutable_parts:true},"all capture buffers released only after full immutable backpointers");
need(finalIO.resident_complete_capture_records===0&&finalIO.total_captured_binary_bytes===12657534,"final buffer release accounting");
stage("actual_IO_and_authorization");
const start=control.host_start.value,go=control.root_authorization.value,rs=control.runner_start.value;
need(start.status==="STARTED"&&go.status==="GO_EXACTLY_ONCE_COMPLETE_METADATA"&&rs.status==="STARTED","three durable control statuses");
equal(start.metadata_run,go.metadata_run,"START and GO exact official tuple");equal(rs.metadata_run,go.metadata_run,"runner same official tuple");equal(rs.complete_host_START,control.host_start.pin,"runner binds actual host START");equal(rs.complete_Root_authorization,control.root_authorization.pin,"runner binds actual GO");
equal(go.durable_io_binding.complete_programs,source.programs,"Root GO entire source program map");
equal(rs.source_manifest,ready.source_manifest,"runner exact current manifest");equal(rs.original_host_loader,source.programs.host_loader,"runner original loader unchanged");
need(go.actual_executor==="root"&&go.prior_actual_attempt===null&&rs.prior_actual_attempt===null,"actual executor and no inherited attempt");
for(const x of [start,rs])need(x.archive_download_or_decode===false&&x.native_or_Torch_execution===false,"START prohibits archive/native execution");
need(go.no_native_or_Torch_execution===true&&go.no_original_ZIP_or_TAR_decode===true&&rs.cross_runtime_resume_permitted===false,"GO scope and no cross-runtime retry");
const fio=finalIO.complete_base_IO,events=fio.complete_IO;
need(events.length===945&&fio.unknown_creates.length===0&&fio.quarantined===false&&fio.no_ref_operations===true,"complete actual945 IO with no unknown outcome/ref");
const eventCounts={};
for(let i=0;i<events.length;i++){
 const e=events[i];need(e.ordinal===i,"complete IO ordinal "+i);const key=e.operation+"/"+e.status;eventCounts[key]=(eventCounts[key]||0)+1;
 need(["GET_GIT_BLOB","CREATE_GIT_BLOB"].includes(e.operation),"immutable blob-only IO "+i);
 if(e.operation==="CREATE_GIT_BLOB"){
  need(e.status==="CREATED"&&e.complete_tool_response?.isError===false&&e.complete_tool_response?.structuredContent?.sha===e.expected.blob_sha,"complete CREATE success response "+i);
  const before=events[i-1],after=events[i+1];need(before?.operation==="GET_GIT_BLOB"&&before.status==="EXPLICIT404"&&before.blob_sha===e.expected.blob_sha,"create follows exact explicit404 "+i);need(after?.operation==="GET_GIT_BLOB"&&after.status==="WHOLE_PUBLICATION_VERIFIED"&&after.blob_sha===e.expected.blob_sha,"create followed by complete readback "+i);sameIdentity(after.complete_body_identity,e.expected,"created whole bytes readback "+i);
 }else if(e.status==="EXPLICIT404"){
  need(e.explicit_not_found===true&&e.complete_tool_response?.isError===true&&e.complete_tool_response?.structuredContent?.error_code==="NOT_FOUND"&&String(e.complete_tool_response?.structuredContent?.error_data?.status)==="404","complete original 404 tool response "+i);
  sameIdentity(U.identity(JSON.stringify(e.complete_tool_response)),e.complete_tool_response_JSON_identity,"full original 404 response JSON identity "+i);
 }else{
  need(["WHOLE_VERIFIED","WHOLE_PUBLICATION_VERIFIED"].includes(e.status)&&e.complete_tool_response_body_is_recoverable_by_immutable_blob===true,"whole verified success body pointer "+i);
  need(Number.isSafeInteger(e.complete_body_identity.bytes)&&/^[0-9a-f]{64}$/.test(e.complete_body_identity.sha256),"whole success body identity "+i);
  if(e.expected)sameIdentity(e.complete_body_identity,e.expected,"complete requested read identity "+i);
 }
 ioAudit.push({ordinal:i,operation:e.operation,status:e.status,blob_sha:e.blob_sha??e.expected.blob_sha,entire_record_identity:U.identity(canonical(e))});
}
equal(eventCounts,{"GET_GIT_BLOB/WHOLE_VERIFIED":213,"GET_GIT_BLOB/EXPLICIT404":242,"CREATE_GIT_BLOB/CREATED":242,"GET_GIT_BLOB/WHOLE_PUBLICATION_VERIFIED":248},"complete IO population derived");
const earlier=host.complete_IO.complete_base_IO.complete_IO;need(earlier.length===423,"original host earlier snapshot size");equal(events.slice(0,earlier.length),earlier,"full earlier IO snapshot preserved as exact prefix");
need(finalIO.original_log_read_attempts===1&&finalIO.admitted===true&&finalIO.claim_spent===true&&finalIO.stopped===false&&finalIO.automatic_retry===false&&finalIO.cross_runtime_resume_permitted===false,"single original call state boundary");
for(const field of ["complete_state_write_failures","complete_adapter_failures","complete_original_IO_failure_evidence","complete_original_tool_throw_evidence"])need(finalIO[field].length===0,"complete no-failure ledger "+field);
need(finalIO.complete_primary_IO_failure===null&&finalIO.complete_raw_tool_throws_retained_locally===0,"no hidden primary failure or lost throw");
need(finalIO.next_original_publication===48&&finalIO.expected_original_publications===48,"all expected publications complete");
equal(finalIO.complete_published_receipts,publicationRows.map(r=>r.complete_publication),"final adapter all exact48 nested receipts");
for(let i=0;i<48;i++){for(let j=0;j<2;j++){const e=host.complete_progress_events[2*i+j],p=publicationRows[i];need(e.ordinal===2*i+j&&e.status===(j?"PUBLICATION_AND_READBACK_COMPLETED":"PUBLICATION_STARTED")&&e.path===p.path&&e.kind===indices[i].kind,"complete per-publication progress ordering");sameIdentity(e.identity,p.identity,"complete per-publication progress bytes");}}
need(host.complete_progress_events.length===96,"96 complete progress events");
need(finalIO.complete_input_read_events.filter(x=>x.role==="ORIGINAL_LOG_COMPLETE_REMOTE").length===1,"recorded one original log read only");
need(terminal.complete_bootstrap_IO.actual_log_reads===0&&terminal.complete_bootstrap_IO.actual_host_instantiations===0&&terminal.complete_bootstrap_IO.original_metadata_decoder_called===false,"bootstrap remains source-only before actual call");
need(terminal.actual_receiver_invocations===1&&terminal.actual_host_instantiations===1,"outer records exactly one actual receiver/host");
need(host.actual_stream_decode_count===26,"original26 stream count preserved; not rerun here");equal(host.complete_actual_codec_calls,{decode_base64:26,inflate_zlib:26},"original complete codec counts");
need(caller.original_receiver_reexecuted===false&&caller.complete_actual_receiver_IO_location.field==="complete_final_IO.complete_base_IO","caller scope distinguishes complete actual IO location");
for(const k of ["complete_control_IO","complete_intent_IO","complete_terminal_IO"]){const a=caller[k];need(a.unknown_creates.length===0&&a.complete_state_failures.length===0&&a.quarantined===false&&a.no_ref_operations===true,"complete caller IO no unreported failure "+k);for(let i=0;i<a.complete_IO.length;i++)need(a.complete_IO[i].ordinal===i,"complete caller ordinal "+k+"/"+i);}
stage("qualification_and_complete_saved_coverage");
for(const [name,x] of [["terminal",terminal],["host",host],["semantic",sem]]){
 for(const key of ["native_qualified","source_image_qualified","full_original_qualification"])need(x[key]===false,name+" explicit "+key+" false");
}
need(sem.status==="PASS_COMPLETE22_ORIGINAL_METADATA_AND4616_MEMBER_ROSTER_ONLY"&&sem.qualification==="HOLD_NATIVE_AND_APPLICATION_PAYLOADS_NOT_RECEIVED","metadata-only semantic boundary");
for(const k of ["host_received_native_report_payloads","host_received_application_case_payloads","host_received_original_ZIP_or_TAR_bytes","ELF_or_stack_or_behavior_recomputed","source_only_stage_claimed_actual","native_or_Torch_executed"])need(sem[k]===false,"original scope remains false "+k);
need(sem.original_inline_outcome==="FAIL"&&sem.original_global_refusal_preserved===true&&sem.original_failure_reclassified===false&&sem.original_global_encoded_characters===7376856&&sem.original_global_encoded_cap===4194304,"no promotion of original global failure");
need(host.original_ZIP_or_TAR_reopened===false&&host.original_native_or_Torch_reexecuted===false&&terminal.original_ZIP_or_TAR_reopened===false&&terminal.original_native_or_Torch_reexecuted===false&&terminal.refs_changed===false,"actual receiver did not rerun archived/native work");
need(ready.full_project_status==="HOLD"&&ready.automatic_retry===false&&ready.cross_runtime_reexecution_permitted===false,"Ready preserves full project HOLD/no retry");
need(counts.original_metadata_files===22&&counts.complete_publications===48&&counts.complete_actual_IO_operations===945&&counts.complete_host_capture_parts===captureParts&&counts.complete_host_capture_records===153&&counts.complete_host_capture_part_bytes===captureBytes,"actual counts all independently cross-bound");
need(counts.adapter_failures===0&&counts.state_write_failures===0&&counts.unknown_create_outcomes===0&&counts.original_log_reads===1&&counts.actual_receiver_invocations===1&&counts.actual_host_instantiations===1,"no hidden failure and one recorded actual");
equal(counts.complete_actual_codec_calls,host.complete_actual_codec_calls,"full preserved actual codec census");
equal(counts.publication_counts_by_kind,{"complete-original-file":{bytes:fullBytes,files:22},"complete-original-inventory":{bytes:inventoryIndex.identity.bytes,files:1},"complete-original-raw-part":{bytes:fullBytes,files:25}},"all original publication types exact counts/bytes");
need(counts.semantic_checks===sem.checks.checks&&counts.semantic_checks===153454,"original semantic check total preserved without reexecution");
equal(counts.formal_project_acceptance,{derivatives:"0/688",native_operators:"0/2590",subsystems:"0/17"},"formal project acceptance remains unchanged");
let transportRaw=0,transportEncoded=0,transportChunks=0;
for(const p of host.complete_transport_proofs){need(p.complete_identity.bytes<=1048576&&p.original_chunk_characters===16384,"old raw/chunk bounds preserved");for(const k of ["producer_chunk_text_hash_and_roundtrip_fields_present","complete_original_chunk_fields_verified","complete_base64_and_deflate_extent_verified","Adler32_verified","whole_compressed_and_raw_SHA256_verified"])need(p[k]===true,"complete recorded transport proof "+k);transportRaw+=p.complete_identity.bytes;transportEncoded+=4*Math.ceil(p.compressed_identity.bytes/3);transportChunks+=p.chunks;}
need(host.complete_transport_proofs.length===26&&transportRaw===3172533&&transportEncoded===522628&&transportChunks===53,"full recorded original26 streams/53 chunks/raw and encoded totals");
const originalTerminal=host.complete_original_terminal;
need(originalTerminal.complete_file_count===22&&originalTerminal.complete_part_count===25&&originalTerminal.complete_chunk_count===transportChunks&&originalTerminal.complete_encoded_characters_including_inventory===transportEncoded&&originalTerminal.complete_raw_bytes_including_inventory===transportRaw,"entire original export terminal census");
need(transportEncoded<=4194304&&originalTerminal.native_reexecuted===false&&originalTerminal.original_failure_reclassified===false&&originalTerminal.public_tensor_qualified===false,"metadata export bounded independently of original global FAIL");
sameIdentity(originalTerminal.inventory,U.identity(publicationBytes.get(0)),"complete inventory original terminal binding");
need(storage.complete_original_return_captured_before_storage===true&&storage.original_log_reacquired===false&&storage.original_receiver_reexecuted===false&&storage.maximum_part_bytes===675000&&storage.EOF===1777601,"final saved terminal storage boundary");
need(storage.invocation_boundary.single_invocation_started===true&&storage.invocation_boundary.automatic_retry===false&&storage.invocation_boundary.cross_runtime_restart===false,"saved intent/return single-invocation accounting");
equal(storage.invocation_boundary.intent,ready.invocation_intent,"saved invocation exact intent pin");
need(intent.original_log_API_reacquisition===false&&intent.original_archive_download_or_decode===false&&intent.native_or_Torch_execution===false&&intent.receiver_invocations_at_intent_freeze===0&&intent.original_log_blob_reads_at_intent_freeze===0&&intent.authorized_subsequent_receiver_invocations===1,"intent complete pre-execution scope");
need(seenPaths.size===255&&rosterReads.length===255,"all255 saved output paths wholly read");
equal([...seenPaths].sort(),rr.files.map(p=>p.path).sort(),"exact saved output coverage, no omitted path");
need(rosterReads.reduce((n,p)=>n+p.bytes,0)===26375921,"all saved path bytes recomputed");
equal(bindings.review.whole_terminal_identity,ready.complete_original_return.whole_identity,"output binding exact full terminal");
need(bindings.review.original_codec_calls_in_this_assembly===0&&bindings.review.original_log_reads_in_this_assembly===0,"previous output assembly did not repeat original decode");
stage("complete");
return {
 schema:"heptatorch.main3908.dptr-saved-output-independent-review.v1",
 status:"PASS_COMPLETE_SAVED_METADATA_OUTPUTS_AND_CUSTODY_ONLY",
 original_actual_ready:cfg.ready,original_actual_publication:cfg.actual_publication,
 reviewer_input_identity:U.identity(configRaw),complete_read_roster:reads,
 complete_255_saved_path_roster:rosterReads,complete_original_file_audit:originalAudit,
 complete_153_capture_audit:captureAudit,complete_945_IO_record_audit:ioAudit,
 checks:{total:counter,groups},
 terminal_identity:ready.complete_original_return.whole_identity,
 complete_original_metadata_files:22,complete_original_metadata_bytes:fullBytes,
 complete_original_inventory_bytes:inventoryIndex.identity.bytes,
 saved_base64_values:26,saved_raw_parts:25,empty_original_files:2,complete_original_JSON_files:20,
 exact_unsafe_integer_lexemes:unsafe,complete_saved_capture_records:153,
 complete_saved_capture_parts:captureParts,complete_saved_capture_bytes:captureBytes,
 complete_original_IO_records:945,complete_original_publications:48,
 declared_archive_roster_files:4616,declared_TAR_payload_bytes:declaredBytes,
 declared_application_members:987,declared_native_report_files:85,declared_native_report_parts:121,
 declared_native_report_raw_bytes:declaredSelected,declared_native_report_encoded_characters:declaredEncoded,
 original_inline_failure:{outcome:failure.outcome,exception_type:failure.exception_type,exception_message:failure.exception_message,global_encoded_characters:7376856,global_cap:4194304,reclassified:false},
 qualification:"HOLD_NATIVE_AND_APPLICATION_PAYLOADS_NOT_RECEIVED",
 native_qualified:false,source_image_qualified:false,full_original_qualification:false,
 formal_project_acceptance:counts.formal_project_acceptance,
 reviewer_execution:{saved_reversible_capture_records_read:153,saved_binary_base64_fields_verified:storageBase64Fields,saved_raw_base64_values_verified:26,original_log_API_reads:0,original_log_blob_GETs:0,original_log_protocol_parses:0,original_zlib_or_archive_decodes:0,original_receiver_invocations:0,actual_STARTs:0,native_or_Torch_executions:0,ref_writes:0},
 limits_of_review:["Successful original tool response bodies are retained by immutable blob and their complete response JSON identities; this review validates saved evidence, not new external execution.","The 4616 archive rows and 85 native report plan entries are complete metadata only. Native, ELF, stack, Owner, application and source-image qualifications are not inferred from those declarations.","The captured original log is checked as an opaque saved capture identity only; no original log API, transport parse or compressed stream decoder is called."],
 production_sources_changed:false
};
}
