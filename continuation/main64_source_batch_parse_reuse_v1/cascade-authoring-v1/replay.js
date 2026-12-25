return async function(IO,H){
"use strict";
const review={"path":"continuation/main64_source_batch_parse_reuse_v1/cascade-authoring-v1/review.js","blob_sha":"4515d4510fbd6d573f1875ce100b545c4aa44286","bytes":15845,"sha256":"40930cfe632921a25cf6e301aa62becedcc82d21b7683435f2d13e659abcbebd"};
const finding={"path":"continuation/main64_source_batch_parse_reuse_v1/cascade-authoring-v1/findings.json","blob_sha":"d91136067b3bdbec2d88ac7a56d019ad39b15893","bytes":25228,"sha256":"07dd4a0e79b91f6c5d053aa82ff85f1659974ac7148e50aff7d19ee948a2ac75"};
function check(raw,p){const got=H.identity(raw);for(const key of ["blob_sha","bytes","sha256"])if(got[key]!==p[key])throw new Error("whole "+p.path+" "+key);}
const program=await IO.read(review);check(program,review);
const expected=await IO.read(finding);check(expected,finding);
const value=await Function(program+";return reviewParseReuseQOuter")()(IO,H);
if(JSON.stringify(value,null,2)+"\n"!==expected)throw new Error("complete parse-reuse Q/outer finding differs");
return value;
};
