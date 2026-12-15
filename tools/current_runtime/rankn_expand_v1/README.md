# Native HIA expand / expand_as225

Ten new native HIA functions and one retained dispatcher alias extend exact
HIA2019 to 2030 functions. The composer proves all 2018 other parent bodies
unchanged and a complete byte-for-byte parent inverse. HIA performs geometry,
validation, allocation and execution; Python composes, compiles and observes
the actual native process. There is no Python numerical runtime fallback.

See [PROTOCOL.md](PROTOCOL.md) for complete geometry and ownership rules.

## Build and execute

The exact parent source SHA256 is
0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6.
Use new output directories:

    python3 -I -S -B tools/current_runtime/source2019_v1/build.py --output /new/source2019
    python3 -I -S -B tools/current_runtime/rankn_expand_v1/build.py --parent /new/source2019/aggregate.hepta --compiler /path/to/stack-module-compiler --linker /path/to/generator-session-linker32 --output /new/expand225
    python3 -I -S -B tests/rankn_expand_v1/run.py --runtime /new/expand225/native/heptatorch --output /new/expand-native

Both tool binaries are pinned. All application objects are compiled afresh.
Build success does not establish runtime qualification or a new toolchain
bootstrap.

The 138 explicit fixtures include 90 successful views and 48 domain refusals
over all six dtypes, scalars/empties and ranks through 64. Successful cases
check exact metadata/bytes, physical Storage/Version aliasing, private geometry,
retained view chains, root public release, stale handles, native alias mutation,
shared Version increment and final reclamation. Controls include 12 malformed
records, one failed successful-prefix frame and 24 gradient refusals across
F32/F64/F16/BF16 and ranks 1/5/64, including grad-enabled expand_as other.

Supply independent actual Torch rows with --reference /path/to/cases.jsonl.
Alternatively --torch-python /path/to/python --wheel /path/to/pinned.whl runs
the independent exact-wheel collector in isolated mode. These references are
distinct from analytic development fixtures.

For an image also containing repeat226:

    python3 -I -S -B tests/rankn_expand_v1/integration_repeat.py --runtime /path/to/combined/native/heptatorch --output /new/integration

Its 36 cases consume real zero-stride/gapped aliases after public root release,
covering six dtypes, ranks 2/5/64 and repeat/tile. They check copied bytes and
metadata, independent Storage/Version, unchanged input, output survival after
alias mutation/release and complete reclamation.

## Recovery and qualification

A host reset destroyed the first temporary checkout and native artifacts.
Sources and tests were restored to persistent Git storage; portions of HIA were
reconstructed. Pre-reset source/ELF hashes and runs do not qualify these files.
New build and runtime receipts must bind the restored complete source.

Full original runtime regression, real allocation-exhaustion recovery for this
view, general autograd, accelerators and all fixed PyTorch compatibility
contracts remain separate gates. Reports retain runtime_qualified=false and
full_pytorch_rewrite_complete=false.

Geometry follows the pinned upstream
[ExpandUtils.cpp](../rankn_clone_common_v1/upstream/ExpandUtils.cpp).
