# Capacity applications: exact SGD bridge repair

The original run 52896692923, job 163761457244, failed. Its API112, copy112 and fixed208 stages passed their original populations. Both named-SGD 56-case groups stopped before starting a native process. The two lifecycle groups completed 26 cases each, with 3,102 captured frame pairs in total. This is 52 lifecycle passes and zero named-SGD passes, not a complete SGD164 pass.

The generated named worker still required the canonical CI bridge (7,503 bytes, SHA256 `62f0b8343bcd5defee23d0b039f3e2e4c23a82f7364d406f10dce2c361234904`). The capacity stage supplied the capacity bridge (7,627 bytes, SHA256 `cd7a5df6584bc190723f7bb2e359390148d40a7b860855f8e6c8c719a8d6b4d0`). The exact `ci_build` identity check therefore rejected both roles before native execution.

## Repair and installation

`READY_DELIVERY_LEDGER.json` lists the nine exact installation paths. The worker changes only the fixed bridge pin. Its original four-step derivation is fully reconstructed from the original 8,362-byte worker. A separate complete one-step inverse relates the failed 9,449-byte worker to the repaired 9,449-byte worker. All original cases, comparisons and other worker definitions remain byte-identical.

The capacity controller reads the two new worker artifacts from its private `current110_capacity_apps` directory and checks their exact identities. The original canonical SGD assets remain unchanged. The runtime manifest now lists ten assets, and the outer driver changes only its fixed manifest identity. The workflow, collector, shared admission, original resource policies, active PROFILE and source110 are unchanged.

The complete local suite passed 13 groups, 114 checks and 97 expected refusals. It retains the original 12 groups and adds a regression executing the complete old and repaired worker `ci_build` through the exact current bridge. The old worker reproduces the original refusal. The repaired worker passes all unchanged argument and declaration guards for both roles. The final custody call is an explicit local test marker: these checks do not rerun the endpoint verifier or grant native/application qualification. The subsequent complete CI run must execute all original application groups.

The first local regression run retained all 12 original passes but used an incorrect expected error fragment for a deliberately damaged inverse. Its complete report and streams are retained under `local-check-v1`. The expected fragment was changed to the original verifier's exact `whole forward source identity`; production code was not changed. `local-check-v2` contains the successful complete rerun, source pins and actual process record.

## Original artifact custody

The complete original ZIP is 72,220,107 bytes with SHA256 `1b27e4d18c83f7c7ae4b62759bf7b0d1d6397619575bad081ecdd61192658236`. Every one of its 11,283 members was fully read, ZIP-CRC checked and SHA256 recorded, totaling 508,864,074 decoded bytes.

The immutable transport contains 493 exact original members totaling 9,778,440 bytes. It includes all 424 SGD-stage members except its redundant candidate110 source copy, both complete SGD reports, both original named failure streams, the three successful application reports, original process/resource records and the original collector outputs selected by the custody controller. Every transported file retains its original bytes, including JSON integer lexemes and zero-length streams. The derived transport ZIP is explicitly a new lossless container, not the original CI artifact ZIP.

`archive/COMPLETE_ZIP_MANIFEST_TRANSPORT.json` and its two base64 parts recover the exact full 3,422,097-byte manifest. `archive/SELECTED_ORIGINAL_MEMBERS_TRANSPORT.json` and its six base64 parts recover all 493 selected originals. The original complete ZIP remains available at `/tmp/heptatorch-precision-capacity-sgd-failure-v1/complete.zip`, and the GitHub artifact ID is 18302591121.

The standalone `VERIFY_FROZEN_ARCHIVE.py` checks every part, strict base64, bounded single-stream zlib, complete selected ZIP CRC/SHA, all 493 original member identities and the actual named/lifecycle counts. It passed locally without native or systemd execution. The original job log and the GitHub tool responses for the completed job and artifact are retained separately. No history, main branch or ref was changed by this repair.

## Reproduce the local checks

After installing the nine files into an isolated repository copy, run:

```sh
python3 -I -S -B tests/current110_capacity_apps/test_applications.py --repo "$PWD" --output /fresh-local-check/REPORT.json
```

After materializing the archive files from the custody ledger, run:

```sh
python3 -I -S -B VERIFY_FROZEN_ARCHIVE.py --bundle archive --output /fresh-custody-check/REPORT.json
```

Both output paths must be fresh. These commands perform local control and custody checks only.
