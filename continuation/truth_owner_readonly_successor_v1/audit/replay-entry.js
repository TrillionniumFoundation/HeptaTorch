async function replayTruthReadonly(H,IO) {
 const verifier={"path":"continuation/truth_owner_readonly_successor_v1/audit/review.js","blob_sha":"67af845d094b57f045f6373adbcb6e2fc4385c83","bytes":18957,"sha256":"756f5ec5b1f170b15d67cb804d4f606429f52f16ee52994bda1c9ba431df1e0c"};
 const input={"path":"continuation/truth_owner_readonly_successor_v1/audit/review-input.json","blob_sha":"05ec5c0f48e650b1c020767fb35277b247d2658d","bytes":1807,"sha256":"8fc07cc39017c31d46c3481c53559f7ca7bd375c241169ed65e404fc937ee2f5"};
 const finding={"path":"continuation/truth_owner_readonly_successor_v1/audit/complete-construction-review.json","blob_sha":"e6157a6a83a03d6c964d82e724b5d3b41a9da9f1","bytes":137025,"sha256":"f2b32d8b122fbcc02218dfaa6c3a7419b5344c1f3cb31030c34eafdbfc7b0285"};
 const code=await IO.read(verifier);
 const actual=await Function(code+";return reviewTruthReadonly")()(H,IO,input);
 const raw=JSON.stringify(actual,null,2)+"\n";
 if(raw!==await IO.read(finding)||JSON.stringify(H.identity(raw))!==JSON.stringify({blob_sha:finding.blob_sha,bytes:finding.bytes,sha256:finding.sha256}))throw Error("whole sealed construction finding differs");
 return actual;
}
