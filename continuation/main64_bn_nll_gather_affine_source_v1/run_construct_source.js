async function runFourComponentSourceConstruction(IO,H,hooks) {
 "use strict";
 hooks=hooks||{};
 const INPUT={"path":"continuation/main64_bn_nll_gather_affine_source_v1/construction-input.json","blob_sha":"3c3ec82341a0a776141d25aa361f8e07c930f8b4","bytes":93187,"sha256":"dc2924fcef179493aedfa5c9d0e89000f9e0b8ab6134c63a033580d073ce431d"},GENERATOR={"path":"continuation/main64_bn_nll_gather_affine_source_v1/construct_source.js","blob_sha":"e761348ea5b7dcb58e3cfc3f42764f3fc385630b","bytes":31219,"sha256":"efdf12d951d505cf6df49835844e75787cbda24794358bd3722839427f4750bc"};
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function read(p){const raw=await IO.read(p);if(!same(H.identity(raw),p))throw Error("whole fixed driver input "+p.path);return raw;}
 const inputRaw=await read(INPUT),I=JSON.parse(inputRaw);
 const generatorRaw=await read(GENERATOR),parserRaw=await read(I.authorities.parser),graphRaw=await read(I.authorities.graph_and_domain);
 const F=Function(parserRaw+";return {parseCompleteHIA};")();
 const G=Function(graphRaw+";return createSharedUASourceIntegration;")()(H,F,null);
 const K=Function(generatorRaw+";return createFourComponentSourceConstruction;")()(H,F,G);
 const state=await K.prepare(IO,I);
 if(hooks.prepared)await hooks.prepared(state);
 for(let index=0;index<64;index++){const row=await K.inspectUnit(IO,state,index);if(hooks.unit)await hooks.unit(row,state.checks);}
 const result=await K.finish(IO,state);
 if(hooks.finished)await hooks.finished(result);
 return result;
}
