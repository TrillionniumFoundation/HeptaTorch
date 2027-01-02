async function verifyCapacity39Archive(){
 const C=eval(load("source:codec:raw")),read=eval("("+load("source:read")+")"),started=Date.now();
 C.need(C.pin(C.bytes(load("source:codec:raw"))).git_blob_sha==="d2dd84900261f56e6dd55baf6fe06d48b6966860","fixed whole decoder");
 await read("082f598b2ee8919d13a9928ade879acc853c3b70");
 const iraw=load("source:blob:082f598b2ee8919d13a9928ade879acc853c3b70"),index=JSON.parse(iraw);
 C.need(index.member_count===147&&index.expanded_bytes===42286858&&index.parts.length===39,"fixed complete population");
 C.need(index.ZIP.bytes===7484267&&index.ZIP.sha256==="bf156bbc1a87be6be7c4d91a4f7665eaf3103db3e8c8aeef76c6f70812060228","whole original ZIP identity");
 const bytes=new Uint8Array(index.ZIP.bytes);let offset=0;const partRows=[];
 for(let at=0;at<index.parts.length;at+=6){
  const rr=await Promise.allSettled(index.parts.slice(at,at+6).map(async p=>{
   const found=await read(p.encoded.git_blob_sha),raw=load("source:blob:"+p.encoded.git_blob_sha);
   C.need(C.bytes(raw).length===p.encoded.bytes&&found.sha256===p.encoded.sha256,"whole encoded original Git part");
   C.need(raw.endsWith("\n")&&!raw.slice(0,-1).includes("\n"),"single canonical encoded line");
   const decoded=C.b64(raw.slice(0,-1)),pin=C.pin(decoded);
   C.need(Object.entries(pin).every(([k,v])=>p.decoded[k]===v),"whole decoded original part");
   store("source:blob:"+p.encoded.git_blob_sha,null);return{p,decoded};
  }));
  for(const r of rr){if(r.status==="rejected")throw r.reason;const{p,decoded}=r.value;C.need(p.offset===offset,"contiguous original pieces");bytes.set(decoded,offset);offset+=decoded.length;partRows.push({path:p.path,offset:p.offset,encoded:p.encoded,decoded:p.decoded,whole_Git_readback:true});}
  notify({stage:"whole_Git_parts",complete:partRows.length,total:39});
 }
 C.need(offset===bytes.length&&Object.entries(C.pin(bytes)).every(([k,v])=>index.ZIP[k]===v),"whole ZIP inverse");
 const expected=new Map(index.members.map(x=>[x.path,x]));C.need(expected.size===147,"all unique original members");
 const records=C.zip(bytes,{ZIP_members:147,expanded_bytes:42286858},(name,body,row)=>{
  const e=expected.get(name);C.need(e&&row.content.bytes===e.bytes&&row.content.sha256===e.sha256&&row.content.git_blob_sha===e.git_blob_sha,"whole member SHA/Git "+name);
  C.need(row.mode===(0o100000|e.mode)&&row.mode===Number(e.physical_before.st_mode)&&(row.mode&0o7777)===e.mode&&parseInt(row.CRC32,16)===e.crc32,"whole original regular-file type, permission mode and CRC "+name);
  C.need(JSON.stringify(e.physical_before)===JSON.stringify(e.physical_after),"original capture physical equality "+name);
 });
 C.need(records.length===expected.size&&records.every(x=>expected.has(x.path)),"whole complete147 inverse");
 const proof={schema:"heptatorch.capacity39db.complete147-whole-Git-independent-ZIP-readback.v1",status:"PASS_ALL39_PARTS_AND147_COMPLETE_MEMBERS",INDEX:C.pin(C.bytes(iraw)),ZIP:C.pin(bytes),part_count:39,member_count:147,expanded_bytes:42286858,parts:partRows,members:records,all_original_member_bytes_SHA_Git_CRC_mode_equal:true,whole_local_and_central_headers_checked:true,all_raw_DEFLATE_EOF:true,whole_source113_and_client16_preserved_from_frozen_index:true,original_SOURCE_not_repeated:true,native_or_HIA_execution:false,original_physical_claimed_in_restoration:false,decoder_git:"d2dd84900261f56e6dd55baf6fe06d48b6966860",elapsed_seconds:(Date.now()-started)/1000};
 return proof;
}