async function runBackwardInputsOracleReview(IO,H){
 const program={"path":"continuation/public_backward_inputs_v1/oracle-workflow-v1/review_complete.js","blob_sha":"f49d4589637fd9b0003d83d3357195d14d4ccd27","bytes":11295,"sha256":"d9a320c99757b0c5c68a5a9cd64a68e9721bcd82c5a938b01b5c43fffabdcdca"},input={"path":"continuation/public_backward_inputs_v1/oracle-workflow-v1/review-input.json","blob_sha":"c0a19241bc935172488ea9550a953bcc77826e80","bytes":1168,"sha256":"71a68c39437b1dfe1c4a9838d83e48977bd5ecc5a654a4ae39f46f4829b6fd46"},expected={"path":"continuation/public_backward_inputs_v1/oracle-workflow-v1/review-finding.json","blob_sha":"094cbea506ced7c081f1236f0de178f2b64991e8","bytes":36631,"sha256":"382584f419c8638fdff18e376ef9e64540c02e501f70aef2ea67a0fdc8a4e07e"};
 const [p,i,e]=await Promise.all([IO.read(program),IO.read(input),IO.read(expected)]);
 const value=await Function(p)()(IO,H,JSON.parse(i));
 const raw=JSON.stringify(value,null,2)+"\n";
 const got=H.identity(raw);if(got.blob_sha!==expected.blob_sha||got.bytes!==expected.bytes||got.sha256!==expected.sha256||raw!==e)throw Error("entire independently replayed finding differs");
 return value;
}
return runBackwardInputsOracleReview;
