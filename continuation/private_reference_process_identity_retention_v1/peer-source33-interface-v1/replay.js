return async function replayPrivateReferenceRetentionSource33(IO,H) {
const PINS={"review":{"path":"continuation/private_reference_process_identity_retention_v1/peer-source33-interface-v1/review.js","blob_sha":"d06b99352e8f6f90abb7627b89289baec34d3ecc","bytes":16084,"sha256":"c9c25919a702e4de812834d68a2501caa5dba15e401ac715425b0b6e736b9c1c"},"finding":{"path":"continuation/private_reference_process_identity_retention_v1/peer-source33-interface-v1/findings.json","blob_sha":"507685f88ec706ccc04732fa76c7b3107dc49d60","bytes":22216,"sha256":"a8fb612ffc0ea00497c1f961ae50a92f17f7253d461380b602fbe7a125921e75"}};
async function read(p) {
 const r=await IO.read(p),raw=typeof r==="string"?r:r.raw,id=H.identity(raw);
 if(id.blob_sha!==p.blob_sha||id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("whole peer entry source identity "+p.path);
 return raw;
}
const source=await read(PINS.review);
const value=await Function(source)()(IO,H);
const expected=await read(PINS.finding);
if(JSON.stringify(value,null,2)+"\n"!==expected)throw Error("private reference identity retention complete peer differs");
return value;
};
