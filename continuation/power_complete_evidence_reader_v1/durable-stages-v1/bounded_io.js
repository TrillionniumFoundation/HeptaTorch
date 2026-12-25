(function createBoundedPowerStageIO(tools,H,Exact) {
"use strict";
const REPOSITORY="TrillionniumFoundation/HeptaTorch",PART=400000,RESULT_LIMIT=16*1024*1024,CHECKPOINT_LIMIT=400000;
let closed=false,reads=0,writes=0,readBytes=0,writtenBytes=0;
function need(ok,label){if(!ok)throw new Error("Power staged IO: "+label);}
function count(value,label,limit){if(typeof value==="bigint"){need(value>=0n&&value<=BigInt(limit),label);value=Number(value);}need(Number.isSafeInteger(value)&&value>=0&&value<=limit,label);return value;}
function identity(pin,limit=RESULT_LIMIT){need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&/^[0-9a-f]{64}$/.test(pin.sha256),"three identities");return{blob_sha:pin.blob_sha,bytes:count(pin.bytes,"byte extent",limit),sha256:pin.sha256};}
function eq(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
function path(value){need(typeof value==="string"&&value.startsWith("continuation/")&&!value.includes("\\")&&!value.includes("\0")&&value.split("/").every(x=>x&&x!=="."&&x!==".."),"immutable locator path");return value;}
async function read(pin){
 need(!closed,"open finite IO");const p=identity(pin,32*1024*1024);
 const response=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:REPOSITORY,blob_sha:p.blob_sha});
 need(!response.isError&&response.structuredContent&&typeof response.structuredContent.content==="string","whole Git blob response");
 const raw=response.structuredContent.content;need(eq(H.identity(raw),p),"whole Git blob exact three identities");
 reads++;readBytes+=p.bytes;return raw;
}
async function put(locator,raw,limit=PART){
 need(!closed,"open finite IO");path(locator);need(typeof raw==="string","whole UTF8 publication");
 const p=H.identity(raw);need(p.bytes<=limit&&limit<=PART,"bounded immutable physical output");
 const response=await tools.mcp__codex_apps__github_create_blob({repository_full_name:REPOSITORY,content:raw,encoding:"utf-8"});
 need(!response.isError&&response.structuredContent?.sha===p.blob_sha,"immutable CREATE exact Git identity");
 const pin={path:locator,...p};const back=await read(pin);need(back===raw,"entire immutable publication readback");
 writes++;writtenBytes+=p.bytes;return pin;
}
async function publish(locator,raw){
 path(locator);need(typeof raw==="string","derived UTF8 result");const bytes=H.utf8(raw),whole=H.identity(bytes);
 need(bytes.length<=RESULT_LIMIT,"finite derived metadata result bound");
 const parts=[];let offset=0;
 do {
  let end=Math.min(offset+PART,bytes.length);while(end<bytes.length&&(bytes[end]&192)===128)end--;
  need(end>offset||bytes.length===0,"UTF8 part progress");const text=Exact.utf8(bytes.subarray(offset,end));
  const p=await put(locator+".parts/"+String(parts.length).padStart(4,"0")+".jsonpart",text);
  parts.push({ordinal:parts.length,byte_offset:offset,pin:p});offset=end;
 }while(offset<bytes.length);
 const descriptor={schema:"heptatorch.derived-power-stage-metadata.v1",logical_path:locator,identity:whole,
  encoding:"utf-8",parts,derived_metadata_not_original_evidence:true,all_parts_whole_read_back:true};
 const back=await readPublished(descriptor);need(back===raw,"whole derived result assembled from all remote immutable parts");return descriptor;
}
async function readPublished(descriptor){
 need(descriptor&&descriptor.schema==="heptatorch.derived-power-stage-metadata.v1"&&descriptor.encoding==="utf-8"&&descriptor.derived_metadata_not_original_evidence===true&&descriptor.all_parts_whole_read_back===true,"derived result descriptor domain");
 path(descriptor.logical_path);const expected=identity(descriptor.identity),parts=descriptor.parts;
 need(Array.isArray(parts)&&parts.length>0&&parts.length<=Math.ceil(RESULT_LIMIT/PART)+1,"complete bounded metadata parts");
 let offset=0;const texts=[];
 for(let i=0;i<parts.length;i++){const row=parts[i],p=identity(row.pin,PART);path(row.pin.path);
  need(count(row.ordinal,"part ordinal",4096)===i&&count(row.byte_offset,"part offset",RESULT_LIMIT)===offset,"ordered complete metadata parts");
  need(p.bytes>0||parts.length===1&&expected.bytes===0,"complete empty metadata only");
  texts.push(await read(row.pin));offset+=p.bytes;need(offset<=expected.bytes,"no appended derived bytes");
 }
 const raw=texts.join("");need(offset===expected.bytes&&eq(H.identity(raw),expected),"entire derived metadata three identities");return raw;
}
function stats(){return{cache_entries:0,cache_raw_bytes:0,cache_limit_bytes:0,physical_reads:reads,physical_read_bytes:readBytes,immutable_creates:writes,immutable_created_bytes:writtenBytes,refs_or_trees_written:false};}
function close(){closed=true;}
return{read,put,publish,readPublished,stats,close,limits:{physical_part_bytes:PART,checkpoint_bytes:CHECKPOINT_LIMIT,derived_result_bytes:RESULT_LIMIT,raw_cache_bytes:0},no_global_store:true};
})