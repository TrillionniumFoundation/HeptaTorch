async function replayTruthSourceWorkflow(H,IO){
 const reviewer={"path":"continuation/i64_expanded_truth_client_v1/source-workflow-v1/review_workflow.js","blob_sha":"d78edc118e3dcf2e18f5f8429772c8f392d500fe","bytes":7594,"sha256":"52a9d12524aa743c203ef6b18577a36e90c4d086e51e5b9e6aef39037bcdf7e0"}, expected={"path":"continuation/i64_expanded_truth_client_v1/source-workflow-v1/construction-review.json","blob_sha":"6b7fb10f6293d6ec54d4e5b28aacebca83ad57c6","bytes":5163,"sha256":"612a3b1c67d486391888535ed88b4e6aea539f7c28cd3c8f2e203f9da4e8b6a7"};
 const actual=await Function(await IO.read(reviewer))()(H,IO);
 const raw=JSON.stringify(actual,null,2)+"\n";
 if(raw!==await IO.read(expected))throw Error("whole sealed workflow finding differs");
 return actual;
}
return replayTruthSourceWorkflow;
