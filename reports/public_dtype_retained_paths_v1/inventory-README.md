# Complete saved dtype inventory diagnostic

This route diagnoses the exact final-reader failure from run **49824833286**, job **153516834350**, commit **164f6ca7c382509b02ad538d319e21918f1ca9ca**. The official job says the native/public producer step succeeded and the final pure-reader step failed at the complete retained-path list comparison. The original run remains failed.

The producer recorded **538752 foreign scalar calls, 723732 native bridge calls, and 60372 public cases across two cold builds**. Those numbers describe the successful producer step. They do not describe a successful final reader or a complete public API qualification.

## Exact input

The diagnostic downloads only artifact **17015627367**, named `hia-public-dtype-arguments-49824833286-1`:

- ZIP bytes: **507037393**.
- ZIP SHA256: `4b273dad90e6989792ff16d008f0a31ff140d3de69e74bd1e4b89776a4c672ff`.
- TAR SHA256: `cce6191da2aed39fbd93b2aea2b3775b701b73aa694e295a71cdf99e0611735e`.
- Complete archived member count: **3415**.
- Original full payload bytes reported by the completed archive step: **995598862**.

Official metadata, the entire ZIP, all TAR member headers, modes, owners, timestamps, ordinary payloads, hardlink identities, symlink text, padding, trailing data, and ZIP CRC/EOF checks remain required. The whole existing download and archive parsers are retained. Their complete source inverses change only the fixed artifact identity and the exact three-root historical metadata assertion.

## Sorting correction

The live producer sorts `Path` objects before converting them into relative POSIX strings. The old reader sorted the complete relative strings. Those orders differ for real directory pairs such as `bridge/` and `bridge-process/`, and `call-adapter/` and `call-adapter-compile/`.

The fixed live reader now uses the producer's path-component order. The regular-file filter, original `report.json` exclusion, original `.tmp` suffix exclusion, and exact ordered-list equality remain intact. No extra path is accepted, no path is removed, and no list is reduced to a set in the live gate.

The separate diagnostic evaluates only the complete inventory initialization/loop/report-assignment statements from the fixed current producer and the two exact retained-list assignments derived from the fixed current reader. It uses complete ordinary data copies authenticated by the archive. It does not invoke the complete producer or complete live reader.

## Complete output

`complete-retained-inventory.json` retains all four full ordered lists: the saved producer list, the freshly evaluated producer list, the old reader's string order, and the corrected reader's path order. It also retains every missing path, every extra path, every duplicate, every ordered mismatch, every input-identity mismatch, and the complete byte/hash identity of every retained file.

The diagnostic also preserves the complete saved producer report, source preflight, original source identities and workflow pin maps, all original registered source inputs, full official job/artifact metadata, and all 32 losslessly parsed official job-log JSON records. The complete original source files and every selected application data file remain in the diagnostic artifact.

A successful diagnostic requires empty missing/extra/duplicate/input-identity difference populations, complete agreement between the saved producer list and the corrected order, and reproduction of the old reader's ordered-list disagreement. If any additional difference exists, the complete diagnostic is saved before the job fails. No difference is sampled or silently discarded.

## Scope of the result

The only success label is `PASS_COMPLETE_SAVED_RETAINED_INVENTORY_ORDER_DIAGNOSTIC`. It qualifies a complete historical inventory diagnosis.

The original native/public workflow has been repaired separately and must finish its fresh final reader to obtain a new complete runtime qualification. Historical `/proc` device/inode fields are not treated as current restored-file identities. No source or native artifact from the old archive is executed, no Torch is imported, and no native compiler, foreign caller, adapter or bridge is rerun by this diagnostic.

The source ledger contains the complete original 43505-byte diagnostic, four whole-text edits, complete forward and both positional/global inverse proofs, and the exact eight unchanged archive/source helper bodies. The workflow independently pins every current helper, the fixed live six-file repair chain, the complete original job evidence, this diagnostic, its source ledger, and this README. Its separate whole-workflow inverse is checked without introducing a hash cycle.

At preparation time this route is **source only and pending actual CI execution**. The artifact's complete path sets and complete order differences have not yet been observed by this new diagnostic.

Official original job: https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49824833286/job/153516834350
