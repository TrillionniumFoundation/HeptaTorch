const PROGRAM={"path":"continuation/integrated_root_seed_profile_v1/peer-producer-interface-review.js","blob_sha":"d68ca63daa2a9f2883d29148345e2668ab446d56","bytes":20218,"sha256":"206bd881249d374069bfaaa3379af8679dd76b6407221260b18285e6af4420ff"};
const FINDING={"path":"continuation/integrated_root_seed_profile_v1/peer-producer-interface-review.json","blob_sha":"ffaa079b1dfa3149fca1c4559119d68d8c14efe2","bytes":68638,"sha256":"7671e6874159f8ddf5fa81676f206a8b4374c0c07755b21a568d0e67cd1837c2"};
async function runIntegratedRootSeedProducerPeer(IO,H){
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 const raw=await IO.read(PROGRAM);if(!same(H.identity(raw),PROGRAM))throw Error("complete producer peer program identity");
 const result=await Function(raw)()(IO,H);
 const expected=await IO.read(FINDING);if(!same(H.identity(expected),FINDING))throw Error("complete producer peer finding identity");
 if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("complete producer peer replay differs from sealed finding");
 return result;
}
return runIntegratedRootSeedProducerPeer;
