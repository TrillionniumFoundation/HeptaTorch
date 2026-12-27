# Preserve optional as_strided storage offsets

This source increment preserves the difference between an omitted or None storage_offset and an explicit resolved integer in the saved AsStrided metadata. It composes with the complete published combined_view_geometry_f64_r47_v1 parent; the parent's high-rank geometry, low-rank Transpose and F64 self-root changes remain intact.

Run from a checkout containing the fixed parent and its declared ancestors:

```sh
python3 -I -S -B tools/current_runtime/owned_view_none_offset_r47_v1/materialize.py --output /absolute/new/output
```

The default command materializes all 82 source files and both complete 14-file clients. It reproduces the original None transformation, both source/client composition orders, complete inverses and the independent same-block u64 constant proof: 465 duplicates removed in 127 functions. All 64 typed units and all 14 original limits remain enforced. The output contains a candidate tree and a detailed materialization report.

## Recorded actual results

The original 64 compiler processes and one linker completed with exit 0. The native image is 16,773,120 bytes (SHA256 45022a7b5d944600ddedc7a977bc0e4ba84822954278b13acc5b4bf376cc380d), within the unchanged 16,777,216-byte limit. Five objects changed and the other 59 are byte-identical to the parent build.

The fixed Torch 58-case saved-parameter population matches in full. All 144 original raw positive/negative queries and 54 separate offset queries match, including pre-backward, post-backward and output-deletion stages. The actual collector reread 3,440 frames and 572 complete Owner snapshots, decoded all 84 descriptor words and eight tables, and verified complete wire replay and final public-handle release. Compared with the combined parent, eight None cases improve, the other 50 observations are identical, and no prior match regresses. Compared with the independent None candidate, the ten low-F32 Transpose cases improve and the other 48 observations are identical.

The package contains exact original controllers, requests, reports, six terminal records, recorded complete comparisons, failure histories and full transformation proofs. ASCII parts are bounded to 48,000 bytes and decoded records to 8 MiB. Original paths are evidence labels mapped to packaged bytes; the offline command does not require the historical machine or Torch prefix.

The offline command reruns source verification and the original finite comparison predicates. It does not execute a compiler, linker, Torch or native image. Large raw Owner/object trees remain externally pinned records from the actual collector; they are not re-decoded by this command. The original failed preparation attempts remain recorded. The 58-case result is a finite scope, not full SOURCE admission or full PyTorch qualification. Original 3043 qualification is separate and remains open in this package snapshot.
