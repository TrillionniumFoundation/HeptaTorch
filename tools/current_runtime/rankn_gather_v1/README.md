# Native rank-N gather, isolated 1,505-function profile

This profile adds opcode 162 gather to the frozen 1,498-function CPU noAD
shape-view runtime. Seven hand-written HIA functions implement the operation.
The composer proves an exact inverse to the complete parent aggregate; all
1,497 parent functions other than the dispatcher remain byte-identical.
The runtime operation has no Python or Torch fallback. Existing isolated
profiles and the canonical runtime remain unchanged.

The finite domain is six source storage dtypes, I64 indices, ranks 0 through 64,
admitted nonnegative strides/offsets, and independent contiguous output. See
[PROTOCOL.md](PROTOCOL.md) for the exact request and finite qualification limits.

## Exact identities

| Artifact | SHA-256 |
| --- | --- |
| Complete source | `26692fff33637c5adaf44337db73203de78fe0287d46ecbfd3bf6e17f919c264` |
| Native ELF | `beb107c7c7f35e52137bbd062d878e71c43b0684570fb4f3132cf9787b7e7aa0` |
| Partition manifest | `78846a7b7972f5865413532a4d973c8084126d5f81540933303dbc658b0418b3` |
| Composer | `b880eed033321b8a39046a163fd58337161427a3e06b67d25d591f4913e8d0cf` |
| Fixed 4,710-input population | `de566cb5b3a02c32c43d5246a9b2480ec01fe5c2e08737d8d46e6be821189a64` |

The completed durable cold build compiled 28 objects and linked them in 29
recorded processes. The strict binder checks the whole source, every object,
the exact link request, native image, tool identities and complete process
streams. Its build report SHA is
`7d51e5545cff27006b157b0e921d2fb81a754448b48b9e69deffdd0318b46945`.

## Checkpoint qualification

The pinned actual CPU Torch reference completed 4,710 ordinary calls
successfully. Its original observations SHA is
`3d4fcc8fed0c601f584ac39f310e268987ee439eb70407b2d3f7ce5ac418d0ec`;
its report SHA is
`e976417454e814e2786bf590216079b7e69f15389d318045309f63c8c66a024b`.
The collector records wheel and loaded package identities before and after,
uses the existing exclusive nonblocking oracle lock, and preserves original
input/output identities, geometry and bytes. Independent coordinate enumeration
provides a separate finite mathematical comparison.

The ordinary native run and independent pure replay completed 4,710 cases
successfully in 74 native children, with 23,624 frames and 28,260 complete Owner
observations (19,754,418,240 cumulative observed bytes). They verified 9,420
unchanged input-owned-byte witnesses, 4,710 fresh outputs, 4,710 cases where
outputs survived both input releases, and complete final reclamation.

The pure reader imports neither the native controller nor Torch. It reconstructs
every raw request/response and every retained physical Owner. The subsequent
independent actual-reference audit matched all 4,710 native output snapshots
with the original Torch results, including complete physical and logical bytes.
The common physical-output population SHA is
`ae549b06e5e00d92d082737e91650639460499476d6e49889912dfa2dcc66997`.

Both original job status receipts and complete outer stdout/stderr streams are
retained. The original native, pure and agreement reports are included in
[the checkpoint receipts](../../../tests/rankn_gather/evidence/checkpoint), with
complete-download identities. See [qualification.json](qualification.json) for
their exact hashes, finite scope and external record locations.

The large raw traffic/Owner/cold-build archives remain external durable
dependencies. This small checkpoint does not claim that the Git tree contains
a complete raw archive or that such a published archive has been restored and
replayed. The build-only profile retains its original qualification flag; the
separate qualification report records the later finite runtime gates.

The first native staging attempt failed before candidate execution because its
input bundle omitted an existing reader dependency. Its complete failure stream
is retained. The corrected bundle includes all 14 producer dependencies without
changing the HIA source or the frozen native checker.

## Reproduction

Use `build.py` with `--output`, `--compiler` and `--linker` to cold-build
the exact isolated profile, or `--check-only` for source admission only.
`tests/rankn_gather/build_binding.py` supplies strict complete-build binding.
`native.py` executes the entire fixed ordinary population; `replay.py`
independently reconstructs raw traffic and whole Owner bytes.
`verify_reference.py` audits the original Torch archive and can compare its
physical output population digest with the native pure report. Complete pinned
helper dependencies and external raw records are required for these gates.

This feature does not establish full PyTorch coverage, AD, accelerator support,
full scalar conversion or dtype promotion. Detached-input, finite-float and
canonical-Bool qualification limits remain explicit in the protocol.
