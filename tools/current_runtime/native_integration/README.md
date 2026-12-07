# One HIA image, nineteen complete independent observers

This composition runs the existing F32 strided unary, square and reciprocal
implementations, F32 reverse-mode graphs, integral extensions, F16/BF16 abs,
sign, rounding, square, reciprocal and square root, and empty F32 view support
in one native runtime. Tensor arithmetic, iteration, graph recording, allocation
and ownership remain HIA.
Python composes exact source components and observes the resulting native
executable against the locked independent PyTorch CPU oracle.

## Current qualification

The current composition preserves all seventeen existing suites and adds the
native Half-reciprocal and Half-square-root implementations with their entire
independent observers. The resulting candidate has 885 functions in sixteen
translation units and nineteen required suites. It must complete two new cold
builds and every suite before it can receive an integrated pass. Its full
execution is pending; prior standalone results do not establish the combined
result. Every new ownership case still executes the exact fixed858 predecessor
refusal before requiring success, complete numerical output, fresh ownership,
and rollback behavior from this combined image.

All sixteen predecessor observers completed successfully in one invocation on the source and ELF below. That first complete invocation remains **FAIL**: its coordinator miscounted two out-of-band Owner memory reads as wire frames in each of two original controls. The original refusals plus releases contain two wire frames, and each new successor contains thirteen. Physical readback of all fourteen original sign/frac sessions verifies a net addition of 22 frames and exactly recovers the original 59,810-frame census. The corrected coordinator requires this complete physical census. A new full invocation is still required; the original failure is retained in [the first-run index](evidence/first16-20261206/index.json).

| Identity | Value |
| --- | --- |
| Parent source | `6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd` |
| Previous sixteen-suite source | `58dbbb83ff72a178ac6486a02bcc874f7bf024b48abc9c6bf59b842833b565bc` |
| Previous sixteen-suite ELF | `87e59a9b2b9be75a64d8a46e5c10b5c01624dfc03072b12cb8487ac8af9ee121` |
| Previous native functions / translation units | 876 / 16 |

The Half-square composition adds three functions to that predecessor. Half
reciprocal and square root add three more functions each. The current projection
and cold build must independently verify the resulting 885 functions, all
sixteen object files, and the new complete source/ELF identities.

The required observers are:

| Observer | Required scope |
| --- | --- |
| Strided F32 unary | 970 cases, 97 geometries, 485 view-backward cases |
| Scalar/vector F16/BF16 abs | 4,422 cases, 395,260 words, two actual allocation refusal/recovery controls |
| Row-major F16/BF16 abs | 394 cases, 412,138 words, ten retained cases and ten original refusal records |
| Transposed F16/BF16 abs | 36 cases, 67,952 words, original over-cap refusals |
| Original sign/frac qualification | Original 518 autograd cases, 2,072 seeded rounds, integer extensions and physical allocation recovery |
| Original mixed gradients | Original chain, fanout and retained-gradient cases |
| Original retained gradients | Original retained-intermediate and repeated-backward cases |
| Original seed layouts | Original strided incoming-gradient cases |
| Strided F32 square | 194 cases, 97 view-backward cases, 176 original predecessor refusals and 18 preserved successes |
| Square incoming gradients | 28 cases and 84 seeded-backward rounds |
| Reciprocal autograd | 390 cases, 906 seeded rounds, 324 exceptional scalar pairs, 30 graph compositions, actual resource recovery |
| Strided reciprocal | 194 cases, 97 view-backward cases, 185 original predecessor refusals and nine preserved successes |
| Reciprocal incoming gradients | 16 cases and 48 seeded-backward rounds |
| F16/BF16 rounding | 1,524 cases, 836,896 words, all 65,536 words of each dtype for each of four operations, eight actual allocation recoveries, 48 unchanged prior routes |
| F16/BF16 sign | 302 cases, 668,094 elements, all 65,536 words of both dtypes, two allocation recoveries, six original Half regressions |
| F16/BF16 square | 4,604 cases, 806,422 elements; all 65,536 words of each dtype on both vector and scalar paths, 374 full ownership/lifetime cases, 4,230 scalar-tail batches, 609,734 exact integer-square checks, two allocation recoveries and eight retained routes |
| F16/BF16 reciprocal | 4,604 cases, 806,422 elements; every encoding on vector and scalar paths, 374 ownership/lifetime cases, 4,230 scalar-tail batches, 609,734 exact-rational checks, two actual allocation recoveries and ten retained routes |
| F16/BF16 square root | 4,604 cases, 806,422 elements; every encoding on vector and scalar paths, 374 ownership/lifetime cases, 4,230 scalar-tail batches, 352,924 exact-integer midpoint checks, two actual allocation recoveries and eight retained routes |
| Empty F32 views and F64 regressions | 2,130 cases, 791 view-backward cases, 846 original-refusal successors, 16 protocol controls; tagged empty offsets through signed 64-bit maximum |

