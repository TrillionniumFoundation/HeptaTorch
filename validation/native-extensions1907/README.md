# Actual native 1907 qualification

The selected Linux x86-64 CPU image has 1,907 HIA functions in 35 compilation
units. Its complete native SHA256 is
`fc04e7a34a97d38a03beb647a0c6bae6783f6234ac33704d9f648297c6f8aaf9`;
its complete source SHA256 is
`d6da1dcf40c35c5999602da0bfdc67e467f000932d00b2de11cecf32d21737dc`.
Implementation was published in commit
`8df644424a05ec3f65fb5c70e3441f7a01cfbb39`; the dedicated workflow and complete
cold-build artifact comparator were published in
`be1b6b95ef683ad5196a202b05617f612bd717d8`.

## Executed scope

| Gate | Actual result |
| --- | --- |
| Two fresh native builds | All 111 selected source, object, tool, linker-request and executable artifacts agree byte for byte; each build receipt is separately bound to its actual files |
| Private reference custody | The full 12,567-member official Torch wheel and all 17,526 private installation files are checked before and after both collectors |
| Scalar conversion | 7,830 calls: 6,803 successes and 1,027 expected refusals |
| Scalar fill | 8,460 cases: 7,344 successes and 1,116 expected refusals; 630 cases exercise additional layouts |
| Scalar physical execution | 35,211 frames; 53,757 complete live Owner reads; 7,348 exact mutation checks; 2,821 rollback checks |
| Scalar controls | 13 malformed requests, 8 strict-leaf refusals, 4 no-grad successes, 3 no-grad overflow refusals, and one late-error transaction rollback |
| Flip actual-reference population | 942 cases: 864 independent copies and 78 expected dimension-list refusals |
| Flip complete physical replay | All 6,707 frames, 7,302 Owner observations, 4,476 unique Owner manifests and 6,074 compressed blocks consumed |
| Flip negative/resource controls | 35 refusal transactions for each of six dtypes; six genuine address-space-limited allocation failures and six smaller successful recoveries in the same children |
| Flip control physical replay | All 288 frames and 484 Owner observations consumed |
| Inherited decimal parser | 13,206 valid conversions, 272 invalid inputs, 12 malformed formats, stale/dtype/late-overflow controls; all 396 frames and 784 complete Owner observations replayed |
| Independent additional review | 858 scalar and 192 flip cases, zero mismatches; these reviewers do not themselves claim complete interpreter custody |

The actual numerical reference is official CPU Torch 2.15.0+cpu with AVX2 and
one thread. Expected data is collected in a separate interpreter. The native
gates import no Torch and do not calculate their native output through a host
numerical implementation. [qualification.json](qualification.json) binds every
retained component report by its complete byte count and SHA256.

## Retained original evidence

[archives.json](archives.json) records complete archive identities and Git blob
identities. Extract each archive into a separate directory; some historical and
successful reference collections use the same internal directory names.

| Archive | Contents |
| --- | --- |
| `native-builds-and-controls.tar.xz` | Both complete fresh native builds, compiler/linker process streams and artifacts; final flip controls and physical replay; inherited decimal execution and complete physical replay; private-copy manifest and install receipts; earlier capture controls; the explicitly interrupted disk-full reference collection |
| `flip-reference-native.tar.xz` | The successful complete private reference collection for both scalar and flip, original observations and producer copies, final flip execution, raw requests/responses, complete lossless Owner store, and full physical replay |
| `scalar-native.tar.xz` | Complete successful scalar gate report, checks, raw requests/responses and terminal transport receipt |
| `independent-review.tar.xz` | Cold-pair and workflow-control receipts, component report copies, the exact scalar1893 baseline, both independent review programs and their original inputs/outputs/transport |

The interrupted disk-full collection in the build/control archive is not a
qualified reference. The later successful collection in the flip/reference
archive is authoritative for the new operator matrices; it includes matching
complete installation verification before and after execution.

The private interpreter and complete official wheel are identified by the
retained inventories and installation receipts, but their roughly two-gigabyte
installed file trees are not duplicated in these Git archives. Reconstruct them
using the pinned official wheel and the existing preparation workflow. The
dedicated hosted workflow archives its actual installation and process inputs
when it executes.

## Reproduction and limits

### Additional complete inherited fill execution

A subsequent execution on this exact 1907 image now passes the unchanged
original **44 of 48 fill cases**: 108 fills, 1,480 complete seventeen-field
snapshots, 1,516 wire frames and 2,302 Owner observations. All 404 Owner
manifests and 565 compressed blocks are consumed by the original complete
physical replay. The original 38-file producer inventory is SHA-pinned. Its
case loop, numerical checks, alias/Version/lifetime checks, original case 42
adaptation and replay functions are unchanged; one explicit build-admission
dependency is replaced with full 1907 artifact and two-stage source-inverse
verification. See [the execution receipt](fill44/report.json) and
[archive identity and exact commands](fill44/archive.json).

The frozen `qualification.json` above describes the earlier operator execution
and parser-only regression. This additional receipt closes the missing complete
supported original fill population on the selected image without changing the
earlier historical record. Cases 36–39 remain on hold. The historical complete
48-case reference and installation inventories were reverified; this follow-up
does not claim a new Torch sampling run.

Use the [source build and reference commands](../../tools/current_runtime/native_extensions_v1/README.md),
the [scalar gate](../../tests/scalar_float_fill_v1/README.md), and the
[flip execution and physical replay](../../tests/rankn_flip_v1/README.md).
The [workflow](../../.github/workflows/hia1907-extensions.yml) reconstructs the
pinned source ancestry and native toolchain, performs two complete builds, and
runs the same operator gates. It preserves existing historical workflows.

Scalar execution compares complete live Owner bytes, but its retained Owner
records contain lengths and hashes; complete raw-Owner offline replay is not
claimed. Flip and inherited decimal do retain and replay their complete Owner
archives. Physical replay uses an independent wire encoder/parser, while its
numerical predicates remain shared with the corresponding producer; it is not
an additional numerical oracle.

Original Half/BFloat16 differentiable-view cases 36–39 remain on hold. Beyond
the additional original fill execution above, this record does not claim every
older numerical population, general autograd, an accelerator backend, a Python
frontend, or whole PyTorch compatibility. Subsequent executions may add separate
evidence without retroactively changing the scope of these records.

The complete-project ledger remains **0 / 2,590 full native declarations,
0 / 688 derivative contracts and 0 / 17 full subsystems closed**. These exact
full-contract counts are distinct from implemented HIA functions and passing
finite test cases. The reports establish actual local execution, not completion
of a hosted GitHub Actions run.
