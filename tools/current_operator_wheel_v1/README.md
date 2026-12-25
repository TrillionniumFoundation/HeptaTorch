# Explicit operator775 wheel

This exporter packages the exact HIA operator profile for a separate CPython 3.12 installation on Linux x86_64. The installed package contains the native executable and all fourteen original client files. Opening the package reads its installed members; it does not require the original repository, profile directory or retained source checkout.

The source profile is `operator-inputs-gc-775ed`. This packaging increment does not change the HIA source or the default runtime. Full PyTorch acceptance remains HOLD. Actual wheel export, installation and relocated execution are pending the independent workflow.

## Export from a complete original installation

First build and install the [explicit source profile](../current_operator_profile_v1/README.md). Keep those original directories in place while exporting. Run:

```sh
python3.12 -I -S -B tools/current_operator_wheel_v1/build_wheel.py \
  --base-installation /absolute/base-installation \
  --repository /absolute/HeptaTorch \
  --output /absolute/fresh-wheel-output
```

The output directory must be fresh and outside the original installation and build profile. Export calls the unchanged complete profile reader before and after archive creation. Both original cold builds, 53 modules, 14 clients, 108 tool processes, 114 product instances, 57 equal product pairs, 45 original objects and 22,463 relocations retain their original validation.

The wheel filename includes the actual native image identity:

```text
heptatorch_operator775-0.1.0+gc775ed.<native-sha256-prefix>-cp312-none-linux_x86_64.whl
```

The producer writes `EXPORT.json` after the second complete original read succeeds. Failures retain their original exception and any written archive. Only the successful export report identifies an accepted archive.

## Install and use

Transfer the wheel to the target Linux x86_64 machine. Install the exact local filename into a CPython 3.12 virtual environment:

```sh
python3.12 -m venv /absolute/venv
/absolute/venv/bin/python -m pip install --no-index --no-deps /absolute/exact-wheel-filename.whl
```

The installed import name is `heptatorch_bundled`:

```python
from heptatorch_bundled import inspect_bundle, open_bundle

receipt = inspect_bundle()
with open_bundle() as runtime:
    ht = runtime.api
    with runtime.session(timeout=120) as session:
        x = session.tensor([2.0], dtype=ht.float32, requires_grad=True)
        y = x.square().sum()
        y.backward()
        print(y.item(), x.grad.tolist())
```

The session factory is the unchanged original client factory. It always supplies the bundled executable path and its complete expected SHA256. Session exit uses the original process close and trace behavior; all sessions are closed before private client modules are unloaded. No Python numerical fallback is added.

The wheel's compatibility tag is limited to CPython 3.12 and Linux x86_64. No manylinux, macOS, Windows, accelerator or general ABI portability is claimed.

## Complete contents

| Members | Count | Purpose |
| --- | ---: | --- |
| Facade, portable reader, unchanged original client loader | 3 | Package API and original session creation |
| Original complete clients under `client14/heptatorch/` | 14 | Fixed public client implementation |
| Native executable | 1 | Original HIA image selected by the complete build |
| `ORIGIN.json` | 1 | Entire original successful build readback |
| `BUNDLE.json` | 1 | Relative installed members and independent package identity |
| Wheel metadata, LICENSE, NOTICE and RECORD | 5 | Standard installation metadata and complete notices |

All 25 archive members are verified after writing. `RECORD` uses URL-safe SHA256 hashes for every other member; its own hash and size cells remain empty. The native member retains executable mode. The format follows the [PyPA wheel specification](https://packaging.python.org/en/latest/specifications/binary-distribution-format/).

Original build paths remain in `ORIGIN.json` as provenance. The installed reader compares their recorded source and image identities with package bytes without opening those former paths. The original qualification object is retained inside the separate package qualification. Successful packaging alone does not qualify numerical compatibility or relocated execution.

## Actual functional validation

The [wheel functional worker](../../tests/current_operator_wheel_v1/functional_smoke.py) adapts the original three public examples to `open_bundle`. Only the package name, opener and report labels change. It preserves the complete F32, F64 and selected-leaf cases, numerical and metadata comparisons, actual process identities, original trace readback and clean exit checks.

Pass `--installation` as the site-packages directory containing the newly installed `heptatorch_bundled` package and `--output` as a fresh evidence directory. Run it with the newly created environment's Python. The independent workflow will retain pip installation, whole package inspection and every functional result.

Known source behavior, including the separately tracked F64 shared-leaf backward mismatch, remains attached to the frozen `775ed` source. A future repaired source requires its own explicit package identity and validation.
