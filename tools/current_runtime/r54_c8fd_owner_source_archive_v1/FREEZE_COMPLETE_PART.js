async function freezeOwnerSourcePart(index, partIndex) {
 const B=eval("("+load("byteTools")+")")(),E=eval("("+load("pythonStyleJSON")+")"),normal=eval("("+load("hnorm")+")"),decode=eval("("+load("decodeBase64")+")"),up=eval("("+load("gitUploadVerified")+")");
 const need=(v,m)=>{if(!v)throw Error(m);},q=JSON.parse(load("r54OwnerTransportFixedPlan")),item=q.artifacts[index];
 const key="r54OwnerPart:"+index+":"+partIndex,existing=load(key);
 if(existing)return existing;
 const offset=partIndex*524288,size=Math.min(524288,item.artifact.bytes-offset),partCount=Math.ceil(item.artifact.bytes/524288);
 need(Number.isSafeInteger(partIndex)&&partIndex>=0&&partIndex<partCount,"bounded part index");
 const bytes=new Uint8Array(size),calls=[];let at=offset;
 while(at<offset+size){
  const saved=load("r54OwnerChunk:"+index+":"+at),checked=load("r54OwnerChunk:"+index+":"+at+":verified");
  need(saved&&checked,"every whole original MCP chunk present and checked");
  const x=normal(saved.response),a=decode(x.data_base64);
  need(saved.request.expected_version===item.expected_version&&x.version===item.expected_version&&x.offset===at&&x.next_offset===at+a.length&&x.eof===(x.next_offset===item.artifact.bytes),"whole original version/extent");
  need(a.length===Math.min(65536,item.artifact.bytes-at)&&B.sha256(a)===x.chunk_sha256,"whole original chunk bytes");
  bytes.set(a,at-offset);calls.push(saved);at=x.next_offset;
 }
 need(at===offset+size,"complete part coverage");
 const after=partIndex===partCount-1?load("r54OwnerInfoAfterRaw:"+index):null;
 if(partIndex===partCount-1){need(after,"actual after file_info");const v=normal(after);need(v.path===item.artifact.path&&v.size===item.artifact.bytes&&v.sha256===item.artifact.sha256&&v.version===item.expected_version,"exact before/after file identity");}
 const p={schema:"r54.c8fd.source-v5.exact-owner-source-payload-readback-part.v1",artifact:item.artifact,declared_decoded:item.declared_decoded,part_index:partIndex,part_count:partCount,offset,bytes:size,sha256:B.sha256(bytes),expected_version:item.expected_version,whole_file_info:partIndex===0?item.whole_file_info:null,whole_file_info_after:after,raw_complete_read_calls:calls};
 const raw=E(p),envelope=await up(raw,key+":Git"),out={offset,bytes:size,sha256:p.sha256,envelope};
 store(key,out);
 const progress=load("r54OwnerPartRows:"+index)||[];need(progress.length===partIndex,"ordered persistent part publication");progress.push(out);store("r54OwnerPartRows:"+index,progress);
 for(const c of calls)store("r54OwnerChunk:"+index+":"+c.offset,null);
 return out;
}