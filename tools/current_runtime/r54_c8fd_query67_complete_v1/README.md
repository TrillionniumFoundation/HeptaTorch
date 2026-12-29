# Current R54 Query closure and complete 67-case SSA execution

The current 110-member source contains 4,470 logical functions and 4,498 scoped function instances across the original 64 units. Its independently recomputed Query closures contain 395 and 666 functions. The complete logical/scoped source, ABI, ordered call and closure checks preserve the six original private-name overlaps.

The original 51,758-byte whole-SSA model now binds the current source through three exact identity assertions. Its entire 38,652-byte VM, fixture, case and mutant callable prefix is unchanged. The target-only baseline reverses the original twelve page-cursor edits; every other current source byte is retained.

## Actual complete execution

| Stage | Job | Result |
| --- | --- | --- |
| Materialize all 19 controls | 1a2c321d44b-49c7-19098 | PASS |
| Bind all 110 current members and 12 negative controls | 1a2c323314e-49c7-190ca | PASS |
| Execute the original whole-SSA population | 1a2c323cb75-49c7-190e6 | PASS |

All three jobs have complete, durable terminal records and stdout/stderr EOFs. The model diagnostic took 7.42 seconds and 303,892 KiB maximum RSS. Its original complete population is preserved:

| Population | Completed |
| --- | ---: |
| Whole-function cases | 67 |
| Upper-bound descriptors, in exact order | 65,535 |
| Page-tail continuations | 256 |
| Byte-reader comparisons | 822 |
| Original inline pointer comparisons | 117 |
| Complete-entry calibrations | 4 |
| Cursor-algebra seeds | 12 |
| Detected semantic mutants | 6 |

Root independently replayed the complete graph verifier and the complete actual-detail verifier. The 19,798,579-byte graph and 9,463,616-byte model record were checked as exact compressed and decoded bytes, strict UTF-8 and JSON with no duplicate keys. Selected-member parsing kept the largest graph member at 158,968 bytes and the largest model member at 62,690 bytes.

Every case's outcome, recorded state, audit rows and complete descriptor sequence was compared without rounding 64-bit integer tokens. The entire 65,535-descriptor sequence was re-encoded to 2,941,296 bytes with SHA-256 `906bf9e34cab5642c69622b9074b566ad93e5f9ffb3415713a9b5d30578865eb`.

The original reports and prepared derivation retain their original pending/prepared flags. The separate complete readback and root review record which checks subsequently finished. The original launch metadata, raw MCP records, inner model streams, complete proofs, all prepared controls, whole model/factory/preparer inverses and twelve target-function edits are retained.

## Scope

The physical source composition remains `c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a`. The Query-only baseline has 4,470 functions, 44,358 blocks and 211,340 instructions; the current physical source has 44,361 blocks. These identities remain distinct.

This is the complete current Query-67 diagnostic and its full source binding. The four original Query groups still need execution inside the new complete SOURCE run. Current SOURCE admission, the original 3,043-case native population and full PyTorch acceptance remain separate gates. SOURCE's original 180-second / 2 GiB budget is unchanged.
