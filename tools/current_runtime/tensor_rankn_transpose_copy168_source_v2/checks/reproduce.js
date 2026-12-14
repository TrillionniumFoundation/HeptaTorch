return function reproduceTransposeV2(X) {
  const need = (ok, message) => { if (!ok) throw Error(message); };
  const H = new Function(X.hash_codec)();
  const equal = (a, b, message) => need(H.canonical(a) === H.canonical(b), message);
  const legacy = new Function(X.original_project)();
  const project = new Function(X.project)();
  const reconstructed = project(X.parent, JSON.parse(X.derivation),
                                JSON.parse(X.separator_revision), legacy, H);
  need(reconstructed.candidate === X.corrected, "full corrected runtime equality");
  const expected = JSON.parse(X.parser_partition_original_result);
  const predict = new Function("return (" + X.parser_port + ")")();
  const parent = predict(H, X.parent, X.rng, X.owners, "overlap_view_vjp1565");
  equal(parent, expected.parent_result, "entire parent parser/partition result");
  equal(parent.manifest, expected.parent_original_manifest, "all original 30 parent unit pins");
  let failure = null;
  try { predict(H, X.original, X.rng, X.owners, "transpose_copy1572"); }
  catch (error) { failure = String(error); }
  need(failure === expected.original_candidate_failure.error,
       "same original fixed parser rejection");
  const corrected = predict(H, reconstructed.candidate, X.rng, X.owners, "transpose_copy1572");
  equal(corrected, expected.corrected_result, "entire corrected parser/partition result");
  return {
    schema: "heptatorch.transpose-copy168.source-v2-root-reproduction.v1",
    status: "PASS_V8_SOURCE_RECONSTRUCTION_AND_FIXED_PARSER_MODEL_ONLY",
    reconstruction: reconstructed.report, parent_prediction: parent,
    original_rejection: failure, corrected_prediction: corrected,
    parser_and_partitioner_original_source_unchanged: true,
    formal_Python_SOURCE_executed: false, native_compiler_executed: false,
    HIA_executed: false, Tensor_executed: false, qualification_transferred: false,
    scope: "Pure JavaScript source reconstruction and parser/partition model; no Python, native compiler, tensor command or reference runtime was executed."
  };
};
