# Typed functional SGD: actual Torch and complete Owner gate

The fixed 120-case population passed on the same freshly built 2210-function native image, including all four empty cases and all forty nonfinite cases. This qualifies the plain functional SGD step in this matrix. Optimizer-owned state, momentum, weight decay, Nesterov, other dtypes, foreach/fused execution, and the full PyTorch rewrite remain outside this gate.

## Completed result

| Check | Observed result |
| --- | ---: |
| Actual Torch cases | 120 |
| Native cases on one ELF | 120 |
| Parameter updates | 480 |
| None-gradient skips | 240 |
| Complete Owner rollback refusals | 1,440 |
| Exact successful mutation footprints | 480 |
| Native request frames | 7,680 |
| Complete Owner snapshots read back | 9,720 |
| Cumulative uncompressed Owner bytes | 6,794,513,280 |
| Unique Owner manifests / storage blocks | 1,602 / 1,576 |

The native ELF SHA256 is 3a5eacb3972e825db55d274d13e439240b6d07e3581378c523230fffd2457b73. Its source SHA256 is d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58. The image has 8,396,800 bytes and uses the explicitly admitted larger linker profile. Earlier passes on other images are not substituted for this full run.

The native report SHA256 is 22b7541dccc494079691fab241ab10c3edc78119055be9fcbf0575b834be4f2a. The actual-reference observation stream SHA256 is a69b4bcbc3a572e511691a0837297ffd1f1bf89e0e315da5f3045b6733857aea; its report SHA256 is 794d81ad407b0442035e1e8c14ea9a5f8cf5207c43a0cf90423bed003a342bbe.

## Inputs, actual reference, and protocol

The 120 fixed inputs cover Half/BF16, ranks 5 and 64, counts 0/1/15/16/17/31/32/33/63/64/65, signed zeros, subnormals, rounding witnesses, NaN signs/payloads, infinities, zero learning rate with nonfinite gradients, and small learning rates. Each case performs four SGD updates, retains every old gradient, retains a parameter view alias, and performs a None-gradient step before and after the updates.

The population SHA256 remains 57799bcfd49c57d4a5607898b81e8aebce2be5fc552328723eda90a1089fd5aa. All expected outputs come from actual torch.optim.SGD with foreach=False, fused=False, momentum=0, dampening=0, weight_decay=0, nesterov=False, and maximize=False. There is no arithmetic-model fallback and raw16 NaN payload comparisons are not weakened to generic NaN equality.

The actual oracle is Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, CPython 3.12, AVX2 dispatch, and one CPU thread. The complete official wheel has 209,530,490 bytes and SHA256 0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3. All 12,567 immutable installed members were verified before and after the actual run.

The native functional step is:

    (229, 1, 1, parameter_token, learning_rate_f32_bits, 0, 0, 0)

A defined gradient returns opcode 229, value 1, and an empty payload. A None gradient returns value 0 and leaves the entire Owner unchanged. The step consumes the real gradient bound through 220/221. A defined empty gradient is a real retained gradient object and increments the shared parameter Version on each SGD step; it is not replaced by the None-gradient path.

Opcode 228 belongs to rank-n roll. The SGD source package is tools/current_runtime/typed_sgd229_v1 and its explicit successors. No SGD alias is accepted on 228. records/wire229-migration.json preserves the four-literal migration from the earlier test source.

## Exact state and evidence checks

The runner compares all parameter, alias, current-gradient, and retained-gradient raw bits and metadata at twelve events per case. It validates public replies, live Tensor identities, Storage and Version references, geometry holds, private gradient bindings, and all eight ownership tables.

Every successful SGD step may change only parameter data and one shared Version word. The Version increments exactly once. The gradient objects, descriptor state, alias saved Version, allocation state, and all other Owner bytes must remain unchanged. Eight malformed-command controls and four successful-step-then-invalid-command batches require complete rollback, including Owner pointer, length, and bytes. All retained objects are finally released and the complete remaining arena-page ownership is checked.

