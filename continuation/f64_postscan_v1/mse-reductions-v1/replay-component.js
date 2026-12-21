"use strict";
function createMseReductionComponentReplay(U) {
 async function run(input,readWhole,capture) {
  if(typeof capture!=="function")throw Error("complete return capture required");
  async function read(pin){const raw=await readWhole(pin);const actual=U.identity(raw);if(actual.blob_sha!==pin.blob_sha||actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("whole fixed source identity");return raw;}
  const componentRaw=await read(input.component),component=JSON.parse(componentRaw);
  const hia=await read(input.HIA),source=await read(input.SSA);
  const bodies=Object.fromEntries(component.replacements.map(r=>[r.name,r.complete_after]).concat(component.additions.map(r=>[r.name,r.complete_body])));
  if(Object.values(bodies).join("\n")!==hia)throw Error("complete HIA body corpus");
  const headers=Object.fromEntries(component.complete_direct_providers.map(r=>[r.name,r.ABI]));
  const reviewer=new Function(source+";return createF64ViewCloneSSAReviewer;")()(U);
  const result=reviewer.run(bodies,headers),raw=JSON.stringify(result)+"\n";capture("complete-original-result",raw);
  const actual=U.identity(raw),wanted=input.expected_result;
  if(actual.blob_sha!==wanted.blob_sha||actual.bytes!==wanted.bytes||actual.sha256!==wanted.sha256)throw Error("complete finite SSA result identity");
  const expected=await read(wanted);if(expected!==raw)throw Error("complete original result bytes");
  return result;
 }
 return{run};
}
