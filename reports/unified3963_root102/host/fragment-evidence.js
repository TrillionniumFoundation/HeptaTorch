async function freezeAsciiEvidence102(raw,path,io,U,G){
"use strict";
function need(ok,label){if(!ok)throw Error("Root102 evidence: "+label);}
need(typeof raw==="string"&&!/[^\x00-\x7f]/.test(raw),"complete ASCII record");
need(typeof path==="string"&&path.split("/").every(x=>x&&x!=="."&&x!=="..")&&!/[\\\u0000-\u001f\u007f]/.test(path),"literal repository path");
need(raw.length<=33554432,"unchanged32MiB complete record bound");
const whole={blob_sha:G(raw),...U.identity(raw)},CAP=675000;
need(whole.bytes===raw.length,"exact ASCII UTF8 extent");
if(raw.length<=CAP){
 const result=await io.publish(path,raw,whole);
 need(result.complete_remote_readback_verified===true,"whole original readback");
 return{whole,storage:"whole",files:[{path,...whole}],complete_original_bytes_verified:true,logical_aggregate_created:true};
}
const parts=[];
for(let start=0;start<raw.length;start+=CAP){
 const end=Math.min(start+CAP,raw.length),part=raw.slice(start,end),pin={blob_sha:G(part),...U.identity(part)};
 const partPath=path+".parts/part-"+String(parts.length).padStart(5,"0")+".utf8";
 need(pin.bytes===end-start&&pin.bytes<=CAP,"unchanged physical bound");
 const result=await io.publish(partPath,part,pin);
 need(result.complete_remote_readback_verified===true,"complete original physical bytes read back");
 parts.push({ordinal:parts.length,start,end_exclusive:end,path:partPath,...pin});
}
need(parts.map(p=>raw.slice(p.start,p.end_exclusive)).join("")===raw,"complete original reconstructs exactly");
const manifest={schema:"heptatorch.root102.complete-ascii-evidence-parts.v1",logical_path:path,whole,encoding:"UTF-8",ascii_only:true,physical_part_max_bytes:CAP,logical_aggregate_blob_created:false,logical_aggregate_GET_permitted:false,complete_ordered_parts:parts,complete_original_bytes_verified:true};
const text=JSON.stringify(manifest,null,2)+"\n",pin={blob_sha:G(text),...U.identity(text)},manifestPath=path+".manifest.json";
const saved=await io.publish(manifestPath,text,pin);
need(saved.complete_remote_readback_verified===true,"whole physical manifest readback");
return{whole,storage:"parts",manifest:{path:manifestPath,...pin},complete_manifest:manifest,files:[...parts.map(p=>({path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256})),{path:manifestPath,...pin}],complete_original_bytes_verified:true,logical_aggregate_created:false};
}
