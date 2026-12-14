(function verify188a4(U,C,I){
"use strict";
function need(ok,message){if(!ok)throw new Error(message);}
function eq(a,b,label){need(U.canon(a)===U.canon(b),label);}
function keys(o){return Object.keys(o).sort();}
function sdk(s){need(s&&!s.isError&&Array.isArray(s.content),"positive original SDK");const t=s.content.filter(x=>x.type==="text");need(t.length===1&&typeof t[0].text==="string","one original text");return U.lossless(t[0].text);}
function pinned(text,p,label){const q=U.pin(text);need(q.bytes===p.bytes&&q.sha256===p.sha256&&(!p.git_blob_sha1||q.git_blob_sha1===p.git_blob_sha1),label);return q;}
function integer(x){if(typeof x==="number"){need(Number.isSafeInteger(x),"exact safe integer");return BigInt(x);}need(typeof x==="string"&&(/^-?\d+$/.test(x)||/^__exact_integer__-?\d+$/.test(x)),"exact integer token");return BigInt(x.replace("__exact_integer__",""));}
function signature(s,kind,bytes,mode,links){need(Array.isArray(s)&&s.length===7&&s.every(x=>typeof x==="string"&&/^\d+$/.test(x)),"seven literal decimal signature fields");need(integer(s[2])===BigInt((kind==="regular"?32768:16384)+mode)&&integer(s[3])===BigInt(links)&&integer(s[4])===BigInt(bytes),"signature kind/mode/links/size");for(const x of s)need(integer(x)>=0n&&integer(x)<(1n<<64n),"signature uint64");}
function fact(x,kind){need(x&&x.kind===kind&&Number.isSafeInteger(x.bytes)&&x.bytes>=0&&Number.isInteger(x.mode)&&x.mode>=0&&x.mode<=511&&Number.isInteger(x.links)&&x.links>=1,"whole file/directory fact");need(x.uid===1000&&x.gid===1000,"original operator owner");signature(x.signature,kind,x.bytes,x.mode,x.links);}
function version(sig){return [0,1,4,5,6].map(i=>sig[i]).join(":");}
function normal(name){need(typeof name==="string"&&!name.startsWith("/")&&!name.includes("\\")&&name.split("/").every(x=>x&&x!=="."&&x!==".."),"normalized original path");}
const H=U.lossless(I.original_H_text);
eq(keys(H),["job_id","launch_raw","output_pages_raw","request","schema","terminal_raw"].sort(),"six exact authority fields");
need(H.schema==="heptatorch.original_H.authority.v1"&&H.job_id==="1a274496f54-10ced-188a4","exact current census job");
need(typeof H.launch_raw==="string"&&typeof H.terminal_raw==="string"&&H.output_pages_raw.every(x=>typeof x==="string"),"original SDK strings");
const request=H.request;
need(U.sha256(U.utf8(U.canon(request)))==="656c04153168c52553877260efd8358fdc0e67e19b52da54623ef6ef32678d67","entire approved request");
need(request.host==="ai395"&&request.timeout_seconds===600&&request.cpu_quota_percent===100&&request.memory_max_bytes===1073741824&&request.idempotency_key==="scope-overlap-view-vjp167-installed-mirror-current-census-v2"&&U.canon(request.env)==="{}","unchanged exact metadata-only budget/key");
const L=U.lossless(H.launch_raw),T=U.lossless(H.terminal_raw);
need(L.reused===false&&L.job.id===H.job_id&&L.job.launch_state==="launched"&&L.launch.ok===true&&L.job.launch_error===null,"original nonreused launch");
eq(L.job.args,request.args,"exact launched args");need(L.job.executable===request.executable&&L.job.cwd===request.cwd&&L.job.idempotency_key===request.idempotency_key,"exact launched identity");
need(T.job_id===H.job_id&&T.state==="succeeded"&&T.exit_code===0&&!T.cancelled&&!T.timed_out&&!T.automatic_retry&&T.output_complete&&T.output_durable&&T.terminal_publication_confirmed,"original completed zero terminal");
const streams={stdout:"",stderr:""},cursors={stdout:0,stderr:0},eofs={stdout:false,stderr:false};
for(const text of H.output_pages_raw){const p=U.lossless(text);need(p.job_id===H.job_id&&p.audit_recorded,"same original process read");
 for(const k of ["stdout","stderr"]){const r=p[k],bs=U.utf8(r.text),hex=bs.map(x=>x.toString(16).padStart(2,"0")).join("");need(!eofs[k]||bs.length===0,"no bytes after EOF");need(r.offset===cursors[k]&&r.next_offset===r.offset+bs.length&&r.size===T.log_bytes[k].stored&&r.bytes_hex===hex,"whole-stream size/hex/byte cursor");cursors[k]=r.next_offset;streams[k]+=r.text;eofs[k]=r.eof;}}
for(const k of ["stdout","stderr"]){need(eofs[k]&&cursors[k]===T.log_bytes[k].stored&&T.log_bytes[k].stored===T.log_bytes[k].seen&&T.log_synced[k]&&!T.log_truncated[k]&&T.log_errors[k]===null,"complete durable stream");}
need(cursors.stdout===4143&&cursors.stderr===0&&streams.stderr==="","complete 4143/0");
const emitted=U.lossless(streams.stdout),files={},infos={},errors=[];let positiveReads=0;
for(const bt of I.raw_batch_texts){const batch=U.lossless(bt);const records=batch.requests||batch.records;need(Array.isArray(records),"complete ordered raw batch");
 for(const r of records){need(r.request.host==="ai395","only original ai395 reads");
  if(r.original_sdk.isError||r.original_sdk.rejected){errors.push(r);continue;}
  const o=sdk(r.original_sdk);positiveReads++;
  if(Array.isArray(r.request.paths)){
   need(o.atomic_snapshot===false&&o.encoding==="utf-8"&&!o.truncated&&o.files.length===r.request.paths.length,"whole read-multiple result");
   eq(o.files.map(f=>f.path).sort(),r.request.paths.slice().sort(),"exact requested full files");
   for(const f of o.files){need(f.eof&&typeof f.version==="string","whole file EOF/version");pinned(f.text,{bytes:f.size,sha256:f.sha256},"whole returned file bytes");if(files[f.path])eq(files[f.path],f,"same version repeat");files[f.path]=f;}
  }else{
   need(r.request.path===o.path&&o.metadata.link_count===1&&o.mode===o.metadata.mode&&o.metadata.uid===1000&&o.metadata.gid===1000,"independent positive single-link info");
   if(infos[o.path])eq(infos[o.path],o,"same independent info repeat");infos[o.path]=o;
  }
 }}
need(errors.length===3&&positiveReads===18&&Object.keys(files).length===30&&Object.keys(infos).length===8,"all original positive/errors/read counts");
const outputPins=[emitted.receipt,...Object.values(emitted.result.outputs)];
need(outputPins.length===8,"complete eight physical outputs");
function body(path){need(files[path],"complete direct physical text");return files[path].text;}
const reportPath=emitted.receipt.path,reportText=body(reportPath);
const report=U.lossless(reportText);eq(report,emitted.result,"whole physical report equals emitted result");
const out=reportPath.slice(0,reportPath.lastIndexOf("/"));
const controller=body(out+"/census-controller.py");need(controller===request.args[4],"complete actual controller original arg");
pinned(controller,{bytes:47171,sha256:"3745a886779f6955494d815b2494f30d0028f650381712d0c217146e46537584"},"complete approved controller");
const cfgLine=controller.split("\n").find(x=>x.startsWith("CFG=json.loads("));
need(cfgLine&&cfgLine.endsWith(")"),"exact controller configuration line");
const cfg=U.lossless(JSON.parse(cfgLine.slice(15,-1)));
need(cfg.out===out&&cfg.no_repair&&cfg.no_original_output_mutation&&cfg.actual_current_missing_set===null&&cfg.restoration_request===null,"no restoration in census config");
const ti=U.lossless(body(out+"/transport-index.json"));need(ti.files.length===1&&ti.all_roundtrips,"one complete census transport");
const t=ti.files[0];need(t.label==="current-target-census"&&t.parts.length===23&&t.whole_roundtrip&&t.compression==="zlib","exact current transport");
let b64="",offset=0;
for(let n=0;n<t.parts.length;n++){const p=t.parts[n];need(p.ordinal===n&&p.offset===offset&&p.mode===384,"ordered fixed parts");const raw=body(p.path);pinned(raw,p,"physical part");offset+=p.bytes;b64+=raw;}
need(b64===I.current_carrier_text&&offset===t.base64_bytes&&U.pin(b64).sha256===t.base64_sha256,"all original parts complete carrier");
const compressed=C.base64(b64);need(compressed.length===t.compressed.bytes&&U.sha256(Array.from(compressed))===t.compressed.sha256,"whole compressed census");
const decoded=C.inflateZlib(compressed,t.raw_bytes),censusText=C.ascii(decoded.bytes);const censusPin=pinned(censusText,{bytes:t.raw_bytes,sha256:t.raw_sha256},"whole complete census output");
need(censusPin.bytes===11283561&&censusPin.sha256==="8f75157d9c50325a2e4bef32c610670d808bcbdfec5bebeda0b5039d2c1aa3be","exact new census");
const census=U.lossless(censusText);
for(const p of outputPins){const raw=p.path===t.source_path?censusText:body(p.path);pinned(raw,p,"all eight physical bytes");const f=infos[p.path];need(f&&f.size===p.bytes&&f.sha256===p.sha256&&f.mode===p.mode&&p.mode===384,"all eight independent physical infos");if(files[p.path])need(f.version===files[p.path].version,"same physical text/info version");}
const anchorPin=pinned(I.anchor_text,{bytes:2227036,sha256:cfg.anchor_sha256,git_blob_sha1:"6f9073c409a3d7abcbe2475635a7c4f4254ef1f9"},"official complete anchor");
const anchor=U.lossless(I.anchor_text);need(anchor.member_count===13337&&Object.keys(anchor.members).length===13337&&anchor.file_count===12568&&anchor.directory_count===769&&anchor.shared_libraries.length===12,"official whole census");
need(anchor.captured_core_members["original-wheel-RECORD"]==="torch-2.15.0+cpu.dist-info/RECORD","only original rewritten RECORD excluded");
const expected={},dirNames=new Set(["pytorch-reference-installed"]);
for(const [name,row]of Object.entries(anchor.members)){if(row.kind!=="file"||name===anchor.captured_core_members["original-wheel-RECORD"])continue;normal(name);const full="pytorch-reference-installed/"+name;expected[full]={bytes:row.bytes,sha256:row.sha256,mode:row.mode&~18};const bits=full.split("/");while(bits.length>1){bits.pop();dirNames.add(bits.join("/"));}}
need(Object.keys(expected).length===12567&&dirNames.size===770&&Object.values(expected).reduce((n,x)=>n+x.bytes,0)===751277549,"independent entire expected installed domain");
const oldTransport=U.lossless(I.original_archive_transport_text),oldIndex=U.lossless(oldTransport.original_transport_index_text);
const ot=oldIndex.files.find(x=>x.label==="original-member-index"),oldParts={};
for(const r of oldTransport.original_multi_file_read_SDKs){if(r.SDK.isError)continue;const s=sdk(r.SDK);for(const f of s.files||[]){if(!f.path.includes("/original-member-index-part-"))continue;need(f.eof,"old exact part EOF");pinned(f.text,{bytes:f.size,sha256:f.sha256},"old full part");if(oldParts[f.path])need(oldParts[f.path]===f.text,"old repeated part");oldParts[f.path]=f.text;}}
for(const r of oldTransport.original_binary_read_SDKs){if(r.SDK.isError||!r.request.path.includes("/original-member-index-part-"))continue;const f=sdk(r.SDK),b=C.base64(f.data_base64);need(f.offset===0&&f.eof&&f.next_offset===f.size&&b.length===f.size&&U.sha256(Array.from(b))===f.chunk_sha256,"old exact full binary part");const text=C.ascii(b);if(oldParts[r.request.path])need(oldParts[r.request.path]===text,"old repeated binary");oldParts[r.request.path]=text;}
let oldB64="";for(const [n,p]of ot.parts.entries()){need(p.ordinal===n&&p.offset===oldB64.length,"all original ordered index parts");const raw=oldParts[p.path];pinned(raw,p,"all old original part bytes");oldB64+=raw;}
need(ot.parts.length===19&&oldB64.length===ot.base64_bytes&&U.pin(oldB64).sha256===ot.base64_sha256,"whole prior index carrier");
const oz=C.base64(oldB64);need(oz.length===ot.compressed.bytes&&U.sha256(Array.from(oz))===ot.compressed.sha256,"whole prior index compressed");
const od=C.inflateZlib(oz,ot.raw_bytes),oldText=C.ascii(od.bytes),oldPin=pinned(oldText,{bytes:6729253,sha256:"e23af590544528fa91eac690f089a9018e725315d3f81e960f3a741b64d6401c",git_blob_sha1:"77d0d11bc02111748e55b29a6d8a092f8c0408bb"},"whole original archive index");
const old=U.lossless(oldText);eq(old.archive,cfg.original_archive_metadata,"historical original archive metadata kept separate from current links");
need(old.official_member_anchor_sha256===anchorPin.sha256&&old.excluded_original_record===anchor.captured_core_members["original-wheel-RECORD"],"old index exact anchor and RECORD policy");
const oldMap={};for(const row of old.records){normal(row.name);need(!oldMap[row.name]&&row.uid===1000&&row.gid===1000,"unique original owner member");oldMap[row.name]=row;
 if(dirNames.has(row.name)){need(row.kind==="directory"&&row.bytes===0,"all original directory kinds");}
 else{const e=expected[row.name];need(e&&row.kind==="regular"&&row.bytes===row.logical_bytes&&row.sha256===row.logical_sha256,"all original regular index bytes");eq({bytes:row.bytes,mode:row.mode,sha256:row.sha256},e,"index official whole payload");}}
eq(keys(oldMap),[...Object.keys(expected),...dirNames].sort(),"whole 13337 original index set");need(old.records.length===13337,"all original member rows");
const current=census.current;
eq(keys(current.files),keys(expected),"current all12567 file keys");eq(keys(current.directories),[...dirNames].sort(),"current all770 directory keys");
need(current.extra_entries.length===0&&current.extra_payload_or_subtrees_read===false,"no extras or hidden subtree substitutions");
const missing={};let matchingBytes=0,matching=0,missingBytes=0;
for(const [name,row]of Object.entries(current.files)){
 eq(row.expected,expected[name],"current expected entire file row");normal(name);
 if(row.status==="missing"){need(row.reason==="absent"&&row.actual===null&&row.whole_payload_read===false,"exact absent member only");missing[name]=row;missingBytes+=row.expected.bytes;}
 else{need(row.status==="matching"&&row.reason===null&&row.whole_payload_read&&row.archive_owner_matches===true,"whole regular matching current payload");fact(row.actual,"regular");need(row.actual.links===1,"every retained file single-link");eq({bytes:row.actual.bytes,sha256:row.actual.sha256,mode:row.actual.mode},expected[name],"every retained whole original byte pin");matching++;matchingBytes+=row.actual.bytes;}
}
for(const [name,row]of Object.entries(current.directories)){const oldRow=oldMap[name];need(row.status==="matching"&&row.reason===null,"all directories present");eq(row.expected,{mode:oldRow.mode,uid:oldRow.uid,gid:oldRow.gid},"original exact directory mode/owner");fact(row.actual,"directory");need(row.actual.mode===oldRow.mode,"all actual original directory modes");}
const counts={directories:{blocked:0,matching:770,mismatch:0,missing:0},extra_entries:0,files:{blocked:0,matching,mismatch:0,missing:Object.keys(missing).length},whole_payload_bytes:matchingBytes,whole_payload_files:matching};
eq(counts,current.counts,"entire current census recomputed");eq(counts,report.counts,"entire physical report count relation");
need(matching===12388&&matchingBytes===83580969&&Object.keys(missing).length===179&&missingBytes===667696580&&matchingBytes+missingBytes===751277549,"full current 12388/179 actual bytes");
eq(census.target_before,census.target_after,"original installed root unchanged");eq(census.target_before,report.target_before,"report root before");eq(census.target_after,report.target_after,"report root after");
need(census.two_complete_censuses_identical&&census.no_target_mutation&&census.official_member_anchor_sha256===anchorPin.sha256&&census.original_failed_job===cfg.original_failed_job,"two full census no mutation");
eq(census.target_before.signature,current.directories["pytorch-reference-installed"].actual.signature,"whole original root identity");
const missingFile=U.lossless(body(out+"/current-missing-candidates.json"));eq(missingFile.rows,missing,"all179 current exact missing rows");need(missingFile.source_census_sha256===censusPin.sha256&&missingFile.count===179&&missingFile.bytes===missingBytes&&missingFile.restoration_executed===false,"missing candidate bound to this full census");
const failed=U.lossless(body(out+"/failed-reference-census.json")),fcur=failed.current,wanted=cfg.failed_output_expected_payloads;
need(failed.two_complete_censuses_identical&&failed.no_target_mutation,"failed original two full stable censuses");eq(keys(fcur.files),keys(wanted),"all90 unchanged failed payload set");need(keys(wanted).length===90,"whole90 original failure inputs");
let failureBytes=0;
for(const [name,row]of Object.entries(fcur.files)){normal(name);fact(row.actual,"regular");need(row.actual.mode===(name.startsWith("source-inputs/")?256:384)&&row.actual.links===1&&row.whole_payload_read,"failed original whole file: frozen source snapshots0400, other original outputs0600");eq({bytes:row.bytes,sha256:row.sha256},wanted[name],"every original failed payload pin");need(row.actual.bytes===row.bytes,"failed metadata size");failureBytes+=row.bytes;}
eq(keys(fcur.directories),[".","reference-capsule","reference-capsule/reference-inputs","source-inputs"],"four complete failure directories");
for(const row of Object.values(fcur.directories)){fact(row,"directory");need(row.mode===448,"original failure directory0700");}
need(failureBytes===67681068&&fcur.payload_bytes===failureBytes&&fcur.files_count===90&&fcur.directories_count===4,"whole failed payload denominator");
const inventory=U.lossless(body(out+"/input-inventory.json"));eq(keys(inventory),keys(cfg.fixed_inputs),"all16 exact physical originals");
for(const [path,row]of Object.entries(inventory)){eq({bytes:row.bytes,sha256:row.sha256,mode:row.mode},cfg.fixed_inputs[path],"original fixed source input pin");signature(row.signature,"regular",row.bytes,row.mode,1);}
need(keys(inventory).length===16&&version(inventory[cfg.original_member_index.path].signature)===cfg.original_member_index.version,"original index current same version");
const lockSignature=inventory[cfg.strict_lock].signature;need(inventory[cfg.strict_lock].bytes===0&&inventory[cfg.strict_lock].mode===384,"same empty strict lock mode");
const archives=U.lossless(body(out+"/original-archive-identities.json"));eq(archives.before,archives.after,"full before/after archives exact");
need(archives.full_bytes_unchanged&&archives.original_link_counts_preserved&&!archives.payloads_decoded,"unchanged undecoded original archives");
eq(keys(archives.before),keys(cfg.multilink_full_inputs),"both original full archives");
for(const [path,row]of Object.entries(archives.before)){const ex=cfg.multilink_full_inputs[path];fact(row.actual,"regular");need(row.read_only&&row.path===path&&row.bytes===ex.size&&row.sha256===ex.sha256&&row.version===ex.version&&row.actual.mode===ex.mode&&row.actual.links===ex.metadata.link_count&&version(row.actual.signature)===ex.version,"original multi-link archive complete unchanged identity");}
need(archives.before[cfg.repository+"/build/pytorch-reference-wheel.whl"].actual.links===4&&archives.before[cfg.repository+"/build/pytorch-reference-installed.tar.zst"].actual.links===2,"current archive4/2 original facts preserved");
for(const k of ["all_fixed_original_inputs_unchanged","original_strict_lock_unchanged","original_archive_link_counts_preserved","two_complete_target_censuses_identical","two_complete_failed_reference_censuses_identical","whole_original_archive_bytes_verified","eligible_for_subsequent_exact_missing_file_only_review"])need(report[k]===true,"positive readonly report condition "+k);
for(const k of ["target_modified","target_restored","failed_reference_modified","historical_snapshots_maps_or_RECORD_modified","Torch_executed","native_executed","source_gate_reexecuted","original_HIA_SOURCE_or_cold_reexecuted","archive_payloads_decoded"])need(report[k]===false,"no unauthorized mutation/execution "+k);
const parentNames=[...new Set(Object.keys(missing).map(n=>n.slice(0,n.lastIndexOf("/"))))].sort();
need(parentNames.length===21&&parentNames.every(n=>current.directories[n].status==="matching"),"all21 direct insertion directories already present");
return {schema:"scope.overlap167.census188a4.lossless-complete-verification.v1",status:"PASS_COMPLETE_ORIGINAL_CENSUS_BYTES_AND_METADATA",job_id:H.job_id,
 original_H:U.pin(I.original_H_text),request_canonical_sha256:U.sha256(U.utf8(U.canon(request))),request_fingerprint_exact:String(L.job.request_fingerprint).replace("__exact_integer__",""),
 stdout_bytes:cursors.stdout,stderr_bytes:cursors.stderr,whole_physical_outputs:8,independent_infos:8,full_small_texts:7,transport_original_parts:23,original_read_errors_preserved:errors.length,
 census:censusPin,original_archive_member_index:oldPin,original_archive_index_parts:19,official_anchor:anchorPin,
 counts,missing_members:179,missing_bytes:missingBytes,immutable_total_bytes:751277549,direct_insertion_parents:parentNames,
 original_failed_payloads:90,original_failed_directories:4,original_failed_bytes:failureBytes,original_fixed_inputs:16,
 literal_uint64_signatures_checked:true,current_archive_links:[4,2],strict_lock_signature:lockSignature,
 transport:{compressed_bytes:compressed.length,compressed_sha256:t.compressed.sha256,adler32:decoded.adler32,blocks:decoded.blocks},
 restored:false,new_Torch_or_native_executed:false,old18607_failure_preserved:true,old17e6e_failure_preserved:true,whole_current_missing_set_is_only_recovery_candidate:true};
})