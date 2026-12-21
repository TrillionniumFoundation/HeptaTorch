# load_state_dict current12: complete H records

This namespace preserves the complete H epoch of the original package replay and the current-client composition replay. It adds no tensor implementation, runs no native executable, Torch, compiler, or linker, and does not repeat either numerical/wire reader.

The reference capsule restores **5,332 regular files (622,510,060 bytes), 1,562 directories, and 10 directory symlinks**. Each regular file retains its exact original bytes, POSIX mode, original path, and physical identity ledger. Directory symlinks retain their original text and identity; restoration maps them to explicit new identities and portable targets. Restored inode/device/timestamps are not presented as the historical identities.

## Restore and verify

Use Python 3 and the original immutable 286-file package plus its 1,397 recovered content-addressed objects:

```sh
python3 -I -S -B verify.py \
  --package /absolute/path/to/load_state_dict_v1 \
  --objects /absolute/path/to/original-restoration/objects \
  --output /absolute/path/to/new-current12-records
```

The output must not exist. The entry validates every referenced base object and package file, reconstructs the complete selected directory tree and its link mappings, restores the new custody records, and writes `verification.json`. The optional `--compare-originals` additionally compares every current H source byte, mode, and recorded physical identity. It is only usable while the original source paths still exist.

The base objects are the `objects/` directory produced by the original 286-file package's `verify.py --restore-only --output NEW_DIRECTORY`. A restored original package is sufficient; the numerical/source replay is unnecessary for this restoration. The base archive is reconstructed from its unchanged 242 parts if the selected historical copy is needed. This namespace contains neither another copy of the 32,564,568-byte base archive nor the original 44 MB of public transport parts.

Pinned dependency:

- Repository: `TrillionniumFoundation/HeptaTorch`.
- Original commit: `94acd8f033aa9f663ebf6e7011106caae466fed3`.
- Namespace: `tools/current_runtime/load_state_dict_v1`.
- Namespace tree: `593a53a3098ae54de1e16bf54b377902bb480491`.
- `files.json`: 68,059 bytes, SHA-256 `d743bbd61cd70ec605dd8a77061cbc6f812172f7cdafcdf35fedfd856b35b9f4`.
- Base archive: 32,564,568 bytes, SHA-256 `a151c2776dbc5f4d9140dde2494897bbdb8b3f30f6ece859d1bc83fd46fead66`.

## Exact selected scope

The source root is `/var/tmp/HeptaTorch-root-env6-loadstate286-v1`. The complete selected entries are:

- `primary-entry-v1` and `primary-entry-control-v1`.
- `current12-reference-replay-v1` and `current12-reference-control-v1`.
- `current12-scripts-v2`, `baseline`, and `client`.
- `recovery-input.json`, `download-requests.json`, `download-results.json`, and `recovery-report.json`.

The large primary record tree contains the original raw frames, complete source and cold-product checks, historical failures, reference observations, and all newly recorded input identities. The current12 tree retains the whole unchanged observer/plans, profile adaptations and inverses, complete comparison/replay reports, and all 12 client modules. Referenced symlink directories are not followed or silently duplicated during sealing.

The original primary entry actually passed in the H epoch, as did the current12 adapter: 93 cases, 94 sessions, and 11,876 frames. Those results are preserved as existing records, not re-executed by this capsule. The original package's 260 historical sessions and 34,219 frames retain their original scope. No new runtime, default, or whole-domain qualification is asserted.

## Encoding and custody

There are 182 new unique content objects, totaling 4,787,619 bytes. The reference manifest and those objects occupy a 926,624-byte XZ archive, SHA-256 `5a9501944125b5d10cb700fb023d2bfd14d8b794808ce7b4a70b1fd604a3eb37`. The manifest itself is 4,043,591 bytes, SHA-256 `804a77540cdf83b665e22f3563c19d04118ef5ef8e81a18f5cdc16de2db01a21`. Each transport part is strict base64 with one trailing LF.

`seal.py` compared every archive member with the actual source bytes and retained source mode/physical records. The first complete new restoration also compared all restored files directly with their source files. Its original control streams and terminal records, the complete base-input ledger, and the new file/directory/link identity mapping are in the separate custody archive. Public files contain no full SDK transport bundle, private routing/launch record, or unrelated MSE transfer. No original source or record is deleted or rewritten.

Four old status records contain two distinct, 32-hex-character `launch_nonce` values. A complete field review found only non-authentication job/terminal identity metadata and no authentication tokens, credentials, private route, URL, or IP. The four records and their original CAS objects therefore remain byte-for-byte unchanged. `privacy-assessment-v1.json` records only field names, lengths, and digests; it does not repeat those values. This narrow classification is not a claim about arbitrary SDK records.

## Historical gap

The earlier Primary rootfs reference-CAS attempt and restore session `72689` are separate historical work. Their rootfs outputs disappeared after environment reset; that session's recoverable terminal remained UNKNOWN. This H epoch does not repair that custody gap or relabel the old physical identities. The original source archive, preserved composition checkpoint, and all current H records remain distinct.
