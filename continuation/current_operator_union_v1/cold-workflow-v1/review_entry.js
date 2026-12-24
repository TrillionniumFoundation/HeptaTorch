async function runCurrentOperatorUnionColdReview(IO,H){
 const program={"path":"continuation/current_operator_union_v1/cold-workflow-v1/review_complete.js","blob_sha":"de604deebf169a3fbc070e1c12a3764b30ce6637","bytes":15774,"sha256":"adc23fa63ab05dfc9d2ebcb52dd605073459e5181f65fd214d431ea1108097b0"};
 const input={"path":"continuation/current_operator_union_v1/cold-workflow-v1/review-input.json","blob_sha":"b10c2425dba6ec80e0e5a5f09fbfdb5beac50928","bytes":654,"sha256":"2fbacab3d77f4e8029d852d2a4703c36be5a13f73783aac0418dc7a216132e41"};
 const sealed={"path":"continuation/current_operator_union_v1/cold-workflow-v1/complete-construction-review.json","blob_sha":"1dab90d905ad20153d9d6010943b389f4413507c","bytes":263488,"sha256":"12f1a70bf611514ab2e611a51486d88ec2010b8f96d5a02161dc30fdc8fafffe"};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const p3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 async function read(p){const raw=await IO.read(p);if(JSON.stringify(canonical(H.identity(raw)))!==JSON.stringify(canonical(p3(p))))throw Error("whole review input identity "+p.path);return raw;}
 const raw=await read(program),E=JSON.parse(await read(input));
 const result=await Function(raw+";return reviewCurrentOperatorUnionCold")()(IO,H,E);
 const original=await read(sealed),actual=JSON.stringify(canonical(result),null,2)+"\n";
 if(actual!==original)throw Error("entire sealed construction review differs");
 return {finding:sealed,result,whole_sealed_result_byte_equal:true};
}
