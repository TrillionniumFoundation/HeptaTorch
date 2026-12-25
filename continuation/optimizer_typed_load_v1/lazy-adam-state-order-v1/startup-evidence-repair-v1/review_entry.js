return async function runLegacyAdamStartupReview(IO,H){
const program={"path":"continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/startup-evidence-repair-v1/review_startup_repair.js","blob_sha":"31a5a05a318956f6ca03c4bc65be53a5f71eca0e","bytes":15906,"sha256":"738431a04a09be3915ce8ec92d4acbfcab689d4488df19a19e42254bef8fa9e0"};
const expected={"path":"continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/startup-evidence-repair-v1/complete-static-review.json","blob_sha":"21467a7056fa36438e58c1385b916f56d10962e1","bytes":127340,"sha256":"006f6728d6b783a5b1cb4113bfd71ae59441890f0d090a69374c297a2411de14"};
const a=await IO.read(program),raw=typeof a==='string'?a:a.raw;
const id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const same=(a,b)=>Object.keys(a).sort().join(',')===Object.keys(b).sort().join(',')&&Object.keys(a).every(k=>a[k]===b[k]);
if(!same(H.identity(raw),id(program)))throw Error('entire reviewer identity');
const result=await Function('return '+raw)()(IO,H);
const b=await IO.read(expected),sealed=typeof b==='string'?b:b.raw;
if(!same(H.identity(sealed),id(expected)))throw Error('entire sealed finding identity');
if(JSON.stringify(result,null,2)+'\n'!==sealed)throw Error('complete static review exact serialization differs');
return result;
};
