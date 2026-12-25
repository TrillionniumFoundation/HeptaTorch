async function runActualPowerSourceObservedEntry(IO,H) {
  const reviewer = {"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/review_actual_power_source.js","blob_sha":"fcab84366edd18512b3d20f47d985daaf341e6e6","bytes":41008,"sha256":"225570547d081fe2a3f1c2d67a6b1cfcdff317cb9edbec6643a1fe3e55dfce64"};
  const expected = {"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/complete-observed-finding.json","blob_sha":"84e17a1fe0ece8eafbcc4fcce0e4546f0c60af4e","bytes":754971,"sha256":"584ca2595268b66d38773a4cf7c2fefe771a2f05cb2afefc10bade656cc870fa"};
  const source = await IO.read(reviewer);
  const got = await Function(source + ";return reviewActualPowerSource")()(IO,H);
  const raw = JSON.stringify(got,null,2) + "\n";
  const sealed = await IO.read(expected);
  if (raw !== sealed || H.identity(raw).sha256 !== expected.sha256) throw Error("actual pow SOURCE observed finding must exactly replay");
  return {status:"PASS_BYTE_IDENTICAL_ACTUAL_POWER_SOURCE_OBSERVED_REPLAY",finding:expected,reviewer,checks:got.check_count,whole_fixed_files:got.fixed_input_count,whole_fixed_bytes:got.fixed_input_bytes,actual_CPython_SOURCE:true,actual_HIA_compilation:false,actual_native_execution:false,actual_Torch:false,numerical_qualification:false};
}
