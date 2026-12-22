# Merged35: original finite regression archive

This directory preserves the checker and receipts from an actual run of the original 2,130 numerical cases and 14 declared protocol cases against the merged35 HIA native executable. The run completed with exit code 0 and complete, durable stdout/stderr through both terminal EOFs.

| Population | Cases | Compared fields | Native sessions |
| --- | ---: | ---: | ---: |
| Memory and gradient cases | 2,080 | 350,235 | 2,080 |
| Fill cases | 34 | 6,182 | 34 |
| Warning cases | 16 | 2,339 | 19 |
| Declared protocol cases | 14 | Protocol assertions | 1 |

The numerical comparisons retain all 358,756 original semantic fields and types. Complete saved wire output was independently replayed for 2,114 cases. The run used 2,134 native sessions, 145,518 frames, and 204,865 commands; 12,869 result files in 24 trees were checked before publication. The protocol cases make no PyTorch-oracle claim.

## Exact source and native basis

- Native image: `35d6005cf0163347e53801c0dbc48d45385846707aaae297c79f50c3c3ed558e` (14,630,912 bytes).
- HIA runtime: `73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586` (12,717,530 bytes).
- Source manifest: `a5cd0036b31c97489f64bfdcb503442ab29800e65aee462901c20ff8b238651c`.
- Fixed `_tensor.py`: `44b9f69360ef960868a2233beb43fc1ea4f0125f3b67dc5ca4504dcbfdbf3aa4`.

The run reused an independently completed two-cold build. It revalidated all 35 object files, both complete 39-product tables, source bytes, and the original nine physical identity fields. It launched no compiler or linker itself. Original expected results, observers, and comparison semantics were preserved; PyTorch was not rerun to regenerate expectations.

## Contents and reproduction scope

`checker.py`, `CHECK_INPUTS.json`, and `peer-inputs.json` archive the exact executed checker and its original host paths and physical identities. `checker.patch` is the complete reversible change from the published warning checker. `request.json`, `terminal.json`, and `streams.json` preserve the actual invocation and terminal output. `qualification.json` records the populations, native identities, large-log locations, and the complete report digest.

This archive is tied to the captured host inputs. It is not a portable fresh-build entry point. The parent directory's `apply.py` reconstructs the merged HIA source and supports exact inverse reconstruction; source reconstruction and this reused-build regression are separate completed checks.

These results do not qualify later frontend edits, alpha changes, or other native images. The default frontend and runtime are unchanged. All 17 repository-wide completion gates remain HOLD; the full PyTorch rewrite remains in progress.
