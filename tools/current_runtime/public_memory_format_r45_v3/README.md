# Public memory formats, gradient-layout warnings, and backward errors

This increment connects existing HIA operations to the complete current fourteen-module Python client. It preserves the previously added public partition, gradient-mode, inspection, Node, version, and lazy metadata behavior. Tensor arithmetic, copying, layout selection, gradient accumulation, ownership, and version checks still execute in HIA.

The final client index is `1786 / 74450a4716f3a9c3ac0cf85f0458ef76a8467bad4791c70773e69206d31047e2`. The qualified native image is `15331328 / 1fccca9a6d86f4c37d0f3407d4963e3b986c9b96507938a0e69ae23658c29574`; this Python increment does not change that image.

## Exact source chain

Apply the three independent, reversible packages in order. Each basis is the directory directly containing all fourteen `.py` modules; each output must be an absent absolute parent directory.

```sh
python3 -I -S -B tools/current_runtime/public_memory_format_r45_v1/apply.py --basis /absolute/lazy14/heptatorch --output /absolute/memory-v1
python3 -I -S -B tools/current_runtime/public_memory_format_r45_v2/apply.py --basis /absolute/memory-v1/heptatorch --output /absolute/memory-v2
python3 -I -S -B tools/current_runtime/public_memory_format_r45_v3/apply.py --basis /absolute/memory-v2/heptatorch --output /absolute/memory-v3
```

The initial lazy-metadata client index is `8baa30a54f1986b8e2365959e3dd6af9eb4329151acdfe9001acc7de6dda29ba`. The intermediate indices are `92f3b132d130b3bfa690b36cd5009a85b0d47e85fc062a62c54bf2871835a375` and `6e7cf0017e682601a8bf67e225d53504086a9d0a2ee5b85399033759c7a251da`. Each applier also accepts `--reverse`, verifies complete module membership, applies the literal whole-module transform in both directions, and checks the input bytes and nine physical identity fields.

V1 changes only `__init__.py`, `_functional_ops.py`, and `_tensor.py`. It imports the exact original memory-format enum/constants, argument validation, native copy/query routing, identity handling, and functional clone forwarding from the pinned thirteen-module donor. It does not replace the current Tensor module with the donor module. Existing functions outside the named closure retain their complete bytes.

The explicit memory-format commands retain the donor domain: real and Boolean tensors of rank 0 through 4. The channels-last constants are exported with the original argument and unsupported-domain errors. Ordinary no-argument clone keeps its existing opcode 18 fallback outside the explicit memory-format copy route. This package does not claim new rank-5 channels-last-3d execution.

V2 changes only `_tensor.py`. It adds the complete original opcode 60133 gradient-layout event reader: absent events require value zero and empty payload; present events require value one, exactly 144 bytes, two bounded ranks, and all original shape/stride padding checks. The original warning text and once lock are retained. The event query stays within the session gate, and Python warning hooks execute after both locks have been released. The existing opcode 57 call expression is unchanged. No opcode 58 partial-backward behavior is imported.

V3 changes only the public `Tensor.backward` error boundary. Exactly three original donor mappings are restored:

| Native status | Public exception |
| --- | --- |
| 6 | Exact `RuntimeError(str(original NativeError))` |
| 12 | Exact donor message that the tensor does not require gradients and has no grad function |
| 64114 | Exact donor overlapping-write message |

All other native statuses retain their original `NativeError`. The entire `_native.py` module is unchanged. The three mapped exceptions use `raise ... from None`: the original `NativeError` and status remain in `__context__`, `__cause__` is `None`, and traceback context display is suppressed. The original thirty fill34 failures were checked against every raw frame: all thirty were opcode 57, status 6.

## Qualification on the final image

| Gate | Actual result |
| --- | --- |
| Original numerical population | 2130/2130; all 358756 original fields |
| Original protocol controls | 14/14 |
| Original process-supervisor controls | 10/10 |
| Saved-frame replay population | 2114 cases |
| Complete original legacy transport | 2134 sessions; 145518 frames; 204865 commands |
| Independent complete legacy readback | All 145518 raw frames, 13031 accepted products, 222 inputs, and 26 tree memberships verified |
| Frozen F32 mixed-gradient population | 16/16, lifecycle 16/16, exact replay 16/16 |
| Current public program populations | low100, replay100, negative12, state16, no-grad20, client38, mode34, diagnostics3, live32, and lifetime14 all pass under the explicit error/transport transitions below |
| Separately run original 98 plus role controls | 96/100, lifecycle 100/100, replay 100/100; the four previously recorded original Node20 construction differences remain failures |

The last row retains the exact original Node20 population. Its separate aligned-construction population passes; that result does not overwrite the four original construction differences.

The original 2130/14 controller is preserved in full. `public_leaf_view_broad_r45_v1/legacy14.py` adds only `_functional_partition.py` to the complete client-membership guard, with the full inverse recorded. It retains the original 23-phase numerical/replay program. These 2130 cases are a bounded regression population; they are not the complete original 35-suite/16365-case gate and do not establish a full PyTorch rewrite.

## Explicit public-test contract and physical-frame transitions

The original public runner remains unchanged. Its v2 execution reports three physical-count failures because public backward now reads the native warning event. The v3 original execution additionally preserves two mode-test subcase errors and four live32 SavedVersion failures: those old controls catch `NativeError` directly at the public boundary.

`public10_transition/` versions only those two test files. The original status-6 assertions are retained through the original exception context, and additional checks require the exact public `RuntimeError` class, exact `NativeError` context, complete unchanged message, cause `None`, and suppressed context display. The entire two files and the original runner have complete byte inverses. No numerical input, expected tensor value, layout, gradient identity, version, release, audit, or replay predicate is changed. The raw protocol rejection tests still require `NativeError` directly.

The derived ten-program execution retains the three original frame-count failures. `wire_transition_r2.py` then verifies every available saved transport: 320 sessions, 29735 original frames, 30098 actual frames, and exactly 363 added opcode 60133 frames. It removes only complete, validated warning-query requests and responses and compares every remaining request and response byte with the original same-image execution. It then reinserts the exact recorded frames and compares the complete reconstructed streams. All 100 independent replay streams are compared in full. The original failure reports remain intact.

The mode/unit-test programs retain their original temporary trace cleanup behavior. The 320-session claim covers every saved transport in the selected original run trees; it does not claim that temporary files removed by those original unittest programs are present in this archive.

## Evidence

The publication preserves the initial fourteen-module 0/2080 failure, V1 2079/2080 warning failure, V2 fill34 4/34 exact-type failure, all original public count/type failures, the final successes, the intermediate source inverses, and the authoritative process receipts. A historical executable retirement by an independent cleanup job also caused two preflight failures before any native case; those failures and the cleanup marker are retained.

Small reports and complete execution receipts are under `artifacts/current_runtime/public_memory_format_r45_v3/qualification/`. A separately indexed lossless archive records the complete selected run trees and their byte/mode restoration proof. Native images and an installed Torch environment are separate dependencies unless explicitly present in that archive's member manifest. The numerical/reference/observer bytes used by the runs are preserved in the selected run trees.

Final public qualification report: `build/public-memory-warning-wire-transition-v3/report.json`, 8514 bytes, SHA256 `1ec763876dfdc31c7bde4c7ec246100944f5ff89d41a742e8da0a728b2db8862`. Final legacy report: `build/leaf-view-legacy2130-memory14-v3-seed-joint/report.json`, 185440 bytes, SHA256 `49fa363ae9eb2516085eaca1968658241a4f990d79af3131b2e297b8c7809165`.
