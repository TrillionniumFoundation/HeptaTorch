async function runNativeAdmissionSourceReview(H,IO,G){
  const checkerPin={"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/audit/review_current_source.js","blob_sha":"a13957ca20299e00e19e3171ff555316eba16fe8","bytes":25481,"sha256":"626e41b3051a7d087fdf493dd74976186bcd821d0acb6ccc7c4eaaa71e0e3c6a"};
  const inputPin={"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/audit/review-input.json","blob_sha":"757c384561ee98a96155df9ce47a7821d79d9cc0","bytes":49523,"sha256":"ecd258d8bc25ee11085677cfd4b8f5ed45edb841f24674caa2a701eb2e8c0016"};
  const reportManifestPin={"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-admission-v1/audit/review-report.json","blob_sha":"1c2444c05aa301c2599c07a57320dc3059538485","bytes":4576,"sha256":"99895a9a27d03b38397f27901ee70bf33f39a7ce44b5bf913aed05369bf07eb4"};
  const checkerRaw=await IO.read(checkerPin),inputRaw=await IO.read(inputPin);
  const review=Function(checkerRaw+";return reviewFinalZ")();
  const actual=await review(H,IO,G,JSON.parse(inputRaw));
  const actualRaw=JSON.stringify(actual,null,2)+"\n";
  const manifest=JSON.parse(await IO.read(reportManifestPin));
  let complete="",offset=0;
  for(const [index,row]of manifest.whole_utf8_parts.entries()){
    if(row.index!==index||row.offset!==offset)throw Error("complete report part order");
    const raw=await IO.read(row.pin);
    if(H.identity(raw).bytes!==row.byte_length)throw Error("complete part bytes");
    complete+=raw;offset+=row.byte_length;
  }
  if(complete!==actualRaw||JSON.stringify(H.identity(actualRaw))!==JSON.stringify(manifest.complete_original_report))throw Error("complete independently recomputed hosted report differs");
  return actual;
}
