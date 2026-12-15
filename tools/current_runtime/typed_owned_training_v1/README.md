# Combined typed owned training application

This coordinator cold-builds the fixed 2269-function HIA application containing
functional typed SGD, typed backward lifetimes, owned momentum, genuine momentum
views, and the typed `maximize` path. It joins the complete 2262 view branch and
2267 maximize branch through their independently checked complete source inverses.

`derive.py` admits the complete original `typed_training_v1/build.py` by SHA-256,
applies fourteen named single-anchor edits, and reconstructs every original byte
by reversing those edits. The inherited source, registry, process, complete input
and cold-build checks remain in force. The final partition has 41 units and 42
fresh compiler/linker processes. The final executable is checked against its
complete expected SHA-256; no previous executable or numerical result is reused.

```sh
python3 -I -S -B tools/current_runtime/typed_owned_training_v1/build.py \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/generator-session-linker32 \
  --linker-image16 /absolute/path/generator-session-linker-image16 \
  --unified-source /absolute/path/exact-guarded2191.hepta \
  --output /absolute/new/output
```

Omitting `--unified-source` selects the inherited reconstruction of its parent.
The retained run in `observed-build2269.json` used the exact provided guarded2191
source; it does not assert that the new coordinator's default reconstruction mode
was executed. The compiler and linker executables were admitted inputs, not
rebuilt in this run.

The retained source is 7,087,677 bytes with SHA-256
`184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839`.
The executable is 8,671,232 bytes with SHA-256
`57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126`.
The complete cold build, declared stage inputs and process records are retained
as 291 paths backed by 190 distinct content objects. Every archived object and
every original path's full hash, size and mode were checked before retention.

The success status is `PASS_TYPED_OWNED_TRAINING_NATIVE_BUILD_ONLY`.
Numerical qualification requires the separate owned-SGD, maximize, lifetime and
ancestor regression gates on this exact executable. This package does not
promote the repository default or claim the complete PyTorch rewrite. The
inherited nested-new-session timeout cleanup limitation remains recorded.
