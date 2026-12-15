# Original typed-chain2077 regression on an explicitly selected current image

This package executes the original 44 native children from
`tools/ci/typed_view_chain218_2077_add_v1` against a current cold build.
The original numerical comparisons, seventeen-field snapshots, Owner decoding,
rollback checks, reference counts, release order, and child process checks are
unchanged. The original source package is restored byte for byte from
[commit 89917308c0df1b0de215e500de9d4cfbadfd5d58](https://github.com/TrillionniumFoundation/HeptaTorch/tree/89917308c0df1b0de215e500de9d4cfbadfd5d58/tools/ci/typed_view_chain218_2077_add_v1).

## Actual current result

The fresh combined **2096-function** image passed all 44 children:

- 26 supported finite typed-view-chain lifetimes, with all original reference
  checkpoints and all seventeen fields compared exactly.
- Four native domain refusal children. Their four independent Torch
  observations all succeeded; native domain refusal is explicitly not
  presented as matching a Torch rejection.
- Fourteen native overflow, depth, empty-parent, nonfinite, and shape controls.
- 736 native frames, 2,554 complete Owner observations, 688 physical
  checkpoints, and 46 native rollback conditions.
- All actual children exited successfully. The selected source, binary,
  complete build artifacts, source readers, and reference files were read
  again after execution.

Current source SHA256:
`b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54`.

Current ELF SHA256:
`d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4`.

The small `local-2096-receipt.json` summarizes the actual new run and binds its
complete raw report. The full 39.8 MB local capture contains 1,043 files under
`build/recovery2077-c5cb/native2096-regression-v1/`, including every recorded
request, response, content-addressed compressed Owner, case result, and the
complete report. These build outputs are not source fixtures.

## Run

From the repository root, with a complete fresh build directory:

```sh
python3 -I -S -B tests/typed_chain2077_recovery_v1/run.py \
  --profile layout2096 \
  --build build/layout2096-persistent-v2/native \
  --output build/current-2096-original-chain44
```

The output must be a new directory. There is no case sampling or success
normalization. A failed child preserves its partial capture and stops the run.

The `recovered2077` profile selects the exact recovered 2077 source and ELF
instead. Both profiles explicitly pin source hash, ELF hash, function count,
and partition prefix. Selecting 2096 does not give it the historical 2077
qualification. A future image requires a separately declared profile and an
actual new execution.

The original `artifacts38` module derives the existing 38-unit reader with its
complete inverse proof. Its unchanged `bind` function checks all 120 complete
current artifacts and all 39 actual compiler/linker process streams, using
the selected function count and prefix. The old 2077-specific admission
wrapper is retained unchanged in the restored upstream package; this runner
uses its own explicit current-image binding.

## Historical Torch reference

The fixed observations came from the original successful
[Actions run 49476072020](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49476072020),
whose head was the source commit above. They contain all 30 original rows,
536 checkpoints, 1,874 seventeen-field snapshots, 31,858 fields, and 82
successful automatic backward calls. They are actual recorded
Torch 2.15.0+cpu observations, with the original input recipes and exception
metadata preserved.

`historical-reference/` contains all 23 original collection files and the
original reference-reader receipt. The original 7.9 MB private-copy manifest
is stored as a 1.01 MB lossless gzip file. All other bodies are unmodified
text. The full fixture occupies approximately 2.58 MB; it does not include
the original installed wheel bodies or historical native Owner archives.

`archive_reference.py` verifies the current repository's unchanged upstream
source manifest, all fixture transport hashes, all 32 original input bodies,
and the original input facts. It then runs the original complete
`reference_records.read_all` function through an explicit archive
`Path`/`Inputs` adapter. This maps historical absolute paths to the
corresponding restored bytes without rewriting process argv, source text,
Torch observations, original paths, or historical metadata. The entire
original reference proof and its 32 original input facts must match.

Historical inode metadata is labeled as historical and never attributed to
current files. Current input identities and current physical metadata are
recorded separately and checked before and after the native run. No Torch
process is started by this regression, and the original 12,567 installed
wheel-member bodies are not rechecked locally.

## Scope

This is a new native regression against a complete frozen reference. It
does not repeat the original full private-installation CI, transfer
historical native qualification, or claim that offline capture replay has
run. Those distinctions are explicit booleans in both the full report and
the small receipt.

The underlying automatic backward implementation remains bounded: Half and
BFloat16 CPU rank 5 through 64, at most eight admitted view edges, and a
terminal same-leaf two-branch Add. Contiguous parent admission, nonoverlap,
finite arithmetic, and the existing size limits still apply. This result
does not cover arbitrary graph AD, different-leaf Add, broadcasting,
overlapping parents, higher-order derivatives, or a complete PyTorch
frontend.

The 2096 image additionally contains the expand225 and repeat/tile226
extensions. Their own forward, alias, ownership, and domain regressions are
separate populations; they are not counted in these 44 children.
