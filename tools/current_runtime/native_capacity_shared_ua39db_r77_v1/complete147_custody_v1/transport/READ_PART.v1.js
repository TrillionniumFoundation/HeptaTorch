async function uploadCapacityPart(i){
 const C=eval(load("source:codec:raw")),info=JSON.parse(load("r76:capacity:zip-file-info")),index=JSON.parse(load("r76:capacity:custody-index")),part=index.parts[i];
 C.need(info.size===index.ZIP.bytes&&info.sha256===index.ZIP.sha256,"frozen archive identity");
 const offsets=[];for(let off=0;off<part.decoded.bytes;off+=65536)offsets.push(off);
 const rs=await Promise.allSettled(offsets.map(async off=>{
   const r=await tools.mcp__codex_apps__h_binary_read({host:"ai395",path:info.path,offset:part.offset+off,limit:Math.min(65536,part.decoded.bytes-off),expected_version:info.version});
   C.need(!r.isError,"ZIP part binary read");const x=JSON.parse(r.content.find(q=>q.type==="text").text),b=C.b64(x.data_base64);
   C.need(x.version===info.version&&x.size===info.size&&x.offset===part.offset+off&&x.next_offset===part.offset+off+b.length&&C.sha256(b)===x.chunk_sha256,"whole pinned range");
   return{off,b};
 }));
 const raw=new Uint8Array(part.decoded.bytes);for(const r of rs){if(r.status==="rejected")throw r.reason;raw.set(r.value.b,r.value.off);}
 C.need(JSON.stringify(C.pin(raw))===JSON.stringify(part.decoded),"whole decoded part");
 const textBody=eval("("+load("r76:b64encode")+")")(raw)+"\n";C.need(JSON.stringify(C.pin(C.bytes(textBody)))===JSON.stringify(part.encoded),"whole encoded original part");
 const p=await eval("("+load("source:upload")+")")(textBody);
 store("source:blob:"+p.sha,null);
 const row={index:i,path:part.path,offset:part.offset,decoded:part.decoded,encoded:part.encoded,actual_whole_Git_readback_equal:true};
 const all=load("r76:capacity:zip-part-pins")??[];C.need(!all.some(x=>x.index===i),"no duplicate completed part");all.push(row);all.sort((a,b)=>a.index-b.index);store("r76:capacity:zip-part-pins",all);
 return{index:i,...p};
}