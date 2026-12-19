function createMain3908Original48MetadataFileReceiver(U,utf8,codec,intake){
 const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 async function receiveOne(file,records,io){
  io.startFile(file);
  const received=await intake.receiveFile(records,file,io),parts=[];
  for(const p of received.complete_parts){
   const encoded=io.readCapturedPart(file.path,p.index);
   const bytes=codec.decodeBase64(encoded);
   if(!same(U.identity(bytes),p.raw_identity))throw Error("complete original metadata part readback "+file.path+"/"+p.index);
   parts.push(bytes);
  }
  const whole=new Uint8Array(file.complete_identity.bytes);let at=0;
  for(const part of parts){whole.set(part,at);at+=part.length;}
  if(at!==whole.length||!same(U.identity(whole),file.complete_identity))throw Error("entire original metadata bytes "+file.path);
  const raw=utf8.decode(whole);
  if(!same(U.identity(raw),file.complete_identity))throw Error("lossless whole UTF8 metadata "+file.path);
  const pin=await io.publish(raw,"original-metadata/"+file.path);
  const result={...received,whole_original_UTF8_blob:pin};
  io.captureWhole(file.path,raw,result);
  return result;
 }
 return Object.freeze({receiveOne});
}
