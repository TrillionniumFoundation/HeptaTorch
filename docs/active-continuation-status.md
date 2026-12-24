# HeptaTorch HIA continuation — current verified state

Branch: `hia/continuation-20261215`. Latest execution-entry publication: [c8f0f10](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c8f0f103bbe5d34d64656f95b5312b5031bbbcd8), following the Union client14 correction [de2c789](https://github.com/TrillionniumFoundation/HeptaTorch/commit/de2c78941100e4604bb130ab7d91a88d537788c4) and explicit DType fixture successor [cc0cd78](https://github.com/TrillionniumFoundation/HeptaTorch/commit/cc0cd78a2c09ba91bffcbf7da4f99729c4b41be7).

**Full acceptance remains HOLD: 0 of 17 complete gates is closed.** The unchanged frozen ledger contains 2,590 native and 688 derivative declarations, with no complete native declaration qualified. Baseline `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` is the repository's frozen source contract, not a claim about the newest upstream release.

## Actual execution results

| Work | Original run / head | Result and scope |
| --- | --- | --- |
| Operator Union SOURCE and two cold builds | [51659395819](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51659395819), `de2c789` | PASS. Two builds of 52 units plus a link: 106 tool processes, 112 complete product instances, all 56 corresponding products byte-identical. Each build preserves 48 original objects and verifies 22,179 physical relocations. Application execution and numeric qualification remain false. |
| DType metadata / Owner binding | [51649593388](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51649593388), `a07fa36` | Actual job passes three cold images, fixed Torch reference168 and both public candidates. It reports 166 finite numeric observations and 42 Owners per candidate, with mutual equality. All 336 reference before/observed files are in the complete console capture. Public input creation and target-source/wheel equivalence remain unqualified. |
| Original integer operations and Heaviside | [51653391162](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51653391162), `8584610` | PASS: 50 original cases / 183 actions plus 52 Heaviside cases / 52 actions. Root read all 102 case files, compared all 215 successful logical byte strings with complete Torch snapshots, and retained 20 reported atomic refusals. All 102 input regions remain equal and public/geometry holds are released. Original readers verify 11 stopped native processes and eight stopped parent phases. Public Heaviside API and Bool-clone qualification remain false. |
| Backward inputs after Enum fixture correction | [51661325648](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51661325648), `cc0cd78` | Actual SOURCE passes. Cold A then fails at `public_backward_inputs_v1`: 51 modules compile, the 52nd invocation exits 2 after 0.023534357 seconds with complete empty stdout/stderr. Link and cold B do not start. Two-cold qualification remains false. |

The complete finding and original report links are in [root-complete-observed-results.json](../continuation/actual_collector_terminal_recovery_v1/actual-results-v422/root-complete-observed-results.json). DType console coverage is 409 whole / 25 index-only / 1 missing role; its large public readbacks remain indexed and were not reconstructed. Heaviside native coverage is 159 whole / 18 index-only / 5 missing roles. Index-only records are not treated as complete locally recovered bodies.

The Union image is 16,117,760 bytes, SHA-256 `fb70332964225463c269b27b1b1a70eece74f4181fb580c5c42a907936e4cca3`, from aggregate `96534b0` with 4,211 functions / 43,201 blocks / 198,514 instructions. The separately tested Heaviside image has equal size but SHA-256 `df1edb149f4f9e4af0b41a51b4192ffbb792b1025cef9b407a078024d1efec12`. Results do not transfer between those images.

## Active implementation blockers

### Selected-input HIA compilation

The failed module is 68,159 bytes with SHA-256 `101bb37759f546056576b7003b1bd2d2053e00819d6c806d758d9a6e859d7543`. SOURCE review found an unreachable `block done` in each of `backward_inputs_check_node_v1` and `backward_inputs_release_saved_v1`. The frozen compiler requires every block to be reachable. A minimal 112-byte deletion and new 53-module producer are being prepared, with complete function inverses, 19-function reachability checks and the two original bad-block controls. Actual corrected compilation remains pending; the original silent exit2 is not represented as an observed compiler error43 diagnostic. Original signatures, numeric plans, deadlines and all 14 limits remain fixed.

### Descriptor-page reclamation

The original [backward Owner run51649932442](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51649932442), head `ff039eb`, still fails the unchanged eight-table-zero condition on the first before-image case. Two original cold builds and reference28/46 completed; later native phases did not run.

Independent complete decoding and re-encoding preserved all 54,610 u64 words of the 436,880-byte Owner. Live counts are `[0,1,0,0,0,1,0,0]`: descriptor page 0 retains one Storage / Hold pair. Root replay completed 118,174 checks, including 18 codec controls. This is analysis of the captured Owner, not a new native run. See [complete root decode](../continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/independent-actual-decode-v1/root-complete-review.json).

A single-function experimental `ua2019_entry` candidate and full unit are preserved in [HANDOFF.json](../continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/HANDOFF.json). The candidate has SOURCE-level observations only and is not activated as a production image. Its observable changes are explicit: empty-page reclamation rebases `nextnode` and its high-water statistic, and can change old reset refusals from 6 to 7 while changing a zero reset counter to 1. Creation counters and slot generations are preserved. The bounded header peer records 181 fixed writes, 138 exact-getter reads and 2,334 unresolved local `putw` address expressions; it does not claim all extended protocols safe. Production apply/manifest integration, actual compilation and original public backward cleanup/numeric gates remain pending.

## Published execution entries

Commit `c8f0f10` added 85 files after verifying 410 current paths and 68 fixed retained paths. It activates:

- `.github/workflows/hia-current-operator-inputs-union-fixture-source.yml`
- `.github/workflows/hia-current-operator-inputs-union-two-cold.yml`
- `.github/workflows/hia-public-backward-inputs-native.yml`

The integrated 070 source before the pending dead-block correction contains 4,230 functions / 43,417 blocks / 199,422 instructions in 53 units. Its SOURCE gate retains 506 complete outputs and 1,438 metadata checks. Each cold requires 53 compiles plus one link, 57 products, 46 exact original objects and 22,398 relocations. The selected-input entry preserves 35 cases / 57 steps / 48 backward attempts and the original None before/after workload. These are required populations, not completed native results.

Independent hosted reviews include core62,516; fixture1,959 over311 whole files; two-cold caller2,631 over316 files; native caller1,132 plus baseline1,567 and ordered370. A separate audit-only correction makes parallel reads register findings in declaration order. Root forced reverse completion of four complete inputs and obtained the exact original 327,936-byte finding without normalizing the result; see [controlled replay](../continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/audit/ordered-review-v1/root-complete-review.json). The earlier unretained mismatch's cause remains unproven. This audit correction changes no production or workflow pin.

## Full rewrite and recovery

Complete operator declarations, full autograd/higher-order behavior, Python/C++ frontend coverage, all devices, distributed execution, compiler/export, serialization, data pipelines and the other full gates remain open. Finite tests, source counts and cold builds are not completion percentages.

Earlier pinned results remain in the [previous verified status](https://github.com/TrillionniumFoundation/HeptaTorch/blob/cc0cd78a2c09ba91bffcbf7da4f99729c4b41be7/docs/active-continuation-status.md). The v103 recovery overlay preserves 76 closed job-log budgets, 156 legacy closed runs and 88 fixed specifications. Closed logs/artifacts are not requested again. No periodic continuation automation or claimed 40-hour completion is introduced.