All suites must bind the exact same integrated source and ELF. Original
numerical expectations, oracle provenance, physical ownership observations,
transaction rollback, allocation failures and lifetime checks remain required.
An individual independent pass does not qualify an incomplete integrated run.
This remains bounded CPU qualification; it does not establish a complete
PyTorch rewrite or promote this candidate to the canonical runtime.

## Exact source composition

`project.py` reconstructs the fixed858 parent through sign/frac and integral
extensions and the three original Half abs projections. It then applies
strided unary, strided square, reciprocal autograd, Half rounding, Half sign,
empty-view, Half-square, Half-reciprocal, and Half-square-root extensions in that
order. `input-pins.json` binds their original source components, contracts,
fixtures and observers. Component projectors
check exact predecessor and dependency bodies, reject collisions, and prove
complete source inverses. The integrated admission reconstructs the entire
candidate byte for byte and checks the complete function inventory.

The coordinator cold-builds the candidate twice and requires identical
complete source, all 16 application objects and ELF. It also cold-builds the
three original Half abs predecessors, the original unary predecessor for
square, and the common 871-function predecessor before the new Half operators.
The Half rounding observer uses that common predecessor for all 48 existing
route comparisons, preserving already implemented Bool and I64 behavior.
Other original predecessor refusals still execute their original fixed ELF.

## Strict observer successors

Original observers remain unchanged in their own directories. Most observers
receive only the exact integrated-source admission callback. `source_replay.py`
adds that callback at one bound entry site for Half sign, Half rounding,
Half square, Half reciprocal, Half square root and empty views, and reverses the
complete adapted source back to every original byte before execution. The transpose observer similarly has one reversible
source-admission assignment. Numerical and ownership code is unchanged.

The original scalar and row-major Half abs observers each require one exact
refusal successor for each dtype because the later Half extensions implement
those requests. The scalar observer preserves its original `(1, 1)` input;
the row-major observer preserves its F32-view/preserve-cast `(3, 2)` input with
strides `(1, 3)`. The old ELF must still refuse each request. The candidate must
match exact Torch bytes, shape, strides and fresh ownership, preserve the
input, and keep its result valid after releasing the input chain. The direct
Half-view constructor and original over-cap and rank refusals remain required.
`half_replay.py` binds the original observers and proves the inverse of exactly
four named source changes. All 4,816 original numerical cases remain intact.

`sign_frac_replay.py` handles the two original reciprocal-gradient refusals,
which are now implemented. The exact old request must still return status 5
on the actual original fixed858 ELF with unchanged ownership. The integrated
image must produce exact independent Torch reciprocal bytes and seeded leaf
gradients, fresh Storage and Version objects, unchanged input bytes, and an
output surviving input release. All original sign/frac numerical cases,
integer operations, graph and resource controls remain unchanged. The adapter
binds five exact source sites and proves a whole-observer inverse.

The four inherited sign/frac observers retain their original 59,810-frame
census. Each reciprocal successor measures its actual added frames relative
to the original two-frame refusal/release block. The coordinator requires
observed inherited frames minus exactly those measured additions to equal
59,810; it cannot silently replace the old denominator with a smaller corpus.

## Reproduce the complete invocation

Prepare the fixed parent and locked Torch interpreter using the native
recovery workflow, then run:

```sh
python3 -I -S -B tools/current_runtime/native_integration/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-integration-output
```

