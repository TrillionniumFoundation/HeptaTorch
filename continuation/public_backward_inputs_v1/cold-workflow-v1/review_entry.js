async function runBackwardInputsColdEntry(IO,H) {
  const reviewPin={"path":"continuation/public_backward_inputs_v1/cold-workflow-v1/review.js","blob_sha":"aaa1226d24edb73554ac35e6446e648fbaae9947","bytes":12814,"sha256":"9ed933f8765df76ab04e9898360e16a7510d4f60f9e616700301f65b1a0fd03c"}, findingPin={"path":"continuation/public_backward_inputs_v1/cold-workflow-v1/complete-review.json","blob_sha":"838af60674c2aecb5c5935b612c0b66d9cbdc48e","bytes":152581,"sha256":"ce9be6df0778cfc34e1f1855e8b7dd3b7b9b11731a227f1702a632869a544c6b"};
  const code=await IO.read(reviewPin), sealed=await IO.read(findingPin);
  const result=await Function(code+";return runBackwardInputsColdReview")()(IO,H);
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  if(JSON.stringify(canonical(result),null,2)+"\n"!==sealed)throw Error("whole sealed review result mismatch");
  return result;
}
