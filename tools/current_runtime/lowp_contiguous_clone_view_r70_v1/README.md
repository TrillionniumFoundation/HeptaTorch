# Half/BFloat16 contiguous clone-to-view repair on c7

This is a source and lawful read-only component delivery for runtime `4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533`. It does not transfer the R5 native qualification or claim that the new 32-case application run has passed.

## Concrete failure and lawful input

The original R5 application job `1a2d5ae74f6-2493-eb3` completed with 26 of 32 cases and 90 of 96 stages passing. Cases 10, 11, 14, 24, 25 and 28 matched every forward observation and then received status 9 from public operation 53, before backward. Their original failures are unchanged.

Root's separate lawful capture `1a2d5b649d2-2493-f4a` replayed exactly the original 97 requests and replies for case 10, captured the complete immutable Owner before and after the refusal, and finished the native process with both EOFs. The output is a tracked Half kind-17 clone; its parent is a valid tracked kind-44 typed view. All eight tables and all 84 words of every live descriptor were checked. The eleven original capture files, including the compressed complete Owner, are preserved by `inputs/lawful-prefix-custody-v3/`.

Original predicates actually returned clone_structure=1, original clone node_valid=0, and complete normalization_cast_graph=1. The original half-view selector selects the parent view but does not select the clone.

## Exact source change

Three original functions have one failure edge changed and bounded blocks appended:

1. `native_half_cast_fill_audit_r47_v1`: only its previously rejected inline Half/BF16 tracked kind-17 plain domain enters the new helper.
2. `normalization_cast_maybe_direct_r46_v1`: after the original cast and view selectors fail, the new helper can select the existing complete direct backward route.
3. `normalization_cast_backward_r46_v1`: within an already valid graph=1, after the original view selector fails, the new helper can enter the existing backward implementation.

One private helper, `native_half_contiguous_view_graph_r70_v1`, requires clean status, a valid live node, rank 0..4, dtype 5 or 6, tracked kind 17, plain root flags, the complete original graph predicate returning exactly 1, and the complete original clone_structure for every clone in a bounded decreasing-parent chain. It terminates only at the original Half/BF16 view-selector field domain. All 35 terminal-selector operations are independently checked for exact alpha equivalence after full graph validation.

The original copy, scatter, gradient allocation, capture, retained-gradient, UID binding, arithmetic, version and cleanup functions are unchanged. The shared old halfclone node validator is unchanged. All 4,719 other original core bodies and 61 other units are byte-identical. The three changed bodies are also byte-identical in the 3c capture source and the c7 parent before this patch. The seven F64-seed functions and the c7 backward-command change remain intact.

## Actual gates

- Complete113 construction and original64 source check: `1a2d5c93d70-2493-10eb`, exit 0 and both EOFs; CPU 1.557032 s / wall 1.567625 s under the original 60 CPU / 90 wall / 2 GiB construction budget.
- Separate original ENTRY source gate: `1a2d5cb1631-2493-110a`, exit 0 and both EOFs; CPU 0.413050 s / wall 0.430741 s under 10 CPU / 15 wall / 256 MiB.
- New candidate read-only VM: `1a2d5cb5c3a-2493-1110`, exit 0 and both EOFs; 737,298 steps, CPU 0.933373 s / wall 0.944445 s under the original 90 CPU / 120 worker wall / 150 outer wall / 2 GiB / 20M-step budget. New helper and audit return 1 on output node 3, complete graph returns 1, old clone node_valid remains 0, and the helper rejects the parent view as a root. No Owner write is permitted by the observer.
- Complete64 source census: 4,723 core functions, 45,765 blocks, 217,405 instructions, 64 units, 27,920 imported call instructions. All 14 limits, REL8 compiler, linker, builder and inspector bindings remain unchanged.
- Complete inverse independent reader: all 8 transport parts, all 113 old/new file pairs, the whole runtime inverse, all three changed unit pairs, metadata and ENTRY checked. CPU 0.318842 s / wall 0.376369 s under 10 CPU / 15 wall / 256 MiB.

These are source and finite read-only component results. New machine stack/calls, actual application backward, final public53 and normal cleanup remain separate root-run gates.

## Preserved failures and boundaries

The first whole-audit VM diagnostic stopped at an original global scratch cleanup write. The read-only observer rejected that write before mutation; its FAIL report remains a reader/VM limit and is not called the original native first rejection or a whole-audit PASS. Later diagnostics select pure predicates on the same immutable captured Owner.

Two source-extraction utilities initially failed on a nonexistent `status` function name and support-local duplicate `getr`; their exact original code and H receipts are retained. Neither changed production inputs.

The first two small capture-custody attempts failed at a whole-stat tuple equality assertion. The exact differing old tuple fields were not captured. A subsequent complete eleven-file observation found stable content identities and hashes, no symlinks, and no atime changes during that observation. Version 3 uses the same seven meaningful content-identity fields as the original ENTRY (device, inode, mode, link count, size, mtime_ns, ctime_ns), preserving all source files and both original failed attempts. It also verifies every ZIP member CRC, raw DEFLATE EOF, SHA-256 and Git content identity.

The full VM trace gzip files remain intact on ai395; their report pins and complete observer controls are included here, and a separate complete trace carrier is still pending. This core does not claim that all large trace carriers are already in Git.

## Reproduction and exact inverse

`source/PATCH.v1.json` contains all three complete before/after functions and the complete new helper. `source/inverse-transport-v1/INDEX.json` identifies the eight exact base64 pieces of the compressed 1,699,578-byte complete source relation. The standalone reader checks its full decompression EOF, 113-file membership, every old/new content hash, complete unit/metadata/ENTRY bodies and the full runtime reverse.

The constructor CLI is:

```
python3 CONSTRUCT_COMPLETE113.v1.py --package <exact-c7-package> --entry <exact-c7-ENTRY.py> --patch PATCH.v1.json --output <fresh-directory>
```

Its output is `<fresh-directory>/package` and `<fresh-directory>/ENTRY.py`. It never runs a native compiler, linker, native application, Torch or the source VM.
