async function receiveOriginal94File(row,records,R,I,U,freeze,base){
 const need=(v,label)=>{if(!v)throw Error("Original94 "+row.ordinal+": "+label);};
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 need(Number.isSafeInteger(row.ordinal)&&row.ordinal>=0&&row.ordinal<117,"file ordinal");
 need(row.byte_encoding==="raw"&&row.complete_original_bytes_preserved===true,"raw whole original file");
 need(row.parts.length===row.part_count&&row.part_count>=1,"all original parts");
 const whole=new Uint8Array(row.identity.bytes),parts=[];let cursor=0,encoded=0,chunks=0;
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 const b64=bytes=>{let out="";for(let i=0;i<bytes.length;i+=3){const n=(bytes[i]<<16)|((bytes[i+1]??0)<<8)|(bytes[i+2]??0);out+=alphabet[(n>>>18)&63]+alphabet[(n>>>12)&63]+(i+1<bytes.length?alphabet[(n>>>6)&63]:"=")+(i+2<bytes.length?alphabet[n&63]:"=");}return out;};
 for(let i=0;i<row.parts.length;i++){
  const p=row.parts[i];
  need(p.index===i&&p.start===cursor&&p.end===p.start+p.identity.bytes&&p.identity.bytes<=900000,"contiguous original bounded part");
  const d=R.decodeChunks(records,p.member,"original94-complete-byte-part",p.identity,{chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304});
  need(same(d.proof.compressed_identity,p.compressed_identity)&&d.chunks.length===p.chunk_count,"complete compressed and chunk metadata match export inventory");
  const observedEncoded=d.chunks.reduce((n,x)=>n+x.value.encoded.length,0);
  need(observedEncoded===p.encoded_characters&&observedEncoded===4*Math.ceil(p.compressed_identity.bytes/3),"exact encoded extent");
  whole.set(d.bytes,cursor);cursor=p.end;encoded+=observedEncoded;chunks+=d.chunks.length;
  let format="strict-utf8",raw;
  try{raw=U.decode(d.bytes);need(same(I.identity(raw),p.identity),"strict UTF8 roundtrip");}
  catch(e){format="base64-original-bytes";raw=JSON.stringify({schema:"heptatorch.complete-original-byte-part.v1",original_member:p.member,original_identity:p.identity,encoding:"base64",complete_original_bytes:b64(d.bytes)},null,2)+"\n";}
  const path=base+"/files/"+String(row.ordinal).padStart(4,"0")+"/part-"+String(i).padStart(4,"0")+(format==="strict-utf8"?".txt":".base64.json");
  const frozen=await freeze(path,raw,"original94CompleteOriginalsV1");
  parts.push({index:i,start:p.start,end:p.end,original_member:p.member,original_identity:p.identity,storage_encoding:format,stored:frozen,transport:d.proof,encoded_characters:observedEncoded});
 }
 need(cursor===row.identity.bytes,"complete whole original EOF");
 const actual={bytes:whole.length,sha256:I.digest(whole)};need(same(actual,row.identity),"complete whole original SHA256");
 return {ordinal:row.ordinal,original_path:row.path,complete_original_identity:actual,producer_original_physical:row.physical,part_count:parts.length,parts,encoded_characters:encoded,chunks,complete_original_file_received:true,whole_SHA256_verified:true,original_bytes_changed:false,archived_code_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}