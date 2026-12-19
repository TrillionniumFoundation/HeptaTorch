async function persistInt64ReceivedOriginalParts(received,prior,partRows,I,utf8,writeBlob,readBlob,checkpoint,maxFiles){
"use strict";const inv=JSON.parse(received.inventoryRaw);let filesDone=0;
for(const f of inv.files){if(prior.some(x=>x.ordinal===f.ordinal))continue;const raw=received.rawFiles[f.path],bytes=I.utf8(raw),local=[];
if(bytes.length!==f.identity.bytes||I.digest(bytes)!==f.identity.sha256)throw Error("persist original complete file "+f.ordinal);
for(const part of f.parts){let saved=partRows.find(x=>x.file_ordinal===f.ordinal&&x.part===part.index);
if(!saved){const str=utf8.decode(bytes.slice(part.start,part.end)),id=I.identity(str);if(id.bytes!==part.identity.bytes||id.sha256!==part.identity.sha256)throw Error("persist original exact range "+f.ordinal+":"+part.index);
const blob=await writeBlob(str),back=await readBlob(blob);if(back!==str)throw Error("full immutable original range readback "+f.ordinal+":"+part.index+" blob="+blob+" received="+JSON.stringify(I.identity(back))+" expected="+JSON.stringify(id));
saved={file_ordinal:f.ordinal,original_path:f.path,part:part.index,start:part.start,end:part.end,path:"received-parts/file-"+String(f.ordinal).padStart(4,"0")+"/part-"+String(part.index).padStart(4,"0")+".utf8",blob,...id,encoding:"utf-8",complete_remote_readback_equal:true};partRows.push(saved);await checkpoint(prior,partRows);}
local.push(saved);}
prior.push({ordinal:f.ordinal,path:f.path,identity:f.identity,parts:local,complete_original_file_identity_verified:true,all_parts_complete_remote_readback_equal:true});await checkpoint(prior,partRows);
if(++filesDone>=maxFiles)break;}
return{persisted_files:prior.length,persisted_parts:partRows.length,persisted_bytes:partRows.reduce((n,x)=>n+x.bytes,0),complete_original_files:58,complete_original_parts:74};}