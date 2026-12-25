return async function(IO,H){
"use strict";
const reviewer={"path":"continuation/f32_capacity_three_local_components_v1/review_components.js","blob_sha":"c4ab1c81381401282e9ecc8cd54344e4049c2b53","bytes":25749,"sha256":"7608768176a5ff8f230efb28dc46ca0a2a8f77d5c4db4d3da7c83af4e69bc8fb"},input={"path":"continuation/f32_capacity_three_local_components_v1/input.json","blob_sha":"64bab1f2ff05796b4fb4c6f401f327512c7739e1","bytes":31762,"sha256":"cb12082ffcdc039e0d05af4cf57540ad0ab50ac0cbd8c3055f4ccee7966486b6"},finding={"path":"continuation/f32_capacity_three_local_components_v1/findings.json","blob_sha":"8372b8eb09b6d53cb8f60e67c99520ad221c47ee","bytes":220566,"sha256":"ef57c7db24149e5688c0487d282f49a7c77b207d6bd3a8c1819141471d05716b"};
function check(raw,p){const q=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(q[k]!==p[k])throw Error("complete three-component entry identity: "+k);}
const raw=await IO.read(reviewer);check(raw,reviewer);
const run=Function(raw+";return reviewThreeLocalComponents")();
const result=await run(IO,H,input);
const sealed=await IO.read(finding);check(sealed,finding);
if(JSON.stringify(result,null,2)+"\n"!==sealed)throw Error("complete local finding replay differs");
return result;
};
