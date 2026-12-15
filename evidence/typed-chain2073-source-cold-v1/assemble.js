(function assembleTypedChain2073(master, blobTexts, h) {
 const need=(x,m)=>{if(!x)throw Error(m)};
 const pin=t=>{const b=h.utf8(t);return {bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)}};
 const unpack=t=>{
  let offset=0,whole="";
  for(let i=0;i<t.parts.length;i++){
   const p=t.parts[i];need(p.number===i && p.offset===offset,"ordered contiguous UTF8 part");
   const body=blobTexts[p.actual_git];need(typeof body==="string","complete actual blob "+p.actual_git);
   const actual=pin(body);need(actual.bytes===p.bytes && actual.sha256===p.sha256 && actual.git_blob_sha1===p.actual_git && p.git_blob_sha1===p.actual_git && p.full_readback===true,"full part identity");
   whole+=body;offset+=p.bytes;
  }
  const actual=pin(whole);need(offset===t.bytes&&actual.bytes===t.bytes&&actual.sha256===t.sha256&&actual.git_blob_sha1===t.git_blob_sha1,"whole complete transport identity");
  return {text:whole,value:JSON.parse(whole)};
 };
 need(master.schema==="heptatorch.typed-chain2073.formal-source-dual-cold.master.v1","fixed master schema");
 const review=unpack(master.complete_review),sdk=unpack(master.current_endpoint_SDK);
 need(review.value.schema==="heptatorch.typed-chain2073.formal-source-dual-cold.complete-review.v1","whole review schema");
 need(review.value.current_parent_endpoint_check.status==="PASS_ALL23_EXISTING_CURRENT_ENDPOINTS" &&
      sdk.value.result.status==="PASS_ALL23_EXISTING_CURRENT_ENDPOINTS","all existing current endpoints");
 need(JSON.stringify(sdk.value.result)===JSON.stringify(review.value.current_parent_endpoint_check),"same complete current endpoint result");
 for(const [path,record] of Object.entries(review.value.inputs.new_files)){
  const expected=master.new_publication_files.find(x=>x.path===path);
  need(expected&&expected.sha===record.actual_git&&expected.bytes===record.bytes&&expected.sha256===record.sha256,"every new publication endpoint");
 }
 const checker=blobTexts[master.static_checker.actual_git]||review.value.static_checker.text;
 const checkPin=pin(checker);need(checkPin.bytes===master.static_checker.bytes&&checkPin.sha256===master.static_checker.sha256&&checkPin.git_blob_sha1===master.static_checker.actual_git,"complete frozen checker");
 const result=eval(checker)(review.value.inputs,h);
 need(JSON.stringify(result)===JSON.stringify(review.value.static_checker.result),"whole static result reproduced exactly");
 return {review:review.value,current_endpoint_SDK:sdk.value,result};
})