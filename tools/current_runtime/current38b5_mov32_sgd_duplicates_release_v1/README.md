# current38b5_mov32_sgd_duplicates_release_v1

This is a separate offline Linux x86-64 release of the existing 38b5 HIA source and MOV32 native image with the previously validated duplicate-parameter SGD client.

The only changed installed payload is `client/heptatorch/optim.py`: the complete 43,013-byte file with Git identity `e2030a190896a4da8b9efbe2a3a002f20d0bc3ef`. The other 13 client files, all 113 source-package files, the native image, and the complete source-check entry remain byte-for-byte equal to the preceding release. The eight original client edits and the complete old and new source are retained in [the client relation](provenance/OWNER_COMPLETE_CLIENT_SOURCE_RELATION.json).

## Install without network access

Keep all files under `release-v1/`, including its `parts/` directory. Run the installer with a new absolute destination:

```sh
python3 -I -B release-v1/INSTALL.py --output /absolute/new/heptatorch-directory
```

The installer checks all 47 transport parts, the complete archive, every one of its 130 members, all hashes, file modes, CRCs, and complete decoding before recording the installation. The payload consists of 113 source files, 14 client files, one native image, LICENSE, and NOTICE. `RELEASE.json` and `INSTALLATION.json` are additional installation receipts.

The archive is 9,197,735 bytes, SHA256 `c73aa1472ed4c08b23bfc3e3634cf1160117c0015840713f16e2aab7bb580c82`. Its 130 decoded members contain 50,371,611 bytes. The installed image is 16,441,344 bytes, SHA256 `0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d`.

## Client behavior

SGD retains repeated occurrences of a parameter within one group, emits the established UserWarning during construction or addition of that group, and processes each occurrence. Checkpoint numbering reuses the last occurrence's index for the same object. A parameter shared across different groups remains rejected. Adam, AdamW, the numerical dispatch algorithms, and all HIA bodies are unchanged.

The source client was already tested in the independent duplicate-SGD cohort: 26 cases, 261 stages, on this exact image. This release preparation reread the complete 14 client files and matched them to that run's before/after input records, full report, and original terminal. It did not repeat those cases or execute Torch.

## New execution on the installed release

| Stage | Actual result | Total child CPU | Wall |
|---|---|---:|---:|
| Build complete offline release | PASS, 130 members | 5.347144 s | 5.438779 s |
| Install into a new directory | PASS, all 130 payloads | 3.077868 s | 3.186229 s |
| Original F32 and BF16 smoke | PASS, 2 cases / 64 frames / 2 updates | 4.587034 s | 4.667380 s |
| Original unique-parameter SGD48 | PASS, 48 cases / 5,640 frames / 88 version-4 updates | 13.079862 s | 13.183228 s |

The new application runs used the original 90 CPU-second, 120 alarm-second, 150 outer-second, 2 GiB address-space, nice-19 limits. The original 48 case definitions and independent exact dyadic oracle are unchanged. Both application processes exited zero, produced complete stdout/stderr EOF, were reaped, and left their process groups gone. No application was retried.

The smoke additionally ran the unchanged complete source entry against the installed 113-file package. All original 14 source/build limits remain in the manifest.

## Complete evidence and source relationships

- [Actual summary](ACTUAL_SUMMARY.json) records exact input identities, measured limits, and scope.
- [Release manifest](release-v1/MANIFEST.json) fixes all 130 payloads and 47 transport parts.
- [Build-control inverse](COMPLETE_RELEASE_BUILDER_RELATION.json) retains the complete old and new builder. Its four edits change the proven client binding, release name, archive name, and client-provenance field.
- [Installer and regression inverses](COMPLETE_INSTALL_AND_REGRESSION_INVERSES.json) retain complete old and new controls. The smoke changes only its manifest pin; unique48 changes only its optim.py pin. The installer changes only its manifest pin. ENTRY and the outer supervisor are unchanged.
- [Complete custody index](complete-custody-v1/INDEX.json) describes 386 original evidence members, 25,331,522 decoded bytes, and all eight custody transport parts. The complete custody ZIP is 4,182,689 bytes, SHA256 `8d088a00fe79c3cd9d7cc51baf1bd64c90cfb817c2afd20d6dd71dab90a05b49`.
- The bounded custody reader replayed the original 48 trace audits, checked the two smoke sessions, reread every release member and transport part, and preserved all original requests, responses, stream events, and process terminals. It executed no application.

This task built no HIA objects and linked no new image. It changed no acceptance registry, did not grant aggregate-cgroup or full-PyTorch qualification, and did not alter the prior release or its formal CI. Original SOURCE session 11116 remains UNKNOWN. All earlier failures and execution identities remain separate.
