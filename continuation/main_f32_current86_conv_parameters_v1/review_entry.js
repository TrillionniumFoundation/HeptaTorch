return async function replayCompleteConvParametersSource(IO, H) {
  const REVIEW = {"path":"continuation/main_f32_current86_conv_parameters_v1/review_source.js","blob_sha":"8d388bbbc47a8a881a0e970cdabd8c72d3bce529","bytes":31673,"sha256":"d780a84faf1bab1c00fb90a7a1b7e34bc2ae65bd780bab2828ee428ffecfe519"};
  const EXPECTED = {"path":"continuation/main_f32_current86_conv_parameters_v1/complete-source-review.json","blob_sha":"5c0f05bbea593cbab1da78e89c0e92673f85b305","bytes":257383,"sha256":"34afcfb30b7ee526d2276b15be339eb236465e41edd984d3fa5b729147aead2e"};
  const PACK = {"input":{"path":"continuation/main_f32_current86_conv_parameters_v1/input.json","blob_sha":"a18ec8c5267a73e1429869783f2bbb9c76ab1955","bytes":170364,"sha256":"4fb70539cc5242fd172455e9d6e78ae06c293f106717fc61e51280bd17b89808"},"projection_review":{"path":"continuation/main_f32_current86_conv_parameters_v1/review_projection.js","blob_sha":"3ae9d26d905ce67d98c1da482a27f9535dc07032","bytes":16023,"sha256":"b0f22ec0a8e299746fa9e9b25fa30770d4234df57a6102fd016514b64b3f3bbc"},"original_paths":{"path":"continuation/main_f32_current86_conv_parameters_v1/original-capsule-paths.json","blob_sha":"a99cd922f4dd28fb63aec9f2d27e075a87f11390","bytes":29914,"sha256":"cde3aeed686dea6c4424d1ef69bdc4105c12cb50e1381e3622b48e6a2a24222a"}};
  async function whole(pin) {
    const raw = await IO.read(pin);
    const actual = H.identity(raw);
    if (actual.blob_sha !== pin.blob_sha || actual.bytes !== pin.bytes || actual.sha256 !== pin.sha256)
      throw Error("complete fixed review identity differs: " + pin.path);
    return raw;
  }
  const review = Function(await whole(REVIEW) + ";return reviewConvParametersSource;")();
  const result = await review(IO, H, PACK);
  const expected = await whole(EXPECTED);
  if (JSON.stringify(result, null, 2) + "\n" !== expected)
    throw Error("complete independent Conv parameter SOURCE finding differs");
  return result;
};
