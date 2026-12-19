async function replayMain3777SourcePreflightPeer(fetchBlob,U){
"use strict";
if(typeof fetchBlob!=="function"||typeof U?.identity!=="function")throw Error("complete raw Git reader and identity required");
async function read(p){const raw=await fetchBlob(p.blob);if(typeof raw!=="string")throw Error("fetchBlob must return the complete raw string");const actual=U.identity(raw);if(actual.bytes!==p.bytes||actual.sha256!==p.sha256)throw Error("complete input identity mismatch: "+p.blob);return raw;}
const index=JSON.parse(await read({blob:"39b360fa934cb1c8dd6d22a0ea593ee18854c4af",bytes:1795,sha256:"471a82495e6355882f98dbd51488e9339b04c9bc6eee02aaba68837fbc9f1637"}));
const entries=[...Object.entries(index.inputs),["reviewer",index.reviewer],["expected",index.expected_report]];
const settled=await Promise.allSettled(entries.map(async([key,p])=>[key,await read(p)])),raw={};
for(const s of settled){if(s.status!=="fulfilled")throw s.reason;raw[s.value[0]]=s.value[1];}
const input={manifest:raw.manifest,verify:raw.verify,workflow:raw.workflow,sourcePackage:JSON.parse(raw.sourcePackage),plan:JSON.parse(raw.plan),initialFailure:index.initial_reviewer_failure};
const review=new Function("return ("+raw.reviewer+");")(),result=review(input,U),complete=JSON.stringify(result,null,2)+"\n";
if(complete!==raw.expected)throw Error("full replay report differs");
return result;
}