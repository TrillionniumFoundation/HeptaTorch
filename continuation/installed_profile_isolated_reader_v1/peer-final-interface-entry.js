return (async function replayInstalledProfileInterfacePeer(IO,H) {
  const reviewer={"path":"continuation/installed_profile_isolated_reader_v1/peer-final-interface-review.js","blob_sha":"115446a8f5a9721e989a997f7ff5aa366abb0a82","bytes":32095,"sha256":"db75078fe6178f8608e06e57b64f90d321bd8f7f4a4b27a01fc912cf0f0e8573"};
  const finding={"path":"continuation/installed_profile_isolated_reader_v1/peer-final-interface-review.json","blob_sha":"9470d0dc5a47ade7329cf12b7923f471c874d416","bytes":79333,"sha256":"1248a4a9bae202e1f8b413435163e16acaf02819252b7b07f0047be023079956"};
  const raw=await IO.read(reviewer);
  const actual=H.identity(raw);
  for(const k of ["blob_sha","bytes","sha256"]) if(actual[k]!==reviewer[k]) throw Error("whole peer reviewer identity");
  const value=await Function(raw)()(IO,H);
  const encoded=JSON.stringify(value,null,2)+"\n";
  const sealed=await IO.read(finding);
  if(encoded!==sealed) throw Error("complete peer result differs from sealed observation");
  for(const k of ["blob_sha","bytes","sha256"]) if(H.identity(encoded)[k]!==finding[k]) throw Error("whole peer finding identity");
  return value;
});
