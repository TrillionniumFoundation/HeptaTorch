# F64 leaf version Python profile

This package installs the existing public Tensor client and session factory for
the exact `operator-inputs-gc-f64-leaf-version-v1` profile. The installed package
is named `heptatorch_f64_leaf`. It leaves main800, the original 775ed profile,
the existing wheel, and all fourteen client files unchanged.

The fixed producer is
`continuation/f64_shared_leaf_gradient_version_v1/profile-v1/build.py`
(`c84a5b5b4f264f0144aa239697e24509f5416682`), with input
`7f9a9ec82b98bdce431238481f31f0c401e30e04`.
It derives runtime `2c1c2528057d9e90086b905391c501222f7ac6af`,
14,696,969 bytes, SHA-256
`7073fb42fc692ebf2df9babd335efb6173a2eb09d8639fa7cf132c48fe254584`.
This installation makes no additional HIA change.

## Complete read and session binding

Installation invokes the producer's complete `read_profile` twice: before
writing the installation and while reopening its public loader. Each later
`open_profile` invokes that reader again and requires its entire return to
equal the frozen installation-time return.

| Producer gate | Exact requirement |
| --- | ---: |
| Source modules | 53 |
| Functions / blocks / instructions | 4,230 / 43,453 / 199,759 |
| Unchanged original objects per cold build | 44 |
| Physical external calls per build | 22,463 |
| Cold builds | 2 |
| Stopped compiler/linker observations | 108 |
| Complete product instances | 114 |
| Equal products between builds | 57 |
| Compiler/linker limits | all original 14 |

The producer still reads complete source derivation, manifest, ownership,
inputs, retained recovery files, process receipts, streams, products and the
output tree. Choosing a profile name alone is insufficient.

The factory imports the original fourteen client files, including Tensor
`9bf8c8b49c9621e6855e2de42f6259f15ef261e7`, into a private namespace.
Its original session method supplies the receipt-bound binary and
`expected_sha256`; users cannot override either. Original session options,
constructor errors and cleanup behavior remain unchanged. Factory-owned
sessions close before the private modules unload.

## Required locations

`runtime-input.json` lists 77 current files / 33 Python / 19,864,692 bytes.
The original separate retained checkout remains 68 files / 17,070,606 bytes at
commit `fbacd3681ba12533e41ee1aba2cfc664490a526b`.

Keep the current repository, retained checkout, completed profile directory
and build interpreter at their recorded locations. The installation contains
three package programs, `INSTALLATION.json` and `install-readback.json`.
Its binary and fourteen client files remain in the profile directory.

All new outputs must be fresh and have existing parent directories. Keep
installation and evidence outside the profile: every complete read checks the
profile's original output tree.

## Build, read and install

Use an already completed matching profile, or run the existing producer with
the exact retained checkout. Its recovery 2040/900-second limits, SOURCE 600,
two cold builds of 330 seconds each and tool 120-second limits are unchanged.

```bash
F64_REPOSITORY=/absolute/current-checkout
F64_RETAINED=/absolute/fixed-retained-checkout
F64_PROFILE_ROOT=/absolute/fresh-f64-profile
F64_INSTALL=/absolute/fresh-f64-python

cd "$F64_REPOSITORY"
python3.12 -I -S -B continuation/f64_shared_leaf_gradient_version_v1/profile-v1/build.py \
  --mode build --profile operator-inputs-gc-f64-leaf-version-v1 \
  --repository "$F64_REPOSITORY" \
  --input "$F64_REPOSITORY/continuation/f64_shared_leaf_gradient_version_v1/profile-v1/input.json" \
  --input-sha256 77b41d0c2c4afbb7f30dc4b52c3fe4cc3f794760a30e25b94a898853effd24b8 \
  --retained-root "$F64_RETAINED" --output "$F64_PROFILE_ROOT"

python3.12 -I -S -B continuation/f64_shared_leaf_gradient_version_v1/profile-v1/build.py \
  --mode read --profile operator-inputs-gc-f64-leaf-version-v1 \
  --repository "$F64_REPOSITORY" \
  --input "$F64_REPOSITORY/continuation/f64_shared_leaf_gradient_version_v1/profile-v1/input.json" \
  --input-sha256 77b41d0c2c4afbb7f30dc4b52c3fe4cc3f794760a30e25b94a898853effd24b8 \
  --output "$F64_PROFILE_ROOT"

python3.12 -I -S -B tools/f64_leaf_profile_v1/install_python.py \
  --repository "$F64_REPOSITORY" --profile-root "$F64_PROFILE_ROOT" \
  --profile operator-inputs-gc-f64-leaf-version-v1 --output "$F64_INSTALL"
```

The installer returns a JSON summary and imports the verified client while
reopening the installation. It starts no native process.

## Public use

Add the installation directory explicitly to the import path. This example
uses the same F64 input as the original three-case functional entry:

```bash
python3.12 -I -S -B - "$F64_INSTALL" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
from heptatorch_f64_leaf import open_profile

with open_profile(
    sys.argv[1], profile="operator-inputs-gc-f64-leaf-version-v1"
) as selected:
    with selected.session() as session:
        x = session.tensor([1.5, -2.0], dtype=selected.api.float64, requires_grad=True)
        loss = x.square().sum()
        loss.backward()
        print(x.grad.tolist())
PY
```

The returned object exposes `.profile`, `.api`, `.binary` and
`.qualification`. Its original session signature is:

```python
selected.session(
    *, timeout=120, trace_directory=None,
    deterministic_algorithms=False, fill_uninitialized_memory=True
)
```

Leaving the context closes all factory-created sessions. Accessing its API or
starting a session after closing still fails under the original loader rules.

## Reused checks and qualification

The SOURCE entry reuses the original 21 import/factory controls. The functional
entry reuses the original F32 square-sum default backward, F64 square-sum
default backward, and F32 square-sum selected-leaf backward cases. Whole expected
and observed fields, transport files and process-exit checks are retained.
No case, protocol population or memory test is added.

```bash
python3.12 -I -S -B tools/f64_leaf_profile_v1/python_source_controls.py \
  --repository "$F64_REPOSITORY" --output /absolute/fresh-f64-loader-source

python3.12 -I -S -B tools/f64_leaf_profile_v1/functional_smoke.py \
  --installation "$F64_INSTALL" --output /absolute/fresh-f64-functional
```

These three examples do not replace the separate 28-case / 46-attempt
regression, two original None refusals per image, or that gate's Owner checks.
The build reader's qualification object is copied unchanged. Installation,
profile selection and two cold compilations confer no native numeric or
full-PyTorch qualification and import none from another profile or run.

`complete-derivation.json` records six full-file routes and fourteen exact
literal edits, with complete forward and inverse reconstruction. The loader
changes only its profile-name constant; every function/class body, client
identity, session factory, binary hash binding and cleanup remain unchanged.
The wrapper changes only the fixed producer/input bindings, installation
schema and installed package path.

At sealing, validation consists of hosted complete-identity and exact-source
derivation checks. The author has not executed CPython import, installation,
SOURCE21 or the three functional cases. This package creates no workflow,
ref change or historical log/artifact read.
