return async function runPrivateImportPowerSourceSuccessorReview(IO,H) {
  const reviewPin = {"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/review_source_successor.js","blob_sha":"0cebf0265944ae3904ab91b8bada30f581654b62","bytes":31405,"sha256":"482c7e45b9b054e18e536eafa4c3572e935110f81cab30ae52b6ce00dc3cda5e"};
  const findingPin = {"path":"continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/complete-author-findings.json","blob_sha":"363bf72a1c951360c8e3b3d64662effb7bf1866f","bytes":563722,"sha256":"07ebb8fc1b6dbcd3328755d1f6f9372683ae99d1bdba7fa52398d3a09089841b"};
  function exact(raw,p) { const q=H.identity(raw); if(q.blob_sha!==p.blob_sha || q.bytes!==p.bytes || q.sha256!==p.sha256) throw new Error('complete sealed entry input identity'); }
  const source = await IO.read(reviewPin); exact(source,reviewPin);
  const result = await Function(source+';return reviewPowerPrivateAuthoritySuccessor')()(IO,H);
  const sealed = await IO.read(findingPin); exact(sealed,findingPin);
  if(JSON.stringify(result,null,2)+'\n' !== sealed) throw new Error('complete author finding mismatch');
  return result;
};
