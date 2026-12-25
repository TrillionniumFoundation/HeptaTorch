return async function(IO,H){
"use strict";
const reviewer={"path":"continuation/main64_source_batch_parse_reuse_v1/materializer-binding-v1/peer-source33-interface-v1/review.js","blob_sha":"ab983b82e6c40229072ec087d26af777af3d7400","bytes":18483,"sha256":"3f153a34d7a41f8b53532ee71a84579bfe717f72690ba6e2303b5a626f403c9a"};
const sealed={"path":"continuation/main64_source_batch_parse_reuse_v1/materializer-binding-v1/peer-source33-interface-v1/findings.json","blob_sha":"a24efbd7cc51cde8ad64dba426ff5f174559ec85","bytes":19769,"sha256":"5524b968fac43b830c43f5d335e05a3451acff4cf92766e5b1e1daa0648ff869"};
function check(raw,p){const f=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(f[k]!==p[k])throw Error("complete identity "+p.path+" "+k);}
const program=await IO.read(reviewer);check(program,reviewer);
const expected=await IO.read(sealed);check(expected,sealed);
const result=await Function(program+";return reviewParseReuseMaterializerInterface")()(IO,H);
if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("complete independent M binding finding differs");
return result;
};
