# Composed optimizer source with the Adagrad SSA repair

This prepared source applies the exact local `adagrad_public_state_bind_v1` alpha repair to the complete 4,588-function optimizer composition. The runtime is 15,993,805 bytes at SHA256 `0b78d42fd8ff0ae4a27224c5828bc89a51464258f36148a2dd116f363c63d937`.

Root reconstructed all 138 members of the original composition archive in V8 and checked complete raw DEFLATE EOF, CRC, member SHA256, archive identity and all 18 transport parts. The entire runtime and unit26 then passed the exact forward/inverse replacement. All 4,588 ABI headers, 4,587 other function bodies, 63 other complete unit files and the 14-file public client remain unchanged. Source counts stay at 4,588 functions, 44,768 blocks and 211,656 operations across 64 units. Unit26 stays at 143 definitions, 2,437 blocks and 7,497 operations.

## Restore the complete candidate

Run from the repository root with fresh output directories:

```sh
python3 -I -S -B tools/current_runtime/composed_public_optimizers_v1/RESTORE_SOURCE.py --output "$PWD/.heptatorch-composed-base"
python3 -I -S -B tools/current_runtime/composed_public_optimizers_alpha_v1/RESTORE_SOURCE.py --parent "$PWD/.heptatorch-composed-base/composed/result" --output "$PWD/.heptatorch-composed-alpha"
python3 -I -S -B .heptatorch-composed-alpha/ENTRY.py --package "$PWD/.heptatorch-composed-alpha/package" check
```

The second command reads the fixed complete113 delta, all 113 original package members, the original entry and all 15 client files including their census. It checks the complete original and new content identities, preserves each ordinary file mode, creates a fresh package, and rereads all original and produced files. It executes no archived code. The third command executes the original source checker with only its exact PROFILE binding changed.

The delta changes four package files: runtime, unit26, manifest and PROFILE. All other 109 package members retain their entire bytes. The entry changes only its PROFILE binding. The delta and original complete archive together carry the entire new runtime; its computed Git object identity does not imply a separately uploaded 16 MB runtime blob.

## Verification status

This is a frozen source candidate prepared while the local executor was offline. The V8 reconstruction and byte inverses are observed; the new Python restorer, source gate, native 64-unit compilation, link, complete MACHINE check and optimizer application have not yet executed. The independent two-input Adagrad compiler diagnostic uses the earlier 9fa8 parent and cannot qualify this larger composed candidate. Its original failed compile and all earlier failures remain unchanged.

The installed default remains the separately qualified 8b83 release. Full PyTorch qualification, whole-Owner qualification and numerical acceptance are separate obligations. `COMPLETE113_DELTA.json` includes the full before/after source census, complete changed function bodies, complete manifest/PROFILE/entry inverses and the fixed original archive binding.
