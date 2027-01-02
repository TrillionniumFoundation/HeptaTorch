(async function checkA79WholeGitTransport(C,readRaw,rows,indexRaw,priorReadbackRaw,archive){
"use strict";
function need(x,m){if(!x)throw Error(m);}
function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256&&(a.git_blob_sha||a.sha)===(b.git_blob_sha||b.sha);}
function safe(s){return typeof s==="string"&&s.length>0&&!s.startsWith("/")&&!s.includes("\\")&&!s.split("/").some(x=>x===".."||x==="");}
const started=Date.now(),I=JSON.parse(indexRaw),old=JSON.parse(priorReadbackRaw);
need(rows.length===142&&new Set(rows.map(x=>x.path)).size===142,"all142 unique fixed paths");
need(I.original_files===510&&I.files.length===510&&I.unique_members===310&&I.original_bytes===143699466&&I.unique_bytes===108150189,"full original populations");
need(old.status==="PASS_ALL510_ORIGINALS_AND136_PARTS_AND311_ZIP_MEMBERS"&&old.ZIP_members.length===311&&same(archive,old.archive),"whole prior independent readback");
need(same(C.pin(C.bytes(indexRaw)),old.index),"complete index exact bytes");
const partRows=rows.filter(x=>/\/parts\/[0-9]{4}\.json$/.test(x.path)).sort((a,b)=>a.path.localeCompare(b.path));
need(partRows.length===136,"all136 raw part bodies");
const zip=new Uint8Array(archive.bytes),parts=[];
for(let k=0;k<partRows.length;k+=4){
 const result=await Promise.allSettled(partRows.slice(k,k+4).map(async (row,j)=>{
  const raw=await readRaw(row.sha),encoded=C.pin(C.bytes(raw));need(same(encoded,row),"whole encoded part");
  const T=JSON.parse(raw),expectedIndex=k+j;
  need(T.schema==="heptatorch.a79.complete-originals-transport-part.v1"&&T.count===136&&T.index===expectedIndex&&T.offset===expectedIndex*196608&&same(T.archive,archive),"original part role/order/archive");
  const decoded=C.b64(T.data_base64),pin=C.pin(decoded);
  need(same(pin,T.chunk)&&decoded.length===Math.min(196608,archive.bytes-T.offset),"all original decoded chunk bytes");
  zip.set(decoded,T.offset);return{index:T.index,offset:T.offset,encoded,decoded:pin,path:row.path};
 }));
 for(const r of result){if(r.status!=="fulfilled")throw r.reason;parts.push(r.value);}
}
need(parts.length===136&&parts.at(-1).offset+parts.at(-1).decoded.bytes===zip.length&&same(C.pin(zip),archive),"whole original ZIP from immutable Git");
const extras=rows.filter(x=>!partRows.includes(x));
for(const row of extras){const raw=await readRaw(row.sha);need(same(C.pin(C.bytes(raw)),row),"full original metadata body");}
const expected=new Map(old.ZIP_members.map(x=>[x.member,x])),objects=new Map(),seenPaths=new Set();
for(const f of I.files){
 need(safe(f.path)&&!seenPaths.has(f.path)&&f.member==="objects/"+f.content.git_blob_sha,"safe original path and object role");seenPaths.add(f.path);
 need(Number.isInteger(f.mode)&&f.mode>=0&&f.mode<=511&&Number(f.physical_decimal_strings.st_mode)%512===f.mode&&f.physical_decimal_strings.st_size===String(f.content.bytes)&&f.physical_decimal_strings.st_nlink==="1","original mode/physical decimal strings");
 if(objects.has(f.member))need(same(objects.get(f.member),f.content),"all alias paths have equal complete bytes");else objects.set(f.member,f.content);
}
need(objects.size===310&&[...objects.values()].reduce((n,p)=>n+p.bytes,0)===I.unique_bytes&&I.files.reduce((n,f)=>n+f.content.bytes,0)===I.original_bytes,"all original and unique byte totals");
let indexSeen=false;
const members=C.zip(zip,{ZIP_members:311,expanded_bytes:I.unique_bytes+C.bytes(indexRaw).length},(name,bytes,record)=>{
 const e=expected.get(name);need(e&&same(record.content,e.content)&&record.CRC32===e.CRC32,"exact member CRC/content against original independent reader");
 if(name==="INDEX.json"){need(!indexSeen&&C.string(bytes)===indexRaw,"whole embedded original index text");indexSeen=true;}
 else need(objects.has(name)&&same(record.content,objects.get(name)),"complete unique source/body mapping");
});
need(indexSeen&&members.length===311&&new Set(members.map(x=>x.path)).size===311,"all original311 member EOF");
for(let k=0;k<members.length;k++)need(members[k].path===old.ZIP_members[k].member,"original complete ZIP member order");
return{schema:"heptatorch.a79.complete-immutable-Git-transport-independent-inverse.v1",status:"PASS_ALL142_GIT_BODIES_136_PARTS_311_ZIP_MEMBERS_510_ORIGINAL_PATHS",actual_V8_elapsed_ms:Date.now()-started,archive:C.pin(zip),index:C.pin(C.bytes(indexRaw)),prior_readback:C.pin(C.bytes(priorReadbackRaw)),complete_Git_payload_paths:142,complete_parts:parts,complete_ZIP_members:members,original_files:510,original_bytes:I.original_bytes,unique_objects:310,unique_bytes:I.unique_bytes,complete_original_path_mode_mapping:I.files.map(f=>({path:f.path,member:f.member,content:f.content,mode:f.mode})),all_CRC_raw_DEFLATE_EOF_SHA256_GitSHA_verified:true,all_original_64bit_decimal_string_metadata_preserved:true,physical_restore_performed_by_this_reader:false,prior_physical_restore_report_unchanged:true,original_execution_repeated:false,old_unknown1435_requalified:false,remote_refs_written:false,full_PyTorch_qualification:false};
})