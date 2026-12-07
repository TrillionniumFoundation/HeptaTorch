# Independent integral-reciprocal evidence readback

The original archive is described by the component `execution.json` and
`evidence-readback.json`. Its complete 378-file byte-and-mode readback includes
all three actual native builds, the fixed toolchain and the installation report.

`independent_readback.py` is a second, read-only numerical audit. It reconstructs
the inputs from `cases.py`, binds them to the actual constructor frames, and
selects nearest binary32 values by exact Fraction distances to neighboring cells
with ties to even. It checks every recorded physical storage word and logical
word against this independent reference. Captured physical storage came from the
native process; the original observer compared it with actual Torch storage.
The script also binds logical outputs to actual native response frames before
and after input release, and binds all 256 predecessor refusals to actual frames.

Run it on the extracted `formal-v1` directory:

```sh
python3 -I -S -B tools/current_runtime/native_integral_unary/evidence/independent_readback.py \
  --repo /absolute/path/to/HeptaTorch \
  --run /absolute/path/to/extracted/formal-v1 \
  --output /new/absolute/independent-readback.json
```

The checked-in result covers 256 cases, 107,103 elements, 512 captures and
5,314 protocol frames across 39 native processes. It does not rerun native or
Torch execution. Full Owner snapshots were not saved, so the original live
Owner equality assertions cannot be independently repeated from this archive.
It establishes no additional canonical or whole-project acceptance credit.
