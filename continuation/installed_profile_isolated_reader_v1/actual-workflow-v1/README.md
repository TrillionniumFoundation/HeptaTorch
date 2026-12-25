# Ordinary Python profile loader: actual five-stage workflow

This independent workflow executes the published isolated-reader component
(`e7a2ca2625617731b429c683fdfce15bbf238c16`) with the fixed 86c827 source profile. It keeps the
existing two-job F64/Heaviside workflows unchanged. There are no added numerical,
protocol, or memory workloads.

The executable workflow is `.github/workflows/hia-installed-profile-isolated-reader.yml`.
Its job is `installed-profile-isolated`, on the original Ubuntu 24.04 runner.
The checkout paths are `.installed-profile-isolated-current` and
`.installed-profile-isolated-retained`. The output scope is the actual
`$GITHUB_WORKSPACE/installed-profile-isolated-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT`.
The new push filter contains precisely the 163 current checkout paths. It
also retains a manual dispatch entry, with no fabricated producer selection.

## What actually runs

The controller keeps the original five phase order and deadlines:

| Phase | Seconds | Actual command boundary |
| --- | ---: | --- |
| Original Python SOURCE controls | 300 | Real CPython 3.12 `-I -S -B`, unchanged 21 controls |
| Fresh profile build | 4200 | Fixed65b producer, complete recovery and two independent cold builds |
| Independent complete profile read | 600 | Fixed65b CLI read, actual `-I -S -B` |
| Install and reopen | 600 | Published a31ad installer, five installed Python files, three real isolated full reads |
| Original public examples | 600 | Ordinary CPython 3.12 with no command-line flags, unchanged three-example program, entry and exit full reads |

The ordinary entry records its real PID, parent PID, executable, argv, cwd,
BASE3 environment, and Python flags. It requires the actual flag values
`isolated=0, no_site=0, dont_write_bytecode=0, optimize=0`. It then calls the
unchanged b71d28 original program's `main()` once. It does not set Python flags,
replace source assertions, mock a session, or change the original expected
values or cleanup logic.

The original examples remain:

1. F32 `[2]`: square/sum loss 4 and gradient `[4]`.
2. F64 `[1.5, -2]`: loss 6.25 and gradient `[3, -4]`.
3. Selected F32 leaf `[-3, 0, 2]`: loss 13 and gradient `[-6, 0, 4]`.

Their complete original transport and cleanup checks remain in b71d28.
The original 21 SOURCE controls check the existing client/import/factory
surface; they do not by themselves exercise the new isolated reader.
The installation and ordinary example phases supply the actual new reader
execution path.

The fixed producer still checks complete source71/client14, 53 units,
4230 functions, 43460 blocks, 199786 instructions, all 44 original object
identities, 22463 external relocations, both 54-tool cold runs, all 114
product instances, and all 57 equal paired products. Its 14 builder limits,
330-second builds, 120-second tools, original recovery/source controls,
and retained68 remain unchanged. The selected public factory still forces
the actual binary SHA and the entire fixed client14.

## Public API and read domains

The five installed files and public `open_profile(installation, *, profile=...)`
and `.session(...)` interfaces are exactly the already published component.
The profile label is:

`operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1`

The wrapper obtains each complete producer return from a real, separately
supervised `-I -S -B` reader process. It never synchronously executes producer
SOURCE checks in the ordinary site-enabled process. Each child retains the
original BASE3 environment and the original producer assertions.

The pre-isolation wrapper had one complete read on entry. The published
candidate additionally reads the whole profile on exit, after original
session cleanup and private module unloading. That new exit check is not
misdescribed as an old invariant. Public user code inside the context has
no newly imposed global deadline.

Installation performs its original initial read plus the candidate's public
entry and exit reads, giving three reads. The ordinary smoke context performs
two more. Each successful workflow therefore has exactly five distinct
complete reader outputs.

## Full evidence and stop boundaries

The original d434 stage supervisor remains byte-identical. A derived da3b
parent supervisor uses its original complete ProcessTree and execute bodies
around the complete controller for 6600 seconds. The explicit environment
extension adds the actual RUNNER_OS to da3b's ten original public fields; no
job field is synthesized. The controller's own original ten-field check stays
in place. This caller invokes `execute` directly; it does not claim that
da3b's unrelated 600/2040-only `supervise_parent` wrapper accepts 6600.

Each reader retains these nine files outside the build profile:

- request.json
- reader.stdout and reader.stderr
- complete-profile-readback.json
- child-report.json
- supervisor/runner.json, runner.stdout, and runner.stderr
- reader-proof.json

