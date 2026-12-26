# Shared graph classification: finite static replay

This package contains a frozen, isolated owner27 transformation. It extracts the identical 239-operation classification block from `publicinspect_typed_body_v1` and `native_f32_owned_graph_query_r46_v1` into `capacity_graph_classification_shared_r46_v1`. The helper returns the original class and provenance words plus three Boolean flags packed into one word. The original branches and all ordered opaque reads and checked operations remain unchanged.

## Run the declared local check

From this directory, with a standard Python 3 interpreter and assertions enabled:

```sh
python3 -I -B -S replay_local_static.py --output /absolute/fresh/output-directory
```

The output directory must be new and outside this package. The runner verifies every member listed in LOCK.json, reconstructs the complete owner transformation in both directions, replays the finite typed effect proof, and inspects the two recorded ELF objects. It executes no compiler, source-admission gate, cold build, native runtime, Torch, linker, or network operation. Its report is a local static replay result.

## Exact source scope

The two complete original functions contain 154 blocks in total. Both classification blocks are replaced; the other 152 blocks remain byte-for-byte identical. The proof retains all 239 original operations, four opaque calls, the checked shift and their order. Each opaque result remains independent and arbitrary. All eight assignments of the three Boolean flags are checked.

The two complete original caller bodies and their exact edges are included and checked against both complete owner units. The other 111 owner functions retain their source bytes and recorded symbol sizes. There are 113 to 114 definitions and 241 to 242 signatures. All old signatures, exports, import ordering, cross-owner dependencies and the original 14 limits remain checked. No existing public API is activated or replaced by this package.

The frozen 82-source/14-client identity maps and original input ledger are included as historical provenance. The original static preparation read those 96 files. This local runner checks the preserved maps and the included complete owner/caller material; it does not claim to reread all 96 private parent paths or rerun the ancestor admission chain.

## Recorded isolated compilation

The package preserves the two original ELF objects and full recorded measurement streams. The original measurement used the fixed compiler under the original 330-second outer budget, 4 GiB memory limit, two 120-second child budgets, and the original FIFO/14-limit controls. No compilation is performed by this package.

| Recorded owner27 quantity | Before | After | Change |
| --- | ---: | ---: | ---: |
| ELF text bytes | 836,462 | 830,886 | −5,576 |
| Complete object bytes | 955,320 | 950,136 | −5,184 |
| External relocations | 958 | 957 | −1 |

These are isolated owner27 measurements. They do not establish a linked-image reduction, a full 65-product build, whole-program stack compliance, native graph behavior, garbage collection correctness, or complete PyTorch compatibility.

## Stack formula boundary

Under the original fixed compiler formula, the caller frame decreases by 3,632 bytes while the new helper frame is 4,608 bytes. Including the 16-byte call/saved-frame overhead gives an estimated classification-path increase of **992 bytes**. The runner recomputes the relevant SSA-name counts and this formula. This is a formula-derived estimate, not a completed whole-runtime stack qualification.

## Historical failure and exact projection

The first static checker failed because its expected ABI used Python strings while the original builder returned byte strings. The second checker changes only that one expected-ABI assertion to byte literals. The original transform and every HIA byte remain unchanged. The complete verifier repair and both verifier endpoints are included.

The three original job records comprise that one failed checker, the successful corrected static preparation, and the successful two-object measurement. Their original six-file contents and exact private identities remain in the private publication archive. Public records retain complete metadata, streams and code endpoints with consistently projected host paths, job identifiers and nonces. Original content pins remain available; public pins bind the projected bytes. Numeric JSON values retain Python integer precision.

The original transform, verifier, parsers, HIA, effect proof, owner inverse and recorded objects are included without byte changes. Identity projection applies to historical metadata and control records. Projected control endpoints have newly computed complete forward/reverse edits; archival original offset records remain identified as archival. The private archive preserves every original byte and the full mapping. The public package contains no claim that projected process metadata is the original host metadata.

FILES.json and LOCK.json provide member hashes and Git blob identities without self-reference. No original source, running job, active client, or measurement output is modified.
