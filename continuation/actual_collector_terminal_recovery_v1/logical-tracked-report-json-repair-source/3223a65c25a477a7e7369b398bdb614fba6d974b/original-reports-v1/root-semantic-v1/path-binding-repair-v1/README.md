# Original123 exact checkout path binding repair

The original root review reproduced 5,130 SOURCE report checks, but its input metadata named a nonexistent logical fixture path. This separate repair directory preserves the original review, inputs and gates and adds exact original checkout binding.

## Confirmed defect and repair

The original input blob 2ef7712073731f4b15c2b7da3713c884f5125367 names `tracked-owner-composition-v1/source-input.json`. That path is absent from source commit `3223a65c25a477a7e7369b398bdb614fba6d974b`, tree `841fefa62a3d9ee6d320b336562fbe47ecdd7562`. The correct file is `fixture-input.json` in the same directory: blob `10d117754c3c9583f2f5e95ee9b36ba9e80c5d44`, 219,192 bytes, SHA-256 `96b344ad817912df54e6f34726078694eddf6da81f9301e980086007a9953d57`. The whole original producer explicitly requires this filename.

The previous loader checked immutable body identities but did not resolve the declared logical path in the original Git tree. Its entire 5,130-check byte-semantic result independently reproduces. This does not establish a successful path audit. The corrected gate explicitly records the old defect and preserves the historical files unchanged.

Before reconstructing reports, the corrected verifier requires the fixed original repository, commit and tree; resolves the exact logical fixture, tracked input and original source-validator paths; requires their original regular-file Git entries and blob identities; and reads and verifies their complete bodies. All original 5,130 ordered checks remain an identical prefix. Eight appended checks establish these original checkout bindings and the producer's required fixture path. The full corrected run passes 5,138 checks.

Four hosted regression controls pass. The original wrong path and a changed tree declaration fail before any read. A wrong blob at the correct tree path fails at entry binding. A changed complete body fails its identity check after the correct tree binding. The controls use local immutable source fixtures, with no production network requests.

Both complete derivation routes replay forward and backward: four unique literal edits for the verifier and five for the inputs. All new files live here; no old evidence path is replaced.

## Independent complete report and reader evidence

The eleven original report Git parts were whole-read and reconstructed to 2,598,387 main-report bytes and 1,563,713 tracked-report bytes. Their exact original Git blob identities and SHA-256 values match the original INDEX records. The 4,162,100 original bytes are never reconstructed through JSON serialization.

The strict parser retains all 3,072 main and 288 tracked unsafe integer lexemes as exact decimal strings. The ledger contains every original offset and lexeme, checked against the complete raw reports.

The already retained reader127 terminal Git blob was independently decoded with the original reader decoder. Its manifest and complete original SOURCE40 raw reports verified, and all eleven report parts reconstructed to the same original bodies. Retained session receipts report one artifact API request, one storage request and eleven immutable blob POST/GET roundtrips. This peer performed no new archive, storage or log request.

The separate reader source peer whole-read all 23 candidate files and eight ancestry files (1,235,471 bytes), replayed three full routes with 45 literal replacements, checked all 23 original top-level regions including 19 unchanged regions, and executed all 18 hosted decoder controls with results equal to the published result. Those synthetic controls are distinct from the production report-part readback.

## Reproduction

The corrected input pins the original strict JSON and frame decoders. Pass whole three-identity reads to IO. Use the established verified Git helper; its readPath must verify complete immutable Git tree objects before returning entries.

```javascript
const Parse = createStoppedDiagnosticSourceDecoder(H).parseBody;
const Decode = decoderFactory(H).decode;
const result = await reproduceOriginal123CompleteSourceReports(
  H, IO, Parse, Decode, correctedInputs, Git
);
```

The reader-source checker exposes `verifyReader123Peer(H, fileBodies, readyPin, readyRaw)` for the original reader READY and complete 31-file map. The path regression program exposes `runOriginal123PathBindingControls`, using the corrected verifier source, inputs, verified original commit and tree entries, and complete immutable source-body fixtures.

The corrected gate covers SOURCE report bytes, semantics and exact original checkout binding. It grants no HIA compilation, runtime admission, native numerical qualification or full PyTorch qualification. Original SOURCE and reader gates remain unchanged. Root is the sole ref writer.
