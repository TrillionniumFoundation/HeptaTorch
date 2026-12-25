(async function replayFunctionalAdapterInterfacePeer(IO,H) {
  const program = {
  "path": "continuation/integrated_root_seed_profile_v1/peer-functional-adapter-interface-review.js",
  "blob_sha": "e95b9b56cee54d6e35eac79643c6f9e4c40f01f1",
  "bytes": 27454,
  "sha256": "503de21a6490ecd2a6bcb6bbfd21bbc59a163eb8d9133cdadfb2e0103ce2d0a4"
};
  const finding = {
  "path": "continuation/integrated_root_seed_profile_v1/peer-functional-adapter-interface-review.json",
  "blob_sha": "97c263589c4ca54fc31e650ec1959e69ac9ecba2",
  "bytes": 187845,
  "sha256": "d531256998becf58261be8b76ef67bd5d1ae10a15e7802496b55a10c4b8517a4"
};
  const source = await IO.read(program);
  const recorded = await IO.read(finding);
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const pin3 = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  if (!same(H.identity(source),pin3(program)) || !same(H.identity(recorded),pin3(finding))) throw new Error('whole fixed peer program and finding');
  const observed = await Function('return '+source)()(IO,H);
  const complete = JSON.stringify(observed,null,2)+'\n';
  if (complete !== recorded) throw new Error('complete independent interface finding replay differs');
  return {status:'PASS_COMPLETE_PEER_REPLAY',program,finding,checks:observed.checks_passed,whole_read_scope:observed.whole_read_scope};
})
