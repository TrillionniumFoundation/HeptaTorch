# Square root on direct F16 and BF16 aliases

This composition makes the native Half square-root route available on direct
`as_strided` aliases. The earlier standalone sqrt matrix constructed its Half
layouts through preserve-format casts. A cast can materialize an offset,
overlapping or broadcast view, so that matrix did not establish behavior on
the original Half alias.

`project.py` composes the existing empty-view, Half-view and native sqrt HIA
implementations. It preserves their numerical kernels and verifies each
source contract, every direct-view function, and the complete projected
source. The standalone candidate has 866 functions and 16 compilation units.
No Python or Torch operation executes inside the native application.

The direct observer requires 422 cases: 211 actual geometries for each of
F16 and BF16. These include rank zero through four, nonzero element offsets,
gaps, overlapping storage, zero-stride broadcasts, dense permutations,
singletons, empty aliases with the maximum signed 64-bit element offset,
vector/tail lengths and every NaN encoding on both contiguous and gapped
aliases. Expected values come from the locked official Torch process.
Every non-NaN result also passes the independent integer midpoint sqrt check.

Each case checks exact physical and logical bytes, dtype, shape, strides,
the shared input Storage and Version, independent result ownership, input
lifetime after backing release, output lifetime after input release, stale
handles and rollback of a successful request prefix. Two mutation controls
check version propagation and output independence. Two actual allocation
refusals under `RLIMIT_AS` must leave ownership unchanged and recover on the
identical request after the limit is restored. All six native transports
must finish successfully. The original fixed858 image must still refuse
the direct Half constructor.

```sh
python3 -I -S -B tools/current_runtime/half_view_sqrt/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/half-view-sqrt-run
```

The driver rebuilds all objects twice, verifies byte-identical objects and
ELF, runs the complete observer and retains actual process receipts and
oracle streams. `qualify.run(a, source_admission=...)` also supports a shared
image whose coordinator independently verifies the entire composed source.
Its full matrix and ownership/resource checks remain mandatory.

Execution results belong to the exact source and image recorded by the run.
This composition implements bounded CPU forward sqrt; it does not change
the canonical or full-PyTorch acceptance counts.
