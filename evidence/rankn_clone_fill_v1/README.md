# Complete fill and strict-leaf evidence on the fixed 1888 image

This directory preserves the complete original fill gate archive. Join the four parts in their declared order:

```sh
cat fill1888-complete-evidence.tar.xz.part-001 fill1888-complete-evidence.tar.xz.part-002 fill1888-complete-evidence.tar.xz.part-003 fill1888-complete-evidence.tar.xz.part-004 > fill1888-complete-evidence.tar.xz
sha256sum fill1888-complete-evidence.tar.xz
xz -dc fill1888-complete-evidence.manifest.json.xz > MANIFEST.json
```

The archive is 30,428,044 bytes; its SHA256 is `215c95548e09fd9354eff1dbd25497fd7221fb680a7709d3323f644ec08a72eb`. The full raw manifest is 354,998 bytes with SHA256 `dc954c328b199d02e051dde943c30877152ffbfd725941c0dfbb278a0bb66913`. `PARTS.json` binds every part by offset, size, SHA256 and Git blob identity.

The 1,705 original files contain 162,662,126 bytes; the tar has 1,706 regular members including its complete manifest. It includes all 48 historical reference cases, full reference/custody replay, the two unsuccessful harness attempts with their executed sources, the successful R3 native and physical replay, every recorded complete build-binding input, and the complete selected cold build. It excludes the private installed Python/Torch environment and original wheel binaries.

The actual native gate covers 43 cases and 107 fills: 105 successes and two strict-leaf refusals. Its strict-leaf subset contains cases 32–35. Every original case remains in the scope ledger. Cases 36–39 require AD views; case 42 is the Python scalar conversion refusal before encoded-word wire admission. These five cases remain HOLD. The archive does not establish native qualification for all 48 cases, complete autograd, or a complete PyTorch rewrite.

During initial upload the executor paths disappeared after the first three parts were saved. The historical partial checkpoint remains under `checkpoints/initial-upload`. Those exact parts preserved all 1,503 new execution/reference files, including every failed attempt and actual R3 observation. The complete original manifest was recovered from the first tar member. The missing tail contained only repository duplicates and the selected cold-build duplicates. The latter were restored from the already published, fully checked original cold archive at fixed commit `7e9f15c11e841ec1a77900a787fc9a27ec1eefce`, whose archive SHA256 is `ccf75c8b62393152337ae4736d84e920e54f1ccc46eeb6e6ddc1c588e6918394`. This restoration did not rerun native code or Torch or manufacture a new cold build.

Every restored file was checked against the original fill manifest, including its full bytes, SHA256 and mode. Recreating the tar and xz stream reproduced the original complete archive SHA256 exactly. The complete reconstructed archive was then read back member by member, and all restored originals were rehashed again. `READBACK.json` records that actual full check; `RECOVERY.json` identifies the original cold members used. The executed recovery scripts are retained under `recovery/`. Returned Git blob identities were checked for all uploaded parts. The report does not claim that all parts were fetched again after the final upload.
