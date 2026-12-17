# Native build and exact-request comparison

The lookup optimization changes only HIA function `f8` in the fixed four-argument image16 linker. The complete source derivation is in `tools/current_runtime/linker_lookup_hoist_v1`.

`build.py` verifies the entire 582-member completed hosted input artifact, preserves that complete ZIP, and extracts the compiler and bootstrap bridge actually used in that artifact. It applies the fixed nine-capacity derivation and the fixed lookup transformation. Four new native processes compile and link the original and candidate sources. The original must reproduce the entire 450,560-byte `63ccc847…` executable. The candidate has its own content pin, `02efd321…`, first obtained by the complete actual build preserved under `reports/linker_lookup_hoist_v1/first-native-build-v1`.

Every native process records the kernel PID/start time and complete actual executable, unchanged input bytes, both complete output streams, timeout, exit status and elapsed time. The complete build records and all 47 original files are retained in the linked Library archive. Restoring the completed hosted artifact does not repeat or transfer that earlier execution.

Run a fresh build from a checkout with assertion-enabled isolated Python:

```sh
python3 -I -B -S tools/ci/linker_lookup_hoist_v1/build.py --repo . --artifact /absolute/path/to/completed-hosted-artifact.zip --output /absolute/new/build-directory --expected-native 02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33
```

The original application tests and their 30-second linking deadline remain separate acceptance gates. A successful tool build alone does not establish a timing improvement, a successful 59/37 Generator run, or a complete PyTorch rewrite.
