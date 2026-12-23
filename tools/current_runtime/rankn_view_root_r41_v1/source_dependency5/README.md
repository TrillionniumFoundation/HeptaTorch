# Original source33 dependency restoration

This increment closes the missing original wheel dependency for five unchanged
source profiles: signbit, typed_index_select, indexed_f32, forward_nograd, and
join_forward. Their native source domains remain unqualified. The original
complete source33 preflight still reports **14 passed / 19 failed**, both before
and after restoration. All five profiles remain failed at their original
source-inverse predicates.

## Missing dependency and recovery

The isolated original source33 consumer did not contain a build directory.
The unchanged pinned_reference_custody.py requires the complete official wheel
member manifest and build/pytorch-reference-wheel.whl. The manifest was present;
the wheel was absent. Its exact size is 209,530,490 bytes and its SHA-256 is
0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3.

The restore.py CLI accepts only the frozen eight original source inputs in
INPUTS.json and this exact wheel. It creates missing destination parents,
streams an independent copy, checks the complete copied bytes, publishes
without overwriting an existing target, and checks the final independent file.
Every input read records size, SHA-256 and all nine physical identity fields.
An existing correct wheel is verified without mutation. Conflicts, symlinks,
nonregular files and multiple-link inputs are rejected.

    python3 -I -S -B tools/current_runtime/rankn_view_root_r41_v1/source_dependency5/restore.py \
      --repository /absolute/path/to/frozen-original-source33-consumer \
      --wheel /absolute/path/to/the-fixed-original-wheel.whl \
      --output /absolute/path/to/new-dependency-evidence

The repository argument is the restored original consumer whose eight inputs
match INPUTS.json. The input wheel must already exist. The helper does not
install or import Torch, alter an observer or expectation, launch a native
image, change Make, or promote a default profile.

## Actual validation and retained failures

The first one-off copy attempt failed because it tested free space in the
missing build directory. Its request, traceback and terminal receipt are
preserved. The corrected copy restored the original wheel. The unchanged
complete original preflight then reached its genuine exit 1 with 14 passes
and 19 failures.

The shipped helper was subsequently executed in four controls:

| Control | Actual result |
| --- | --- |
| Fresh frozen input subset, entirely missing build directory | Restored complete original wheel, exit 0 |
| Repeat over that same destination | Verified bytes and physical identity unchanged, exit 0 |
| Pre-existing wrong destination bytes | Rejected with exit 2 and preserved the conflict |
| Actual original source33 consumer | Verified existing wheel and all eight inputs unchanged, exit 0 |

Formal control process 1a2a1fd8cb4-d253-116b7 completed with authoritative exit 0,
complete durable output and confirmed terminal publication. test_restore.py
runs these same controls with fresh outputs. Source wheel and accepted inputs
remained unchanged.

The five former FileNotFoundError failures now reach these existing guards:

| Profile | Remaining original guard |
| --- | --- |
| signbit | Complete 799-function source inverse precedes unchanged 775-function predecessor predicates |
| typed_index_select | Complete 799-function inverse and all original F32 AD bodies retained |
| indexed_f32 | Complete actual F64 view source inverse before original forward predicates |
| forward_nograd | Same original F64 view inverse guard |
| join_forward | Same original F64 view inverse guard |

The comparison.json preserves both complete traceback records for each
profile. The original 33 stage names, every failure, and original 35-group /
16,365-case plus mandatory F64 1,124-case / 1,175-session requirements remain
unchanged. Shared accepted input byte/mode records agree across both full
preflight runs. A 33-stage source preflight does not execute those 16,365
numerical cases.

## Exact evidence and scope

The evidence/dependency5-complete.tar.xz contains both complete source33 output
trees, original reports and stage results, the first failed copy and corrected
copy process records, all four controls, the exact eight source inputs, helper
sources, raw process streams and authoritative terminal receipts.
member-index.json records every payload size/SHA and observed physical
identity. Every archived member was read back and compared. excluded-index.json
records the 209 MB wheel copies and duplicate fixture inputs retained on AI395.
The complete wheel bytes were actually read, copied and checked; they are not
duplicated in Git.

The product remains root64 source
9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324
and native
d50f69524d9217e791082347bc155174f070a09e04dd69a1806aa95f8b79017a.
This increment changes neither product. The separate original F64 execution
remains 1,174 passed / 1 failed out of 1,175. Original source admission, complete
original35 execution, default promotion and the full PyTorch rewrite remain
unqualified here.
