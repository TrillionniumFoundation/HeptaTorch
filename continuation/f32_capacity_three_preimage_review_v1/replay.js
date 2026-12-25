return async function replayThreeCapacityPreimages(IO,H){
 const REVIEW={"path":"continuation/f32_capacity_three_preimage_review_v1/review.js","blob_sha":"c5deb19443eb04d86eafe4afd9be090f3d132f6c","bytes":8581,"sha256":"dc42681002d548e9dec8a5929b5213609e30372a8d73dc04f0546d9b9734eb1e"},FINDING={"path":"continuation/f32_capacity_three_preimage_review_v1/findings.json","blob_sha":"383d1b1c0728fb9b8737d691ba0b3467e717692c","bytes":46063,"sha256":"743ae6f6764a618ae5370eab5cb4cf8b690b75d45aa6344ae6b32f645c8c37e1"};
 const r=await IO.read(REVIEW),raw=typeof r==='string'?r:r.raw;
 const id=H.identity(raw);if(id.blob_sha!==REVIEW.blob_sha||id.bytes!==REVIEW.bytes||id.sha256!==REVIEW.sha256)throw Error('complete source reviewer identity');
 const value=await Function(raw)()(IO,H),sealed=await IO.read(FINDING);
 if(JSON.stringify(value,null,2)+'\n'!==(typeof sealed==='string'?sealed:sealed.raw))throw Error('complete three-capsule location result differs');
 return value;
};
