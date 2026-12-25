return async function replayCompletePoolRank4Source(IO,H) {
 const REVIEW = {"path":"continuation/main_f32_current86_pool_rank4_v1/review_source.js","blob_sha":"89b4c0281376a77a4e8b98659b19db34934304fe","bytes":34127,"sha256":"4c539251f3aff11a06e3d015cfa78d268d16473e8b37e1c756b0cf83a9253ec2"};
 const EXPECTED = {"path":"continuation/main_f32_current86_pool_rank4_v1/complete-source-review.json","blob_sha":"f4e8eb3841c9bef3bf4b553e6b517f4a5b25c46b","bytes":243336,"sha256":"89c2c8d749c5fcf0b997a7639c2e125348caf035b25feca3f1040d8f8d7b5440"};
 const PACK = {"input":{"path":"continuation/main_f32_current86_pool_rank4_v1/input.json","blob_sha":"c69aa8b9d53cd3925867ffa8ce5bb47ec3d063f3","bytes":180025,"sha256":"41107169f664e6539db01165aff77f2d1f7842895c85288dad08ec8d22f13fc0"},"projection_review":{"path":"continuation/main_f32_current86_pool_rank4_v1/review_pool_projection.js","blob_sha":"9fcc196e114143b70c858be5226a20119353904e","bytes":18762,"sha256":"f878c5899000fef5e2e6071f0b07db99a3580f553dcee216b2d53bf8f46368ff"},"original_paths":{"path":"continuation/main_f32_current86_pool_rank4_v1/original-capsule-paths.json","blob_sha":"9876025da53ddda223fedc93b632521e6fa2f9ab","bytes":14795,"sha256":"e4cdbe9276d2a6ab4d030ab9264e2559d1b20b0e79b95fb86f89f0408013a186"}};
 async function whole(pin){
  const raw=await IO.read(pin),id=H.identity(raw);
  if(id.blob_sha!==pin.blob_sha||id.bytes!==pin.bytes||id.sha256!==pin.sha256)
   throw Error("complete fixed Pool review identity differs: "+pin.path);
  return raw;
 }
 const review=Function(await whole(REVIEW)+";return reviewPoolRank4Source;")();
 const result=await review(IO,H,PACK),expected=await whole(EXPECTED);
 if(JSON.stringify(result,null,2)+"\n"!==expected)
  throw Error("complete independent Pool rank4 SOURCE finding differs");
 return result;
};
