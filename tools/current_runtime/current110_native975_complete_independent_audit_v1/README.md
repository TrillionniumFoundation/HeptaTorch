# Independent complete native975 archive audit

The successful original CI execution was run `52883855869`, attempt `1`, at commit `782ac5c3f5d5b5f9b42c038feceb9129a165d19e`. This package independently replays the complete recorded evidence. It does not run a native process or import Torch, recreate the old runner, or grant SOURCE, original 32, full 3043, or all 17 qualification.

## Result

All five independent checks passed: whole ZIP/member custody, unchanged original numerical/wire/Owner predicates, unchanged current 110 / 65 / 64/stack/link/image admission, the original same-job reference readers and installation records, and the full output/process/resource census.

| Population | Original731 | Additional244 | Total |
|---|---:|---:|---:|
| Numerical cases and calls | 731 | 244 | 975 |
| Compared Bool values | 156332 | 14064 | 170396 |
| Complete sessions | 48 | 21 | 69 |
| Raw request/response frame pairs | 5091 | 1685 | 6776 |
| Complete Owner observations | 7739 | 2528 | 10267 |

The original 93 gradient cases, 36 inline leaves, three output-first calls, 30 inherited gradient-domain refusals, 30 original protocol refusals, 120 additive protocol refusals, seven plus four allocation refusals, and all recoveries were replayed. The two original reference readers were each executed twice over complete recorded bytes. Original case and control functions, Run methods, packet serializers, response parsers, and bounded Owner CAS readers were retained. Explicit archive adapters replace only operating-system transport and output sinks. Historical pointers, process IDs, paths, and physical versions are recorded values, not current process or inode claims.

The whole admission gate independently redecoded every 64 object, recomputed the entire call/frame/stack proof and link request, checked all 110 source/client members and 65 actual build products, and replayed the original header HIA model and generic build predicates. The full resulting objects equal the actual same-job preflight. The bound image is `16756736` bytes, SHA256 `8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d`.

All 10049 numerical files were read in full. The artifacts contain 10614 native files and 357 reference files, respectively 216912693 and 56355995 decoded bytes. Every ZIP member was independently checked for CRC32, SHA256, unique safe relative name, regular-file kind, and complete extent. A final pass found every extracted byte unchanged. The native output uses 56549376 recorded allocated bytes, within the original 200 MiB cap. The original 1200-second / 4 GiB aggregate, 120-second per-frame, 24 MiB allocation refusal test, filesystem and memory floors, Nice 19, recorded service/ancestor CPU limits, and terminal stream records were preserved and checked.

### Explicit input boundary

Of 11022 complete input rows, 10975 have complete raw bytes in the artifact or fixed immutable Git sources. Another 33 installation records are reconstructed byte-for-byte from the full environment proof, with exact original SHA256 and recorded physical metadata: 11 RECORD CSVs including exact row order/CRLF, 11 `INSTALLER` files, and 11 `direct_url.json` files. The remaining 14 intentionally omitted inputs are 11 wheel archives, two standalone-Python interpreter copies, and one bootstrap pip metadata file. Their identities and full recorded custody were checked against the complete environment proof; this audit does **not** claim to have reread their raw binaries or the former live installation tree.

The complete environment proof was decoded as one bounded zlib stream, with full extent, checksum, UTF-8 and SHA256 checks. All 12567 immutable Torch file records, 751277549 immutable bytes, all 11 distribution RECORDs, all 37 standard-library imports, the source and installed prefix censuses, and their recorded before/after equality were independently verified. No old H qualification was imported.

There are 18 adversarial replay checks, including raw request/response corruption, wrong Bool/geometry/gradient identity, Owner/CAS tampering, gzip corruption, image/population errors, and a changed 24 MiB limit. All were rejected. A further real create-only recovery test restored all 49 fixed audit controls, plus six payload/recovery refusals. These are tests of the archive verifier and do not count as new native tests.

## Original immutable artifact inputs

- Native artifact 18297250976: `native.zip`,45729274 bytes, SHA256 `c296c47b15c6d3d43fee7b2a57f189ba2faeb65bf26816256c99183e7378175a`.
- Reference artifact 18295704794: `reference.zip`,41258411 bytes, SHA256 `bd1e31649546ba978e2fe7c2707329d5c6220472284f6c6a3e5734a719b2106e`.

The ZIPs are the inputs; they are not duplicated in this small audit package. `PAYLOAD_INDEX.json` names the lossless envelopes for all complete independent reports and member inventories. Every envelope is split into bounded base64 parts. `ARCHIVE_PAYLOAD.py` checks all encoded part hashes and Git identities, compressed identity, single-stream EOF/CRC, decoded extent/SHA, and UTF-8 before returning bytes. JSON is parsed with Python integers and duplicate-key/nonfinite rejection; no JS roundtrip of u64 values is used.

## Reproduction

Place the two original ZIPs in a directory `INPUTS`, and choose a fresh directory `AUDIT`. Set `PACKAGE` to this package's directory. These commands run only archive extraction, pure Python replay, and fixed-source checks:

```bash
export PYTHONDONTWRITEBYTECODE=1
python3 "$PACKAGE/ARCHIVE_PAYLOAD.py" "$PACKAGE/evidence/FIXED_CHECKOUT_CONTROLS.manifest.json" --restore-controls "$PACKAGE/FIXED_CHECKOUT_CONTROLS"
python3 "$PACKAGE/READ_ARCHIVES.py" --inputs "$INPUTS" --output "$AUDIT"
python3 "$PACKAGE/REPLAY975.py" --root "$AUDIT" --output "$AUDIT/COMPLETE_REPLAY.json"
python3 "$PACKAGE/REPLAY_BINDING.py" --root "$AUDIT" --supplement "$PACKAGE/FIXED_CHECKOUT_CONTROLS" --output "$AUDIT/COMPLETE_BINDING_REPLAY.json"
python3 "$PACKAGE/REPLAY_REFERENCE.py" --root "$AUDIT" --output "$AUDIT/COMPLETE_REFERENCE_REPLAY.json"
python3 "$PACKAGE/TEST_ARCHIVE_BOUNDARIES.py" --root "$AUDIT" --output "$AUDIT/BOUNDARY_TEST_REPORT.json"
python3 "$PACKAGE/FINAL_AUDIT.py" --root "$AUDIT" --supplement "$PACKAGE/FIXED_CHECKOUT_CONTROLS" --output "$AUDIT/COMPLETE_FINAL_AUDIT.json"
python3 "$PACKAGE/TEST_PACKAGE.py" --output "$AUDIT/PACKAGE_TEST_REPORT.json"
```

If the fixed-control directory is already present, do not rerun its create-only recovery command. Check `FIXED_CONTROL_CUSTODY.json` instead. Complete original case bytes and all original real failures elsewhere remain untouched.

## Cleanup

After this complete package is frozen, `/tmp/heptatorch-native975-independent-audit-v1/native` and `/tmp/heptatorch-native975-independent-audit-v1/reference` are safe to remove: they are this verifier's reproducible extraction only. All independent results and complete inventories are retained losslessly in `evidence/`. Keep the original ZIPs until the parent has archived them. The original artifacts, root checkout, production runtime, and refs were not modified by this audit.
