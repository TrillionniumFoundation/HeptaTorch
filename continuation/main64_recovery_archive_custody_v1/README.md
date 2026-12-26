# Independent retained archive custody candidate

This is an isolated source candidate. No Python compilation, fixture, actual archive, run/read API, old restorer, SOURCE, native image, Actions, or closed entry has been executed during authoring.

## Fixed scope

The production input binds the original retained commit and all 68 retained files, including the 65 ordered archive parts. It fixes the original archive/index/recovery input and the exact 5,771 logical files, 2,708 unique payloads, and 86 selected original paths. The original metadata declares 213,102,862 logical bytes, 136,045,862 unique payload bytes, and 31,367,337 selected-original bytes. Those metadata counts have not been promoted to newly observed archive results.

Only archive custody and selected-original86 belong to this component. The selected-output86 copies, new recovery worker/driver/provider, and integration into the cold-build chain have not been created or verified here. There is no claim that all172 original/current entities are present.

## New explicit layout

All owned output is below the same caller count_root:

```text
recovery/recovered/original-restore/
  complete-evidence.tar.xz
  ORIGINAL_FILES.json
  ARCHIVE_MEMBERS.json
  SELECTED_ORIGINAL_FILES.json
  REPORT.json
  restored/<the fixed86 original member paths>
```

The final component inventory must contain exactly91 regular files, all with one link and no symlink paths. The archive and original manifest remain complete current physical files. ARCHIVE_MEMBERS records every logical member, its original historical metadata, the actual decoded content identity and tar member/alias ordering. Archive-only entries are not described as current physical files. A computed Git-content hash is not claimed to be a remotely stored immutable Git blob; missing locators remain null.

Original directory metadata remains in the exact original manifest and logical ledger. Only ancestors needed for the selected86 physical files are created. This deliberately does not satisfy the old 5,771-independent-physical-files contract or its old REPORT schema/PASS status.

## API and independent read

`run(repository, retained_root, count_root, input_path, input_sha256)` requires a fresh custody output and an existing, disjoint count_root. It verifies all original retained input files, reassembles the original archive with the original part order and full identities, decodes every unique payload and hashes the actual bytes for every logical alias. It writes selected86 original files with their original permission modes. It returns SAVED status and explicitly requires independent read.

`read` takes the same five arguments. It freshly binds and completely reads all input authorities, then reopens the current physical archive and decodes all its payloads again. It compares selected86 files byte for byte during decoding, including modes, regular/nlink1 and all nine stable physical fields. It recomputes the full logical ledger, selection record and report, compares their full canonical bytes, and performs a final complete reread of all owned files. It does not reuse a validation summary or an earlier decoder result.

The archive decoder checks the original XZ format, stream integrity and complete EOF, legal4-byte stream padding, tar header parsing, original member names/type/mode/size, exact unique-member coverage, alias mapping, logical path hierarchy, and complete zero tar end padding. The actual original archive and Python tarfile interoperability still require execution validation.

The new input is `continuation/main64_recovery_archive_custody_v1/input.json`, SHA256 `ea66bcfb2dd875a42a58f429f83d2f74674b2f7d582ad29e3eb2609fc5939e0e`. The command shape is:

```text
python3 -I -S -B <repository>/continuation/main64_recovery_archive_custody_v1/archive_custody.py run|read --repository <repository> --retained-root <retained> --count-root <counted-build-root> --input <repository>/continuation/main64_recovery_archive_custody_v1/input.json --input-sha256 ea66bcfb2dd875a42a58f429f83d2f74674b2f7d582ad29e3eb2609fc5939e0e
```

This command is documentation only; it has not been executed.

## Limits and physical accounting

The component preserves the64MiB bound for every physical file and the1GiB bound for its complete owned subtree. It does not traverse concurrently written runner-stream siblings or claim that its subtree gate replaces Q's complete count_root gate. The latter must remain unchanged in a separately reviewed future integration. All component files remain below count_root; no archive, ledger, payload or metadata is moved outside the counted root.

The component has a600-second cooperative deadline and a CLI alarm. The original900-second recovery-worker and2040-second outer-retained budgets are recorded unchanged; no new process wiring has yet been introduced. Success and failure console packets remain bounded by2MiB. Failure never substitutes INDEX for an omitted body or returns an old PASS; partial evidence is left in place.

The181,735,525-byte nonselected logical-payload amount is a metadata-derived candidate for avoiding duplicate expansion. It is not an observed net saving. New ledger/metadata sizes, process streams, execution time, RSS and the complete parent1GiB fit remain unknown.

## Finite tests: source only, not executed

`test_archive_custody.py` contains the original eight small storage-format tests plus one tiny metadata-only tool-alias regression test. They build only tiny synthetic tar.xz data and invoke private core functions, without a production fixture mode. They cover whole independent reread and exact integers above2^53; unselected payload corruption; selected body/mode/link/extra-file changes; duplicate/missing/extra/unsafe members; XZ truncation/checksum/trailing garbage; current archive/manifest/ledger/selection/report tampering; duplicate/nonfinite JSON. The public production bind remains fixed to the real original identities and5771/2708/86 domain.

No Python parser or test runner was used during authoring. The first compile and finite test execution is reserved for a later authorized CI step. Actual original archive execution requires separate authorization and remains pending.

## Derivation and review

`complete-source-derivation.json` contains complete new program/input/test bodies, complete original restore and selector sources, explicit source mappings, and the predecessor188 direct JavaScript source/metadata assertions, retained as historical checks. The successor adds38 direct static repair checks. These are static identity/relationship assertions, not runtime tests or a semantic execution proof. New files are added under this independent namespace; no original file or active workflow is overwritten.

No callable author review entry or fixture result has been created. Reviewers should read the fixed sources and relation metadata directly. All SOURCE/native/numerical qualification remains false, and all prior closed entries stay closed.

## Exact tool-alias gate repair

The first unexecuted candidate filtered tool aliases by basename before sorting. The original fixed4ef recovery source instead sorts every manifest path with an equal complete bytes/SHA256 identity. The successor restores that full identity candidate set and still strictly requires its first path to equal the fixed selected-original path. This is one complete program literal change; all other program bytes remain identical. The input changes only its program pin and the corresponding runtime-files item. No actual manifest has been decoded, so no different real selected path or observed runtime failure is asserted.

The added unexecuted regression fixture uses a lexicographically earlier equal-identity alias with a different basename and checks the precise alias-gate rejection. The old filter would reach an unrelated population-count error, which does not satisfy the test. It adds no production fixture mode or changed5771/2708/86/91 population. The complete original nine candidate files remain under before-tool-alias-fix/ with their unchanged identities.
