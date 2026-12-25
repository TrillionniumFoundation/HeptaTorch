return async function replaySource33EncodingInterfacePeer(IO,H){
 const reviewer={"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/peer-source33-encoding-interface-review.js","blob_sha":"4c78a07d1fe7fbaba698040af11b11583e4a242d","bytes":17781,"sha256":"b3378fbf60f8a5d0b305b672d1964b2b2220c52785fbbc1e2a0ea36232d99b53"};
 const sealed={"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/peer-source33-encoding-interface-review.json","blob_sha":"2396feadc508d2b07905362a5e53242fd4d1d083","bytes":43956,"sha256":"3e197adae9e97dcf42cdaf3f106c19a41b2643096b6ec6344b917da8f8e0ad0c"};
 async function whole(p){
  const v=await IO.read(p),raw=typeof v==="string"?v:v.raw,id=H.identity(raw);
  if(id.blob_sha!==p.blob_sha||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("whole fixed encoding interface peer identity");
  return raw;
 }
 const raw=await whole(reviewer),expected=await whole(sealed);
 const observed=await Function(raw)()(IO,H);
 if(JSON.stringify(observed,null,2)+"\n"!==expected)throw Error("complete encoding interface peer differs");
 return observed;
};
