# Fixed Power artifact evidence recovery

This package prepares one read-only recovery of the **existing** successful Power artifact. It has not downloaded that artifact, executed CPython, or activated a workflow.

The target is run `51796478080`, attempt `1`, job `160129559641`, head `925abe07557abfe4e9829b0860a51eafcccce428`. The only downloadable artifact is `17857324446`, named `portable-power-root-seed-51796478080-1`, exactly `5,913,947,156` bytes with SHA256 `471e0528d7715829eb7856915127b456964abaf08c4944b8ec328d777dc97a62`.

## What the program does

1. It verifies its fixed request, its own complete program bytes, final selection `fc29d059737aca52bbc88d2ad78d37b9ff8a7051`, original functional input, and original 37-recipe case file. The future workflow also compiles the exact program under actual CPython 3.12 `-I -S -B` before any download.
2. It reads the exact run-attempt, attempt-job list, job, and artifact metadata. All original run, attempt, head, repository, workflow, job, successful conclusion, artifact size/digest, and creation interval must agree.
3. It follows the artifact API redirect using a newly constructed unauthenticated HTTPS storage request. The whole ZIP is downloaded once and retained locally. Its complete byte count and SHA256 must match before any extraction.
4. It checks every ZIP entry's canonical relative path, exact upload-root membership, name uniqueness, file type, declared size and compression. It streams every entry to completion for CRC and size validation. Unselected files are not retained or published.
5. It restores all 403 observed existing roles and the three additional original outer process files by their original Git blob identity, size and SHA256. Twelve originally missing roles remain explicitly missing observations.
6. From the exact recovered native, reference and functional REPORT bytes, it restores their complete original sorted output trees. This includes all 37 case files on each side, the original 111 reference before/actual pairs, native records, original frames, child runner receipts and streams. Existing copy relationships are checked; no operation is rerun.
7. It verifies every original Owner gzip carrier, then fully decompresses and checks its raw Git identity, byte count and SHA256. The compressed carrier and raw Owner are separately retained and published. This verifies byte integrity only; it does not run the original Memory, protocol or release checker.
8. It publishes complete original bytes as immutable Git blobs. UTF8 content is split only at complete code-point boundaries, at most 400,000 bytes per part. Binary content is canonical base64 text. Every logical original, encoded representation, and physical part has its own three identities. Each unique part is POSTed once, then read back completely. The complete manifest uses the same part mechanism.

## Original evidence and qualification remain separate

The original execution was the fixed 37 recipes × three forms, using the frozen 31a CPU oracle and integrated 86 profile. This recovery does not execute SOURCE, Torch, HIA, numerical operations, protocol frames, or Owner memory semantics. It does not grant a new numerical qualification. Original JSON files remain byte-for-byte files, including their original integer lexemes. Python's integer parser is exact; publication never reserializes an original report.

The 403 initial roles plus three outer files total 55,900,598 original bytes. The previously visible 168 Owner raw identities account for another 73,395,840 bytes, for a known combined amount of 129,296,438 bytes. Those 168 carriers cover only the already visible 28 recipes / 84 calls. The entire 37/111 Owner population and complete final restored size are determined from the fixed native REPORT when the real artifact is read. They have not been inferred here.

## Network and write authority

`GITHUB_TOKEN` is supplied only to the recovery step and removed from the Python process environment immediately. Only explicitly listed GitHub API paths receive Authorization. Cross-host storage requests are newly created without Authorization, cookies, a proxy, or reused API headers. Signed URLs and tokens are never printed or written into the receipt.

The only write endpoint is `POST /repos/TrillionniumFoundation/HeptaTorch/git/blobs`. There are no commit, tree, ref, workflow, issue or message writes. Each Git request starts at least 1.1 seconds after the preceding Git request, and complete physical parts are deduplicated by all three identities. The final successor also reads GitHub quota headers. It honors exhausted-window reset times plus one second and Retry-After seconds or HTTP dates. Only a clearly rate-limited 403/429 may repeat the exact same API method/path/body/token, at most five retries, with secondary backoff of 60, 120, 240, 480 and 960 seconds. Every wait must fit the current phase and global deadline. Ordinary authentication, permission and network failures are not generically retried. Storage-body requests never enter this API retry loop.

