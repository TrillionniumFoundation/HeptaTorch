(async function runInstalledProfileIsolatedReaderReview(IO,H){
"use strict";
const reviewer={"path":"continuation/installed_profile_isolated_reader_v1/review_component.js","blob_sha":"054fddfc82e94d93650564e05971d0cef4fb2b02","bytes":16362,"sha256":"20763377fe3aea92a2b8c43457c6fd298935fec4797d4141c29e5d21a3dd3097"},finding={"path":"continuation/installed_profile_isolated_reader_v1/complete-hosted-review.json","blob_sha":"9e82bb0a54365233aca0c80da1c56b7718e0d04d","bytes":81418,"sha256":"fe6e65e3383d5390233b7a51a3c705b12aa9fcbb3445041e88f53cc4c5025824"};
const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b));
function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
async function read(pin){const value=await IO.read(pin),raw=typeof value==="string"?value:value.raw;if(typeof raw!=="string"||!same(H.identity(raw),id3(pin)))throw Error("complete entry input identity "+pin.path);return raw;}
function sorted(v){return Array.isArray(v)?v.map(sorted):v!==null&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;}
const program=await read(reviewer),sealed=await read(finding);
const value=await Function("return "+program)()(IO,H);
if(JSON.stringify(sorted(value),null,2)+"\n"!==sealed)throw Error("complete isolated-reader hosted finding differs");
return value;
})