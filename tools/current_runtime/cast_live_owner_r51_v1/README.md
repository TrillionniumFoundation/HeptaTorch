# Live Owner audit for low-rank cast graphs

This increment closes the observed live-graph audit failure on the current
64-unit public-cast composition. It changes one existing HIA function,
`native_half_cast_fill_audit_r47_v1`, and adds three instructions. It changes
no client, function ABI, compilation unit, import, allocation kernel, reference
counter or storage/version implementation.

The same controller and client files produce **0/104 before and 104/104 after**
for each of the two clients. Each successful population includes **888 audits
with live graph objects**, 512 exact gradient-byte checks, 256 forward-byte
checks and 104 cleanup audits. The original historical cases 2803 and 2804
also pass their own original reference comparison and complete wire replay,
2/2 for each client. These populations are recorded separately.

## Why the audit rejected the graph

The global dtype audit calls the existing strict cast-audit helper before its
older complex and legacy AD paths. That helper selected BF16 and complex-half
cast outputs, but omitted F16, C64 and C128. The older complex AD validator
recognizes multiplication and sum graph kinds; it does not recognize the
ToCopy kind 64162. Thus a tensor could be constructed, exported and used for
backward while the global audit rejected the same live graph.

The corrected helper adds only dtype 5, 7 and 8 to its cast branch. Admission
still requires all of the existing conditions:

- A live descriptor accepted by `rankn_previous_valid`.
- Rank at most four, `requires_grad == 1`, kind 64162 and zero view flags.
- The complete, unchanged `normalization_cast_graph_r46_v1` validator returning
  exactly 2, including its descriptor, storage, geometry, parent, metadata and
  reference-count checks.

The existing dtype 6/13 behavior and the separate untracked complex-half leaf
branch remain unchanged. All other 4,454 runtime functions are byte-identical
to the parent. `evidence/SOURCE_ATTRIBUTION.json` binds the relevant unchanged
audit and graph-validator bodies to their actual hashes.

## Source and model evidence

The parent is the complete 110-file `r51-public-cast-v4` assembly, containing
the public opcode 60018 bridge and its publication fix. `PATCH_SPEC.json` pins
its exact index and the complete function before and after images. The index
can be supplied unchanged while its assembly is relocated through the explicit
`--base-assembly` argument.

`SOURCE.py` preserves the original builder, all 64 units and all 14 original
limits. The actual execution took 23.263 seconds within a 180-second process
wall limit and 2 GiB address-space limit. Full source validation, exact
110-file inverse, complete SSA declarations, SSA capacity with maximum slot
2047, all function ABIs and the module DAG passed. Final counts are 4,455
functions, 44,254 blocks and 210,746 instructions.

The model executes the complete old and new selector bodies over 14,076
bounded states. The complete result and call trace are identical outside the
new scope in 14,049 states. Nine newly accepted states satisfy all retained
conditions and the required complete-graph result. Ten deliberate mutations
of the rank, dtype, tracking, kind, view, live-header, full-graph and legacy-leaf
requirements are detected. The external graph result in this model is an
explicit predicate input; it does not claim to execute native Owner checks.
The actual native checks are recorded separately below.

`ORIGINAL_PUBLIC_SOURCE.py` and `CONTROLLER_ADAPTER.json` preserve the source
controller from which this one was derived. The adaptation is explicit and
reversible. No claim is made that the controller bytes are unchanged.

## Actual cold build and native comparison

The new image was built from a fresh directory with 64 compiler processes and
one link process; no objects were reused. Its SHA-256 is
`05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310`.
It is 16,723,968 bytes, leaving 53,248 bytes under the original image limit.
The recorded local build took 74.715 seconds. All 65 actual process inputs and
outputs were read back against the builder's recorded digests. The original
build report, stderr files and process supervisor records are archived in
`evidence/COLD_BUILD.tar.xz`; its index records the readback and image margin.
This is a current-executor result, with no inherited host or cgroup claim.

| Same 104-case controller | Before image `0e30f0dd` | After image `05ecd976` |
| --- | ---: | ---: |
| Client 14 cases passed | 0/104 | 104/104 |
| Canonical client 14 cases passed | 0/104 | 104/104 |
| Live Owner checks per client | 104 leaf checks passed, then all 104 cast checks rejected | 888 passed |
| Exact gradient-byte checks per client | 0 reached | 512 passed |
| Cleanup audits per client | 104 passed | 104 passed |

The 96 complex-target cases cover F32, F64, F16, BF16, C64 and C128 sources;
C64/C128 targets; ranks 0, 1, 2 and 4; direct and opposite-complex-type
two-cast chains. Audits occur after source creation, cast creation, retention,
seed creation, both backward operations and publication of held gradients.
Eight additional cases cover F64-to-F16 graphs with input or output `no_grad`
fill and check their version change, bytes, gradients and live ownership.

The separately frozen original cases 2803/2804 use their original observer,
reference data and full wire replay. Both clients report 2/2 matches, zero
differences, successful release/audit and clean process termination. Their
complete small evidence trees are in `evidence/ORIGINAL2803_2804.tar.xz`.

All before/after traces, reports and supervisor records are in the native
archives, with every member read back and hashed. The earlier eight failures
on image `dcc3ebf7` are also preserved. An optional error-tagging diagnostic
candidate passed source checks but was **never compiled or executed**; it is
not a production candidate and no native status-109 observation is claimed.

## Separate remaining numerical contract

The unchanged original 160-case retained-gradient controller was also run
against this image and both clients, using its recovered real PyTorch reference
with the exact same controller hash. It passes 68/160 for each client. The
remaining 92 cases comprise 80 `grad = None` rejections and 12 seed-alias or
gradient-version differences. These are preserved in
`evidence/ORIGINAL160_REMAINING_BASELINE.tar.xz` for the next independent
integration. The reference was recovered with complete archive/member checks;
no fresh PyTorch execution is claimed in this session.

The remote `complex_retained_native_r50` alias implementation and its separate
Owner composition remain independent work. Their pass counts and image hashes
are not assigned to this image. This package qualifies only the recorded
source, cold build and exact native populations; it does not qualify all 224,
318, 3,043 cases or a full PyTorch rewrite.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/cast_live_owner_r51_v1/SOURCE.py \
  --base-assembly /absolute/public-cast-v4/candidate \
  --base-index /absolute/public-cast-v4/STATIC_SOURCE_INDEX.json \
  --output /absolute/fresh-live-owner-source

python3 -I -S -B tools/current_runtime/cast_live_owner_r51_v1/probe_native.py \
  --client /absolute/fresh-live-owner-source/candidate/client14 \
  --native /absolute/actual-cold-build/heptatorch \
  --native-sha256 05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310 \
  --output /absolute/fresh-native-observations
```

Build with the original source builder, manifest and restored compiler/linker
before invoking the native probe. Repeat the probe with `canonical-client14`
and a separate fresh output directory. The code never substitutes a numerical
host implementation for HIA execution.
