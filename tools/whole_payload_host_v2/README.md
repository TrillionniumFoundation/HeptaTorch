# Complete original payload receiver, version 2

This hosted JavaScript receiver verifies original GitHub Actions byte evidence against exact committed receiving contracts. It supports the continuous bounded-bundle layouts of `short32v2`, the first `native8` diagnostic receiver, and `coldv2`. Version 1 remains unchanged for the already received case12 evidence.

## Interface and trust boundary

`receive.js` contains the factory `createBoundedBundleReceiver(identity, codec, parseJSON, streamingSHA256)`. The complete dependency factories are in `dependencies.json`; `streaming-sha256.js` returns the incremental SHA256 object. The receiver pins the entire contract identity, receiving workflow, run, attempt, immutable commit, successful individual job, uploaded artifact, source-check record, and the complete original compressed records. It checks every field, chunk order, byte extent, zlib EOF, Adler32, compressed SHA256, and raw SHA256.

`receivePreparation` consumes the complete original inputs: profile, contractRaw, run, job, artifact, binding, and log. `receivePart` additionally takes manifestRaw, index, and the complete original successful preparation inputs.

`assembleStream` and `readCompleteFile` require those original preparation inputs. Their `getPart(index)` callback returns the complete original part input with its full log and official metadata. Cached hex/proof objects are rejected. Every part is revalidated. Empty files still require complete preparation provenance. Exported nested contract pins are frozen.

Whole assembly hashes every part, bundle, whole file, and final payload. It requires distinct original jobs and artifacts and reaches complete EOF before returning whole-payload success. Optional extraction buffers one requested whole file at a time. A whole-file result explicitly keeps `whole_payload_received=false`.

## Actual reproducible fixture

`reports/whole_payload_host_v2/actual50119243470/` contains the original preparation log, complete manifest, complete input metadata, and original part logs0 through18. The complete original payload declares91 parts and94,607,136 bytes; this fixture does not contain the other72 parts.

The verified complete files are:

| Original member | Complete bytes | SHA256 |
| --- | ---: | --- |
| recovered/complete-archive-readback.json | 49,550 | ee77b4f56b8dc8c5976ff116c9b289ae140fa69eb5456f446a9dfdd91cbebeed |
| recovered/complete-child-diagnostics.json | 18,862,074 | 770e3de5682d74c14e64d2425751fcb8d921a3538e161c7b7f4eca287c51c42f |

`replay-original-file.js` exports a factory-form asynchronous function. Supply a `readText(path)` callback returning each entire repository file, and optionally the exact original member path. It restores the original input objects and invokes the strict receiver. Its default member is the complete49,550-byte archive report. The complete child report uses all19 covering parts.

For example, in a Node.js ES module opened at the repository root:

```js
import { readFile } from "node:fs/promises";
const readText = path => readFile(path, "utf8");
const source = await readText("tools/whole_payload_host_v2/replay-original-file.js");
const replay = new Function("return " + source)();
const result = await replay(readText, "recovered/complete-child-diagnostics.json");
console.log(result.proof);
```

The fixture preserves the full original logs as the lossless source of the large diagnostic bytes. It does not duplicate the18.9MB decoded report in the tree. The replay driver was exercised against the complete original49,550-byte file; the same receiver independently received and checked all18,862,074 child-diagnostic bytes.

## Closed receiving defects

The first draft accepted altered cached receipt fields, permitted a wrongly bound empty-file result, and exposed mutable nested contract identities. The independent peer retained all11 original counterexamples. The final version rejects them plus16 additional original-input and missing-part controls. The root also replayed84 metadata/chunk/manifest negative controls. All remain transport controls.

The streaming SHA256 implementation passed229 root cases and90 independent boundary/subview cases, with known vectors and invalid-state controls. The67,253,593-byte,65-part, two-bundle synthetic boundary exercise belongs to the explicitly retained46,221-byte prior draft. The final version preserves the streaming hash/file loop and adds stricter provenance; the boundary report is not presented as a new final-revision execution.

## Original failure and remaining work

The complete original child report identifies the short32 build failure at the native linker:45 prior compile processes completed and the linker returned exit code2 with zero-byte complete stdout and stderr. The outer process did not time out. The exact rejecting linker predicate is still pending the complete original link request and further analysis. The original failing run remains failed.

The first native8 receiver reached a full1,078-file census but exceeded its192MiB payload bound. That failed preparation cannot supply a successful native8 fixture. A separately bounded grouped receiver is being implemented. Coldv2 preparation also requires its own successful actual job before the host accepts it.

These files provide byte reception and scoped failure evidence. They do not run Python, the compiler, a native application, or Torch, and do not change application qualification or the full PyTorch rewrite HOLD.
