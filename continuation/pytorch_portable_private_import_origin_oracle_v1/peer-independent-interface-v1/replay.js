return async function replayIndependentPrivateOriginInterface(IO,H){
  const reviewer={"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/peer-independent-interface-v1/review.js","blob_sha":"2322ee2f8b5d7a92f8d9a826cc91531f7d233fa8","bytes":38940,"sha256":"c4b13daef1921e1691b2039484b6e917daa424884cc603148b752ef08d7f21a2"};
  const sealed={"path":"continuation/pytorch_portable_private_import_origin_oracle_v1/peer-independent-interface-v1/findings.json","blob_sha":"05af070988d7f1b25aa5b0bf6bd85aade5c45bfb","bytes":79966,"sha256":"5e5cba85784f5f9cb0fa41d13bd0c50a11e988cef00e91babd5b8bd2709d61df"};
  function identity(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function same(a,b){return a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
  const program=await IO.read(reviewer);
  if(!same(H.identity(program),identity(reviewer)))throw new Error('whole fixed independent reviewer');
  const result=await Function(program)()(IO,H);
  const encoded=JSON.stringify(result,null,2)+'\n';
  const expected=await IO.read(sealed);
  if(!same(H.identity(expected),identity(sealed))||encoded!==expected)throw new Error('complete independent findings differ from sealed original');
  return result;
};
