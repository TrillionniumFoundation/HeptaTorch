async function freezeRootEvidenceParts72(raw,path,io,U,UTF8,G){
"use strict";
const need=(v,m)=>{if(!v)throw Error("Root72 evidence freeze: "+m);},CAP=675000;
need(typeof raw==="string"&&typeof path==="string"&&path.length>0&&path.split("/").every(p=>p&&p!=="."&&p!==".."),"complete evidence and literal path");
const bytes=UTF8.encode(raw);need(bytes.length<=33554432,"existing32MiB whole Git identity bound; no larger logical object");
const whole={blob_sha:G(raw),...U.identity(raw)};
if(bytes.length<=CAP){const saved=await io.publish(path,raw,whole);need(saved?.complete_remote_readback_verified===true,"whole evidence saved");return {schema:"heptatorch.Root72.frozen-evidence.v1",whole,storage:"whole",files:[{path,...whole}],complete_original_bytes_verified:true,logical_aggregate_created:true};}
const parts=[],texts=[];let start=0;
while(start<bytes.length){
 let end=Math.min(start+CAP,bytes.length);while(end<bytes.length&&(bytes[end]&192)===128)end--;
 need(end>start,"complete UTF8 codepoint fits unchanged physical cap");
 const text=UTF8.decode(bytes.slice(start,end)),pin={blob_sha:G(text),...U.identity(text)},partPath=path+".parts/part-"+String(parts.length).padStart(5,"0")+".utf8";
 need(pin.bytes===end-start&&pin.bytes<=CAP,"whole original UTF8 physical extent");const saved=await io.publish(partPath,text,pin);
 need(saved?.complete_remote_readback_verified===true&&saved.blob_sha===pin.blob_sha&&saved.bytes===pin.bytes&&saved.sha256===pin.sha256,"whole physical part stored");
 parts.push({ordinal:parts.length,start,end_exclusive:end,path:partPath,...pin});texts.push(text);start=end;
}
need(texts.join("")===raw&&start===whole.bytes,"complete original byte order reconstructed from every positively readback part");
const manifest={schema:"heptatorch.Root72.complete-evidence-parts.v1",logical_path:path,whole,encoding:"UTF-8",physical_part_max_bytes:CAP,logical_aggregate_blob_created:false,logical_aggregate_GET_permitted:false,complete_ordered_parts:parts,complete_original_bytes_verified:true};
const manifestRaw=JSON.stringify(manifest,null,2)+"\n",manifestPin={blob_sha:G(manifestRaw),...U.identity(manifestRaw)},manifestPath=path+".manifest.json";
need(manifestPin.bytes<=CAP,"bounded complete reconstruction manifest");
const saved=await io.publish(manifestPath,manifestRaw,manifestPin);need(saved?.complete_remote_readback_verified===true,"whole complete manifest stored");
return {schema:"heptatorch.Root72.frozen-evidence.v1",whole,storage:"parts",manifest:{path:manifestPath,...manifestPin},complete_manifest:manifest,files:[...parts.map(({path,blob_sha,bytes,sha256})=>({path,blob_sha,bytes,sha256})),{path:manifestPath,...manifestPin}],complete_original_bytes_verified:true,logical_aggregate_created:false};
}