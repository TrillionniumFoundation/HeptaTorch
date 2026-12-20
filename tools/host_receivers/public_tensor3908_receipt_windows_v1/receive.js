async function receiveTensor3908WindowBytes(args,deps,io){
"use strict";
const {B,token,U,UTF8,parseJSON,Strict,streamingSHA256,codec}=deps;
const state=B.data(token),p=state.profile,c=state.contract,L=p.host_limits;
const groups=new Map();let checkCount=0;
function need(ok,s){checkCount++;let r=groups.get(s);if(!r){r={check:s,executions:0,passed:0,failed:0};groups.set(s,r);}r.executions++;r[ok?"passed":"failed"]++;if(!ok)throw Error("Tensor3908 complete window: "+s);}
const equal=B.equal,id=B.identity;
function keys(o,k,s){need(o&&typeof o==="object"&&!Array.isArray(o)&&equal(Object.keys(o).sort(),k.slice().sort()),s);}
function fact(x,max,s){keys(x,["bytes","sha256"],s+" identity fields");need(Number.isSafeInteger(x.bytes)&&x.bytes>=0&&x.bytes<=max&&/^[0-9a-f]{64}$/.test(x.sha256),s+" bounded complete identity");}
function b64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="",block="";for(let n=0;n<bytes.length;n+=3){const x=bytes[n],y=n+1<bytes.length?bytes[n+1]:0,z=n+2<bytes.length?bytes[n+2]:0;block+=a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(n+1<bytes.length?a[((y&15)<<2)|(z>>>6)]:"=")+(n+2<bytes.length?a[z&63]:"=");if(block.length>=32768){out+=block;block="";}}return out+block;}
function sameBytes(a,b){return a.length===b.length&&a.every((v,i)=>v===b[i]);}
need(args.window===0||args.window===1,"one exact fixed window");
need(io&&typeof io.save==="function","bounded immutable publication interface");
keys(args.official,["run","jobs","artifacts","log"],"all four whole official original strings");
keys(args.official_pins,["run","jobs","artifacts","log"],"all four exact official original pins");
for(const name of ["run","jobs","artifacts","log"]){const raw=args.official[name],pin=args.official_pins[name];need(typeof raw==="string"&&equal(U.identity(raw),id(pin)),"whole official bytes "+name);}
need(U.identity(args.official.log).bytes<=L.complete_log_bytes,"whole actual job log bound");
const official=B.official(token,args.official,args.window,need),rows=Strict.records(args.official.log);
const chunks=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
const sourceRows=rows.filter(r=>r.value.status==="PASS_COMPLETE_FIXED_RECEIVER_SOURCE_BINDING_ONLY");
const controlRows=rows.filter(r=>r.value.schema==="heptatorch.public.tensor3908.receipt-window-finite-controls.v1");
const endRows=rows.filter(r=>r.value.schema==="heptatorch.public.tensor-baseline-cdfa-export-complete.v1");
need(sourceRows.length===1&&controlRows.length===1&&endRows.length===1&&rows.length===chunks.length+3,"all actual top-level JSON records accounted without ignoring extras");
keys(sourceRows[0].value,["status","files","native_reexecuted"],"complete original source-admission fields");
need(sourceRows[0].value.files===16&&sourceRows[0].value.native_reexecuted===false,"actual complete sixteen-source admission");
const controls=B.controls(token,controlRows[0].value,need),eof=endRows[0].value;
need(eof.status==="COMPLETE_ORIGINAL_BASELINE_FAILURE_BYTES_EXPORTED"&&eof.complete_file_count===19&&eof.original_failure_reclassified===false&&eof.native_reexecuted===false&&eof.public_tensor_qualified===false,"complete export and original failure boundary");
need(sourceRows[0].line<controlRows[0].line&&controlRows[0].line<chunks[0]?.line&&chunks[chunks.length-1]?.line<endRows[0].line,"original source, controls, complete data and EOF order");
let encoded=0;for(const r of chunks){need(typeof r.value.encoded==="string"&&r.value.encoded.length>0&&r.value.encoded.length<=L.chunk_characters,"every bounded complete chunk");encoded+=r.value.encoded.length;need(encoded<=L.complete_encoded_characters,"all original encoded chunks including inventory within unchanged4MiB");}
need(encoded===eof.complete_encoded_characters_including_inventory&&chunks.length===eof.complete_chunk_count,"whole encoded and chunk EOF census");
const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:L.stream_bytes,maximumEncodedCharacters:L.complete_encoded_characters};
fact(eof.inventory,L.stream_bytes,"complete original inventory");
const invMember="tensor-baseline/complete-inventory.json",invRole="complete-public-tensor-baseline-inventory";
const invDecoded=Strict.decodeChunks(rows,invMember,invRole,eof.inventory,format),invRaw=UTF8.decode(invDecoded.bytes);
need(equal(U.identity(invRaw),eof.inventory),"complete inventory strict UTF8 byte roundtrip");
const inv=B.parse(invRaw,need,"new complete transport inventory");
need(inv.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1"&&inv.file_count===19&&inv.raw_part_bytes===675000&&inv.public_qualification==="HOLD"&&inv.all_selected_and_metadata_files_complete===true,"exact original inventory population and scope");
for(const k of ["original_failure_reclassified","actual_archive_code_executed","actual_native_reexecuted","actual_Torch_reexecuted"])need(inv[k]===false,"original inventory scope "+k);
need(equal(inv.original_run,c.original)&&equal(inv.original_artifact,{id:c.artifact_id,name:c.artifact_name,...c.zip}),"complete inventory original failed run and artifact");
const [first,last]=p.window_ranges[args.window],names=[...p.metadata_names,...Array.from({length:last-first},(_,i)=>"ZIP-parts/"+String(first+i).padStart(4,"0")+".bin")].sort(B.pathOrder);
need(Array.isArray(inv.files)&&inv.files.length===19&&names.length===19&&inv.files.every((f,i)=>f.ordinal===i&&f.path===names[i]),"exact four binary ZIP parts and fifteen complete metadata paths");

let rawFiles=0,partCount=0,declaredEncoded=invDecoded.chunks.reduce((a,r)=>a+r.value.encoded.length,0);
const members=[invMember],planned=[];
for(const f of inv.files){
 keys(f,["ordinal","path","complete_identity","current_physical","complete_parts"],"all complete original file fields");
 B.relative(f.path,need);fact(f.complete_identity,L.complete_file_bytes,"complete file "+f.path);
 B.physical(f.current_physical,f.complete_identity.bytes,need,f.path);
 need(Array.isArray(f.complete_parts)&&f.complete_parts.length===Math.max(1,Math.ceil(f.complete_identity.bytes/L.part_bytes)),"whole original675k partition including zero length");
 rawFiles+=f.complete_identity.bytes;need(rawFiles+eof.inventory.bytes<=L.total_decoded_file_bytes,"whole host64MiB decoded budget including inventory");
 const isZIP=f.path.startsWith("ZIP-parts/");
 if(isZIP){const n=Number(f.path.slice(10,14));need(n>=first&&n<last&&f.complete_parts.length===1&&f.complete_identity.bytes===Math.min(675000,4757234-n*675000),"exact original binary ZIP interval length");}
 let at=0;for(let i=0;i<f.complete_parts.length;i++){
  const q=f.complete_parts[i];keys(q,["index","start","end","member","role","raw_identity","encoded_characters","chunk_count"],"all original stream descriptor fields");
  fact(q.raw_identity,L.part_bytes,"complete raw stream");
  need(q.index===i&&q.start===at&&q.end===Math.min(at+675000,f.complete_identity.bytes)&&q.raw_identity.bytes===q.end-at&&q.member==="tensor-baseline/"+f.path+".part-"+i&&q.role==="complete-public-tensor-baseline-original-and-receiver-bytes","exact original part coordinates, names and roles");
  need(Number.isSafeInteger(q.encoded_characters)&&q.encoded_characters>0&&q.encoded_characters<=L.complete_encoded_characters&&Number.isSafeInteger(q.chunk_count)&&q.chunk_count===Math.ceil(q.encoded_characters/16384),"complete per-stream encoded census");
  members.push(q.member);planned.push(q);at=q.end;partCount++;declaredEncoded+=q.encoded_characters;
 }
 need(at===f.complete_identity.bytes,"complete file descriptor EOF");
}
need(inv.file_count<=L.maximum_export_files&&inv.complete_raw_file_bytes===rawFiles&&partCount===eof.complete_part_count&&rawFiles+eof.inventory.bytes===eof.complete_raw_bytes_including_inventory&&declaredEncoded===encoded,"whole inventory, file, part, raw and encoded censuses");
need(new Set(members).size===members.length&&members.length===partCount+1,"unique full original stream population");
const ordered=[];for(const r of chunks){const m=r.value.original_member;if(ordered[ordered.length-1]!==m)ordered.push(m);}
need(equal(ordered,members),"all complete streams appear once in original inventory and file order");
const saved=[],wholeFiles=[],allParts=[],metadataRaw={},binaryParts=[];
async function save(path,raw){const pin=await io.save(path,raw);need(pin&&equal(U.identity(raw),id(pin))&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&pin.whole_readback===true,"whole immutable output independently read back "+path);const row={path,...pin};saved.push(row);return row;}
function originalRecordRaw(row){const line=args.official.log.split("\n")[row.line-1].replace(/^\uFEFF(?=[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z )/,"").replace(/^[0-9]{4}-[0-9]{2}-[0-9]{2}T\S+Z /,"");need(equal(B.parse(line,need,"whole original JSON log row"),row.value),"original JSON row bytes retained");return line;}
const inventoryPin=await save("original/transport-inventory.json",invRaw);
const inventoryProof=await save("transport/inventory-proof.json",JSON.stringify(invDecoded.proof,null,2)+"\n");
const controlsPin=await save("original/actual-cpython-controls.json",originalRecordRaw(controlRows[0]));
const sourcePin=await save("original/actual-source-admission.json",originalRecordRaw(sourceRows[0]));
const eofPin=await save("original/actual-export-eof.json",originalRecordRaw(endRows[0]));
let receivedRaw=eof.inventory.bytes,receivedEncoded=invDecoded.chunks.reduce((a,r)=>a+r.value.encoded.length,0);
for(const f of inv.files){
 const isZIP=f.path.startsWith("ZIP-parts/"),buffer=isZIP?null:new Uint8Array(f.complete_identity.bytes),hash=streamingSHA256.create(),fileParts=[];let at=0,base64Pin=null;
 for(const q of f.complete_parts){
  const decoded=Strict.decodeChunks(rows,q.member,q.role,q.raw_identity,format),actualEncoded=decoded.chunks.reduce((a,r)=>a+r.value.encoded.length,0);
  need(actualEncoded===q.encoded_characters&&decoded.chunks.length===q.chunk_count,"complete actual original stream census");
  hash.update(decoded.bytes);if(buffer)buffer.set(decoded.bytes,at);
  const stem="transport/files/"+String(f.ordinal).padStart(3,"0")+"-part-"+String(q.index).padStart(3,"0");
  if(isZIP){const text=b64(decoded.bytes);need(text.length<=900000&&sameBytes(codec.decodeBase64(text),decoded.bytes)&&b64(codec.decodeBase64(text))===text,"complete original arbitrary ZIP bytes canonical base64 roundtrip");base64Pin=await save("ZIP-base64/"+f.path.slice(10,14)+".b64",text);}
  const proof={schema:"heptatorch.public.tensor3908.two-window-complete-original-stream.v1",window:args.window,file:f.path,ordinal:f.ordinal,index:q.index,start:q.start,end:q.end,raw_identity:q.raw_identity,complete_original_physical:f.current_physical,original_chunk_lines:decoded.chunks.map(r=>r.line),complete_transport:decoded.proof,canonical_base64:base64Pin};
  const proofPin=await save(stem+".json",JSON.stringify(proof,null,2)+"\n");
  fileParts.push({index:q.index,start:q.start,end:q.end,raw_identity:q.raw_identity,proof:proofPin,canonical_base64:base64Pin});allParts.push({file:f.path,...fileParts[fileParts.length-1]});
  at=q.end;receivedRaw+=decoded.bytes.length;receivedEncoded+=actualEncoded;
  need(receivedRaw<=L.total_decoded_file_bytes&&receivedEncoded<=L.complete_encoded_characters,"actual whole decoded and encoded budgets including inventory");
 }
 need(at===f.complete_identity.bytes&&equal(hash.finish(),f.complete_identity),"whole original file incremental SHA256 and exact EOF");
 let original=null;if(!isZIP){const raw=UTF8.decode(buffer);need(equal(U.identity(raw),f.complete_identity),"whole metadata UTF8 byte roundtrip");B.parse(raw,need,f.path);metadataRaw[f.path]=raw;original=await save("original/"+f.path,raw);}
 const fileReceipt={ordinal:f.ordinal,path:f.path,complete_identity:f.complete_identity,complete_original_physical:f.current_physical,complete_parts:fileParts,original,canonical_base64:base64Pin,arbitrary_binary:isZIP,whole_raw_SHA256_and_EOF_verified:true,strict_UTF8_JSON_verified:!isZIP};
 const filePin=await save("whole/"+String(f.ordinal).padStart(3,"0")+".json",JSON.stringify(fileReceipt,null,2)+"\n");
 wholeFiles.push({...fileReceipt,receipt:filePin});if(isZIP)binaryParts.push({index:Number(f.path.slice(10,14)),raw_identity:f.complete_identity,canonical_base64:base64Pin,whole_receipt:filePin});
}
need(receivedRaw===eof.complete_raw_bytes_including_inventory&&receivedEncoded===encoded&&allParts.length===partCount,"all actual original bytes and counters complete");
const metadata=B.metadata(token,args.window,metadataRaw,need);
for(const part of binaryParts){const row=metadata.all_ZIP_part_identities[part.index];need(equal(part.raw_identity,row.raw_identity),"received arbitrary ZIP bytes bind the original whole-ZIP interval");part.start=row.start;part.end=row.end;}
const bindingPin=await save("complete-original-bindings.json",JSON.stringify(metadata,null,2)+"\n");
return{schema:"heptatorch.public.tensor3908.two-window-byte-receipt.v1",status:"PASS_COMPLETE_FIXED_WINDOW_ORIGINAL_BYTES_ONLY",window:args.window,producer_run:p.producer_run,producer_attempt:p.producer_attempt,producer_head:p.source_head,producer_job:p.jobs[args.window].id,fixed_profile:B.fixedProfile,complete_official_pins:args.official_pins,complete_official_binding:official,complete_source_admission:sourcePin,complete_actual_controls:controlsPin,complete_control_validation:controls,complete_export_EOF:eofPin,complete_inventory:inventoryPin,complete_inventory_proof:inventoryProof,complete_original_bindings:bindingPin,complete_whole_files:wholeFiles,complete_original_parts:allParts,complete_ZIP_binary_parts:binaryParts,complete_all_ZIP_interval_identities:metadata.all_ZIP_part_identities,complete_publication:saved,complete_checks:[...groups.values()],check_count:checkCount,complete_file_count:19,complete_part_count:partCount,complete_chunk_count:chunks.length,complete_raw_bytes_including_inventory:receivedRaw,complete_encoded_characters_including_inventory:encoded,all_nineteen_original_files_received:true,original_175_inventory_retained:true,original_158_bodies_inside_ZIP_only:true,original_failure_reclassified:false,original_global_export_passed:false,whole_ZIP_reassembled:false,host_ZIP_members_decoded:false,actual_native_or_Torch_executed:false,public_tensor_qualified:false};
}
