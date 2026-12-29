# Portable native descriptor-page cursor increment

This entry restores the exact combined47 source package, applies the existing
whole-SSA page-cursor derivation to HIA, and runs the original complete native
builder. The derivation can be reproduced from a fresh checkout and explicit
compiler/linker paths.

## Source contract

The input is runtime/combined47_native_r47. Both the archive and index must
match their pinned SHA256 values. All 110 files are verified: 82 source/build
files, 14 matching-client files, and 14 canonical-client files.

The derivation in
tools/current_runtime/query_page_cursor_whole_ssa_r47_v1/source-draft
contains 12 forward edits. Every unique anchor must match. All 12 inverse
edits must reconstruct the original function byte for byte.

The HIA change is confined to native_f32_graph_external_owner_r46_v1.
The scan still visits the complete historical descriptor range. A cursor
advances by the existing 672-byte descriptor stride and refreshes its page
base at 256-descriptor boundaries. The original graph-owner tests,
raw/enabled lease counting rules, and rejection order are preserved.

Exactly three restored files change:

- source82/tools/current_runtime/source/runtime.hepta
- source82/tools/current_runtime/source/units/scan3920v1_27.hepta
- source82/tools/current_runtime/source/manifest.json

The other 107 files, including both complete 14-file clients, remain identical.
The function keeps its 115 instructions and adds three control-flow blocks.
The complete source has 4,461 functions, 44,272 blocks, and 211,637
instructions. Unit 27 retains 256 signatures and 8,112 instructions.
Imported signatures and all 14 original limits are checked.

## Reproduce

Use Linux and Python 3.12 or later with assertions enabled. The output must
not exist and must be outside the source package.

~~~sh
python3 -I -S -B tools/current_runtime/page_cursor_portable_r53_v1/apply.py \
  --source-only --output /tmp/heptatorch-page-cursor-source

python3 -I -S -B tools/current_runtime/page_cursor_portable_r53_v1/apply.py \
  --output /tmp/heptatorch-page-cursor-native \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session
~~~

If both tool paths are omitted, the entry uses the repository's original
restore_tools.py. Explicit paths avoid that optional restoration dependency.

The original builder is called unchanged. All 64 compiler children, one
linker child, and complete output streams must be recorded. Objects are not
reused. The original 600-second stage wall limit, 4-GiB address-space limit,
and all 14 static limits remain unchanged.

| Candidate image | Value |
| --- | --- |
| Bytes | 16,769,024 |
| SHA256 | 7679d0be7d2a76966a968b04151d0361ef5c1dea7eef607c99f6c8c7b9036505 |
| Original image limit | 16,777,216 bytes |
| Remaining image space | 8,192 bytes |

Outputs include CUSTODY.json, the full candidate SOURCE_INDEX.json,
REPORT.json, the 110-file assembly, and original native/build.json.
Final checks reread the original package and derivation inputs and all 110
candidate outputs.

## Native checks and scope

tests/page_cursor_native_r53_v1 observes native descriptor counts at
11 boundaries for 12 dtype/rank cases. It checks graph ownership, retained
backward gradients, Node collection, final audits, and exact frame replay.
A new live graph created after descriptor 1025 requires finding owners on
a later page.

The original combined47 image is built independently with r50.py.
Each unchanged client uses the same controller on both images.
compare.py requires the complete observation files and every original
capture and replay request/response byte to match.

Public descriptor counts, owner queries, and native audits are observed.
Every raw page address and complete private owner table are not exposed.
The finite evidence does not establish unrestricted SOURCE admission, all
3,043 compatibility obligations, or a complete PyTorch rewrite.

probe_grad_clear.py retains a separate expected-success grad=None
regression. Refusal is a failure; it is never counted as a successful
page-cursor case.

evidence/OFFLINE_EXECUTION_CHECKPOINT.json is explicitly a summary of
observations before the previous environment disconnected. It preserves
failures and unknown outcomes, and does not reconstruct unavailable raw
reports. Fresh execution evidence is kept separately.

## Related machine evidence

The matching native image has separately published [complete machine and independent graph evidence](../page_cursor_current47_machine_r47_v1/README.md), reviewed at commit 4e79591065cf338712cccdbd0a7e9c0615084757. That packet binds the same 7679d0be image and records 8,367 nodes, 28,191 edges, a 460,896-byte maximum path, and a 464,992-byte required stack including reserve. Its SOURCE, numerical, and full3043 admission boundaries remain explicit. The checks in this directory add reproducible cold construction and the finite behavioral comparison described above.

## Recorded fresh execution

Both independent complete cold builds passed: the candidate ran 64 compiler children and one linker in 86.350 seconds; the original baseline ran the same complete 65-child build in 112.729 seconds. Their full original reports are in evidence/COLD_REPORT.json, evidence/COLD_BUILD.json, evidence/BASELINE_COLD_REPORT.json, and evidence/BASELINE_COLD_BUILD.json.

The four fixed native suites all passed 12/12. Both baseline/candidate comparisons passed with all observation bytes and all original capture/replay stream bytes equal. The complete results, including the separate six-case failing grad=None contract on both images, are in [the native evidence report](../../../tests/page_cursor_native_r53_v1/evidence/REPORT.json).
