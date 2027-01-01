# Explicit 917d -> c24a42 -> ee60 -> 6e6f5e fresh65 native entry

This is a separately pinned one-shot native recipe for the public SGD empty-zero-stride HIA successor. It does not reuse the queued ee60 run, previous objects, a previous image, or a previous native qualification.

## Exact source chain

Each runtime is 15,674,964 bytes.

| Stage | Complete runtime SHA256 | Unchanged application controller |
| --- | --- | --- |
| Original compact/shared baseline | 917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2 | Original full 113-file preparation |
| CP150 positive empty strides | c24a42acfaa059d30073dfe17d9342a3bf34867f5bbfd8e7c2c43bbe798211c8 | Git 46c9f368f39d50fab1ffa8fdf2d2d50ebfdbe5e4 |
| CP151 zero empty strides | ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2 | Git 1cae964f9ab08de3d04f40168dd2f2dd426811cb |
| Public SGD zero strides | 6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd | Git 0515228621b561b06453411b1793db79cfb6ce21 |

The final profile is the unchanged 26,534-byte SGD profile from package ledger a3b580bd5467bf928f11097082b04f04ebce893e: Git da037df4d11544a0a3c65d3f711d2ac023aabf94, SHA256 bc98e5e293a014633570d8125b4715729844e8bc8557b57f582ca5d2b9f7ca2a. The final manifest is Git 5d1094a49a6ec581efb7a47c445764e9a074c3e6, 12,332 bytes / 5e3b53767bbf90dcfd50fd4fbe008516a0e8a9f381309f0b14e07d49dc17bfd1.

Relative to 917d, exactly four source members change: runtime.hepta, manifest.json, alpha_f64_partition_r39_v1.hepta and scan3920v1_04.hepta. The other 106 source members remain identical. Relative to ee60, only runtime, manifest and scan3920v1_04 change; its other 107 source members remain identical. The two active helper bodies also remain unchanged. These two comparisons are recorded separately.

The underlying HIA changes are the existing te_empty_contiguous successor and the existing one-comparison tb221_contiguous successor. The new native entry adds no HIA algorithm, Python replacement for HIA behavior, ABI change, source-budget increase or qualification change.

## Complete original recipe and fixed inputs

INPUTS.json binds 90 complete fixed files, totaling 9,819,675 bytes. It retains all 58 original preparation dependencies and adds the exact source applications, original and final profiles, original preparation body, controller inverses, complete fixed protocol and one-shot workflow.

PREPARE.py performs these operations serially:

1. Run the unchanged original full 113-file preparation.
2. Run the unchanged CP150 application against the complete original 64-unit source tree.
3. Run the unchanged CP151 application against that complete output.
4. Run the unchanged SGD application against the complete ee60 output.
5. Materialize the exact final 110 source files, the two original active helpers and the final profile.
6. Recheck all 64 source units, whole source bodies, ABI, exports, counts, module dependency graph, complete input versions and resource observations.

Every application retains its complete forward and inverse runtime/unit relation. COMPLETE_PREPARATION_EXTENSION.json also binds the complete original ee60 preparation source and its exact forward/reverse extension. COMPLETE_CONTROLLER_DERIVATIONS.json restores the four original native controllers in full. Their computational code and coverage remain unchanged; only fixed input identities and isolated paths differ.

The four native stages remain in their original order: source, toolchain, native, machine. The toolchain stage retains all four independent processes. The native stage performs 64 fresh unit compilations and one fresh final link. The machine stage retains every original object decode and complete stack-path check. No old object is reused.

## Original resource envelope

| Stage | Wall limit | MemoryMax | Nice | CPU setting |
| --- | ---: | ---: | ---: | --- |
| Complete preparation, including all three applications | 180 s | 2 GiB | 19 | Original LimitCPU=120 and RLIMIT_CPU=120 |
| Each unchanged application | At most 120 s, within remaining aggregate wall time | Same 2 GiB service | Inherited 19 | Original RLIMIT_CPU=90 |
| Source | 600 s | 4 GiB | 0 | Original LimitCPU=infinity |
| Toolchain | 600 s | 4 GiB | 19 | Original LimitCPU=infinity |
| Fresh native65 | 600 s | 4 GiB | 0 | Original LimitCPU=infinity |
| Machine64 and stack | 600 s | 4 GiB | 19 | Original LimitCPU=infinity |

