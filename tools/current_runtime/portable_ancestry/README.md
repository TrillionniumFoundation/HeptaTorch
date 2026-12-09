# Portable source ancestry: canonical972 → canonical933 → canonical800

`runtime.py` accepts the complete actual canonical972 source bytes and a caller's
physical input binder. It returns the exact original canonical800 source and a
source-only proof. Its API is:

```python
canonical800, proof = verify(actual972_bytes, bind)
# bind(path: pathlib.Path, expected_sha256: str | None = None) -> bytes
```

The caller must bind and pin `runtime.py` itself before loading it. The reader
pins the unchanged canonical972 projector and source contract, all 393 entries
in that contract's source closure, the original canonical933-to800 transition
reader, the complete repository canonical800 source, and the additionally read
F64 square-root cases source. Including the helper itself, the physical source
input inventory contains 398 files. Every file is
read through the caller's binder, compared with the actual physical file, and
read again before success. Relative paths, links to other files, source inputs
outside the repository, changed input bytes, and changed file identities during
a read are rejected.

The original projectors sometimes import other source files with Python's
file-loader API. The helper temporarily supplies a source-only loader for those
imports: it compiles the exact bound source and never probes or executes a
bytecode cache. All original module bytes and validation predicates remain
unchanged, and the normal loader is restored when verification returns or
fails. Run this evidence reader in its own isolated Python process, as shown
below; the scoped loader is process-wide while verification runs.

## What is proved

The actual supplied 972-function source must match the fixed SHA256
`4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464`.
Six literal inverses remove the EXHA square-root additions, the RNE square-root
wrapper, the pooling route, both empty-view lifetime changes, and the Threshold
extension. Every intermediate source must match its frozen whole-file hash,
byte count, and function count. The unchanged original integration projector
then independently reconstructs the supplied 972 source from the recovered 933
source and verifies its original complete source closure.

The recovered 933 source must be
`54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10`.
The repository canonical800 source must be
`aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c`.
The helper constructs a new, explicitly source-only transition description
from these two independently fixed byte strings. It does not reconstruct or
claim to possess an old native-build profile. The unchanged original
`canonical933_admission/transition.py::restore` verifies all 769 shared bodies,
31 rewritten bodies, 133 additions, the complete delta, both function orders,
and exact whole-file forward and inverse equality.

No historical `/home/qq` source receipt, golden native build, build profile,
process record, or numerical PASS is read or copied. The proof grants no native
execution or numerical qualification. A new candidate still needs its own real
build admission, runtime execution, reference comparison, controls, and complete
claimed matrix. The 1007 reader uses this helper only after recovering the exact
972 parent from its actual 1007 and 1006 sources.

## Reproduction and negative controls

Supply a real 972 source emitted by a separately verified projection or build:

```bash
python3 -I -S -B tools/current_runtime/portable_ancestry/runtime.py \
  --source972 /absolute/path/to/parent972.hepta \
  --output /absolute/path/to/new-source-ancestry.json

python3 -I -S -B tools/current_runtime/portable_ancestry/controls.py \
  --source972 /absolute/path/to/parent972.hepta \
  --output /absolute/path/to/new-source-controls.json
```

Both outputs are created exclusively; existing evidence is never overwritten.
The control runner independently audits actual file opens and blocks process
execution while verification runs. It checks that all source reads, including
reads made by the original frozen modules, belong to the bound repository input
inventory. It then rejects changed or incomplete actual 972 bytes, modified or
missing fixed inputs, external/relative source paths, inputs changed at reread,
an altered reverse-stage identity, incomplete function classifications, changed
body identity/order/count, a changed complete delta, and attempted transfer of
numerical qualification. These controls exercise source evidence only.
