# Explicit Python profile: operator-inputs-gc-775ed

This optional package opens the fixed 53-module HIA build through its original 14 Python client files. It leaves the default `heptatorch.values` package and main800 build separate.

## Install

After the portable builder completes, run:

```sh
python3.12 -B tools/current_operator_profile_v1/install_python.py \
  --repository /absolute/HeptaTorch \
  --profile-root /absolute/completed-profile \
  --output /absolute/fresh-python-install
```

The fresh installation root must be outside the profile root. The installer writes a small `heptatorch_profiles` package, `INSTALLATION.json`, and complete `install-readback.json`. Source, client, build products, and receipts stay at their original locations. The build also retains its fixed original checkout at the path recorded in the full producer report. Keep that checkout and its original files in place. Reinstall after relocating the repository or profile; this small local installation is not a self-contained movable wheel.

Installation invokes the producer's complete reader, including both cold builds and all retained products and streams. It then reopens the public loader and imports all14. It does not start a native session.

## Open and use

```python
import sys
sys.path.insert(0, "/absolute/fresh-python-install")
from heptatorch_profiles import open_profile

with open_profile("/absolute/fresh-python-install",
                  profile="operator-inputs-gc-775ed") as profile:
    ht = profile.api
    with profile.session() as session:
        x = session.tensor(2.0, dtype=ht.float32, requires_grad=True)
        y = x * x
        y.backward()
        gradient = x.grad
        print(y.item(), gradient.item())
        gradient.release()
        y.release()
        x.release()
```

The example is a functional check for an actual build. The loader's SOURCE controls do not establish that this numerical computation has passed.

`open_profile(installation, *, profile='operator-inputs-gc-775ed')` rechecks the installed Python files, pinned producer/input, and complete build readback, then requires equality with the entire install-time result.

- `api` exposes the original client in a fresh private namespace.
- `session(timeout=120, trace_directory=None, deterministic_algorithms=False, fill_uninitialized_memory=True)` calls the original TensorSession with the actual cold-a executable and its fixed SHA-256. It does not accept binary/hash overrides.
- `binary` and `qualification` return copies of the original producer facts.

The 14 client files remain byte-identical. Relative imports stay inside the private namespace. The only extra alias is the original `nn.functional` alias of `_functional`; existing `heptatorch` and `torch` entries are preserved.

Keep tensors and sessions inside the profile context. Factory sessions close before private modules unload. The original same-session checks and NativeError behavior remain. If cleanup also fails, a body exception remains primary and receives cleanup notes.

Raw constructors in `api` keep their original explicit-binary signatures. Use `profile.session()` for the receipt-bound factory; the wrapper does not rewrite those classes.

## Finite SOURCE controls

```sh
python3.12 -I -S -B tools/current_operator_profile_v1/python_source_controls.py \
  --repository /absolute/HeptaTorch \
  --output /absolute/fresh-loader-source
```

The 21 controls check full-file identity, real import of all14, the alias, namespace isolation, factory arguments, and exception cleanup. Constructors are explicitly replaced by SOURCE stubs. No native commands, Tensor-result simulations, or numerical qualifications are involved.

The profile fixes aggregate775ed, 53 modules, 4,230 functions, 22,463 external calls, and client endpoint9bf. A later frontend/runtime needs a separate explicit contract. The public I64 Heaviside successor is not included.
