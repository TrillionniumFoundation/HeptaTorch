# Whole-file gzip console successor

This component changes complete-file encoding inside the existing `OWNED_LEAF-COMPLETE` / `OWNED_LEAF-PART` console stream. It keeps the original 2,097,152-byte shared limit, all 188 logical roles, the same priority order, and the unchanged gate requiring all 49 reader roles to be complete after a successful workflow. It does not change native code, clients, SOURCE controls, the three ordinary examples, reader lifecycle, process supervision, or any original deadline.

## Actual failure retained separately

Run 51742658390 / job 159956958235 at head 9b576fb707955371b647234eee2fdd2e8955f951 completed the five original phases and then failed the emission step. The sealed observation contains 96 complete UTF8 files and one complete binary file; 40 roles are index-only and 51 missing. Of the required 49 roles, 42 were complete and seven index-only.

The 49 declared original byte lengths total 1,824,071. Their base64 alone needs 2,432,124 bytes; the original exact COMPLETE/PART packets need 2,464,500 bytes before other role indexes. Reordering cannot fit this population inside 2 MiB. The complete observation and exact original identities remain in:
`continuation/actual_collector_terminal_recovery_v1/actual-isolated-profile-emitter-failure-v1/actual-emission-budget-observation.json` at Git 3c64d9850b85800e7e8f389f23904de42409b6b0.
Its full independent replay is `continuation/actual_collector_terminal_recovery_v1/actual-isolated-profile-emitter-failure-v1/replay.js`.

The old emitter's stderr and its post-emission index were not included in the captured roster. The old source and visible frames determine the unsatisfied required-role gate; they do not supply an observed traceback from that missing stderr. Seven index-only bodies and raw native transport remain unavailable in this console capture. They are not reconstructed.

## Encoding contract

Every original output is still read completely by the unchanged original emitter `E.read_complete`, with the same regular-file, physical-stability, Git blob, byte-count, and SHA256 checks. Original files remain in their original output trees and existing artifact retention. Files larger than the original 2 MiB buffering bound keep the original index-only behavior.

For a buffered complete file, `whole_file_packets(E, role, raw, identity)` constructs the original raw packets and a level-9, mtime-0 gzip alternative. It first checks the original bytes against all three original identities, then verifies `gzip.decompress(compressed) == raw`. The gzip alternative is used only when the total COMPLETE/PART packet is strictly smaller. Both alternatives use the original 24,576-byte PART chunks and the same channel. No second console allowance, side channel, truncated file, rewritten JSON, or new download is introduced.

A gzip COMPLETE header keeps `identity` equal to the **original complete file** and adds:

- `encoding: "gzip"`;
- `encoded_identity`, the separate Git blob / byte count / SHA256 of the complete gzip bytes;
- `compression_level: 9` and `gzip_mtime: 0`.

PART identities describe their actual encoded bytes. Raw COMPLETE headers are unchanged. A complete decoded binary file retains its original binary identity; it is not treated as UTF8.

The existing common-profile gzip remains an original binary file in its own role. The new emitter never expands its approximately 15 MB inner JSON. At most it considers gzip encoding that already-compressed file as a byte sequence bounded by the original 2 MiB buffer.

## Independent complete decoder

Read the two fixed decoder sources from `workflow-input.json.post_capture_consumers` and instantiate:

```javascript
const gzipReader = Function("return " + gzipReaderRaw)()(H);
const decoder = Function(consoleDecoderRaw + ";return decoderFactory")()(H, gzipReader);
const decoded = decoder.decode(terminalRaw, "OWNED_LEAF");
```

The decoder verifies every whole encoded identity before invoking the unchanged `004596...` gzip reader. It bounds both encoded and original bytes by 2 MiB for the new per-file encoding. That reader validates a single gzip member, header parameters, full deflate stream, CRC32, ISIZE, and all three restored original identities. The decoder repeats the original-identity check and performs the original strict UTF8 or binary roundtrip.

To expand the separately retained common-profile gzip into its full shared original report, use the existing `gzipReader.verifyCommonReadback(completeAliasRaw, commonGzipBase64)` after decoding the console role to its original binary bytes. That is the unchanged five-readback whole-original contract and is distinct from the new per-file encoding.

Whole JSON payloads remain exact raw text. Use the existing strict integer codec when interpreting physical-stat or other JSON integers; do not round-trip unsafe integers through plain JavaScript numbers.

## Runtime and caller

The executable interfaces remain unchanged:

```text
/usr/bin/python3.12 -I -S -B continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/workflow.py
  --mode {supervise,run,emit}
  --repository ROOT
  --input ROOT/continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/workflow-input.json
  --input-sha256 1388f9467b1dd33331f6f845e5b053f96fe4dd0da5cc34e14b4e351b74d9bc3c
  --scope ACTUAL_RUN_ATTEMPT_SCOPE
```

The true job, two checkout roots, ten current context fields, and original run-attempt scope are still required. The successor preflight reads and compiles the complete new manifest: 164 files / 89 Python files / 25,629,863 bytes. Every original 161 descriptor is retained unchanged; only the successor controller, successor preflight, and complete old workflow-input are added.

`workflow-candidate.yml` is an **inactive review artifact**, not a published Actions workflow. It is a complete reversible successor of the old YAML, with 167 current paths and the original 68 retained paths. The same seven step caps are 10 + 10 + 1 + 5 + 112 + 5 + 5 = 148 minutes within the original 150-minute job. Emit remains 270 seconds plus the original 30-second kill grace. The intended active filename is `.github/workflows/hia-installed-profile-isolated-reader-gzip.yml`; no ref or active workflow was changed here.

## Verification and remaining limits

The hosted review verifies every literal forward and inverse, all eight changed top-level input fields, exact role/priority/required lists, all 15 unchanged controller functions, every unchanged preflight definition, and all unchanged step caps and retained checkout paths. The successor decoder replays the actual old terminal to exactly the original 96 UTF8 / one binary / 40 index / 51 missing outputs. It does not expand the 15 MB common original.

There is no attached CPython executor. This package does not claim Python compilation, an actual new gzip emission, measured runtime compression fit for the seven unavailable required bodies, or a passing replacement Actions run. Future emission still fails if any required role cannot be emitted completely within 2 MiB. The same original controls and examples are the only execution population.

The author previously implemented the narrow standard-library smoke `-S` caller correction and some SOURCE components. This encoding repair and its observational evidence do not independently grant those components, the 86 profile, another profile, or frozen PyTorch any new numerical qualification.

## Separate complete common-body observation

During an explicitly granted read window, the existing 1,365,492-byte gzip was expanded once by the unchanged reader to all 15,029,884 original bytes, Git `ded7f0c0c49929dc4c8e3729f22dcaa29bb0837a`, SHA256 `e20d8933c0d920880e9ede8e36b0d8d5bb104956b39d6092de935777b25b0891`. CRC32, ISIZE, both three-identity sets, and all five alias bindings passed. The raw original was retained without JSON reserialization. This is the common profile readback; the seven index-only installation/retention reports remain unavailable.

The separate observation is `continuation/actual_collector_terminal_recovery_v1/actual-isolated-profile-emitter-failure-v1/complete-common-gzip-observation.json` at Git `db92e291a616ad624444583c04a8d6c4144d36fa`; its optional approximately 15 MB expansion replay is `continuation/actual_collector_terminal_recovery_v1/actual-isolated-profile-emitter-failure-v1/replay-common-gzip.js`. The small component review does not repeat that expansion. The optional replay is provided for an appropriate read window and was not rerun after releasing the author's window.
