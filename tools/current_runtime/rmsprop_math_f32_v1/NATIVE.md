# Native qualification of the RMSprop mathematical component

The real HIA mathematical fixture passed **26 cases, 124 snapshots and 1931 exact F32/F64 word comparisons**, with **zero differences** from the retained fixed PyTorch 2.15.0+cpu AVX2 reference. All 16 new mathematical helpers and the 16 inherited arithmetic dependencies were present unchanged in the compiled fixture.

This qualification applies to the mathematical component. The production 3487-function graph and a public RMSprop optimizer interface require their own complete builds and numerical qualification.

## Executed source and native identity

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| Unchanged new mathematical helpers | 18165 | `b2abcaffba834fd29dd1b0abef9bfa04a9159da8f6424cc756067820b31b4be4` |
| Complete mathematical source closure, 32 functions | 59207 | `aee1ea5cfba85264c40b6fb0831e2252e1b770c4029cfef0a6559d19ed82db8a` |
| Separate native fixture, 89 functions | 185249 | `38eaaa7d7f6ecc3fc0c6a7842e31868fbb339ab95fc0314f66e8fbb133943610` |
| Both fresh fixture executables | 290816 | `13839cdf82e23954892c183590225adce9e8d7e6526d8d7522237aa8da2a7579` |
| Complete native numerical report | 92031 | `6485f97836d4faf608172641c3f7d1220643972d2cd67a92a6984d673be73173` |
| Sampled resource and numerical qualification report | 4367 | `23f372cb6d2176580a4a5d861c76b6a984d6f3f6fcc4865958bd55be61783cd3` |

The fixture contains the 32 unchanged mathematical functions, 52 unchanged dependencies required by the original request adapter, and five fixture transport functions. The original RNG and owner support units remain byte-identical. The fixture supplies a separate four-buffer `entry` for normal numerical requests. It is not the production dispatcher.

The native input manifest is `native-source-manifest.json`, 2410 bytes, SHA256 `eb360866484b7072e9898464887fab63b1927eb685f1f4409e70531026dd274f`. It freezes all 12 source inputs, the original 3471-function parent, the 89-function fixture and the reference/custody reports. The mathematical source stage was reviewed separately at commit `f6be79d83053d8393c726478af2c9265e335142f` and subsequently independently integrated on main.

## Actual recurrence and checks

The native process handled 151 normal frames: 26 initial configurations, all 124 original updates, and one independent scalar-control frame. Each next update uses the preceding **actual native** parameter and state buffer. The Python client writes only initial zero state, input gradients and raw option words; it does not compute optimizer updates or substitute expected intermediate state.

The matrix is the unchanged `cases.json`: all 16 centered/momentum/decay/maximize combinations, repeated steps, absent gradients, present zero gradients, default alpha 0.99, alpha 0/0.5/1, a vector prefix and scalar tail, zero learning rate, tiny positive options that round to F32 zero, empty tensors and F64 scalar step state. The native checks include 41 absent-gradient whole-buffer identities, 124 unchanged gradient snapshots, and 125 unchanged disabled-state snapshots. The source-model result and fixed reference result remain separate prior evidence.

The native scalar controls verify maximize before coupled decay, computing the alpha complement in F64 before F32 conversion, distinct F32/F64 step rounding, and absent-gradient scalar-step preservation. The epsilon-after-square-root case also matches its independent closed form. The numerical report retains every compared parameter, gradient and state word and all differences; no tolerance is used.

State buffers in this fixture are allocated by the test caller. The test's logical state-key presentation does not qualify lazy allocation, parameter groups, public ownership or serialization.

## Unchanged complete build and resource gates

`native_compose.py` checks the exact whole parent and every frozen builder file, reconstructs the mathematical closure and complete adapter dependency closure, verifies all new typed calls and unique SSA names, and checks each retained body byte-for-byte. The original `partition_portable.py` then checks and partitions the complete fixture into three units.

Two independent cold builds use the original `linker_image16_v1/portable.py` entry point and its complete original-source inverse. Each build has 16 retained products; all product bytes and modes are identical across builds. Build reports retain their own timing records and are independently pinned. No objects are reused. One of the byte-identical executables is then run against the entire frozen matrix.

The original limits are unchanged: 16 MiB executable image, 32 MiB linker input, at most 64 objects, 8192 instructions and 256 functions per unit, 1 MiB unit source/object, 16 parameters, three results and an 8 MiB stack budget. The existing stack gate reported 30,544 required bytes including its 4096-byte reserve. No separate machine-code investigation was performed.

Every phase runs under the original process supervisor with its 1200-second timeout, complete stdout/stderr records and original completion checks. The outer resource sampler retains its original implementation and full source inverse, 3600-second enclosing timeout, startup disk/memory bounds, 2 GiB reserves, output ceiling and two-second sampling interval. It took two samples, observed no violation, and completed with exit code 0, both streams at EOF, zero stderr and no forced cleanup. The actual native process likewise exited 0 with both streams complete and no stderr.

## Retained evidence

The Git evidence directory is `reports/rmsprop_math_f32_v1/native-v1/`. It includes the complete fixture source, source proof, both build reports and product lists, numerical report, resource report, original supervisor terminal, complete input list, original execution request, failed first attempt and an inventory of every retained artifact.

`retained-output-manifest.json` accounts for **109 files / 6389118 bytes** under host `desktop`, root `/tmp/HeptaTorch-rmsprop-native-math-H-v1`. It includes both compiler/linker snapshots, both complete native product populations, all phase requests and streams, all 151 request/reply frames and the original failed attempt. Its identity is 20801 bytes, SHA256 `b7b9573a90672d47660e5df236db4beff6e2bf42727666ab8db3b04429dcc480`. Binary products and full binary transcripts remain at that retained root and are fully pinned; they are not embedded as text in Git.

The native input transcript is 126192 bytes, SHA256 `3a79ca1e02f33c484cc02b9cf148225ce28dd1a7012498ea327ccf964d2c1b1e`. The native output transcript is 111696 bytes, SHA256 `2beab551da8d8ddc96c4405c21a600494000939d2ae36ad25df034eabc74b45e`.

The first attempt stopped during input admission because its command used the local custody-report filename on the remote host. No compilation occurred in that attempt. The corrected command points to the original reference's `observed/report.json`, whose complete bytes match the frozen custody identity. It writes to a fresh output directory. No source, case, predicate or budget was changed.

## Reproduction

Run `native_resource.py` with Python `-I -S -B`, supplying the original 3471 parent, a directory containing all eight byte-pinned builder files, the pinned compiler and linker, the original supervisor, the complete fixed reference and its custody report, a resource-accounting repository and a fresh output directory:

```bash
python3 -I -S -B native_resource.py \
  --parent /path/to/3471/aggregate.hepta \
  --builder /path/to/frozen/builder \
  --compiler /path/to/stack-module-compiler \
  --linker /path/to/stack-linker-session \
  --supervisor /path/to/original/process.py \
  --reference /path/to/reference.json \
  --reference-custody /path/to/reference/custody/report.json \
  --repository /path/to/resource/accounting/repository \
  --output /new/math-fixture-observation
```

The recorded `native-request.json` and `complete-inputs.json` give the exact executed paths and whole-file identities. A successful result ends with `PASS_RESOURCE_OBSERVED_NATIVE_FINITE_RMSPROP_MATH_ONLY`.
