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
 const stream=eval("("+load("r54Original32V2ConsumeStreamCode")+")")(index,bytes);
 const row={part_index:index,offset:p.offset,raw:p.raw,envelope:{git_blob:pub.sha,bytes:pub.bytes,sha256:pub.sha256},first_page:p.first_page,page_count:p.page_count,original_MCP_batches:receipts,whole_compressed_stream:stream};
 store("r54Original32V2PartRow:"+index,row);
 const custody=await up(E({schema:"r54.c8fd.original32-v2-exact-part-original-MCP-custody.v1",paging_report:{git_blob:"64df79e390ed007904c3b03f6c76a65d5d09ab38",bytes:364843,sha256:"ff7344147461979cb3f113bdcbb4180d4a2d6a989b7a74b09e167b7838c182de"},...row}),"r54Original32V2PartCustodyPublished:"+index);
 store("r54Original32V2PartCustodyRow:"+index,{part_index:index,git_blob:custody.sha,bytes:custody.bytes,sha256:custody.sha256});
 for(const x of pages)store("r54Original32V2Page:"+x.page_index,null);
 store("r54Original32V2ExactPartPublished:"+index,null);store("gitcache:"+pub.sha,{bytes:pub.bytes,sha256:pub.sha256,verified:true});
 return row;
}