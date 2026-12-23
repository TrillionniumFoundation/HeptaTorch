# Native no-grad self-multiplication and retained-state queries

This increment composes two complete HIA function changes onto the exact sixty-file source produced by [client_ack_joint_r42_v1](../client_ack_joint_r42_v1/) at commit `99c0d98aa1ff3086ea01ebbcb7dc1208f152c945`. The thirteen Python client modules remain byte-identical.

`r41_selfmul_forward` now computes an independent untracked result when gradient mode is disabled. Gradient-enabled execution retains the existing recording path. `retained_query` recognizes valid self-multiplication nodes before delegating to the previous query path. The changes keep all 3,966 function identities, 42 units, 32,305 external calls, all existing owner positions, all 934 earlier owner moves, the later scalar owner move, and all fourteen declared source/native limits.

## Reproduce the exact source transformation

First obtain the exact source60 output of the preceding ACK component. Its complete expected file population and byte identities are in `HANDOFF.json` and `component/CONTRACT.json`. This directory contains a bounded component and execution evidence; it does not replace the repository's default runtime or provide a different unverified source basis.

Use new absolute output directories, with each report outside its source directory:

```bash
python3 -I -S -B component/apply.py \
  --basis /absolute/ack-source60 \
  --output /absolute/nograd-source60 \
  --report /absolute/nograd-forward.json \
  --inputs-sha256 7a5973dbb0b1c9e0a7fb4b7786e3062122dc5ae5e9cb73cbf7732bfd49660e1a \
  --direction forward
python3 -I -S -B component/apply.py \
  --basis /absolute/nograd-source60 \
  --output /absolute/recovered-ack-source60 \
  --report /absolute/nograd-reverse.json \
  --inputs-sha256 7a5973dbb0b1c9e0a7fb4b7786e3062122dc5ae5e9cb73cbf7732bfd49660e1a \
  --direction reverse
```

The public component has been physically applied in both directions. All sixty forward outputs equal the actual cold-build source, and all sixty inverse outputs equal the published ACK basis. The source transformation verifies all package members, full function bodies and declarations, complete manifests, dependency graph, existing owner positions, and unchanged limits. It does not itself invoke a compiler. `producer/` retains the original cold controller, requests, whole-product identities and execution receipts.

The qualified image is 15,044,608 bytes with SHA-256
`700e3100cec27d566da79e14f86d62ce012a8d53773e2dfc1c81d61b7edda0f0`.
It was produced by 42 actual native compiles and one actual link, with no object reuse. The complete source is 13,127,040 bytes with SHA-256
`3d7d740bcb0a54c026a3bd99e26ccf94ab4517537b63596434f1e42e30b476c8`.

## Actual qualification

| Population | Observed result |
| --- | --- |
| Unmodified no-grad20 controls | 20 passed |
| Unmodified retained-state16 controls | 16 passed |
| Original154 regression | 150 passed, 4 failed; original failures and exit code 2 retained |
| Two complete derived16 programs | 32 passed; only the original no-grad refusal admission blocks change, with whole-program inverses |
| Other original122 cases | Unchanged and passed |
| Actual PyTorch capture of the four admitted original scenarios | All four comparisons passed, including values and output geometry |
| Separate actual PyTorch20 capture | All 20 match values, dtype, shape, mode, leaf state, owner independence, version and offset |
| Four transpose cases in that separate Torch20 population | Output stride remains open |
| Original192 and original2130 plus14 protocol controls | Passed on the same image and ACK client |

The independent Torch20 capture used PyTorch 2.15.0+cpu, including forty actual owned tensor constructions and ten independent version-mutation controls. Its four transpose outputs have a real layout difference: the native trailing strides are `(2, 1)` while the Torch trailing strides are `(1, 3)`. Full per-axis records are retained in `reports/torch_native_comparison.json`. Passing numeric fields does not qualify those four strides.

The original four refusal failures are not counted as four unchanged passes. `reports/domain32.json` records the separately bounded admission extension, the original outcomes, both complete program inverses, unchanged remaining assertions, and fresh independent references.

## Evidence and scope

The 211-file payload contains the complete portable component, original and derived controls, source and cold-build receipts, original regression reports, independent Torch capture programs and full observations, and restorable raw transport records for all four original failed transactions. `PRIOR_TRACE_INPUTS.json` identifies those exact binary records; their base64 storage preserves complete bytes.

`HANDOFF.json` and `PAYLOAD.json` preserve the producer's original path and content identities. `ROOT_QUALIFICATION.json` records the independent root read of every payload byte and the authoritative durable terminal state of each actual execution, including the original failing run. `PUBLIC_INPUTS.json` binds all files in this published increment except itself.

The larger retained history remains under the explicit producer paths in the handoff; it is separate from this 211-file payload. No qualification from the newer external F64 compositions is inherited. Full layout parity, the complete original35 total population, and the full PyTorch rewrite remain open.
