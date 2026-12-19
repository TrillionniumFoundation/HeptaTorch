async function replayMainSaved6BoundaryPeer(fetchRaw, identity) {
"use strict";
const pins=[
  {
    "name": "closure",
    "role": "mainSaved6-domain-closure",
    "blob": "386e12965abbac25155e8fa45851590c43c6cfe9",
    "bytes": 659134,
    "sha256": "6e00eac338982bcab8cdf7303210b8ed8b2cf947108bfe44daefdfd0415c641c"
  },
  {
    "name": "followup",
    "blob": "853fe8d509347c57eccdc2cc62041709083cbae0",
    "bytes": 20199,
    "sha256": "36f63d46167c0b023db9c68cd11d6a781acf5cd32a48c8d17b21ff0e553dbf85"
  },
  {
    "name": "handoff",
    "role": "mainSaved6-handoff",
    "blob": "10e2386ee6d34aaa2b579362c00930a264fc72be",
    "bytes": 189148,
    "sha256": "9e09c0cbc4f0718bfff63cc43bd24c1c76d078d246a1a9b9118d9fd571baeac4"
  },
  {
    "name": "audit",
    "blob": "9c98609a5f047886e8b98dc6caf87cb19921b32d",
    "bytes": 168392,
    "sha256": "3286c71e295bc6a671dd63841daf6b7d30ae0b2671437e8e64887820aef6895a"
  },
  {
    "name": "final_three",
    "blob": "320eee7d409f113a123190b1bff5a43d434aaafe",
    "bytes": 11451,
    "sha256": "f230bb498349833b6fd9ad7e0fc2926357b8dbea5ae7e97601af5051c61941d9"
  },
  {
    "name": "seed",
    "blob": "4b08febfc12e1b130d6f69da5546ebd593bfef16",
    "bytes": 69522,
    "sha256": "17e37a48ee86a9c9a52dd5067221368c513285e5bda517be89dc9d2815627d57"
  },
  {
    "name": "seed_tail",
    "blob": "32cad1026933a9f7e88f2122ca498230ae5dd826",
    "bytes": 20030,
    "sha256": "7216f50bd0d364301a70759045fc164a34fc0f1253908e3e29fc63d1e3769ebd"
  },
  {
    "name": "domain_code",
    "blob": "7532c11b5b2fa2cdc266f15df7678215ec50ba96",
    "bytes": 18617,
    "sha256": "dbda1067a2bd9733d7120944dea8d32e78f0dc573588a52c30a5ae761bd14bba"
  },
  {
    "name": "boundary_code",
    "blob": "25d23f9942b95b9262d49cebd05d599533666161",
    "bytes": 20777,
    "sha256": "50b9c416a8408b471603aeb73f51c1bf792bd461c0a4e48c508bbdf447c1eddd"
  }
];
const returned=await Promise.allSettled(pins.map(async p=>{
 const raw=await fetchRaw(p.blob);
 if(typeof raw!=="string"||JSON.stringify(identity(raw))!==JSON.stringify({bytes:p.bytes,sha256:p.sha256}))throw new Error("complete source pin "+p.name);
 return [p.name,raw];
}));
const raws={};
for(let i=0;i<returned.length;i++){const r=returned[i];if(r.status!=="fulfilled")throw new Error("input "+pins[i].name+": "+String(r.reason));raws[r.value[0]]=r.value[1];}
const base=new Function(raws.domain_code+"\nreturn reviewMainSaved6Domain;")()(raws.closure,raws.followup,identity);
const result=new Function(raws.boundary_code+"\nreturn reviewMainSaved6Boundary;")()(raws,base,identity);
const resultRaw=JSON.stringify(result,null,2)+"\n";
const expected={"bytes":633415,"sha256":"e8b7e6bccd611623a4a4e11538df12505d22c465cf987f4f20c9c93211f47691"};
if(JSON.stringify(identity(resultRaw))!==JSON.stringify(expected))throw new Error("complete independent review reproduction");
return {status:"PASS_COMPLETE_1367_LIMITED_SOURCE_REPLAY",checks:result.total_check_count,complete_result:result,complete_result_raw:resultRaw,result_identity:identity(resultRaw),source_only:true};
}
