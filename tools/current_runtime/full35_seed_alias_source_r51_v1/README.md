# High-rank view release and complex gradient alias composition

This package composes the six-function gradient-alias repair with the complete
64-unit high-rank candidate, including its strict view-release repair. It keeps
the high-rank branches already present in the seed and backward functions. The
canonical client receives the existing `canonical_copy_r50` two-file overlay.

The full source checks and a new native cold build pass. Native results for this
composition are recorded independently of the earlier `e302da8c` alias image.

## Exact source boundary

The parent is `full35-view-release-v1/candidate`. Its complete 110-file index is
36,593 bytes, SHA-256
`890385da8173785143697ce3a5770c607e3618dd62d539756128e4525d41aa2e`.
The materializer checks this index, every complete function preimage, its
dependencies, exact source membership, and fresh output paths.

Six functions change. Four resulting bodies are identical to the previous alias
package: `normalization_cast_copy_r46_v1`, `normalization_cast_step_r46_v1`,
`normalization_cast_capture_r46_v1`, and `complex_command_refusal_v1`.
The two overlaps are composed explicitly:

| Function | High-rank parent body | Composed body |
|---|---|---|
| `normalization_cast_seed_r46_v1` | 8,952 bytes, `f7347cd79ccb3afa17c9431ede6aa6d00ea3bfc03ca0feb6d738f3fb49df21bc` | 8,952 bytes, `e057cdd924f0c3204460c4f6bd33efe2561fbf019f9b8c5caf6dcea13992a2ca` |
| `normalization_cast_backward_r46_v1` | 13,064 bytes, `6f3f6f18b5adfbdffa66820ef9e51229c04d9789f7ce213c83c715491dcf2cf8` | 15,857 bytes, `64bba88c39a4ccf1e1623b69312634edde6d33427c02d320ed4138e3c70c2443` |

The seed repair changes the existing copy mode in its original low-rank branch.
The preceding high-rank explicit and implicit seed branches remain in place.
The backward repair adds public-seed storage identity as an independent loop
argument. Its explicit-seed and implicit-seed initializer branches both preserve
the parent's `hhi_layout` argument. The high-rank identity fallback also remains.

`upstream/alias_edits.py` is preserved byte for byte. The separate
`upstream/alias_edits_full35.py` makes exactly the two substitutions documented in
`UPSTREAM_ADAPTER.json`. One import of the existing `bind_alias` function is
added. This six-function step adds no functions or module relocations, changes
no client dispatch, and does not change the native ABI.

## Source verification

The resulting HIA source has 4,456 functions, 44,310 blocks, and 211,553
instructions: an increment of 11 blocks and 128 instructions. Verification checks
all 110 files in both directions, all 64 original units against the original 14
resource limits, module declarations and dependency DAG, SSA declaration
uniqueness, and the original maximum SSA slot of 2,047.

The bounded model executes 6,523 copy states, preserves 2,654 complete ordinary
copy-mode traces, and checks 324 capture, 48 clear-dispatch, and 189 seed-capture
layout states. All six mutation controls are detected. Five recipes replay
unchanged; the backward recipe replays with the explicit initializer adaptation.
These model callees use synthetic descriptors and allocation outcomes.

`COMPOSITION_CHECK.py` separately executes the actual old and new backward
initializer blocks for 18 combinations of node kind, seed presence, and public
seed state. Every pre-existing loop argument remains equal. Two mutations that
drop `hhi_layout`, one on each seed-presence branch, are detected. The same check
verifies the exact forward and inverse relationship between `BASE_SOURCE.py`
and the renamed `SOURCE.py` controller.

The first materialization completed in 13.542 seconds under an actual
180-second wall supervisor and 2 GiB `RLIMIT_AS`. Its source index is 37,469
bytes, SHA-256
`85ca2ec8a3bd9f0ffc15218911eb0eef0a98cc83263db005b32297004a5abf6d`.
No prior host or cgroup identity is inherited.

An inherited metadata flag initially described all six resulting bodies as
unchanged from the earlier alias package. `PATCH_SPEC.json` corrects this to four
unchanged bodies and the two high-rank compositions. All executable patch fields
remain identical. A second complete source verification took 23.428 seconds and
produced all 110 files byte for byte equal to the first candidate.
`evidence/PATCH_METADATA_CORRECTION.json` records the exact comparison; both
actual process records and the original metadata are retained. The temporary
duplicate candidate was removed only after the complete byte comparison.

