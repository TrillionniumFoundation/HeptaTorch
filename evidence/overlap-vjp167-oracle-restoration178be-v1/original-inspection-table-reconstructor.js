(function reconstruct(plan,carrierTexts,codec,u){
 function need(v,m){if(!v)throw Error(m);}
 const bodies={},rows=[];
 for(const record of plan){
  const carrier=record.carrier,encoded=carrierTexts[carrier.encoded_git.git_blob_sha1],encodedPin=u.pin(encoded);
  need(encodedPin.bytes===carrier.encoded_git.bytes&&encodedPin.sha256===carrier.encoded_git.sha256&&encodedPin.git_blob_sha1===carrier.encoded_git.git_blob_sha1,"whole actual compressed Git carrier");
  const zipped=codec.base64(encoded);
  need(zipped.length===carrier.compressed_bytes&&u.sha256(Array.from(zipped))===carrier.compressed_sha256,"full compressed identity");
  const decoded=codec.inflateZlib(zipped,carrier.original.bytes),before=codec.ascii(decoded.bytes),beforePin=u.pin(before);
  need(beforePin.bytes===carrier.original.bytes&&beforePin.sha256===carrier.original.sha256,"entire original1453e raw table");
  let after=before;
  for(const change of record.changes){need(after.split(change.before).length-1===change.count,"unique original table text");after=after.split(change.before).join(change.after);}
  let inverse=after;
  for(const change of [...record.changes].reverse()){need(inverse.split(change.after).length-1===change.count,"unique inverse table text");inverse=inverse.split(change.after).join(change.before);}
  need(inverse===before,"entire original table inverse");
  const currentPin=u.pin(after);need(currentPin.bytes===record.whole.bytes&&currentPin.sha256===record.whole.sha256&&currentPin.git_blob_sha1===record.whole.git_blob_sha1,"current complete table physical whole identity");
  bodies[record.name]=after;rows.push({name:record.name,original:beforePin,current:currentPin,deflate_blocks:decoded.blocks,adler32:decoded.adler32});
 }
 return{bodies,rows};
})
