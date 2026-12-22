# Owned-gradient getter on the F64/DAG partition

This capsule fixes ownership of an already published gradient handle. Each successful public getter now returns one owned reference, including repeated reads of the same gradient. The first publication retains the existing behavior. The change is restricted to `ranknmmad3128_previous_gradient_get_public`; the other 3,877 function bodies are unchanged.

## Reproduce the source

Use the exact F64/DAG source produced by `tools/current_runtime/f64_dag_partition_r39_v1/apply.py` as the parent. Both input hashes are checked before writing a fresh output directory.

```sh
python3 -I -S -B tools/current_runtime/grad_owned_f64_dag_r39_v1/apply.py \
  --base /absolute/path/to/f64-dag-source \
  --output /absolute/path/to/new-owned-gradient-source
```

The parent runtime SHA-256 is `0f6a459a27cf7e6be2ce518bc6d49444d792a2b54ed6b414e506628df5e6c581`; its manifest SHA-256 is `a2bb4bd269e3169a0a85f394683a6fc44ca4309eebffdef42664affd3158155f`.

The output contains the pinned builder, stack inspector, runtime source, manifest, and 34 compilation units. It has 3,878 functions, 39,759 blocks, and 177,997 instructions. The exact target runtime SHA-256 is `c150dda5dd26fab1cdccf85219633a565522e9bbb5b901201398327861fb069e`; the target manifest SHA-256 is `8301a48322f2012b4484369f8da0e576253b250d567d3d2793b72bf05ad4efd5`.

Only unit 14 changes. Applying the inverse restores every parent unit and the full runtime byte for byte. Source external calls increase from 32,626 to 32,631, leaving 137 entries below the unchanged 32,768 boundary. The complete source report records every input and output.

## Validation already performed

- **Two independent cold builds:** each compiled all 34 units and linked with the pinned native tools. All 34 object files, the link request, final image, compiler, and linker match byte for byte across the two builds. The pair reader also checked unchanged full bytes and nine physical file fields.
- **Native image:** 14,569,472 bytes; SHA-256 `eec6deae9f18d28a2c404006ac23caa289e7265bc37af4f5b29035b783fb2410`.
- **Ownership controls:** 31 sessions covering 13 native-only cases, 13 cases with the bounded frontend companion, and five repeated/backward getter cases. All matched their recorded expected semantics and wire frames. The checks confirmed that all 18 separately released handles were revoked.
- **Limits:** all 14 original compiler/linker limits are unchanged. The observed stack path is 392,000 bytes plus a 4,096-byte reserve.

The reports are in `evidence/source-replay-report.json`, `evidence/controls31/report.json`, and `evidence/two-cold/report.json`. They retain their original paths and identities. Referenced private evidence paths are provenance, not a claim that those paths exist in another checkout.

The ownership controls use a fixed 13-module client and its bounded companion. They do not qualify an arbitrary current Python frontend, and their finite checks do not transfer all earlier numerical results to this image. The default runtime remains unchanged. All 17 project-wide completion gates remain HOLD.

## Public source contract

`old-function.hepta` and `new-function.hepta` contain the entire before and after function. The applicator checks both hashes, the parent source, the builder and inspector, all unit limits, the exact whole-unit inverse, and stable input bytes and metadata before and after publication. Existing output directories are refused.

## One-command public cold build

The integrated entry reconstructs the pinned bootstrap, applies the call partition, SiLU/resize/GELU union, F64 partition, DAG partition and owned-gradient repair, then compiles all 34 units and links a fresh executable. Its 42 indexed public inputs include the complete build entry, expected products and every source transform. It validates their full bytes and nine physical file fields before and after the run.

With the frozen packet already present in the checkout:

```sh
make grad-owned-f64-dag-runtime-r39 \
  GRAD_OWNED_F64_DAG_OUTPUT=/absolute/path/to/new-build
```

With the original archive instead:

```sh
make grad-owned-f64-dag-runtime-r39 \
  GRAD_OWNED_F64_DAG_OUTPUT=/absolute/path/to/new-build \
  GRAD_OWNED_F64_DAG_ARCHIVE=/absolute/path/to/scientific-atoms.tar.xz
```

The archive is 37,604,812 bytes with SHA-256 `f8b544963efb61fe722b458a4f8adade273732c2792da4524e3dbd80cb51c642`. The packet alternative is validated by the pinned bootstrap materializer against the same complete archive. Set `GRAD_OWNED_F64_DAG_PACKET` to select a different directory containing that exact packet. The existing parent of the new output directory must be writable, and the output must be outside the checkout. An existing output directory is refused.

The direct equivalent is:

```sh
python3 -I -S -B tools/current_runtime/grad_owned_f64_dag_r39_v1/build.py \
  --output /absolute/path/to/new-build \
  --archive /absolute/path/to/scientific-atoms.tar.xz
```

Use `--source-only` or `grad-owned-f64-dag-source-r39` with a separate fresh output to validate source construction without compilation. The native image is written to `OUTPUT/cold/heptatorch`. Every phase retains its exact argv, exit status, timeout state and closed stdout/stderr files. The final pass requires all 35 compiler/linker processes to finish successfully, verifies the complete bytes of all 34 objects and the image, and parses actual ELF relocations. The expected external-call total is **32,631**, with **137** remaining entries under the unchanged limit.

The first integrated entry failed during source validation because its read callback did not accept the verifier's optional expected digest. The corrected callback accepts and checks that digest. The original failed run is retained in `evidence/public-entry/first-failure.json`; it did not reach compilation. The successful archive-path run is recorded in `evidence/public-entry/report.json` and produced the exact image and object hashes already recorded by the two independent cold builds. Rejected input and output cases are retained alongside the successful run.

## Cold build followed by all 31 actual native sessions

The explicit check target builds a fresh candidate and runs the complete fixed
ownership controls against that new executable:

```sh
make grad-owned-f64-dag-check-r39 \
  GRAD_OWNED_F64_DAG_ARCHIVE=/absolute/path/scientific-atoms.tar.xz \
  GRAD_OWNED_F64_DAG_CHECK_OUTPUT=/absolute/path/absent-native31-output
```

The output directory must be absent, outside the repository, and have an existing
parent. The original packet transport is also supported through
`GRAD_OWNED_F64_DAG_PACKET`. `GRAD_OWNED_F64_DAG_TIMEOUT` applies to each phase.

`check.py` checks the complete 102-file dependency index before executing the
public builder, saved-record verifier, relocated original probes, or process
supervisor. It compiles all 34 objects and links the executable, checks each
object and final product against the fixed expected bytes, and then uses that
exact new executable for the 13 baseline-client, 13 owned-client, and 5 additional
owned-reference sessions. Those 31 sessions contain 18 distinct fixed cases,
729 frames, and 869 commands.

Each session is checked against the complete frozen reports and wire records.
The comparison preserves semantic field types, checks the completed report
schema and status, recomputes the transport receipt from the current trace,
compares whole request and response streams, and verifies the native image
before and after every session. Final checks include all nine physical file
identity fields for the public inputs, generated native products, profiles,
relocated probes, and traces.

The Linux phase supervisor owns a separate descendant tree for each phase.
Timeout or interruption cleanup covers descendants that create new sessions,
and successful phases must leave no live descendant. Every phase keeps its
request, stdout, stderr, and terminal receipt. The entry has no automatic retry.

A successful run writes
`PASS_GRAD_OWNED_F64_DAG_BUILD_AND_NATIVE31` to `report.json`.
This result covers the fixed ownership population; the 17 global rewrite gates
remain tracked separately in the repository blocker ledger.
