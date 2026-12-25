# Remaining NLL dimension reads: finite static package

This package reuses the existing `capacity_f32_nll_dimensions_r46_v1` helper at three sites in two current owner19 functions. It contains the complete original and changed functions, the unchanged helper, both complete owner19 source units, the original typed parser, transform, verifier, caller scope, complete effect proof, all finite changes and their inverses, and the historical two-object measurement records.

## Run the local static replay

Use Python 3 with assertions enabled and a new output directory outside this package:

```sh
python3 -I -B -S replay_local_static.py --output /absolute/path/to/fresh-local-result
```

The command verifies the complete LOCK inventory, applies and reverses all three literal changes, replays all eleven full blocks, reproduces the original effect bytes, checks the complete owner19 inverse and original fourteen limits, and checks the original measurement controller adaptations and complete historical records. It writes `REPORT.json` and `FINITE_ALL_U64_FULL_FUNCTION_EFFECTS.json` to the fresh output directory.

This is an explicitly local static replay. It does not run source admission, restore or revalidate an ancestor 82/14 tree, compile, link, execute a native program, or run Torch. The published units and proofs are not a replacement for the original cumulative source and cold gates.

## Exact change and boundary

`classnll3410_forward_none` has two changed sequences, selecting batch and columns respectively. `classweight3471_forward_reduced` has one changed sequence selecting batch. The existing helper and all other owner19 definitions remain unchanged. No helper, signature, import, export, or public ABI is added.

Each sequence preserves one descriptor call and four ordered word reads: rank, offset96, a second independent offset96 read, and offset104. Both offset96 results remain independent arbitrary values. Addresses retain wrap arithmetic. The proof assumes neither read stability nor a fixed rank. Every full-block checked operation, floating-point call, write, error, Saved operation, edge argument, and return is preserved.

The two changed functions rely on their original callers: each route first requires its existing nonzero `valid_f32` result, routes the same input through the original rank-at-most-two branch, and then preserves the original constructor admission/allocation path. The changed callees are not described as self-guarded. Long target and optional weight contracts, spatial branches, and existing rejection behavior remain unchanged. Geometry remains opaque.

## Historical measurement

| Measure | Original | Candidate | Change |
|---|---:|---:|---:|
| Owner19 source bytes | 419478 | 418310 | -1168 |
| Owner19 IR instructions | 4820 | 4790 | -30 |
| Executable ELF section bytes | 459728 | 458429 | -1299 |
| Object file bytes | 567480 | 566112 | -1368 |
| External relocations | 772 | 769 | -3 |

The two object files were produced once with the original compiler under the accepted FIFO controller. The eleven utility functions remain byte-identical to the successful template. Nine controller adaptations, twenty request changes, and three launch changes have complete inverses. The original fourteen limits, two 120-second compiler timeouts, and 330-second/4-GiB outer limit remain fixed.

There is no linked-image measurement or behavior qualification for this increment. The existing 86016-byte common-image shortfall remains the last measured common result; these object measurements do not establish cumulative closure.

## Preserved history and privacy

All six original jobs are represented with their complete six UTF-8 durable records in per-job history archives. Four jobs succeeded; two failures remain explicit: the initial scope intake incorrectly treated an external declaration as an owner19 definition, and the initial measurement preparer attempted to serialize a call set directly. Their complete repairs are retained. The first failure occurred before candidate construction; the second occurred before any compiler launch. Neither failed preparation is relabeled as a test success.

HIA, transform, verifier, typed-parser and complete effect bytes are unchanged. Public history uses consistent same-width placeholders for real job identifiers, launch nonces, invocation identifiers, operator locations, and related encoded appearances. Original bytes and full public/private inverses remain in the private handoff. Original content hashes and witness hashes refer to the unprojected records; the origin index separately binds the actual public bytes. Numerical values and splice coordinates are unchanged. The privacy scan has no exceptions.

No compiler executable or object binary is bundled. The historical object pins and independent complete ELF measurements are included for review; the local command does not regenerate them.
