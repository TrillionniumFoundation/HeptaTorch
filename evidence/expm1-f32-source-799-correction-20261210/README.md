# Expm1: correction from the incomplete 796-input inventory to 799 inputs

This packet corrects the independent source-evidence coverage in the Expm1 source publication at commit `09511df60889a82b295f5521a7bafa9ee2412474`. That publication's inventory and archive described 796 inputs. The original successful source seal printed 799. The subsequent complete physical comparison found exactly three source inputs absent from the old 897-member archive, both by path and by content hash.

The old archive, its inventory, and the runtime source remain unchanged. This new standalone archive restores all 897 old originals **plus the three missing complete source files**, with their original file modes, and the correction evidence. It does not require the older archive or a Git checkout to restore them.

Run `python3 restore.py --output /absolute/new/output/directory` from this directory, or invoke this script by its absolute path. The destination must not exist. The restore validates every archive part, the full compressed archive, the complete member catalog, all object bytes and modes, the exact restored file census, and the complete 799-input map.

The three added files are:

| Repository path | Bytes | SHA256 |
| --- | ---: | --- |
| tools/current_runtime/canonical933_admission/transition.py | 6,898 | db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391 |
| tools/current_runtime/f64_sqrt/cases.py | 3,215 | b462a958d71dd039ff30a9b5365c85a88238c1c6b2662524000c97cc9bca6c56 |
| tools/current_runtime/source/runtime.hepta | 2,664,217 | aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c |

All 796 common inputs have identical sizes and hashes; none was removed or replaced. The complete raw bytes of the three additions are inside the archive, with exact physical-path and mode mappings in the catalog.

## Provenance and scope

The original sealer did not persist its per-file watched map: it printed the count and wrote the sealed source and proof. Therefore observed-source-inputs-799.json is explicitly attributed to the later fixed full source readback, bound to the same candidate source and source contract. The original seal stdout, original sealer, old 796-entry inventory, full later observation, exact path/hash difference, and authoritative comparison output are all retained. This packet does not claim that the later map was emitted at the earlier seal time.

This correction is **source evidence only**. No HIA body, fixture, comparator, compiler output, native process, or historical result is changed. No compiler, Torch reference, or native qualification is run by this packet. The active cold directory is not archived; only the fixed source-readback observation used by the comparison is included. Any numerical or cold-build result remains a separate qualification.

See RESULTS.md, archive-index.json, and complete-members.json for exact scope and identities.
