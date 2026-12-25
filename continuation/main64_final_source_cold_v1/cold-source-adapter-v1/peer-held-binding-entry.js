return async function replayActualFinalQPeer(IO,H) {
  const reviewer = {"path":"continuation/main64_final_source_cold_v1/cold-source-adapter-v1/peer-held-binding-review.js","blob_sha":"fd4408ba37da847ad9c8b78a78b7874bdf0b86c9","bytes":39592,"sha256":"51655c328b32f256ad51423b7bae2362099b2eba091a8cdc01c679c9c7458c43"};
  const finding = {"path":"continuation/main64_final_source_cold_v1/cold-source-adapter-v1/peer-held-binding-review.json","blob_sha":"b339201516e9154f92e0c22da2ae74979f75b618","bytes":21763,"sha256":"60ea9ca4c8314c6ab8b4e50784a019097f51d58f31632c4b9f018b45dd12fdab"};
  function identityMatches(raw,pin) { const got=H.identity(raw); return got.blob_sha===pin.blob_sha && got.bytes===pin.bytes && got.sha256===pin.sha256; }
  const source=await IO.read(reviewer);
  if(!identityMatches(source,reviewer)) throw new Error('whole fixed peer reviewer identity');
  const value=await Function(source)()(IO,H);
  const saved=await IO.read(finding);
  if(!identityMatches(saved,finding) || JSON.stringify(value,null,2)+'\n'!==saved) throw new Error('entire deterministic final Q peer finding differs');
  return value;
}