The output must be new and outside the checkout. `--observer-output` can place
complete observer streams on a second filesystem while keeping all executable
builds under `--output`. The full run receipt records both resolved roots and their actual filesystem
device IDs. A shared filesystem still requires 512 MiB free. When the two
roots are on genuinely different devices, the native root requires 256 MiB
free and the observer root independently requires 512 MiB. The first complete
sixteen-observer run measured about 227 MiB for all cold builds, projections
and logs; its much larger observer streams are stored separately. This is an
explicit storage-budget change from the earlier unconditional 512 MiB floor.
The native free-space check occurs after reserving a one-MiB terminal receipt,
which preserves failure when shared storage is exhausted.
JSON updates are atomic. Every subprocess retains original stdout, stderr,
exit code, timing and timeout status.

One oracle runs at a time by default; `--jobs 2` explicitly enables two. When
several native tasks share a constrained host, serialize the complete
compile-and-observe invocation with the same external lock:

```sh
flock /absolute/shared/oracle.lock \
  python3 -I -S -B tools/current_runtime/native_integration/ci.py \
    --prepared-runtime /absolute/path/to/fixed858 \
    --oracle-python /absolute/path/to/pinned-torch/bin/python \
    --install-report /absolute/path/to/pytorch-install.json \
    --output /absolute/path/to/new-integration-output
```

Omit `--oracle-lock` when holding that outer lock. The optional internal lock
serializes observer subprocesses only and must not reacquire the same external
lock. Earlier signal-9 and storage failures show why the complete invocation
may require serialization on shared machines.

`native-recovery.yml` requires this integration job and each standalone scope,
including reciprocal autograd, Half sign, Half rounding, Half square, Half
reciprocal, Half square root and empty F32 views.
These jobs must be observed independently before claiming a hosted CI result.

## Evidence and prior failures

The [first complete sixteen-observer evidence index](evidence/first16-20261206/index.json) retains the exact original failed aggregate report, all sixteen successful independent reports, the executed driver source, the complete raw archive file census and its readback verification, and the separate physical frame correction. The complete 404,177,529-byte local archive was checked member by member before any expanded temporary files were removed. Its ten parts contain 83,866,447 compressed bytes with SHA-256 `d413b031eeded948d6a833d969a8e95f0cb0de4b06448a71425bb51f9aabb6bf`. This initial failed run's raw parts are local retention, not published downloadable evidence; its original reports and hashes are published here.

The first 13-suite diagnostic of this extension series used 871 functions,
source `87bf0879e44c634e956284c341670b7b03817358d92b12a48eae84fe3ee539c6`
and ELF `658de2a301f319d765c94087ac2b3dac21a0bddfd634a4b6f2e048f53e8b66b7`.
That invocation remains **FAIL**. Its sign/frac observer stopped at an old
reciprocal-gradient refusal after reciprocal had become implemented; its
square observer itself passed all 194 cases, while the coordinator incorrectly
expected the reciprocal predecessor counts rather than square's actual
176 refusals and 18 successes. The new strict successor and corrected census
address those concrete failures. No original failed receipt was rewritten.

The full diagnostic's 1,894 regular files, 312,174,618 bytes, were losslessly
archived and individually checked for SHA-256, byte count and mode before
removing its expanded temporary copy. The gzip is 73,187,970 bytes with SHA-256
`5070b4c20f29f219b126a8f100526b73544cb5fa8eba10fb5f64cf27ea10f7b0`.
The full diagnostic gzip remains local retention. Its member census and original terminal/component/process reports are retained inside the first sixteen-observer archive; an absolute producer path in a report is not a remote download link.

The earlier 860-function six-suite execution and separately completed scalar
and row-major Half observers remain historical evidence at
[evidence/index.json](evidence/index.json) and
[evidence/half-complete/index.json](evidence/half-complete/index.json).
Those records did not demonstrate a single complete eight-suite invocation:
older runs include signal-9 exits, an exhausted filesystem, and externally
cancelled execution. Their original failed or incomplete receipts remain
unchanged. The new sixteen-suite execution is a separate candidate and run.
