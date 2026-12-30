function verifyFailedArchiveBatch(state,remainderRaw,mcpRaw,transportRaw,B,D,A,E){
 const need=(x,m)=>{if(!x)throw Error(m);},pinEq=(x,y)=>x.bytes===y.bytes&&x.sha256===y.sha256;
 const root="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-matching-timeout-complete-archive-v1";
 need(pinEq(B.pin(transportRaw),{bytes:1043567,sha256:"4f4a91936f8483eecb01c12993da595d41c7aa91abd81df86418c7e83b66820e"}),"complete frozen transport");
 const t=JSON.parse(transportRaw),total=t.payload.bytes;
 need(Number.isSafeInteger(state.next_page)&&state.next_page>=0&&state.next_page<t.pages.length&&Number.isSafeInteger(state.next_part)&&state.next_part>=0&&state.next_part<t.parts.length,"bounded nonterminal cursor");
 need(state.decoded_bytes===Math.min(total,state.next_page*46080)&&state.remainder_offset===state.next_part*524288,"complete cursor geometry");
 let tail=new Uint8Array(0);
 if(remainderRaw!==null){
  const r=JSON.parse(remainderRaw);need(r.schema==="r54.failed-native.transport.remainder.v1"&&r.offset===state.remainder_offset&&r.next_page===state.next_page,"bound remainder metadata");
  tail=D(r.data_base64);need(A(tail)===r.data_base64&&pinEq({bytes:tail.length,sha256:B.sha256(tail)},r.decoded),"complete canonical remainder");
 }
 need(tail.length===state.decoded_bytes-state.remainder_offset&&tail.length<524288,"strict one-part memory bound");
 const m=JSON.parse(mcpRaw),count=Math.min(4,t.pages.length-state.next_page);
 need(m.encoding==="utf-8"&&m.snapshot_scope==="independent_file"&&m.atomic_snapshot===false&&m.truncated===false&&Array.isArray(m.files)&&m.files.length===count,"complete bounded independent-file response");
 const decoded=[],receipts=[];
 let add=0;
 for(let j=0;j<count;j++){
  const i=state.next_page+j,r=t.pages[i],f=m.files[j];
  need(Object.keys(f).sort().join(",")==="eof,path,sha256,size,text,version","exact file response fields");
  need(f.path===root+"/"+r.name&&f.eof===true&&f.size===r.bytes&&f.sha256===r.sha256&&typeof f.text==="string"&&typeof f.version==="string"&&f.version.length>0,"exact whole file and version");
  need(pinEq(B.pin(f.text),r),"whole page bytes");
  const b=D(f.text);need(A(b)===f.text&&pinEq({bytes:b.length,sha256:B.sha256(b)},r.decoded),"exact canonical decoded page");
  need(r.offset===state.decoded_bytes+add,"ordered complete page offsets");
  decoded.push(b);add+=b.length;receipts.push({index:i,path:f.path,version:f.version,encoded:{bytes:r.bytes,sha256:r.sha256},decoded:r.decoded,offset:r.offset});
 }
 const joined=new Uint8Array(tail.length+add);joined.set(tail);let at=tail.length;
 for(const b of decoded){joined.set(b,at);at+=b.length;}
 need(joined.length<524288+4*46080,"bounded current-part plus one-batch allocation");
 let used=0,partIndex=state.next_part,offset=state.remainder_offset;const parts=[];
 while(partIndex<t.parts.length){
  const r=t.parts[partIndex],n=r.decoded.bytes;if(joined.length-used<n)break;
  const b=joined.slice(used,used+n),chunk={bytes:b.length,sha256:B.sha256(b)};
  need(pinEq(chunk,r.decoded)&&r.offset===offset,"complete original part bytes");
  const raw=E({schema:"r54.c8fd.original3043.matching-timeout-whole-archive.v1.exact-part",encoding:"base64",index:partIndex,offset,whole:{bytes:total,sha256:t.payload.sha256},chunk,data_base64:A(b)});
  need(pinEq(B.pin(raw),r),"exact entire original part envelope");
  parts.push({name:r.name,index:partIndex,offset,decoded:chunk,raw,pin:B.pin(raw)});
  used+=n;offset+=n;partIndex++;
 }
 const rest=joined.slice(used),nextPage=state.next_page+count,end=state.decoded_bytes+add;
 need(rest.length<524288&&end===offset+rest.length,"complete retained tail");
 const remainder=rest.length?E({schema:"r54.failed-native.transport.remainder.v1",offset,next_page:nextPage,decoded:{bytes:rest.length,sha256:B.sha256(rest)},data_base64:A(rest)}):null;
 if(nextPage===t.pages.length)need(partIndex===t.parts.length&&rest.length===0&&end===total,"complete final page/part coverage");
 return {state:{next_page:nextPage,next_part:partIndex,decoded_bytes:end,remainder_offset:offset},remainder,parts,page_receipts:receipts,raw_mcp:B.pin(mcpRaw),transport:B.pin(transportRaw),whole_payload_hash_recomputed:false};
}