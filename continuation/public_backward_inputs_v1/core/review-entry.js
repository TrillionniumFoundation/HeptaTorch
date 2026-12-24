return async function replayBackwardInputsSource(IO,H){
 const source={"path":"continuation/public_backward_inputs_v1/core/review_source.js","blob_sha":"5772dd547eb5cd673f9caff2a72392be427c4cba","bytes":11028,"sha256":"0d2e96236edb303de41c770d6c3b7e9ad7631a173dd17c639ed0311ec6218d17"};
 const input={"path":"continuation/public_backward_inputs_v1/core/review-input.json","blob_sha":"acd3492c89ad47115af372802057ccc5a5b63e0a","bytes":598,"sha256":"2cf4e3d76c4d31c66465004a050ccfe4fa90bb5434751845be8ce758d0079fcc"};
 const finding={"path":"continuation/public_backward_inputs_v1/core/review-finding.json","blob_sha":"102fe8caec938dd35c8b1eb20d1e621e8866fab6","bytes":314286,"sha256":"78a1140eb07bb31e8ca24211349967a61cb5823b224aa1725a5d501960157a94"};
 const program=await IO.read(source),request=JSON.parse(await IO.read(input));
 const actual=await Function(program)()(IO,H,request);
 const canon=v=>Array.isArray(v)?v.map(canon):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canon(v[k])])):v;
 const expected=JSON.parse(await IO.read(finding));
 if(JSON.stringify(canon(actual))!==JSON.stringify(canon(expected)))throw Error("entire independently replayed source finding differs");
 return actual;
};
