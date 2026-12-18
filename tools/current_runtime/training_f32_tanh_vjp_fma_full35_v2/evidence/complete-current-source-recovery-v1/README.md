# Complete current/original source recovery

This packet preserves the unchanged 742,919-byte H source archive and a whole-byte recovery ledger. The archive contains 1,006 current aggregate function bodies, 122 historical bodies, and 18 linked-unit bodies. The verifier reads every body, checks all recorded byte counts, SHA256 values, declarations and callee lists, and compares all historical bodies against the complete fixed canonical800 source. The 12 version-locked ranges reconstruct the complete gzip, including CRC and raw-size verification.

The first local reader correctly stopped at a mistaken inventory assertion: this selected 1,006-body capture has five aggregate/linked name collisions, while the complete aggregate has six. The unchanged failed source and its observed tool result are retained. The successor has an exact two-edit whole-file inverse and checks the exact five captured collisions without merging their namespaces. It passed all 1,146 complete body records.

This is source custody and readback only. It does not establish the remaining FE97 or I64 op32 semantic-domain proofs, execute the 33 source gates, execute HIA or Torch, or transfer any numerical qualification. The original complete 33-gate result remains 20 PASS / 13 FAIL.
