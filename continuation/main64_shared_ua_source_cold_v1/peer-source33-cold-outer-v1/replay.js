return async function replaySharedUAColdOuterPeer(IO,H) {
  const reviewer = {"path":"continuation/main64_shared_ua_source_cold_v1/peer-source33-cold-outer-v1/review.js","blob_sha":"5818d9a2c9b9d01af05307090ca6a18c6c246397","bytes":61427,"sha256":"011451e63c723862e1a73e0954322e47bb9f352eb8909b934d3f5ce83c03df08"};
  const finding = {"path":"continuation/main64_shared_ua_source_cold_v1/peer-source33-cold-outer-v1/findings.json","blob_sha":"bf2067ab7ceae9d02165ff4cdc7a3fd02d913f10","bytes":148726,"sha256":"4ca954c769ce0928511e470fe4b3236d4fe5e5be73ee73160af4065f97b25a6b"};
  function verify(raw,pin) {
    const actual=H.identity(raw);
    if(actual.blob_sha!==pin.blob_sha||actual.bytes!==pin.bytes||actual.sha256!==pin.sha256) throw new Error('complete independent Q/outer peer identity mismatch: '+pin.path);
  }
  const raw=await IO.read(reviewer); verify(raw,reviewer);
  const sealed=await IO.read(finding); verify(sealed,finding);
  const review=Function(raw+';return reviewSharedUAColdOuterInterface')();
  const result=await review(IO,H);
  if(JSON.stringify(result,null,2)+'\n'!==sealed) throw new Error('entire independent Q/outer peer finding differs');
  return result;
};
