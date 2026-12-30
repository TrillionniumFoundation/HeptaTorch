async function publishPart(index){
 const q=load("r54Original32V2PageReport"),p=q.parts[index],E=eval("("+load("pythonStyleJSON")+")"),B=eval("("+load("byteTools")+")")(),D=eval("("+load("decodeBase64")+")"),up=eval("("+load("gitUploadVerified")+")");
 if(!p||p.part_index!==index)throw Error("part identity");
 const pages=q.pages.slice(p.first_page,p.first_page+p.page_count),items=pages.map(x=>load("r54Original32V2Page:"+x.page_index));
 if(items.some(x=>!x))throw Error("incomplete part pages");
 const data_base64=items.map(x=>x.text).join(""),bytes=D(data_base64);
 if(bytes.length!==p.raw.bytes||B.sha256(bytes)!==p.raw.sha256)throw Error("whole raw part");
 const raw=E({schema:"r54.c8fd.original32-v2-exact-compressed-result-part.v1",source:q.source,declared_decoded:q.declared_decoded,part_index:index,part_count:q.part_count,offset:p.offset,bytes:p.raw.bytes,sha256:p.raw.sha256,encoding:"base64",data_base64});
 if(B.pin(raw).bytes!==p.expected_envelope.bytes||B.sha256(raw)!==p.expected_envelope.sha256||B.gitsha(raw)!==p.expected_envelope.git_blob)throw Error("exact expected envelope");
 const pub=await up(raw,"r54Original32V2ExactPartPublished:"+index);
 const receipts=[];for(let start=p.first_page;start<p.first_page+p.page_count;start+=4){const r=load("r54Original32V2PageBatchRow:"+start);if(!r)throw Error("missing original MCP");receipts.push(r);}
 const row={part_index:index,offset:p.offset,raw:p.raw,envelope:{git_blob:pub.sha,bytes:pub.bytes,sha256:pub.sha256},first_page:p.first_page,page_count:p.page_count,original_MCP_batches:receipts};
 store("r54Original32V2PartRow:"+index,row);
 for(const x of pages)store("r54Original32V2Page:"+x.page_index,null);
 store("r54Original32V2ExactPartPublished:"+index,null);store("gitcache:"+pub.sha,{bytes:pub.bytes,sha256:pub.sha256,verified:true});
 return row;
}