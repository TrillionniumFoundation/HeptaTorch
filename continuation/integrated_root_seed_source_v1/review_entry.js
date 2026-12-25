const ROOT_SEED_SOURCE_REVIEWER={"path":"continuation/integrated_root_seed_source_v1/review_source.js","blob_sha":"c534fedfaf71b732e65f6c9fb2c2077d141e7c14","bytes":8990,"sha256":"267d4bc1f0c974f60306e9d20cc1a44e55b2bca9e21783b2d25dd3b0d97053da"};
const ROOT_SEED_SOURCE_SEALED_FINDING={"path":"continuation/integrated_root_seed_source_v1/complete-source-review.json","blob_sha":"21817d897e26bdce4b18cf2f95650e19727e5d3d","bytes":34301,"sha256":"684ce60d2457c4611dac8f49eb6d9719d0ec732a5f1d8d4518370566f340560f"};
async function runIntegratedRootSeedSourceEntry(IO,H){
 const sameId=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const raw=await IO.read(ROOT_SEED_SOURCE_REVIEWER);
 if(!sameId(H.identity(raw),ROOT_SEED_SOURCE_REVIEWER))throw Error("complete reviewer identity");
 const result=await Function(raw)()(IO,H);
 const expected=await IO.read(ROOT_SEED_SOURCE_SEALED_FINDING);
 if(!sameId(H.identity(expected),ROOT_SEED_SOURCE_SEALED_FINDING))throw Error("complete sealed finding identity");
 if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("complete source replay differs from sealed finding");
 return result;
}
return runIntegratedRootSeedSourceEntry;
