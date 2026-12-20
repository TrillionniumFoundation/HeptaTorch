async function receiveColdCompleteStoredFiles(input, source, U, G, publish, progress) {
"use strict";
const checks=[], need=(v,m)=>{if(!v)throw Error("cold complete saved files: "+m);checks.push(m);};
const eq=(a,b)=>{if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const k=Object.keys(a).sort(),j=Object.keys(b).sort();return k.length===j.length&&k.every((x,i)=>x===j[i]&&eq(a[x],b[x]));};
function fact(raw,p,label){const id=U.identity(raw);need(eq(id,{bytes:p.bytes,sha256:p.sha256})&&G(raw,U)===p.blob_sha,label+" full immutable original");}
for(const role of ["strict12","codec","lossless","log","inventory"])fact(source[role],input[role],role);
const parse=new Function(source.lossless)(),codec=new Function(source.codec)(),R=new Function("return ("+source.strict12+");")()(U.identity,codec,parse,null);
const inv=parse(source.inventory),v=inv.value,rows=R.records(source.log),format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
need(inv.stats.complete_parse&&inv.stats.duplicate_keys_rejected&&v.schema==="heptatorch.public.tensor-baseline-cdfa-export.v1","entire original lossless inventory");
need(v.original_run.run_id===50626739859&&v.original_run.job_id===156216260220&&v.original_run.head==="b3dbba44f8cca20a1596b575043ac4f8ec9823b2"&&v.original_run.attempt===1&&v.original_run.conclusion==="failure","exact original failed tuple");
need(v.original_artifact.id===17370392672&&v.original_artifact.bytes===2478883&&v.original_artifact.sha256==="97f3e72d90b1084f5ed73f6361a4a2996d1ec0c3b8c2f209f2713923ea4f91c0","exact full original artifact");
need(v.file_count===28&&v.files.length===28&&v.raw_part_bytes===675000&&v.complete_raw_file_bytes===1387098&&v.all_selected_and_metadata_files_complete===true,"actual original file census");
need(v.actual_Torch_reexecuted===false&&v.actual_archive_code_executed===false&&v.actual_native_reexecuted===false&&v.original_failure_reclassified===false&&v.public_qualification==="HOLD","original scope retained");
const names=new Set(),members=["tensor-baseline/complete-inventory.json"], physicalKeys=["st_ctime_ns","st_dev","st_ino","st_mode","st_mtime_ns","st_nlink","st_size"];
let total=0,encoded=0;
for(let i=0;i<v.files.length;i++){
 const f=v.files[i],id=f.complete_identity;
 need(Object.keys(f).sort().join(",")==="complete_identity,complete_parts,current_physical,ordinal,path"&&f.ordinal===i,"all exact original file fields "+i);
 need(typeof f.path==="string"&&!f.path.startsWith("/")&&!f.path.split("/").some(x=>x===""||x==="."||x==="..")&&!names.has(f.path),"unique canonical relative path "+i);names.add(f.path);
 need(Number.isSafeInteger(id.bytes)&&id.bytes>=0&&id.bytes<=16777216&&/^[0-9a-f]{64}$/.test(id.sha256),"unchanged whole-file bounds "+i);total+=id.bytes;
 need(f.complete_parts.length===1&&id.bytes<=675000,"actual fixed file single original part "+i);
 const p=f.complete_parts[0];
 need(Object.keys(p).sort().join(",")==="chunk_count,encoded_characters,end,index,member,raw_identity,role,start"&&p.index===0&&p.start===0&&p.end===id.bytes&&eq(p.raw_identity,id)&&p.member==="tensor-baseline/"+f.path+".part-0"&&p.role==="complete-public-tensor-baseline-original-and-receiver-bytes","complete original single-part identity "+i);
 need(Number.isSafeInteger(p.chunk_count)&&p.chunk_count>=1&&Number.isSafeInteger(p.encoded_characters)&&p.encoded_characters>0,"original chunk counts "+i);
 encoded+=p.encoded_characters;members.push(p.member);
 const ph=f.current_physical;need(Object.keys(ph).sort().join(",")===physicalKeys.join(","),"all seven original physical fields "+i);
 for(const k of physicalKeys){const x=ph[k];need(Number.isSafeInteger(x)||(x&&Object.keys(x).join(",")==="exact_integer"&&/^-?(0|[1-9]\d*)$/.test(x.exact_integer)),"lossless physical integer "+i+" "+k);}
 need(ph.st_nlink===1&&ph.st_size===id.bytes&&(ph.st_mode&61440)===32768,"original regular file/nlink/size "+i);
}
const records=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),allowed=new Set(members),seen=new Set();
for(const r of rows){if(Object.hasOwn(r.value,"encoded")||Object.hasOwn(r.value,"original_member")){need(r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"&&allowed.has(r.value.original_member),"no unbound malformed transport record");seen.add(r.value.original_member);}}
need(total===1387098&&total<=67108864&&v.files.length<=256&&seen.size===members.length&&records.length===39,"complete global original byte/member census");
need(encoded+records.filter(r=>r.value.original_member===members[0]).reduce((a,r)=>a+r.value.encoded.length,0)===249324&&249324<=4194304,"whole encoding budget includes inventory");
function b64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="";for(let i=0;i<bytes.length;i+=3){const x=bytes[i],y=i+1<bytes.length?bytes[i+1]:0,z=i+2<bytes.length?bytes[i+2]:0;out+=a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(i+1<bytes.length?a[((y&15)<<2)|(z>>>6)]:"=")+(i+2<bytes.length?a[z&63]:"=");}return out;}
const order=[15,...Array.from({length:28},(_,i)=>i).filter(i=>i!==15)],received=new Array(28),actualOrder=[];
for(const i of order){
 const f=v.files[i],p=f.complete_parts[0],decoded=R.decodeChunks(rows,p.member,p.role,p.raw_identity,format);
 need(decoded.chunks.length===p.chunk_count&&decoded.chunks.reduce((n,r)=>n+r.value.encoded.length,0)===p.encoded_characters,"whole original chunk census "+i);
 const text=b64(decoded.bytes);need(eq(U.identity(codec.decodeBase64(text)),p.raw_identity),"exact canonical base64 byte roundtrip "+i);
 const b64pin=await publish("raw/"+f.path+".base64",text),ascii=decoded.bytes.every(x=>x<128)?codec.ascii(decoded.bytes):null;
 const plain=ascii===null?null:await publish("raw/"+f.path,ascii);
 const receipt={schema:"heptatorch.cold.complete-original-file-receipt.v1",original_ordinal:i,path:f.path,complete_identity:f.complete_identity,complete_original_inventory_row:f,complete_canonical_base64:b64pin,complete_ASCII_original:plain,complete_transport_proof:decoded.proof,original_chunk_lines:decoded.chunks.map(r=>r.line),whole_bytes_verified:true,original_failure_reclassified:false,native_or_Torch_executed:false};
 const receiptPin=await publish("files/"+String(i).padStart(4,"0")+".json",JSON.stringify(receipt,null,2)+"\n");
 received[i]={...receipt,receipt_pin:receiptPin};actualOrder.push(i);
 if(progress)await progress({ordinal:i,path:f.path,receipt:receiptPin,received:actualOrder.length});
}
need(received.every(Boolean)&&actualOrder.length===28,"all28 complete original files durably saved");
return{schema:"heptatorch.cold.complete-saved-log-reception.v1",status:"PASS_COMPLETE28_ORIGINAL_DIAGNOSTIC_BYTES_ONLY",original_failure:"failure",fixed_input:input,inventory_parse_stats:inv.stats,files:received,actual_decode_order:actualOrder,complete_raw_file_bytes:total,complete_inventory_bytes:source.inventory.length,complete_chunks:39,complete_streams:29,complete_encoded_characters:249324,checks,scope:{original_archive_redownloaded:false,original_archive_decoded:false,job_log_API_called:false,original_failure_reclassified:false,archived_code_executed:false,native_executed:false,Torch_executed:false,application_qualified:false}};
}