owner_replay.py independently reads every complete Owner from the shared lossless content-addressed store. It checks all 81 snapshots per completed case, every raw Owner hash, exact manifest and block census, cumulative lengths, and all report denominators. Its result is evidence readback, not a new numerical execution. Three real controls on an isolated copy were rejected: changed decompressed block content, an omitted manifest block, and an omitted Owner witness. No success receipt was written for any corrupted copy and the original evidence was unchanged.

## Corrections retained in the history

The original 228 candidate returned opcode 220 on a None-gradient request. That actual failure remains a failure. After response repair, repository-wide protocol review identified the roll collision, and SGD moved to 229.

The first 229 test also exposed a reference-initialization mismatch: direct assignment of a cloned gradient gives Version 0, whereas actual identity-view backward gives Version 1. An independent 16-case actual-Torch probe confirmed the difference. Reference schema v2 now installs each gradient using the same identity as_strided backward and offset-1, stride-2 seed as the native test. It never edits or ignores Version counters.

All 120 actual cases were recollected after that correction. Comparing the two complete actual runs preserved every input, all 2,880 parameter/alias images, and all 4,320 gradient raw-bit/metadata images except the observed gradient Version changing from 0 to 1. Direct assignment to .grad remains a separate, unqualified API. The entire native Case class, including its numeric, readonly, rollback, and ownership predicates, stayed byte-for-byte unchanged.

The next native failure showed that legacy 211 public reads refreshed the alias saved Version. The runtime was fixed to preserve the complete readonly contract; the test assertion was retained. The resulting 2203 image passed all 116 nonempty cases, while four empty cases still failed. The final 2210 image then passed the entire original 120-case population and complete Owner readback.

The v2 reference, original v1 archive, earlier failures and their raw Owner/transport data, independent probe, and earlier native image are preserved separately in typed-sgd-backward-reference120-and-red-native.tar.gz: 6,794,068 bytes, SHA256 f2b8f4efa55fa64d21fdb1996cdea9124b74bb8fefcebcc1ee0efb0323e96884. That earlier archive explicitly records failed native diagnostics and is not a full native pass.

## Commands

Use fresh output paths and preserve the virtual-environment interpreter symlink.

    "$TORCH_PYTHON" -I -B tests/typed_sgd_v1/reference.py \
      --wheel "$TORCH_WHEEL" --output "$FRESH_REFERENCE"

    python3 -I -S -B tests/typed_sgd_v1/run.py \
      --binary "$FRESH_ELF" --reference "$FRESH_REFERENCE" \
      --output "$FRESH_NATIVE"

    python3 -I -S -B tests/typed_sgd_v1/owner_replay.py \
      --records "$FRESH_NATIVE" --output "$FRESH_OWNER_REPLAY_JSON"

Instead of --reference, the native runner accepts --torch-python "$TORCH_PYTHON" --wheel "$TORCH_WHEEL" --require-torch and requires that actual subprocess to succeed. --case and --finite-nonempty are diagnostic subsets; they cannot claim complete120=true. The default run executes all 120 cases.

## Dependencies and current producers

Actual-wheel custody comes from tests/unified_owned_sgd_v1/gate_support.py, tests/rankn_expand_v1/reference.py, and compatibility/pytorch-official-wheel-members.json. Native transport and independent physical decoding come from tests/typed_backward_branching_v1/run.py and its four pinned original dependencies in tests/typed_view_vjp_common_v1/original.

The borrowed runner SHA256 is 1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58. The shared tests/rankn_views/owner_cas.py SHA256 is 7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b.

| Source | Bytes | SHA256 |
| --- | ---: | --- |
| cases.py | 5,204 | 3d9c10f407284bf456d61c955437a14c61aea82b7f1f2cfc5755093fc847e733 |
| reference.py | 10,007 | 0e771c850209185976d6b8148838a5e52013be8f4a9b3882f36b08cd93a5a97c |
| run.py | 26,702 | 7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42 |
| owner_replay.py | 4,737 | 8169db9a8532b63a286db4d979fdf4c757a0110ee803264a501a2e3cfddbb36e |
