async function receiveColdStoredLogOnce(input, source, U, G, publish) {
"use strict";
const checks=[], need=(p,m)=>{if(!p)throw Error("cold saved-log receipt: "+m);checks.push(m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function fact(raw,p,label){const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,label+" complete immutable bytes");return id;}
function b64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="";for(let i=0;i<bytes.length;i+=3){const x=bytes[i],y=i+1<bytes.length?bytes[i+1]:0,z=i+2<bytes.length?bytes[i+2]:0;out+=a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(i+1<bytes.length?a[((y&15)<<2)|(z>>>6)]:"=")+(i+2<bytes.length?a[z&63]:"=");}return out;}
need(input.run===50641092929&&input.job===156261224563&&input.original_run===50626739859,"exact diagnostic/original tuples");
for(const role of ["strict12","codec","lossless","log"])fact(source[role],input[role],role);
const parse=new Function(source.lossless)(), codec=new Function(source.codec)();
const R=new Function("return ("+source.strict12+");")()(U.identity,codec,parse,null);
const rows=R.records(source.log), format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
const streams=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
const final=rows.filter(r=>r.value.schema==="heptatorch.public.tensor-baseline-cdfa-export-complete.v1");
need(final.length===1,"one complete original export terminal");
const terminal=final[0].value;
need(terminal.status==="COMPLETE_ORIGINAL_BASELINE_FAILURE_BYTES_EXPORTED"&&terminal.complete_file_count===28&&terminal.complete_part_count===28&&terminal.complete_chunk_count===39&&terminal.complete_raw_bytes_including_inventory===1406753&&terminal.complete_encoded_characters_including_inventory===249324,"all exact original populations");
need(streams.length===39&&streams.reduce((n,r)=>n+r.value.encoded.length,0)===249324,"entire original transport census");
need(terminal.native_reexecuted===false&&terminal.original_failure_reclassified===false&&terminal.public_tensor_qualified===false,"original failure and qualification preserved");
const inventoryId={bytes:19655,sha256:"66e366d0ae19883d6ffbde60423ab379a6c3f14d4fc1bd82f8d5fde6f2f1e6b4"};
need(same(terminal.inventory,inventoryId),"fixed complete inventory identity");
const ledger=[], decoded=[];
async function keep(member,role,expected,path){
 const got=R.decodeChunks(rows,member,role,expected,format), encoded=b64(got.bytes);
 need(same(U.identity(codec.decodeBase64(encoded)),expected),"canonical byte storage roundtrip "+path);
 const rawPin=await publish(path+".base64",encoded);
 let plainPin=null;
 if(got.bytes.every(x=>x<128)){const raw=codec.ascii(got.bytes);need(same(U.identity(raw),expected),"whole ASCII view preserves bytes "+path);plainPin=await publish(path,raw);}
 const record={path,original_member:member,original_identity:expected,canonical_base64:rawPin,complete_ASCII_original:plainPin,proof:got.proof};
 ledger.push(record);
 return{bytes:got.bytes,record};
}
const inv=await keep("tensor-baseline/complete-inventory.json","complete-public-tensor-baseline-inventory",inventoryId,"complete-inventory.json");
const inventoryRaw=codec.ascii(inv.bytes), inventoryParsed=parse(inventoryRaw), inventory=inventoryParsed.value;
need(inventoryParsed.stats.complete_parse&&inventoryParsed.stats.duplicate_keys_rejected,"whole lossless inventory");
need(Array.isArray(inventory.files)&&inventory.files.length===28&&Array.isArray(inventory.parts)&&inventory.parts.length===28,"complete inventory file/part census");
const seen=new Set(["tensor-baseline/complete-inventory.json"]);
for(let i=0;i<inventory.files.length;i++){
 const file=inventory.files[i], part=inventory.parts[i];
 need(file&&typeof file.path==="string"&&!file.path.startsWith("/")&&!file.path.split("/").some(x=>x==="."||x===".."||x===""),"canonical original path "+i);
 need(Number.isSafeInteger(file.bytes)&&file.bytes>=0&&file.bytes<=16777216&&/^[0-9a-f]{64}$/.test(file.sha256),"whole file identity "+i);
 need(file.bytes<=675000,"this actual single-part file remains within original675k "+i);
 decoded.push({file,part});
}
return{stage:"INVENTORY_SAVED_REQUIRES_EXACT_FIELD_ADMISSION",terminal,inventory,inventory_parse_stats:inventoryParsed.stats,complete_inventory:ledger[0],complete_streams:streams.map(r=>({line:r.line,value:{...r.value,encoded:undefined}})),complete_file_and_part_rows:decoded,checks,scope:{original_failure_reclassified:false,native_executed:false,Torch_executed:false,archived_code_executed:false,complete_files_decoded:false}};
}