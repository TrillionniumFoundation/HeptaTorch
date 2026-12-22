function createWholeUTF8Custody(H,IO) {
  "use strict";
  const encode=x=>JSON.stringify(x,null,2)+"\n";
  function split(raw,cap=675000) {
    if(typeof raw!=="string")throw Error("complete string required");
    const parts=[];let start=0,bytes=0;
    for(let i=0;i<raw.length;){
      const cp=raw.codePointAt(i),width=cp>65535?2:1;
      if(cp>=0xd800&&cp<=0xdfff)throw Error("unpaired UTF16 surrogate");
      const n=cp<128?1:cp<2048?2:cp<65536?3:4;
      if(bytes+n>cap){parts.push(raw.slice(start,i));start=i;bytes=0;}
      bytes+=n;i+=width;
    }
    if(start<raw.length||!parts.length)parts.push(raw.slice(start));
    return parts;
  }
  async function save(path,raw,role,context={}) {
    const full=H.identity(raw),pieces=split(raw),parts=[],physical=[];let offset=0;
    for(let i=0;i<pieces.length;i++){
      const actualPath=pieces.length===1?path:path+".parts/"+String(i).padStart(4,"0")+".txt";
      const pin=await IO.put(actualPath,pieces[i]);physical.push(pin);
      if(pin.bytes>675000)throw Error("part bound");
      parts.push({ordinal:i,offset_bytes:offset,pin});offset+=pin.bytes;
    }
    const rebuilt=(await Promise.all(parts.map(p=>IO.read(p.pin)))).join("");
    const check=H.identity(rebuilt);
    if(rebuilt!==raw||offset!==full.bytes||["blob_sha","bytes","sha256"].some(k=>check[k]!==full[k]))throw Error("complete UTF8 custody");
    const manifest={schema:"heptatorch.actual-complete-UTF8-parts.v1",role,context,logical_filename:path,logical_identity:full,logical_identity_is_not_a_claim_of_single_physical_blob_creation:pieces.length!==1,part_count:parts.length,parts,truncated:false,whole_ordered_reassembly_verified:true,exact_UTF8_preserved:true};
    const pin=await IO.put(path+".parts-manifest.json",encode(manifest));physical.push(pin);
    return {manifest:pin,value:manifest,all_physical:physical};
  }
  return {split,save};
}