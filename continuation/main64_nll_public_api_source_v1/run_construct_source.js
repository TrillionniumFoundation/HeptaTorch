async function runNllPublicApiSourceConstruction(IO,H,hooks) {
 "use strict";
 hooks=hooks||{};
 const INPUT={"path":"continuation/main64_nll_public_api_source_v1/construction-input.json","blob_sha":"fab61f2b8d949c40ff24c248dfeb03f477489cc6","bytes":111450,"sha256":"7bcf05464af37598648f88b63968cd9079cf6bb54f22639d1f9e253ae1c1033d"},GENERATOR={"path":"continuation/main64_nll_public_api_source_v1/construct_source.js","blob_sha":"cfb372097aeb81d10738339c9f2e7c79777be59d","bytes":40050,"sha256":"25d7fc5f5f4e0843222cddbcd3096a6543d8aeffb3d78c0814780f8f233674d8"};
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 async function read(p){const raw=await IO.read(p);if(!same(H.identity(raw),p))throw Error("whole fixed driver input "+p.path);return raw;}
 const inputRaw=await read(INPUT),I=JSON.parse(inputRaw);
 const generatorRaw=await read(GENERATOR),parserRaw=await read(I.authorities.parser),graphRaw=await read(I.authorities.graph_and_domain);
 const F=Function(parserRaw+";return {parseCompleteHIA};")();
 const G=Function(graphRaw+";return createSharedUASourceIntegration;")()(H,F,null);
 const K=Function(generatorRaw+";return createNllPublicApiSourceConstruction;")()(H,F,G);
 const state=await K.prepare(IO,I);
 if(hooks.prepared)await hooks.prepared(state);
 for(let index=0;index<64;index++){const row=await K.inspectUnit(IO,state,index);if(hooks.unit)await hooks.unit(row,state.checks);}
 const result=await K.finish(IO,state);
 if(hooks.finished)await hooks.finished(result);
 return result;
}
