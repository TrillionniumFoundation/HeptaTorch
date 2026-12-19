function createOriginal16Current3884GzipTarReader(codec,UTF8,U,parseJSON){
"use strict";
const LIMIT=8589934592,BUFFER=268435456;
const need=(v,m)=>{if(!v)throw Error("fixed Adam16 gzip/TAR: "+m);};
const equal=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
const pin=a=>({bytes:a.length,sha256:U.digest(a)});
const freeze=v=>{if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))freeze(x);Object.freeze(v);}return v;};
function exact(v,label){
if(typeof v==="number"){need(Number.isSafeInteger(v),label+" exact safe integer");return BigInt(v);}
need(v&&typeof v==="object"&&Object.keys(v).length===1&&typeof v.exact_integer==="string"&&/^-?(?:0|[1-9][0-9]*)$/.test(v.exact_integer),label+" exact preserved integer");
return BigInt(v.exact_integer);
}
function integer(v,min,max,label){const n=exact(v,label);need(n>=BigInt(min)&&n<=BigInt(max),label+" bounded integer");return Number(n);}
function identity(v,label){need(v&&Object.keys(v).sort().join(",")==="bytes,sha256"&&/^[0-9a-f]{64}$/.test(v.sha256),label+" complete identity");return {bytes:integer(v.bytes,0,LIMIT,label+" bytes"),sha256:v.sha256};}
function samePin(a,b,label){const p=identity(b,label);need(a.bytes===p.bytes&&a.sha256===p.sha256,label+" whole bytes and SHA256");return p;}
function octal(n,width){need(Number.isSafeInteger(n)&&n>=0&&n<8**(width-1),"original nonnegative octal field");return UTF8.encode(n.toString(8).padStart(width-1,"0")+"\0");}
function asciiField(text,width){const chars=[...text].map(c=>c.codePointAt(0)<128?c:"?").join(""),bytes=UTF8.encode(chars),out=new Uint8Array(width);out.set(bytes.subarray(0,width));return out;}
function joined(values){const n=values.reduce((s,v)=>s+v.length,0);need(n<=BUFFER,"bounded complete metadata concatenation");const out=new Uint8Array(n);let p=0;for(const v of values){out.set(v,p);p+=v.length;}return out;}
function header(name,size,mode,type){
const out=new Uint8Array(512);let at=0;
const fields=[asciiField(name,100),octal(mode&4095,8),octal(0,8),octal(0,8),octal(size,12),octal(0,12),UTF8.encode("        "),UTF8.encode(type),new Uint8Array(100),UTF8.encode("ustar\0"+"00"),new Uint8Array(32),new Uint8Array(32),new Uint8Array(8),new Uint8Array(8),new Uint8Array(155)];
for(const part of fields){out.set(part,at);at+=part.length;}need(at===500,"whole original USTAR field extent");
const sum=out.reduce((a,b)=>a+b,0);need(sum<8**6,"original six-digit unsigned checksum");
out.set(UTF8.encode(sum.toString(8).padStart(6,"0")+"\0"),148);return out;
}
function originalHeader(path,size,mode){
const name="evidence/"+path,ascii=/^[\x00-\x7f]*$/.test(name),pax=[];
if(!ascii||[...name].length>100){
const value=UTF8.encode(name),key=UTF8.encode("path"),l=key.length+value.length+3;let previous=0,length;
while(true){length=l+String(previous).length;if(length===previous)break;previous=length;}
const record=joined([UTF8.encode(String(length)+" path="),value,UTF8.encode("\n")]);need(record.length===length,"whole original PAX record decimal length");
const payload=new Uint8Array(Math.ceil(record.length/512)*512);payload.set(record);
pax.push(header("././@PaxHeader",record.length,0,"x"),payload);
}
pax.push(header(name,size,mode,"0"));return joined(pax);
}
function parseManifest(raw){
need(typeof raw==="string","complete original manifest text");
const parsed=parseJSON(raw),a=parsed.value;need(parsed.stats.complete_parse&&parsed.stats.duplicate_keys_rejected,"whole lossless original JSON");
need(a.schema==="heptatorch.main3884-original-adam16.complete-application-archive.v1"&&a.status==="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"&&a.independent_every_payload_readback===true&&a.all_original_payloads_unchanged===true&&a.earlier_failure_conclusions_changed===false&&a.original_application_status==="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES"&&a.original_application_qualification==="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY"&&a.application_execution_attempted===true&&a.actual_Torch_reexecuted===false&&a.qualification==="TRANSPORT_ONLY","all original producer failure/custody fields");
need(Array.isArray(a.complete_files)&&a.complete_files.length===314,"all314 original file rows");
let at=0,previous=null;const entries=[];
for(const row of a.complete_files){
need(row&&Object.keys(row).sort().join(",")==="identity,mode,path,physical","complete original row fields");
const path=row.path;
need(typeof path==="string"&&path.length>0&&!path.startsWith("/")&&!/[\0\\]/.test(path)&&path.split("/").every(x=>x!==""&&x!=="."&&x!=="..")&&UTF8.encode(path).length<=4096&&(previous===null||previous<path),"sorted unique complete canonical original name");
previous=path;const wanted=identity(row.identity,path),mode=integer(row.mode,0,4095,"original permission mode");
need(row.physical&&typeof row.physical==="object"&&!Array.isArray(row.physical),"complete original physical record");
for(const [key,value]of Object.entries(row.physical))exact(value,"original physical "+key);
const physicalMode=integer(row.physical.st_mode,0,0xffffffff,"original physical mode");
need((physicalMode&61440)===32768&&(physicalMode&4095)===mode&&exact(row.physical.st_size,"original physical size")===BigInt(wanted.bytes),"original ordinary file and permission/extent identity");
const h=originalHeader(path,wanted.bytes,mode),end=at+h.length+Math.ceil(wanted.bytes/512)*512;
need(end<=LIMIT-1024,"unchanged complete TAR extent bound");
entries.push({path,identity:wanted,mode,physical:row.physical,header:h,header_offset:at,payload_offset:at+h.length,aligned_end:end});at=end;
}
const total=Math.ceil((at+1024)/10240)*10240;need(total<=LIMIT,"whole original TAR record padding bound");
return {raw,value:a,parse_stats:parsed.stats,entries,payload_end:at,expected_TAR_bytes:total};
}
function gzip(raw,expected,whole){
need(raw instanceof Uint8Array,"complete original gzip bytes");samePin(pin(raw),whole,"complete fixed original gzip");
need(raw.length>=18&&raw[0]===31&&raw[1]===139&&raw[2]===8&&(raw[3]&224)===0,"ordinary complete RFC1952 deflate header");
need(Number.isSafeInteger(expected)&&expected>=0&&expected<=BUFFER,"independent hosted complete-byte buffer bound, without relaxing original TAR gate");
const end=raw.length-8,flags=raw[3],u16=at=>raw[at]+256*raw[at+1],u32=at=>(raw[at]+256*raw[at+1]+65536*raw[at+2]+16777216*raw[at+3])>>>0;
let at=10;
if(flags&4){need(at+2<=end,"complete gzip extra length");const n=u16(at);at+=2;need(at+n<=end,"complete gzip extra bytes");at+=n;}
for(const flag of [8,16])if(flags&flag){while(at<end&&raw[at]!==0)at++;need(at<end,"complete gzip zero-terminated original text");at++;}
if(flags&2){need(at+2<=end&&u16(at)===(codec.crc32(raw.subarray(0,at))&65535),"whole gzip header CRC16");at+=2;}
need(at<end,"nonempty complete original DEFLATE extent");
const decoded=codec.inflateRawDeflate(raw.subarray(at,end),expected),bytes=decoded.bytes;
need(decoded.consumed_bytes===end-at&&Math.ceil(decoded.consumed_bits/8)===end-at,"single entire gzip deflate EOF; final padding bits not assumed zero");
need(bytes.length===expected&&codec.crc32(bytes)===u32(end)&&(expected%4294967296)===u32(end+4),"entire original gzip CRC32 and ISIZE");
return {bytes,receipt:{whole:pin(raw),flags,mtime:u32(4),xfl:raw[8],os:raw[9],header_bytes:at,complete_header_identity:pin(raw.subarray(0,at)),deflate:{offset:at,bytes:end-at,identity:pin(raw.subarray(at,end)),consumed_bits:decoded.consumed_bits},trailer:{offset:end,bytes:8,crc32:u32(end),ISIZE:u32(end+4)},complete_uncompressed:pin(bytes),one_complete_stream:true,whole_crc_and_EOF:true}};
}
async function receive(gzipBytes,manifestRaw,expectedGzip,expectedTAR,saveOriginal){
const m=parseManifest(manifestRaw);samePin(identity(m.value.archive,"archive original gzip"),expectedGzip,"manifest and frozen gzip");
const inflated=gzip(gzipBytes,m.expected_TAR_bytes,expectedGzip),tar=inflated.bytes,whole=pin(tar);
if(expectedTAR!==undefined&&expectedTAR!==null)samePin(whole,expectedTAR,"independently reported complete original TAR");
const rows=[],saved=[];
for(const e of m.entries){
need(equal(tar.subarray(e.header_offset,e.payload_offset),e.header),"every original USTAR/PAX header byte "+e.path);
const value=tar.subarray(e.payload_offset,e.payload_offset+e.identity.bytes);samePin(pin(value),e.identity,"every complete original payload "+e.path);
for(let at=e.payload_offset+e.identity.bytes;at<e.aligned_end;at++)need(tar[at]===0,"every original payload alignment zero byte");
const row=freeze({path:e.path,identity:{...e.identity},mode:e.mode,complete_original_physical:JSON.parse(JSON.stringify(e.physical)),header_offset:e.header_offset,header_bytes:e.header.length,complete_header_identity:pin(e.header),payload_offset:e.payload_offset,aligned_end:e.aligned_end});
rows.push(row);
if(saveOriginal){const copy=new Uint8Array(value),size=e.identity.bytes,hash=e.identity.sha256;
const receipt=await saveOriginal(row,copy);
need(copy.length===size&&U.digest(copy)===hash,"original callback cannot change any admitted payload "+e.path);
need(receipt&&receipt.complete_original_bytes_saved===true&&receipt.identity&&receipt.identity.bytes===size&&receipt.identity.sha256===hash,"independent whole saved file receipt "+e.path);
saved.push(freeze(JSON.parse(JSON.stringify(receipt))));}
}
need(m.expected_TAR_bytes-m.payload_end>=1024,"whole original two end records");
for(let i=m.payload_end;i<tar.length;i++)need(tar[i]===0,"complete two zero end records and record padding");
samePin(pin(tar),whole,"all original materialized bytes remain unchanged after callbacks");
samePin(pin(gzipBytes),expectedGzip,"whole original gzip unchanged after complete receipt");
return {schema:"heptatorch.main3884.original-adam16.actual50519250634.hosted-complete-gzip-TAR.v1",status:"PASS_COMPLETE_ORIGINAL_TAR_BYTES_ONLY",complete_manifest:pin(UTF8.encode(manifestRaw)),manifest_parse:m.parse_stats,complete_gzip:inflated.receipt,complete_TAR:whole,original_complete_file_count:314,complete_original_files:rows,complete_saved_file_receipts:saved,whole_TAR_payloads_and_all_header_bytes_verified:true,complete_zero_end_and_padding_bytes:tar.length-m.payload_end,all_EOF_verified:true,original_application_status:"PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES",original_application_qualification:"ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY",original_failure_reclassified:false,Python_or_native_or_Torch_executed:false,actual_F64_failure_cause:null};
}
return Object.freeze({parseManifest,originalHeader,receive,limits:Object.freeze({maximum_original_TAR_bytes:LIMIT,existing_codec_complete_buffer_bytes:BUFFER})});
}