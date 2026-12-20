# Frozen F64 scalar reduction → view regression

The unchanged eight-case matrix passes on native image `4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef`, bound to source `fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141`.

| Actual image | Frozen cases | Checks reached | Native frames | Recorded outcome |
|---|---:|---:|---:|---|
| 7cf5 | 8 | 32 | 88 | 0 pass / 8 fail |
| d200 | 8 | 114 | 198 | 0 pass / 8 fail |
| 4fac | 8 | 326 | 410 | 8 pass / 0 fail |

All 24 native processes ended cleanly with exit zero. The old finite-test controllers correctly exited one; the new controller exited zero. The new H job `1a294d6d76d-d253-7a1` has authoritative exit zero, both complete EOFs and empty stderr. Its direct outer execution took 0.439943749 seconds.

## What the frozen cases check

Each variant runs for sum and mean:

- A scalar reduction followed by unsqueeze, with two backward calls, graph retention, retained reduction/view gradients and unchanged explicit seed.
- Reshape to a 1×1 view, release of the public reduction parent, and backward to the original input.
- A 2×2 view with zero strides over one scalar, checking the summed pullback multiplicity and original per-element retained seed.
- Three successive unsqueezes followed by release of the reduction and two intermediate public views, then backward through the remaining graph.

All cases retain their original expected values, shapes, strides, storage relationships, grad flags, input and seed preservation checks, native audits and clean transport checks. The matrix is independently generated using exact rational arithmetic. No Torch execution is contained in this scalar-view packet.

The d200 history includes successful first-view creation with an incorrect leaf flag, second-unsqueeze refusals, and successful backward calls producing incorrect gradients. Its complete original failures remain unchanged.

## Complete record recovery

Run in this directory with a fresh destination:

```sh
python -I -S -B verify.py --output /tmp/heptatorch-scalar-view-record-review
```

Three complete archives restore **222 original files / 1,441,472 logical bytes**, with every full byte stream and mode checked. The recovery includes all frozen Python sources, complete case reports, journals, raw request and response frames, process terminals, the original d200 source-review records, and the new H controller/input envelope.

The verifier also checks the saved single-cold build reports for d200 and 4fac: each has 31 compilation units and 32 completed tool processes, with source/object report pins matched. This is report verification; the individual object files are not independently downloaded by this packet.

The original scalar-view runner is then re-evaluated against a read-only wire replay for every case in all three runs. Every outgoing encoded request must equal its complete recorded request. The original response parser consumes each complete saved response. All reached checks, observations, lifecycle events, refusal codes and failure summaries must reproduce exactly. The full independent recovery already completed with exit zero, both EOFs and empty stderr.

Recovery does not execute a native image or Torch. Restored files receive new physical identities. Historical physical input identities remain bound to the original records.

## Fresh native execution

The eleven frozen source/fixture files are supplied at this directory root. Provide the actual executable separately and choose unused output directories:

```sh
python -I -S -B execute.py --control /tmp/scalar-view-fresh-control -- \
  python -I -S -B run.py \
  --binary /absolute/path/to/heptatorch \
  --sha256 4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef \
  --matrix-sha256 108d45422d6f84935495706776717fccc7bba5038d8bf7d769ad7c298c88b201 \
  --output /tmp/scalar-view-fresh-actual
```

The native executables and whole native build inputs are external to this finite-record package. The current claim is the actual 4fac execution of these exact eight cases. It grants no source33, original35, paired-cold, global ownership, unrestricted numerical, default runtime or complete PyTorch-rewrite qualification.
