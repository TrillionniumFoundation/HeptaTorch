# Current1888 Original35/F64 source and recovery checkpoint

**Current status: source/admission preparation only.** There is no current1888
Original35 or mandatory F64 PASS in this checkpoint. All 35 groups, 16,365 cases,
1,124 mandatory F64 cases, 1,175 mandatory sessions, 33 source gates and 206
original observer sources remain required, with their original budgets.

## What actually ran

The new local source audit reads the complete fixed1466 and final common1888
aggregates, executes the original read-only route inspector, and rechecks the
complete original V10 module/reference bytes named by the historical outer
report. Its final current source is
`tools/current_runtime/rankn_original35_common_v1/audit.py`; the first revision is
also retained as `audit-v1-source.py` because both original audit outputs are
kept. V2 adds direct reading of the unchanged XZ-carried preparation document.

Both source audits returned `PASS_SOURCE_DELTA_AND_RECOVERY_AUDIT_ONLY`:

| Fact | Actual result |
| --- | ---: |
| Original functions | 1,466 |
| Current functions | 1,888 |
| Whole unchanged original bodies | 1,452 |
| Changed original bodies, fully recorded | 14 |
| Added complete functions | 422 |
| Complete source forward/inverse reconstruction | exact |
| Read-only outer dispatch wrappers | 21 |
| Checked original opcode representatives | 163 |
| Original six delegation arguments | exact on every checked path |
| Original V10 module/reference paths named by outer receipt | 78, all byte/SHA matches |

The full old/new bodies, diffs, paths and input records are in
`source-audit-v2.json.xz`. They are not replaced with this summary.

## Actual remote recovery and resources

The configured `ai395` host answered authenticated SSH, and the read-only
resource probe completed with exit0, both EOFs, no stderr, no timeout and no log
truncation. At that observation the project filesystem had 249,213,284,352 free
bytes. The hardware snapshot reported 128,650,956 kB total memory and
16,868,160 kB available. These are observed capacities, not reserved resources.

The old `original35-prepared` directory had been archived. A fresh bounded
source/metadata process scanned the complete archive in 5.18 seconds and
terminated with exit0, both EOFs and empty stderr:

| Archive fact | Value |
| --- | --- |
| Original archive | `original35-prepared.tar.zst` |
| Complete compressed bytes | 1,424,676,960 |
| Complete compressed SHA256 | `4de84e549aed1e247e5c08964ce597a4a577ce96aebb63f2dc9d1aa987541a24` |
| Archive members | 27,146 |
| Ordinary files / directories | 24,606 / 2,540 |
| Symlink or hardlink members | 0 |
| Total logical member bytes | 2,453,935,520 |
| Header inventory bytes | 4,558,547 |
| Header inventory SHA256 | `b5618fe2bb2de5f80e6757696a42dff7d086243328b7cad92ba32670cfa57e7f` |

The scan recovered selected small metadata files in a **new independent task
directory**. It did not extract the whole 2.45 GB payload, did not hash every
member payload, and did not execute Torch/native code. Full payload/mode custody
is still required before using the archive as a relocated preparation tree.

The recovered `rankn-preparation.json` is exactly 979,197 bytes, SHA256
`49aa39492e107f571cf4b2577bd806c0cb50ee065703bb8da63b17328aabb93e`,
with archive mode0600. That is the exact preparation identity named by the
historical V10 outer report, not a newly reconstructed summary. It is stored
losslessly in `v10-rankn-preparation.json.xz`, with full readback metadata in
`v10-preparation-recovery.json`.

A second fresh read-only process checked the 2,996 original preparation input
paths: 2,420 still exist and 576 are absent. Of the absent paths, 574 are inside
the archived V10 preparation tree; two are under an older cold-build tree.
Existence does not establish byte/mode custody, and is not reported as such.
The process also located the old 331,056,998-byte oracle archive, an existing
separate CPython3.12 oracle directory, the prior private Half oracle, the old
entropy tool-build and the stack-build directory. The system interpreter is
3.14.4, so it cannot run the unchanged CPython3.12-only coordinator. The retained
oracle candidates still require their complete original custody checks.

`dependency-locations-process.json` retains the initial failed status query;
`dependency-locations-terminal.json` contains the subsequent successful actual
terminal status for the same job. No replacement process was launched to obtain
that status. The source scripts and original tool responses are retained.

## Explicit semantic HOLD

Current1888 changes `data_alias`'s dtype rejection branch. The original F64/Half
control source contains exactly these retained opcode55 requests:

- `unsupported-F64-data-alias`, dtype4, dense `[2]`, bits `[1.0, -0.0]`.
- `unsupported-half5-data-alias`, dtype5, dense `[2]`, bits `[1.0, -0.0]`.
- `unsupported-half6-data-alias`, dtype6, dense `[2]`, bits `[1.0, -0.0]`.

Their old expected status is7. Their new native outcomes and strict Torch
references have not been collected by this checkpoint. The new source audit
preserves all three original slots and records HOLD until explicit new success
or refusal contracts have actual reference/native/full-Owner evidence. `.data`
requires a distinct Version-counter contract from detach. The three existing
typed-detach slots are also retained, with current-source rebinding pending.

The other 13 changed functions and their original-domain obligations are listed
in the module README and full source report. Their byte inverse is not treated
as proof of runtime equivalence. The final cold image remains unchanged.

## Storage and replay

Every XZ file is a single lossless compressed original JSON document. Decode
with Python's `lzma.decompress`; compare the uncompressed SHA256 and byte count
in `checkpoint-manifest.json` before reading claims. The historical outer V10
report remains in the separately published
`evidence/kernels1466-original35-v10-recovered-report-20261213` checkpoint.

This checkpoint does not grant any historical numerical result to current1888,
does not claim full12570 reference custody has rerun, and does not claim a full
PyTorch rewrite.
