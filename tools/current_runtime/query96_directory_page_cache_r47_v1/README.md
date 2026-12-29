# Query96 descriptor directory page cache, R47 v1

This package implements a native HIA change to
`native_f32_graph_external_owner_r46_v1` in `scan3920v1_27`. It retains the
descriptor directory word while scanning its 256-row page. The source component
checks, two actual cold builds, and public native transport controls pass.
**The paired native benchmark does not establish a speedup, and this package does
not close the original3043 owner/query timeout.** The complete measured results,
including the unfavorable timings, are retained below.

## Exact change and scope

The original loop reads `getw(state, 4096 + 8 * (i >> 8))` for every descriptor
index. The transformed loop refreshes that word at index 1 and at every later
256-index boundary. A block argument carries the cached word through the existing
lease/count/next branches. The descriptor address remains the cached word plus
`672 * (i & 255)` with the original wrapping arithmetic. The live-field read,
kind-field read, parent/enabled helper calls, counters, rejection branches and
post-loop tail retain their original order and values.

The first refill is mandatory even though index 1 is not a page boundary. A
boundary refill still occurs before reading the first row of the new page, so
the original initial/boundary directory traps occur before their row reads. The
pre-existing bound `next_node <= 65536` and monotonic index prevent wraparound.
The ten transitively reachable read helpers contain no state mutation and cannot
invalidate the directory word during this synchronous scan. Their exact bodies
are included in `CLOSURE.json`; the build controller checks all eleven original
bodies, including the owner function, against the selected parent.

The loop still visits every historical descriptor. At `next_node = 2916`, it
reduces directory word loads from 2915 to 12, removing 2903 word loads or 23,224
byte loads. This is a read reduction, with unchanged linear scan complexity.

The exact old function is in `CLOSURE.json`; the exact replacement is
`PAGE_CACHED_OWNER.hepta`. `transform.py` produces the replacement without
changing any other function. The candidate controller checks that replacing the
new body with the old body restores each modified HIA source exactly. Only the
runtime, owning unit, and manifest change among the 110 source/client files.

## Evidence

| Check | Result | Retained record |
| --- | --- | --- |
| Exact HIA scan-region execution | 35 paired cases pass | `records/COMPONENT.json` |
| Mutation controls | All 8 mutants rejected | `records/COMPONENT.json` |
| Original183 parent, actual cold 64 compile + 1 link | 65 processes exit zero, 86.997 s | `records/build/` |
| C32 source-v1 parent plus cache, actual cold 64 compile + 1 link | 65 processes exit zero, 17.752 s | `records/joint-build/` |
| Matching and canonical client native controls | Forward, backward, owner query and release controls pass | `records/native-smoke/` |
| Native ABBA, churn 0/256/3000 | All four processes and all observations pass; no speedup established | `records/native-benchmark/` |

The source verifier uses the unchanged `SOURCE_MODEL.py` HIA interpreter. It
renames the complete function closure before execution, preventing the
interpreter's convenience primitives from intercepting the helper calls. It
compares the exact existing scan region through its two continuation boundaries:
the incoming raw/enabled counters at `life_owner_total`, or rejection at
`life_owner_bad`. It checks equal values or traps, unchanged whole memory,
retained read ordering, and exact removed directory reads. This is an explicit
component boundary, not an execution claim for the rest of the owner function.

Cases cover plain and pooled pointers; limits 0, 1, 2, 3, 17, 255, 256, 257, 258,
511, 512, 513 and 2916; invalid enabled counts; truncated row payloads; and five
directory pointer values at u64/wrapping boundaries. Mutants exercise the first
refill, boundary refill, page mask, directory stride, cache propagation, row
stride, live-field offset and invalid enabled acceptance.

The native harness invokes the unchanged client query96 mode 7 action 2 after
allocation/release churn. It checks true ownership while the public tensor is
live, then false after release. It also checks `[2,3] * [2,3] = [4,9]`, sum 13,
gradient `[4,6]`, clean native exit and no cleanup error. Trace files remain in
the remote output directories; their byte counts and SHA256 identities are in
each retained report.

### Native timings

The ABBA order was original, cached, cached, original. Each process used the same
unchanged matching client, retained the original high-water construction counts,
and ran three samples of thirty queries per case. At 3000 churn constructions:

| Run | Image | Median wall ms/query | Native CPU seconds for 90 queries |
| --- | --- | ---: | ---: |
| 0 | Original | 6.993 | 0.60 |
| 1 | Cached | 9.625 | 0.60 |
| 2 | Cached | 7.761 | 0.64 |
| 3 | Original | 7.642 | 0.58 |

