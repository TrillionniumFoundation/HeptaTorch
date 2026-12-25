return async function replayIndependentRootSeedPowerPeer(IO,H) {
  const program = {"path":"continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/peer-independent-interface-review.js","blob_sha":"5ac15c18d6a562f38e1156cad329a24ace260f94","bytes":36903,"sha256":"cceb751be1ed78da8fd58cd18adf4c48d041145b0d460714f0654291671b83aa"};
  const finding = {"path":"continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/peer-independent-interface-review.json","blob_sha":"9ef9dc3623f6e954b3d694bb594783cffac96053","bytes":71205,"sha256":"7fd0a4f2216c855da57cc98491d5d1125c98616264eb357485f5ba57615e56e8"};
  const code = await IO.read(program);
  const pid = H.identity(code);
  for (const k of ['blob_sha','bytes','sha256']) if (pid[k] !== program[k]) throw new Error('whole independent review source identity');
  const result = await Function(code)()(IO,H);
  const raw = JSON.stringify(result,null,2)+'\n';
  const sealed = await IO.read(finding);
  const fid = H.identity(sealed);
  for (const k of ['blob_sha','bytes','sha256']) if (fid[k] !== finding[k]) throw new Error('whole independent finding identity');
  if (raw !== sealed) throw new Error('entire deterministic independent finding differs');
  return result;
}
