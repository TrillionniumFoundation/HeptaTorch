# Typed clone/view native integration, revision 45

This increment continues the HIA implementation. The public runtime remains bounded and the full PyTorch rewrite gate remains HOLD.

## Implemented HIA behavior

- Empty typed gradients retain the complete descriptor and ownership checks while accepting the existing empty-layout convention.
- Retained-gradient capture handles empty source/output tensors without requiring a positive storage extent; nonempty copy/add remains the prior implementation.
- The bounded two-expanded-axis zero-stride path reduces in reverse dimension order with the existing typed pair-sum rounding.
- A clone used as a view base must pass its complete typed descriptor, source-chain and owner checks and have a nonoverlapping dense layout with at most 256 elements.
- Noncontiguous dense clone bases preserve the logical contiguous gradient produced by the existing typed view VJP. Copying the base strides onto this result would reinterpret its values incorrectly.
- The initial collector scan visits the same interval in ascending order, so it validates older ancestors before queueing newer descendants. The entire existing queue drain and all descriptor/owner validation predicates remain unchanged.

The complete 9,091,888-byte exact2748 parent is recovered by the source inverse. This candidate contains 18 replacement functions, 18 complete original aliases and eight helpers, with 2,730 whole parent functions unchanged. Function count 2774 is a source identity, not an operator-coverage count.

## Actual verification

Both independent cold builds exited 0. All 166 corresponding products across 53 units match byte for byte. Exact emitted source SHA-256: `6eeb0dbf9da41709b47c228afdb5009dce45f6a282c141e2f8fe0a6b8b209b0d`. Exact ELF SHA-256: `1e32a789206f868d9ccdf56956eb0711f0195e8a376261e0b68581000ed0dc74`.

The complete original 100-case matrix ran once on this exact ELF. Its driver exited 1: **80 PASS, 20 FAIL**. All remaining failures are the final graph-release step of the `VCVC` chain. The four other chains (`CV`, `CCV`, `CVC`, `CVCV`) pass for both Half/BFloat16, rank 5/rank 64 and slice/transpose/overlap/two-zero-stride/empty geometry. Each passing case checks two backward calls, every retained nonleaf and leaf gradient, clear/rebind, held old-gradient values, graph release and an independent complete live-descriptor sweep.

The exact finite integer reference was corrected for eight nested-transpose cases after independent physical-layout analysis. All 140 original view wire geometries remain unchanged. The separate proposal includes the complete old/new driver inverse, 100 recipes, 600 independent linear-basis checks, fixed upstream source evidence and an already-existing actual PyTorch clone-layout observation. That existing observation is not transferred as qualification of this new runtime. A new complete PyTorch100 comparison is still pending.

Earlier complete actual reports remain:
- exact2769: driver exit 1; 28 PASS / 72 FAIL.
- exact2772: driver exit 1; 38 PASS / 62 FAIL.
- exact2773: driver exit 1; 48 PASS / 52 FAIL.
- exact2774: driver exit 1; 80 PASS / 20 FAIL.

Each `numeric*-actual-complete-report.json.gz.b64` is base64 of a gzip stream containing the entire unchanged original JSON report. Its adjacent identity file pins compressed and original bytes. Decompression must match that original identity; no failed case is omitted or rewritten.

## Remaining concrete blocker

The final lifetime transition for a retained leaf-view followed by clone/view/clone still returns status 9. Original cases 020 and 021 preserve both release orders. This release path is being investigated before a separately pinned successor is built. The ascending initial scan is not a claim that every pre-existing queue or multiple-terminal ownership combination is qualified.

The admitted scope remains rank 5–64, dtype IDs 5 and 6, dense nonoverlapping clone bases up to 256 elements and views up to 4096 elements, with the special empty/two-axis reduction bounds stated above. No new higher-order AD or retain_graph=False semantics are claimed.

## Complete local original checkpoint

A separately saved Library archive, `HeptaTorch_CloneView_R44_Complete_5851.zip`, preserves 5,851 complete source/build/protocol/Owner originals totaling 871,959,918 uncompressed bytes through the frozen exact2769 matrix and exact2772 cold-build stage. All bytes and modes were independently restored with zero original-path reads and zero child processes. The ZIP is 93,272,734 bytes with SHA-256 `59d4025df4ce6064f637eff6fab03b412f6f0624ac04d12f958872d25541b7ab`. Later exact2772/2773/2774 numerical records are outside that earlier archive and remain separately preserved; their complete JSON reports are included here.