Across the two runs per image, original CPU was 1.18 s for 180 queries and cached
CPU was 1.24 s. CPU accounting has the host's `/proc/PID/stat` tick resolution;
wall timings include client/protocol and scheduling time. These measurements
do not justify a native performance improvement. `SUMMARY.json` reports
`NO_NATIVE_SPEEDUP_ESTABLISHED`. No timing sample is dropped.

## Source, image and budget identities

| Candidate | Runtime SHA256 | Image SHA256 |
| --- | --- | --- |
| Original183 + cache | `9b25113ce08f659c95fd26471b54e04b42c79b68cffa92e026745a3445fc883e` | `5e658e710c3a3f0dd4030b7f1ed17c1bada621f5b3286083cb2d8370cc95eda6` |
| C32 source-v1 + cache | `e26aa6b91a5dbfc52793f68720f98289c240abf151974dbc8cd13b44d9391215` | `b19839bb3ce4b2c0e56bfab04c1d074105546f44b241e86b751f9f9d5e7f5662` |

The original183 cache candidate has 4460 functions, 44259 blocks and 211202
instructions. The joint candidate has 4461 functions, 44280 blocks and 211476
instructions, with 26467 imported-call occurrences. Both retain 64 units. The
owning unit is 116 definitions, 1628 blocks and 8111 instructions, leaving 81
instructions below its unchanged 8192 limit. Its function/import signature
population remains unchanged. The transform adds two blocks and five
instructions.

Original183 cache image size is 16,748,544 bytes; joint image size is 16,760,832
bytes, respectively 28,672 and 16,384 bytes below the original 16 MiB limit.
Maximum stack paths are 459,408 and 459,536 bytes. Both actual builders use the
unchanged builder SHA256
`7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46`
and all fourteen original limits. The enclosing build process has a 600 s wall
limit and a 4 GiB POSIX `RLIMIT_AS`, inherited by its children. This evidence
does not claim a cgroup memory or CPU envelope.

The first cold-build controller is retained exactly as executed in
`records/build/BUILD_CANDIDATE_EXECUTED.py`. The public `build_candidate.py` was
then generalized for a pinned 110-file parent; that version was actually used
for the joint build and is also retained in
`records/joint-build/BUILD_CANDIDATE_EXECUTED.py`. The joint source index binds all
110 output files, selected parent index, runtime counts, imported-call count and
all fourteen limits. It is a C32 **source-v1 candidate** receipt, not a claim that
later C32 client or HIA admission issues are closed.

## Reproduction

From the repository root, execute the source component checks:

```sh
python3 -B tools/current_runtime/query96_directory_page_cache_r47_v1/verify.py \
  --output /tmp/query96-page-cache-component.json
```

Apply to a restored 110-file parent in an isolated output directory:

```sh
python3 -B tools/current_runtime/query96_directory_page_cache_r47_v1/build_candidate.py \
  --parent "$parent110" \
  --output "$fresh_output" \
  --compiler "$stack_module_compiler" \
  --linker "$stack_linker_session"
```

By default, the controller requires original183 runtime SHA256
`51885f8302c93eb8ff1905dfc690533abca8671640a53b3ae19fc1847099708e`.
For a composed parent, supply `--expected-runtime-sha256`, `--parent-index` and
`--parent-index-sha256`. The index must bind exactly all 82 source and both 14
client files, and all eleven original closure bodies must still match. The
controller rejects pre-existing output directories, preserves parent bytes,
performs the original full source/ABI/DAG/budget checks, then invokes the original
builder. C32 source-v1 used runtime SHA256
`b5abc742b6ee276239d8a5ad857ccc5f70a8228015e27a3b518d84459c333d77`
and parent index SHA256
`30d326256cf7710bfdfc561ed87e92ead4998208d51895f1ce11aee673ff5bcc`.

Run the targeted native control using a selected matching or canonical client:

```sh
python3 -B tools/current_runtime/query96_directory_page_cache_r47_v1/native_benchmark.py \
  --client-root "$client14" --binary "$native_image" \
  --output "$fresh_native_output" --churn 0 256 3000 --samples 3 --queries 30
```

The exact executed ABBA wrapper, per-process command lines, complete reports,
terminal process status and remote provenance are retained. These controls do
not replace the original full model population, all PyTorch registry coverage,
or same-image qualification of later composed candidates.