Preparation uses the exact isolated service name for the actual GitHub run/attempt. The original protocol retains nonblocking real pipes, reading to actual zero-byte EOF, direct child reaping, process-group exit, complete descendant-cgroup observation, owned-descendant cleanup and same-path/device/inode resource binding.

The new protocol additionally retains each full cpu.stat observation at baseline, during phases, after actual child exit and at final resource checks. It rejects missing, malformed, duplicated or decreasing-from-baseline CPU counters and observed cumulative cgroup usage above 120,000,000 microseconds. This is an additional observed-budget refusal. Periodic sampling is not represented as a new hard CPU limit; the original systemd and process CPU settings remain unchanged.

All 14 original source/object/image/link/stack limits remain exact: 1 MiB source and object limits, 256 functions, 2,560 blocks, 256 blocks per function, 8,192 instructions, 16 parameters, three results, 64 objects, 32 MiB link input, 16 MiB image, 8,384,512-byte stack path, 8,388,608-byte stack and 4,096-byte reserve.

## Actual preflight results

These checks ran on the primary executor. They are source and fixture diagnostics; they are not Linux cgroup or native execution admissions.

- Complete source preflight: PASS in 12.450823685 seconds. It checked the full original 113-file package, executed all three unchanged source applications, then checked the full final 113-file package with the original builder. All 64 units, 4,483 functions, 44,388 blocks, 210,013 instructions, 4,494 exports and the complete module dependency graph were preserved. The three full application reports and exact stdout/stderr bodies are retained.
- Six complete source-relation refusal controls passed: missing controller, wrong edit population, unauthorized computational change, enlarged source budget, missing intermediate runtime identity and inherited runtime qualification.
- Both cross-profile controls passed at the exact initial profile-size boundary: ee60 entry with SGD profile, and SGD entry with ee60 profile.
- Resource-predicate fixtures: all 20 passed, with two positive cases and 18 refusals. They exercise the exact fixed predicate using explicitly synthetic observations, including the exact 120-second boundary and one microsecond above it. They create or read no cgroup and claim no resource enforcement.
- Workflow preflight: PASS in 0.366918554 seconds. All 90 complete inputs were read and matched to their Git identities; 33 Python ASTs, 41 JSON documents, eight Bash scripts and six workflow refusal controls passed. The complete workflow equals the documented original-recipe transform.

The source diagnostic used the previously audited 94,789,383-byte Owner-fusion artifact only as a source-body carrier. Its previous native result is not inherited. The official recipe reconstructs the original sources from the fixed committed source capsule and applies the three HIA successors itself.

The original SGD source ledger 88c38bb127c558d6df8a28a8c0df965c8a2da7b8 retains its six finite VM cases, five source semantic mutants, complete body/caller inverses and historical failures. Those diagnostics are neither replaced nor weakened here, and they are not rerun by this native entry. In particular, their existing lack of aggregate cgroup qualification is not converted into a new qualification.

## One-time installation and complete evidence

The workflow is .github/workflows/heptatorch-empty-sgd-zero-fresh65-once-v1.yml. It runs only on main pushes changing this directory's fixed TRIGGER.json, only for attempt 1, and only for TrillionniumFoundation/HeptaTorch. There is no schedule, workflow_dispatch, report-path trigger or automatic rerun. Its independent concurrency group does not cancel another run.

The first step sets the isolated output root through GITHUB_ENV. The existing non-cone sparse checkout is extended only for the complete pinned input closure. No job-level runner.temp context is introduced.

All original report/stream readback remains. READBACK_EXTRA.py adds the complete third application report/streams and transports the complete new image and all new object bytes in bounded gzip/base64 log parts. The original 64 MiB raw and 24 MiB stdout budgets remain unchanged; complete artifacts are also uploaded, including failure paths. Missing evidence is recorded as missing and never counted as a pass.

Install the complete ledger atomically after, or together with, the exact SGD package-propagation inputs. The root coordinator alone writes the ref. Once installed, this is a new candidate run; it does not cancel, retarget or rerun the existing ee60 workflow.

No fresh65, machine64, runtime, application, whole-frontend, full-SOURCE, Core or universal SGD qualification is granted by this preparation package. The original numerical/Owner transaction obligations and original denominators remain unchanged.
