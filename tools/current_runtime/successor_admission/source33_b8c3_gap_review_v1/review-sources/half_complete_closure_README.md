# Complete Half v4 historical source-input custody

This additive packet preserves every input consumed by the independent original Half source-proof function, plus its control evidence. The source result remains `PASS_CURRENT_HALF_HISTORICAL_SOURCE_ONLY`; it is not a complete source33 or original35 result. The last complete source33 execution remains 28 passed / 5 failed. The later isolated Half success does not rewrite that execution's result or transfer any numerical qualification.

## Exact population and identities

The original source job is `1a292c03642-774e-bfd3`, with authoritative exit 0, complete stdout/stderr EOF, and no native or Torch execution. Its proof is 149,671 bytes / `34a216833d393b5eb2829da0a469d7c5c00730b6da3883ebba0813e17ae6f52d`; its report is 378 bytes / `43180bfef9b1942f3e0f1143ca1548c0ba2107c1b636d5058756dcc378f753f3`.

Its original `inputs.json` contains **3,251 complete registered inputs totaling 583,933,727 bytes**. All 1,439 members of the explicit historical source closure are included and checked against that registry. Eight additional original control files bring the archived population to **3,259 logical members / 585,626,649 bytes**. Identical content is stored once, as 1,944 whole content objects totaling 287,097,844 bytes. Every logical path retains its byte length, SHA-256, mode and captured physical file version in the complete index. Deduplication removes no logical member.

Capture job `1a292ecfb8e-774e-c142` read every source, matched every originally registered byte identity, archived all unique objects, re-read every archived object, and then re-read every original file. Bytes, modes and physical versions were unchanged across the capture. This is a new read-only custody operation, not a replay of the source producer. The complete capture, source and preparation requests, authoritative terminal records and full streams are preserved in the control archive.

## Exact container transport

The original capture XZ is 39,908,348 bytes / `dcfab0e027c9144f064f5e72252d5b4f4339b5c424f330efea0fc4b769134c40`. Its full decompressed tar is 290,416,640 bytes / `5040631dbd86f21bf5bbed6f50940b1344b6a61695a017955daceb07ab589394`.

Independent transport job `1a292eec32b-774e-c153` recompressed that exact tar stream. The transport is 6,631,272 bytes / `05e5e7e69d6469466a63a305d704e8b71602582df039e3af0b6c2eac625cd0aa`, split into 148 complete encoded parts. It then regenerated the original preset-0 XZ and compared every byte with the original file. Both jobs ended with authoritative exit 0 and empty stderr.

After transfer, a separate Primary readback checked every encoded/decoded part, the whole transport, its CRC64 and single EOF, every unique object and logical member, both input/closure populations, and the frozen original proof/report. It also regenerated the original 39,908,348-byte XZ with the exact original SHA. Its complete report is `local-verification-report.json`.

The complete member index is 1,819,219 bytes / `1bef3e87be0b6faabeea1176a30b6d9cf6364db052c6d43912df9a493f04df04`. It is stored as the first complete member in the transport tar. All 28 additional control originals are in the separate small control archive, including failed/unknown preparation history, formal fences, transient read failures, and the ENOSPC-truncated download receipt. Those failed artifacts remain failures or unknowns. No uncertain producer was blindly replayed.

## Qualification boundaries

The frozen historical `source-closure.json` contains a broad metadata flag saying native/reference data were not included. Its actual copy rule also preserved ancillary historical JSON. Those bytes are retained exactly and counted as consumed source-proof inputs; they do not grant historical observations or native execution qualification to this candidate. `scope.json` makes that boundary explicit without rewriting the original metadata.

This packet does not run the original F64 1,124 / 1,175 population or sample a new Torch oracle. They still require the eventual complete same-candidate 33-stage source gate. The four remaining command/owner source obligations are not silently accepted by this archive or by any metadata flag.

## Verify or restore

Run from this directory, choosing a new output directory with sufficient space:

```sh
python3 verify.py --output /absolute/new/half-custody-check
```

This verifies all original contents and both populations without expanding all 585 MB of duplicate logical files. It writes the complete input index, selected original proof/report/registry/closure, the exact regenerated original container, restored control originals, and a fresh verification report. The source checks and native programs are not run.

To also materialize every logical input path beneath the output directory:

```sh
python3 verify.py --output /absolute/new/half-custody-restore --restore
```

Original absolute paths are mapped safely beneath `restored-original-paths/`; no original filesystem path is overwritten. Each logical file is written with its recorded mode. A later producer execution at different physical paths needs its own explicit provenance and path adaptation; this restoration alone does not inherit an old execution identity.