After the original installation or example process has stopped, the workflow
reads all originals, checks the original stop receipt, binds the reader PID and
start time to the original stage, verifies the real child flags and environment,
rechecks every original twelve-file parent custody record and its nine physical
fields, and preserves a byte-identical copy under the workflow scope. Original
temporary paths and records are not rewritten or deleted. Incomplete failures
remain failures and their available original files are retained.

The installer sidecar supplies its actual three-read sequence; the ordinary
entry report supplies the actual two-read sequence. Every complete reader
return is compared byte for byte with install-readback.json. The workflow
retains the original error as primary when later retention also fails.

The full profile readback can exceed the console budget. After all five
successful reader checks, the workflow reads all five original files and all
five retained copies again, requires byte equality, creates one complete
gzip body with mtime 0, and decompresses that saved body completely to verify
equality. The alias manifest records every original and copy path and all
three identities, as well as the complete uncompressed and compressed
identities. It does not substitute a hash-only record for the common body.

The original single 2 MiB emitter still reserves an index for every one of
188 roles and emits only complete payloads. Its sole ordering change gives
the complete common gzip body first payload priority. On an otherwise
successful workflow, emission must contain all 49 required whole reader
roles: the common body and alias, the five sets of request/proof/child/receipt
and full streams, the two reader retention reports, the installer and ordinary
entry evidence, and relevant original stage/outer receipts. A missing or
INDEX_ONLY mandatory role fails the emission step. No old numerical or
process failure becomes a pass.

## Hosted decoding without browser APIs

The payload includes the exact original `decode_complete_console.js` and
a self-contained `read_common_profile.js`. The latter uses only ordinary
JavaScript arrays, maps, and typed arrays. It does not require
DecompressionStream, ReadableStream, Blob, TextDecoder, a filesystem, or a
new external provider.

After a root-owned one-time capture:

```javascript
const frames = Function("return " + consoleDecoderRaw)()(H)
  .decode(completeTerminalText, "OWNED_LEAF");
const alias = frames.rows.find(row => row.role === "common-readback-alias");
const body = frames.binary.find(row => row.role === "common-profile-readback-gzip");
if (!alias || !body) throw Error("Both complete bodies are required");
const decoded = Function("return " + gzipReaderRaw)()(H)
  .verifyCommonReadback(alias.raw, body.base64);
```

The gzip reader handles stored, fixed-Huffman, and dynamic-Huffman blocks;
checks the whole gzip trailer CRC32 and ISIZE; bounds expanded data to the
original 64 MiB; checks the full Git/length/SHA256 identity; and checks the
five alias members. It returns the exact complete UTF8 text without coercing
the full profile's integer literals through JavaScript Number.
The console decoder never treats INDEX_ONLY as a complete role.
A fixed format sanity check in the static review is not native or numerical
qualification. Actual common-body decoding remains conditional on an actual
complete captured body.

## Unchanged deadlines and unresolved timing

The five original maximum phase allocations sum to 6300 seconds. The complete
controller child remains bounded at 6600 seconds. The execution step stays at
112 minutes, and the full job at 150 minutes. All seven step maxima are
10/10/1/5/112/5/5 minutes, totaling 148.

The stage supervisors retain their original explicit failure waits of
10/10/10/1 seconds. Parent bootstrap, stop validation, evidence copying,
compression, and complete rereads use the existing step margin. Their actual
duration has not been established here.

Three possible 600-second reader allocations total 1800 seconds; two total
1200. Neither sum proves that installation or the ordinary smoke can finish
under its unchanged 600-second stage cap. The original hard stage deadline
and original exact-PID process-tree cleanup remain authoritative. No failure
is accepted because a later child had a nominal 600-second allowance.

There is no new global timer around the public context's user body. The
600-second example deadline belongs to the existing finite smoke workflow.
Actual installation/smoke timing and descendant receipts remain pending
until the new workflow runs.

## Reproducible source review and publication

The complete derivation contains every whole program forward/inverse route,
all input fields, precise current and retained checkout lists, complete role
maps, and budget declarations. The static reviewer whole-reads the 161 runtime
files (87 Python files, 25,481,988 bytes), both original and current input
programs, and the complete post-capture decoders. Actual preflight compiles
all complete Python files before project entry.

The replay entry API is:

`Function("return " + entryRaw)()(IO, H)`

Its result must serialize as sorted, two-space JSON plus one final newline
and match the saved finding's three identities exactly. All input reads are
whole; no selected snippets stand in for a complete source file.

Only the root publisher may update a ref or trigger Actions. This package
contains immutable source blobs and a proposed workflow; no Actions logs or
artifacts were fetched while producing it. The independent component peer
9470 remains applicable only to that component, not to this new outer
workflow. Neither static review nor an old workflow result grants new
ordinary-site, native, or full PyTorch qualification.
