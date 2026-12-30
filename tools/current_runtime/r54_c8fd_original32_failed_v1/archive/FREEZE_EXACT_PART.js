async function freezeOriginal32FailurePart(index){
 const B=eval("("+load("byteTools")+")")(),E=eval("("+load("pythonStyleJSON")+")"),N=eval("("+load("hnorm")+")"),D=eval("("+load("decodeBase64")+")"),A=eval("("+load("encodeBase64")+")"),up=eval("("+load("gitUploadVerified")+")");
 const need=(v,m)=>{if(!v)throw Error(m);},p=load("r54Original32FailureArchivePlan"),r=p.files[0],offset=index*524288,size=Math.min(524288,r.bytes-offset);
 need(Number.isSafeInteger(index)&&index>=0&&size>0,"fixed complete part extent");
 const data=new Uint8Array(size),receipts=[];let at=offset;
 while(at<offset+size){const key="r54Original32FailureArchiveChunk:"+r.name+":"+at,s=load(key),v=load(key+":verified");need(s&&v,"whole persisted original chunk");const x=N(s.response),b=D(x.data_base64);
 need(x.path===p.root+"/"+r.name&&x.size===r.bytes&&x.version===load("r54Original32FailureArchiveVersion:"+r.name)&&x.offset===at&&b.length===Math.min(65536,r.bytes-at)&&x.next_offset===at+b.length&&x.eof===(x.next_offset===r.bytes)&&B.sha256(b)===x.chunk_sha256&&x.chunk_sha256===v.chunk_sha256,"complete pinned original chunk");
 data.set(b,at-offset);receipts.push(v);at=x.next_offset;}
 need(at===offset+size,"entire part");const part={offset,bytes:size,sha256:B.sha256(data)},data_base64=A(data);need(B.sha256(D(data_base64))===part.sha256,"whole exact base64 inverse");
 const raw=E({schema:"r54.c8fd.original32-failure-complete-zlib-part.v1",artifact:{path:p.root+"/"+r.name,bytes:r.bytes,sha256:r.sha256},decoded:r.decoded,version:load("r54Original32FailureArchiveVersion:"+r.name),index,parts:Math.ceil(r.bytes/524288),part,data_base64,original_MCP_chunks:receipts.map(v=>v.original_receipt)});
 const published=await up(raw,"r54Original32FailurePartRaw:"+index),result={index,part,published,original_MCP_chunks:receipts.map(v=>v.original_receipt)};store("r54Original32FailurePart:"+index,result);return result;
}
