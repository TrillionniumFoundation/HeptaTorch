async function replayProcessIdentityDiagnostic(IO,H){
  const reviewer={"path":"continuation/actual_collector_terminal_recovery_v1/actual-original-combined-failures-v1/process-identity-diagnostic-v1/review_process_identity.js","blob_sha":"c4478dfaac816826d145d43b23b7c50df0077529","bytes":20793,"sha256":"142e85fe9c0dfcbd08fe1e0beee75c8099db83925d120b36f44da03f2c1ee5f7"};
  const sealed={"path":"continuation/actual_collector_terminal_recovery_v1/actual-original-combined-failures-v1/process-identity-diagnostic-v1/process-identity-diagnostic.json","blob_sha":"fa390da821cb6a0c590d0cf44f132806ddc981b5","bytes":58552,"sha256":"3dcb9e5e4153b981a331618168aa2be08a56f26c1b7dac108d8c8b849d5be920"};
  const raw=await IO.read(reviewer);
  const result=await Function("return "+raw)()(IO,H);
  const expected=await IO.read(sealed);
  if(JSON.stringify(result,null,2)+"\n"!==expected)throw Error("complete process diagnostic differs from sealed source/evidence findings");
  return result;
}
