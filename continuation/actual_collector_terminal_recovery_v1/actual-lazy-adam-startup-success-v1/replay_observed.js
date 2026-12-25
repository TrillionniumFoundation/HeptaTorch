return async function replayLazyAdamStartupObserved(IO,H){
 const P={"review":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-lazy-adam-startup-success-v1/review_observed.js","blob_sha":"6872bdbccd38e9856fb354672052b858286f6fe2","bytes":26100,"sha256":"0ddef34b3ca0ca80c30d17a7c6336c7ddbdd0843e327e444f6ce13387a236e88"},"finding":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-lazy-adam-startup-success-v1/complete-observed-findings.json","blob_sha":"a5a8266887b9ada399eab2188ee079377b2445d7","bytes":252761,"sha256":"4c91dfa67c9434a862fbb7af9031bc1c13f7ccea4d2a317b07aea0576cd6ba9b"}};
 const equal=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const r=await IO.read(P.review);if(!equal(H.identity(r),P.review))throw Error("complete actual review identity");
 const f=await IO.read(P.finding);if(!equal(H.identity(f),P.finding))throw Error("complete sealed finding identity");
 const value=await Function(r)()(IO,H);
 const canon=x=>x===null||typeof x!=="object"?x:Array.isArray(x)?x.map(canon):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])]));
 const raw=JSON.stringify(canon(value),null,2)+"\n";
 if(raw!==f||!equal(H.identity(raw),P.finding))throw Error("entire stopped actual observed finding differs");
 return value;
}
