async function replayOriginal597Recovery(input, readWhole, phase) {
"use strict";
if(typeof readWhole!=="function")throw Error("complete immutable reader required");
const reads=[],checks=[];
const rawUtility=await readWhole(input.utilities.identity);
const U=new Function(rawUtility)();
const rawGit=await readWhole(input.utilities.git);
const G=new Function(rawGit+";return gitBlobSha;")();
function need(ok,label){checks.push({ordinal:checks.length,label,pass:!!ok});if(!ok)throw Error(label);}
function identity(raw,p,label){const q=U.identity(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256,label+" bytes/SHA");if(p.blob_sha)need(G(raw,U)===p.blob_sha,label+" Git");}
identity(rawUtility,input.utilities.identity,"identity source");identity(rawGit,input.utilities.git,"Git source");
async function read(pin,label){const raw=await readWhole(pin);need(typeof raw==="string","complete string "+label);identity(raw,pin,label);reads.push({role:label,pin});return raw;}
const codecRaw=await read(input.utilities.codec,"unchanged codec");
const utf8Raw=await read(input.utilities.utf8,"unchanged UTF8");
const losslessRaw=await read(input.utilities.lossless,"unchanged lossless JSON");
const Codec=new Function(codecRaw+";return createReceiptZipCodec;")()();
const Utf8=new Function(utf8Raw+";return createStrictUtf8;")()();
const J=new Function(losslessRaw)();
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function assemble(receiptPin,label){
 const receipt=JSON.parse(await read(receiptPin,label+" receipt"));const pieces=[];let at=0;
 need(Array.isArray(receipt.storage_parts)&&receipt.storage_parts.length>0,label+" complete nonempty storage roster");
 for(let i=0;i<receipt.storage_parts.length;i++){const pin=receipt.storage_parts[i];need(pin.ordinal===i&&pin.byte_offset===at&&pin.character_offset===at&&pin.bytes<=900000,label+" contiguous bounded ASCII part "+i);const raw=await read(pin,label+" part "+i);need(!/[^\x00-\x7f]/.test(raw),label+" ASCII storage");pieces.push(raw);at+=raw.length;}
 const raw=pieces.join("");identity(raw,receipt.whole_logical_identity,label+" whole");need(at===receipt.raw.bytes&&same(U.identity(raw),receipt.raw),label+" final raw EOF");need(receipt.whole_logical_blob_created===false,label+" no aggregate GET");
 return {raw,receipt};
}
let result;
if(phase==="source47"){
 const raw=await read(input.source47.input,"source47 input"),fixed=JSON.parse(raw);
 const program=await read(input.source47.program,"source47 program"),recover=new Function(program+";return recoverOriginal597ProducerSources;")();
 const source={lead:await read(fixed.lead,"source47 lead"),index:await read(fixed.index,"source47 index"),original_restore:await read(fixed.original_restore,"source47 original restore")};
 for(let i=0;i<fixed.parts.length;i++)source["part"+i]=await read(fixed.parts[i],"source47 compressed part "+i);
 const recovered=recover(fixed,source,U,G,Codec,Utf8,J);
 const savedRaw=await read(input.source47.result,"original source47 result"),saved=JSON.parse(savedRaw);
 const roster=JSON.parse(await read(input.source47.roster,"source47 durable roster"));
 need(roster.rows.length===47&&recovered.members.length===47,"all47 whole source members");
 for(let i=0;i<47;i++){const row=roster.rows[i],member=recovered.members[i];need(row.ordinal===i&&row.original_path===member.path&&same(row.original_binary_identity,member.pin),"whole source47 ordered original identity "+i);const storage=await read(row.storage,"source47 member "+i);need(storage===(member.kind==="UTF8_SOURCE"?member.raw:member.canonical_base64+"\n"),"entire source47 member readback "+i);}
 const projection={...recovered,members:recovered.members.map(({raw,canonical_base64,...rest})=>rest),durable_members:saved.durable_members,history:saved.history};
 need(JSON.stringify(projection,null,2)+"\n"===savedRaw,"whole source47 existing result byte exact");
 const nested=JSON.parse(await read(input.nested_index,"five nested source index"));
 need(nested.entries.length===5,"five exact nested SOURCE bundles");const nestedResults=[];
 for(const row of nested.entries){
  const encoded=await read(row.compressed_storage,"nested compressed "+row.ordinal);need(encoded.endsWith("\n")&&!encoded.slice(0,-1).includes("\n"),"nested canonical LF");
  const b=Codec.decodeBase64(encoded.slice(0,-1));identity(b,row.compressed_identity,"nested binary "+row.ordinal);
  need([31,139,8].every((x,i)=>b[i]===x)&&b[3]===0,"nested fixed no-option gzip");
  const v=new DataView(b.buffer,b.byteOffset,b.byteLength),crc=v.getUint32(b.length-8,true),size=v.getUint32(b.length-4,true);
  need(size===row.isize&&size<=404331,"bounded nested original output");const compressed=b.subarray(10,b.length-8),out=Codec.inflateRawDeflate(compressed,size);
  need(out.consumed_bytes===compressed.length&&Math.ceil(out.consumed_bits/8)===compressed.length&&out.consumed_bits===row.deflate_consumed_bits,"nested complete DEFLATE EOF");
  need(out.bytes.length===size&&Codec.crc32(out.bytes)===crc&&crc===row.crc32,"nested CRC32/ISIZE");
  const decoded=Utf8.decode(out.bytes),stored=await read(row.complete_raw,"nested raw "+row.ordinal);need(decoded===stored,"nested whole original SOURCE body");
  const parsed=J(decoded).value,names=parsed.files?parsed.files.map(x=>x.path||x.name):Object.keys(parsed);
  need(same(names,row.member_names),"nested full source population");nestedResults.push({ordinal:row.ordinal,complete_raw:row.complete_raw,members:names.length,crc32:crc});
 }
 result={complete47:47,original239checks:recovered.complete_source_checks.length,nested:nestedResults,whole_source_result_byte_exact:true};
}else if(phase==="tar"){
 const allow=JSON.parse(await read(input.evidence_allowlist,"old evidence exact20 allowlist"));
 const program=await read(input.tar_program,"original TAR verifier"),verify=new Function(program+";return verifyOriginal597EvidenceTar;")();
 const source=Object.create(null);for(const row of allow.parts)source[row.storage.blob_sha]=await read(row.storage,"old evidence original TAR part "+row.ordinal);
 const actual=verify(allow,pin=>source[pin.blob_sha],U,G,Codec,Utf8,J);
 const old=await read(input.tar_result,"existing full TAR result"),saved=JSON.parse(old);
 const manifest=await read(saved.complete_original_manifest_storage,"complete original TAR manifest");
 need(manifest===actual.complete_original_manifest_raw,"full existing manifest storage equals original TAR member");
 const projection={...actual};delete projection.complete_original_manifest_raw;
 projection.selected=actual.selected.map(({compressed_base64,...row})=>({...row,canonical_base64_storage:input.selected_reports.find(x=>x.name===row.name).compressed_storage}));
 projection.complete_original_manifest_storage=saved.complete_original_manifest_storage;
 need(JSON.stringify(projection,null,2)+"\n"===old,"whole original TAR result byte exact");
 for(const row of actual.selected){const match=input.selected_reports.find(x=>x.name===row.name);need(!!match,"exact allowed report");const storage=await read(match.compressed_storage,"selected compressed "+row.name);need(storage===row.compressed_base64+"\n","full selected original compressed bytes");}
 result={tar:actual.whole_tar,complete_original_members:actual.members.length,checks:actual.complete_checks.length,whole_result_byte_exact:true,XZ_decoded:0};
}else if(phase==="suite"||phase==="reference"||phase==="xz-suite"||phase==="xz-reference"){
 const role=phase.endsWith("suite")?"suite":"reference",selected=input.selected_reports.find(r=>r.role===role);
 need(!!selected,"exact selected report role");
 const saved=await assemble(selected.receipt,role);
 const encoded=await read(selected.compressed_storage,role+" original XZ Base64");
 need(encoded.endsWith("\n")&&!encoded.slice(0,-1).includes("\n"),"single original Base64 LF");
 const compressed=Codec.decodeBase64(encoded.slice(0,-1));identity(compressed,selected.compressed,role+" compressed");
 const factoryRaw=await read(input.xz.factory,"fixed original asm host factory"),factory=new Function(factoryRaw)();
 const driverRaw=await read(input.xz.reader,"strict XZ reader"),decoder=new Function(driverRaw+";return createStrictOriginal597XZDecoder;")()(factory,U,Codec,Utf8);
 const structure=decoder.inspect(compressed,selected.raw.bytes);need(same(structure,saved.receipt.structure),"complete original XZ outer structure equality");
 let decodedCalls=0;
 if(phase.startsWith("xz-")){const decoded=await decoder.decode(compressed,{compressed:selected.compressed,raw:selected.raw});need(decoded.raw===saved.raw,"whole redecoded report equals every saved byte");const wanted=Object.fromEntries(Object.keys(decoded.receipt).map(k=>[k,saved.receipt[k]]));need(same(decoded.receipt,wanted),"all decoder status/CRC/EOF diagnostics exact");decodedCalls=decoded.receipt.complete_decoder_calls.length;}
 const parsed=J(saved.raw);need(parsed.stats.all_unsafe_numeric_lexemes_preserved&&parsed.stats.duplicate_keys_rejected,"complete lossless original report");
 if(role==="suite")need(parsed.value.status==="PASS_COMPLETE_PRIVATE_ACTUAL_F64_AD597_REFERENCE"&&parsed.value.population.cases===597,"full old suite actual fields");
 else need(parsed.value.status==="OBSERVED_COMPLETE_FIXED_TORCH_F64_AD597"&&parsed.value.rows.length===597&&parsed.stats.exact_unsafe_integer_tokens===216851,"all original597 rows and unsafe lexemes");
 result={role,whole_identity:saved.receipt.whole_logical_identity,storage_parts:saved.receipt.storage_parts.length,decoder_calls:decodedCalls,complete_json:parsed.stats,old_reference_report_recovered:true,old_reference_binary_inventory_recovered:false};
}else if(phase==="cases"){
 const suite=await assemble(input.selected_reports.find(r=>r.role==="suite").receipt,"suite"),reference=await assemble(input.selected_reports.find(r=>r.role==="reference").receipt,"reference");
 const program=await read(input.extraction.program,"whole case extraction program");
 const extract=new Function(program+";return extractOriginal597Specs;")();
 const extracted=extract(reference.raw,suite.raw,U,G,J);
 const proofRaw=await read(input.extraction.proof,"whole extraction proof");
 need(JSON.stringify(extracted.proof,null,2)+"\n"===proofRaw,"entire case-extraction proof byte exact");
 const storage=JSON.parse(await read(input.extraction.storage,"derived input storage"));const parts=[];let at=0;
 for(let i=0;i<storage.parts.length;i++){const p=storage.parts[i];need(p.ordinal===i&&p.byte_offset===at&&p.character_offset===at&&p.bytes<=900000,"derived full contiguous part "+i);const raw=await read(p,"derived input part "+i);parts.push(raw);at+=raw.length;}
 need(parts.join("")===extracted.derived&&same(storage.logical_identity,extracted.proof.derived_identity),"all derived case bytes and logical identity");
 need(storage.old_population_identity_recreated===false,"never claim old population wrapper recovered");
 result={derived_identity:storage.logical_identity,census:extracted.proof.census,unsafe_integer_lexemes:extracted.proof.original_json_lexemes.unsafe_integer_tokens,source_span_count:extracted.proof.mapping.length,whole_forward_inverse:true,old_population_identity_recreated:false};
}else if(phase==="upstream"){
 const provenance=JSON.parse(await read(input.xz.provenance,"complete upstream provenance"));need(provenance.repository==="https://github.com/kiwix/kiwix-js"&&provenance.commit==="03fa84d404eff02a0b64ebc68819ff6db0f70e52","fixed original upstream repository/commit");
 for(const row of provenance.source_rows){const raw=await read(row.storage,"upstream "+row.upstream_path);need(G(raw,U)===row.upstream_blob,"whole original upstream Git object");}
 const derivation=JSON.parse(await read(input.xz.derivation,"three host edits and complete inverse"));
 let current=derivation.complete_before;need(typeof current==="string","complete original asm raw");
 for(const e of derivation.edits){need(current.slice(e.character_offset,e.character_offset+e.before.length)===e.before,"exact host edit before");current=current.slice(0,e.character_offset)+e.after+current.slice(e.character_offset+e.before.length);}
 need(current===derivation.complete_after,"all three host bindings whole forward");
 for(const e of [...derivation.edits].reverse()){need(current.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"exact host edit after");current=current.slice(0,e.character_offset)+e.before+current.slice(e.character_offset+e.after.length);}
 need(current===derivation.complete_before,"three host bindings whole inverse");
 result={upstream_files:provenance.source_rows.length,host_binding_edits:derivation.edits.length,algorithm_changes:0,license_and_original_notices_whole:true};
}else throw Error("explicit bounded SOURCE replay phase required");
return {schema:"heptatorch.original597.recovery-independent-replay-phase.v1",phase,status:"PASS_COMPLETE_PHASE_ONLY",result,reads,checks,original597_current_native_qualified:false,original_raw_reference_binary_inventory_complete:false,native_executed:false,Torch_executed:false,original_job_log_API_calls:0,refs_written:false};
}
