# Hosted readback of the retained r46 source archive

This package records an actual V8-only decompression of the fixed original Git carrier. It does not reconstruct source code. The original 65 base64 files concatenate to the 12,728,756-byte XZ whose SHA-256 is `9f3fa47f30bbb988e0fde3d6103eb53e1572ad14ef96f75df16c770fba61086c`.

The first execution reached the original XZ end marker and validated the entire 140,963,840-byte tar stream: one original manifest, all 2,708 unique content members, all 5,771 aliases, every original member SHA-256, complete headers, padding and three terminal zero blocks. The unique contents total 136,045,862 bytes; all aliases total 213,102,862 bytes. The complete member roster is a separate file, not embedded in the small receipts.

The sealed replay entry was then actually run against the same complete carrier. Its entire member roster equals the first run byte for byte, and all 12 recovered source texts equal their previously sealed originals byte for byte. The initial three-file and subsequent four-file range receipts accurately record that those intermediate range-only passes stopped before the XZ end; the final sealed replay validates all twelve during a complete end-to-end pass.

## Decoder provenance and notices

The decoder is the existing Kiwix pure asm.js implementation, copied without changes from `kiwix/kiwix-js` commit `951d94c237bb7bd19bc5c96c24e5e1fd146910d9`. Its full original identity is recorded in `replay-input.json`. The original generated decoder, wrapper with its copyright notice, C interface, build recipe, and full `LICENSE-GPLv3.txt` are retained under `third_party/kiwix-xz/` with their original relative paths.

Primary source: https://github.com/kiwix/kiwix-js/tree/951d94c237bb7bd19bc5c96c24e5e1fd146910d9

The original wrapper states: Copyright 2021 Mossroy and contributors; GNU GPL version 3 or, at your option, any later version. Keep that original notice and the complete licence with the copied files. The unmodified upstream files retain their original notices and licensing. No new compression algorithm is implemented here.

The adapter makes exactly three in-memory loader substitutions: the two `import.meta.url` occurrences become empty string literals, and the single `export default XZ;` becomes `return XZ;`. It does not alter the compiled decompressor. The decoder uses its original 83,886,080-byte heap and original `_init_decompression`, input/output and `_release` interface. Real WebAssembly, Node, filesystem access, network access by the decoder, Buffer, TextEncoder and DecompressionStream were unavailable or unused. Only fixed original Git blobs were read.

## Replay interface

`replay_hosted_xz.js` defines `async function replayHostedXZ(H, assets, progress = () => {})`. `H.identity(text)` returns all three file identities and `H.digest(Uint8Array)` computes the full SHA-256. The supplied repository root helpers provide those established functions. All raw program and original input texts are checked against fixed complete identities before evaluation.

Given the exact `replay-input.json` pin from READY and an immutable-blob reader `read(pin)`, the following recipe supplies the complete inputs. Do not print `result.sources`, `result.manifest_raw` or the full member roster to a bounded console.

```javascript
const I = JSON.parse(await read(inputPin));
const entryRaw = await read(I.programs.entry);
const keys = ['decoder', 'base64', 'tar'];
const codeRows = await Promise.all(keys.map(k => read(I.programs[k])));
const assets = Object.fromEntries(keys.map((k, n) => [k, codeRows[n]]));
assets.recovery = await read(I.original_recovery);
assets.index = await read(I.original_index);
assets.parts = [];
for (let at = 0; at < I.ordered_compressed_parts.length; at += 8) {
  const batch = I.ordered_compressed_parts.slice(at, at + 8);
  const bodies = await Promise.all(batch.map(r => read(r.pin)));
  assets.parts.push(...batch.map((r, n) => ({path: r.pin.path, raw: bodies[n]})));
}
assets.extra_members = I.extra_members;
const smallProgress = value => {}; // Optional small progress counters only.
const result = await Function('return ' + entryRaw)()(H, assets, smallProgress);
if (JSON.stringify(result.receipt, null, 2) + '\n' !== await read(I.replay_receipt))
  throw Error('complete deterministic replay receipt mismatch');
if (JSON.stringify(result.whole_members, null, 2) + '\n' !== await read(I.complete_member_roster))
  throw Error('complete original member roster mismatch');
for (const row of I.expected_sources) {
  const source = result.sources.find(x => x.path === row.original_path);
  if (!source || source.raw !== await read(row.pin))
    throw Error('complete original source bytes mismatch');
}
```

`read` must validate the requested Git blob SHA, full byte length and SHA-256; the retained Git source paths and commit remain explicit in the input and receipts. The replay has no ref, commit, tree, CI, log, artifact or storage operations.

## Scope

All twelve complete original text files are retained under `source70/` using their original source70-relative paths. The manifest proves the complete original 70-file source root and 14-file client root; this package does not claim to have materialized a filesystem tree or performed a semantic review of every original source unit.

The requested successor SOURCE33 lemma hash `33dbbd8255d8d7a5fc71a9f536238ae819282cc44fd6ec313b93af19aa86d092` and API hash `300d6d2333e4c20b8f2dbff7262cd83a6a4ac2708e544554672dcc9510ac165d` are absent from the complete original manifest and unique contents. No older version is substituted.

These receipts grant original-byte recovery only. They do not grant HIA compilation, native execution, numerical qualification, Saved24 success, or completion of the PyTorch rewrite. Original archived physical metadata is not represented as current filesystem state.