[GitHub's official rate-limit documentation](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api), checked by root for this task, documents the usual GITHUB_TOKEN allowance of 1,000 requests per repository per hour and general content-creation limits of 500 requests per hour. The fixed 403 observed roles already contain 342 distinct whole-file identities: 55,789,136 bytes, about 467 raw per-file parts or 511 if every file were base64. Adding the three outer originals gives 344 identities and 469/513 corresponding parts. Full Owner and report expansion adds further parts. POST plus complete GET means two requests per distinct new physical part. The enlarged limits apply only to this unactivated evidence transport; no original execution budget changes. Actual quota, part deduplication, throughput and completion remain unmeasured.

Blob `path` values in the recovery manifest are locators, not claims that a Git tree or branch path has been created. Root remains the only publisher of source commits and refs.

## Resource and time contracts

These are evidence-transport bounds, independent of the original execution's fourteen limits.

| Domain | Limit |
|---|---:|
| One selected original or raw Owner | 32 MiB |
| Selected ZIP originals plus unique raw Owner bytes | 256 MiB |
| Unique published encoded bytes | 256 MiB |
| One immutable UTF8 part | 400,000 bytes |
| ZIP declared uncompressed total, streamed for CRC only | 32 GiB |
| Selected files / unique physical Git blobs | 4,096 / 4,096 |
| Metadata / download / ZIP restoration / publication | 120 / 1,800 / 1,800 / 9,000 seconds |
| Global normal work / finalization | 12,900 / 60 seconds |
| Checkout / recovery / emission steps | 5 / 217 / 1 minutes |
| Sum of step caps / job cap | 223 / 225 minutes |
| Recovery receipt / emitted packet | 64 KiB / at most 2 MiB |

The 12,720-second sum of phase caps fits within the 12,900-second work clock. Work plus finalization totals 12,960 seconds; the recovery step allows 13,020 seconds, leaving 60 seconds for its initial compile and shell launch. Compilation and future service throughput have not been timed. Bounds fail closed; there is no retry of the artifact body, skipped field, dropped original file, or automatic increase of a limit.

On failure, the original error type/code and traceback locations are retained without exception text or locals. A separate bounded finalization may publish a complete failure manifest with partial immutable publication facts. It never resumes failed work. The always-run emission step prints only the small receipt, never raw stderr or a signed URL. Original files and the complete archive stay in the new RUNNER_TEMP scope.

## Prepared activation

The new workflow is `.github/workflows/hia-power-fixed-artifact-evidence-recovery.yml`. Its only push path is the exact fixed `request.json`; optional manual dispatch has no variable inputs. The permissions are `actions: read` and `contents: write`.

Checkout requires exactly five paths: this program and request, final fc29 selection, original functional input, and original cases. Root must verify or publish those exact path identities as part of activation. Their Git blobs existing is not a claim that all paths already exist on the activation commit.

No workflow has been activated by this package. The parent agent will perform final review and the authorized atomic publication.

## Independent reconstruction after the future job

The terminal packet contains `receipt.manifest`. Load `decode_recovered_blob.js` and instantiate:

```javascript
const decoder = Function(raw + ";return createFixedPowerRecoveryDecoder;")()(H);
const complete = await decoder.readLogical(IO, receipt.manifest);
```

This fetches only immutable Git blobs, concatenates every part, verifies the encoded identity, decodes canonical base64 when required, and verifies the complete original identity. It does not parse or rewrite the original JSON. For manifest or report JSON containing nanosecond integers, use the fixed lossless codec `d71afe3c33ec76534d196951a98409513fd7d636` listed in the design. Do not use ordinary JavaScript JSON parsing as evidence that unsafe integer fields are unchanged.

Apply the same reader to exact per-file descriptors in the manifest. Raw Owner descriptors and compressed carrier descriptors are distinct. Full interpretation of the recovered numerical, metadata, Version, Owner and stopped-process records remains a separate finite readback.

## Review boundary

The original author static entry checked 148 source/interface conditions across 15 complete immutable sources, 770,547 bytes. Source33 independently reviewed the original report/Owner/111 contracts, and native_activation independently reviewed its transport/workflow. Those entries remain CLOSED. The quota-aware successor has a separate 191-condition delta entry over eight complete sources, 610,265 bytes: four complete program literals, nine request JSON leaves, three YAML leaves, and both full inverse transformations. It does not rerun the closed entries. All report, Owner, 111-pair, ZIP-body, publication-readback and original execution gates remain byte-for-byte unchanged outside the explicit rate/budget delta. Neither entry runs Python, live HTTP, a ZIP download or original tests. Independent review scopes and author relationships remain explicit.
