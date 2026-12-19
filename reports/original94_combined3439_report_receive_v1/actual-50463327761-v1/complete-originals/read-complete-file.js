async function loadOriginal94CompleteFile(receiptRaw,expectedReceipt,originalPath,readBlob,U){
 const need=(v,m)=>{if(!v)throw Error("Original94 whole-file reader: "+m);},same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 need(same(U.identity(receiptRaw),expectedReceipt),"whole fixed receipt bytes");
 const receipt=JSON.parse(receiptRaw);need(receipt.schema==="heptatorch.original94.complete-originals.receipt.v1"&&receipt.complete===true&&receipt.files.length===117,"all117 complete receipt rows");
 const candidates=receipt.files.filter(r=>r.original_path===originalPath);need(candidates.length===1,"one exact original path");const f=candidates[0];
 need(f.complete_original_file_received&&f.whole_SHA256_verified&&f.parts.length===f.part_count,"complete original file admission");
 const rawParts=[],readbacks=[];let cursor=0;
 for(let offset=0;offset<f.parts.length;offset+=8){
  const rows=f.parts.slice(offset,offset+8),got=await Promise.allSettled(rows.map(async p=>{
   need(p.storage_encoding==="strict-utf8","exact original UTF8 part format");
   const raw=await readBlob(p.stored.blob);need(typeof raw==="string"&&same(U.identity(raw),p.stored)&&same(U.identity(raw),p.original_identity),"whole original stored part SHA256");return raw;
  }));
  for(let n=0;n<rows.length;n++){const p=rows[n];need(got[n].status==="fulfilled","complete original part fetch "+p.index);need(p.index===offset+n&&p.start===cursor&&p.end===cursor+p.original_identity.bytes,"contiguous exact original part range");cursor=p.end;rawParts.push(got[n].value);readbacks.push({index:p.index,...p.stored});}
 }
 const raw=rawParts.join("");need(cursor===f.complete_original_identity.bytes&&same(U.identity(raw),f.complete_original_identity),"entire original file through EOF");
 return{raw,original_path:originalPath,complete_original_identity:f.complete_original_identity,complete_part_readbacks:readbacks,original_bytes_changed:false,archived_code_executed:false};
}