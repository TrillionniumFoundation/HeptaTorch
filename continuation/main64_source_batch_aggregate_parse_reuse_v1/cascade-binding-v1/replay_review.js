return async function replayAggregateParseCascade(IO,H){
"use strict";
const reviewer={"path":"continuation/main64_source_batch_aggregate_parse_reuse_v1/cascade-binding-v1/review_binding.js","blob_sha":"0e563744e639c88cff7316e2db5ea747e504e3c6","bytes":12697,"sha256":"9489590ee2182349746c0133c36fefcaa49a344d35082970eb0247632de9b80d"},input={"path":"continuation/main64_source_batch_aggregate_parse_reuse_v1/cascade-binding-v1/review-input.json","blob_sha":"a684684626a5906a168110262d423ff396fbe82e","bytes":19278,"sha256":"e96ff6de13616584527ba5fb221225c9a455219093f97b10a14b3cc009d3fc86"},sealed={"path":"continuation/main64_source_batch_aggregate_parse_reuse_v1/cascade-binding-v1/binding-findings.json","blob_sha":"40e992b4e8c535bfea78bc6856b6c1c05450fc6b","bytes":42303,"sha256":"7acfd406c3972d43f9c984efeabf45f4cfbe27f8d558e59fd49b5fec58d547b9"};
async function read(pin){const raw=await IO.read(pin),v=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(v[k]!==pin[k])throw Error("aggregate cascade pinned read "+pin.path);return raw;}
const fn=Function(await read(reviewer)+";return reviewAggregateParseCascade;")();
const result=await fn(IO,H,input);
if(JSON.stringify(result,null,2)+"\n"!==await read(sealed))throw Error("aggregate cascade sealed complete finding differs");
return result;
};