## Canonical API overlay

The unchanged `canonical_copy_r50/apply.py` adds `Tensor.copy_`, `Tensor.add_`,
`_alpha_options`, and the required import to the canonical API. Exactly two
canonical files change. All 82 HIA source files, all 14 matching client files,
and the other 12 canonical files remain unchanged. The overlay took 0.725
seconds and has a separate actual process and patch report.

The complete 110-file overlay index is 19,981 bytes, SHA-256
`38ae79bd3cecd6d857b73e08dea05535b8c6e847624d0202a9bbfdd7be98a4e9`.

## Actual cold build and native results

The combined native image is 16,764,928 bytes, SHA-256
`b6ac4daa7ddd5ea0211c9dc30eacbca6cc49d77b7268af54865624d06f7de7d0`.
It retains 12,288 bytes of space below the unchanged 16,777,216-byte image cap.
All 64 compilations and the final link executed afresh, with no reused objects.
The actual build took 64.581 seconds. Its process supervisor used a 600-second
wall limit and 4 GiB address-space bound; the 14 HIA limits stayed unchanged.

Every one of the 70 recorded build inputs and all 65 compiler/linker input and
output streams was read back and matched to the build report. The cold archive
contains the build report, all 65 stderr files, and the four actual supervisor
records. The build report itself does not claim execution of the resulting
program. The following separate tests executed that exact image:

| Population | Matching client | Canonical client | Live audits per client |
|---|---:|---:|---:|
| Original numeric 160 | 160/160 | 160/160 | 0 |
| Live graph 160 | 160/160 | 160/160 | 1,120 |
| Seed alias 40 | 40/40 | 40/40 | 200 |
| Real gradient 24 | 24/24 | 24/24 | 108 |
| Gradient copy 53 | 53/53 | 53/53 | 375 |
| Canonical guards 39 | 39/39 | 39/39 | 117 |
| Live Owner 104 | 104/104 | 104/104 | 888 |

Every run completed with zero comparison differences, empty stderr, unchanged
indexed inputs, and successful case-level cleanup. Each Owner 104 run also
checked 256 exact forward values and 512 exact gradient values. The guards 39
canonical run used the fresh matching-client result from this same image.
These rows are separately defined populations, including repeated cases with
different observers; their counts are not summed into a unique coverage claim.

All 14 complete native observations, frame streams, process records, and stdout
and stderr are retained in `evidence/NATIVE_EVIDENCE.tar.xz` with per-member
hashes and full archive readback. `REFERENCE_CUSTODY_LINK.json` pins and
revalidates the already published reference archive in the earlier alias
package. The later three-function high-rank retained-view repair is a separate
candidate and has no native qualification inherited from this image.

## Reproduction

Run from the repository root, supplying the exact parent and fresh outputs:

```sh
python3 -I -S -B tools/current_runtime/full35_seed_alias_source_r51_v1/SOURCE.py \
  --base-assembly /path/to/full35-view-release-v1/candidate \
  --base-index /path/to/full35-view-release-v1/STATIC_SOURCE_INDEX.json \
  --output /fresh/source-output

python3 -I -S -B tools/current_runtime/full35_seed_alias_source_r51_v1/COMPOSITION_CHECK.py \
  --output /fresh/COMPOSITION_PROOF.json

python3 -I -S -B tools/current_runtime/canonical_copy_r50/apply.py \
  --assembly /fresh/source-output/candidate \
  --output /fresh/final-assembly
```

`NATIVE.py` runs one unchanged controller with explicit binary and complete
assembly-index hashes. It checks all 110 indexed files before and after
execution, validates the exact controller and any original reference, records
the actual process, and enforces 180 seconds of wall time and 2 GiB of address
space. The populations are original numeric 160, live 160, seed-alias 40,
real-gradient 24, gradient-copy 53, canonical guards 39, and live-Owner 104.
Each client role runs independently. The canonical 39-case run requires the
matching 39-case result from the same image.

The four PyTorch references are restored original records with matching
controller hashes. No new PyTorch execution is claimed. These populations do
not establish qualification for the separate original 196, 224, or 318 cases,
or completion of the full PyTorch rewrite.
