# Single-use original NLL control SOURCE extraction workflow candidate

This package prepares a new source-only GitHub Actions job. It has not been activated, run, or used to decompress any shard. The candidate stays at `continuation/main64_nll_public_api_component_v1/control-source-extraction-v1/workflow-candidate.yml`. Its intended future location is `.github/workflows/hia-nll252-control-source-extraction.yml`; only root may publish that activation path.

The candidate binds the existing extractor `7d8be693095585784894cda865c7fc4c21c0e504` and input `b8deba55ba24f9116b17a9ef786a6c7baf81e40a`. It does not modify either file.

## Exact source inputs

`workflow-runtime-inputs.json` is the complete path/three-identity roster. It contains **62 whole inputs, 38,999,635 bytes**:

- Two files from the actual activation commit: the frozen extractor and input.
- Four original source authorities from fixed main `e0665e245d971ba0679c5ddbdf6fe70c8f0c3801`: NAMESPACE.json, SOURCE_BUNDLE.json, restore_source.py and verify_qualifications.py.
- The original 56 encoded Git source shards, in exact ordinal order.

The donor checkout includes the entire **78-path** `tools/current_runtime/ordinary_f32_nllloss_r46_v1/` namespace. The other 18 files have exact namespace membership requirements, not a claim that their bodies were independently read by the extractor. The roster lists all 78 paths separately. The workflow checks the donor commit, root tree, namespace tree and shard tree, plus the 60 donor whole-input Git object IDs. The extractor subsequently performs its full original physical reads and three-identity checks.

Both checkouts use the same existing pinned checkout action and disable persisted credentials, submodules and LFS. The package checkout is separate from the fixed donor checkout. A fresh output directory lives in runner temp, outside both checkouts. Attempt 1 is required; there is one extractor launch and no extraction retry.

## Execution boundary

The workflow invokes only the new frozen extractor:

```text
python3 -I -B -S extract_controls.py
  --repository <activation-package>
  --source-repository <fixed-e0665-donor>
  --input continuation/main64_nll_public_api_component_v1/control-source-extraction-v1/input.json
  --input-sha256 37ba6e8b0cef38fc8261762d2b0b340b0c17bfb3ce9ac120668eb941681351a9
  --output <fresh-runner-temp>/selected
```

The full command uses the exact absolute program path under the package checkout. Original restore_source.py and verify_qualifications.py are source authority bytes only; they are never executed or imported. The extracted worker and comparator are also never executed or imported. There is no Torch, native image, source qualification entry, old 252-case replay, old job log, or old artifact input.

The extractor's three complete XZ/JSON streaming passes remain fixed. Unselected old evidence base64 tokens are scanned and skipped, never decoded into members or written. The exact original index resolves the four internal control paths; this workflow does not guess them.

## Full result transport

On successful extraction the selected output directory must contain exactly:

1. SOURCE_METADATA.json: a new complete canonical document of the source metadata. It is not claimed to be an original raw JSON substring.
2. QUALIFICATION_INDEX.json: the complete original member bytes.
3. controls/PLAN.json: complete original source bytes.
4. controls/worker.py: complete original source bytes.
5. controls/comparator.py: complete original source bytes.
6. controls/CONTROL_SEMANTIC_LOCK.json: complete original source bytes.
7. EXTRACTION.json: the new complete extraction receipt.

The emission step freshly reads every file, checks the receipt and all 62 input descriptors, and retains every selected byte in a new source-only artifact. Original modes and all three identities are recorded. The artifact storage copies use mode 0600; that mode is not substituted for the original recorded mode. Control JSON and numerical lexemes are transported as raw bytes.

Console framing reuses the complete existing `packet` and `whole_file_packets` functions from the pinned original gzip emitter. Both function bodies are byte-identical. The **original per-file 2 MiB limit remains unchanged**. Full gzip encoding uses level 9, mtime 0, whole decompression roundtrip and original/encoded identities; framing uses complete part identities.

A separate **8 MiB bound** applies only to the complete prebuilt packet set for this new source-only workflow. It does not change any cold workflow's 2 MiB console gate or any existing reader. The new selected raw return has a separate 64 MiB aggregate bound.

If any selected file exceeds 2 MiB, or if the full packet set exceeds 8 MiB, the emission step records the exact sizes and exits nonzero. It does not emit INDEX or call a summary a complete return. Complete verified raw files can still be retained in this new artifact, with a manifest explicitly marking console incompleteness. Their actual sizes are currently unknown; complete console fit is not claimed.

The new artifact is `nll252-control-source-${{ github.run_id }}-${{ github.run_attempt }}`, retained for seven days. Only the fresh retained directory is uploaded. There is no old artifact download, archive fetch, or restoration of old evidence members.

## Time bounds and true failure state

The six step limits are 5 + 5 + 2 + 22 + 5 + 5 = 44 minutes, within a new 45-minute job limit. The extractor child has a 1200-second timeout. Timeout cleanup sends TERM, then KILL if needed, with ten-second waits, and records the actual child exit, full or incomplete stream status and cleanup errors. The frozen program's result/error prints are bounded; unexpected streams above 1 MiB cause failure.

Successful source return requires the actual child to exit zero without timeout, forced cleanup or stream failure; a complete matching receipt and all seven freshly read output files are also required. Neither a leftover directory nor a summary alone can confer completion.

These limits apply to this new source transport only. The existing cold 600-second budget, all 14 toolchain limits, current 4400/4403 inputs and numerical populations remain unchanged. Actual extraction elapsed time and memory usage are unmeasured.

## Review and publication

`workflow-source-contract.json` contains the complete non-executable authoring skeleton, all three inline programs and exact whole-YAML forward/inverse reconstruction. It also includes the complete original packet helper bodies and unchanged-per-file bound. The author performed 61 finite source construction/interface checks. No Python/YAML parser, extraction, fixture, old entry or Actions run was executed.

Before any activation root must review this candidate and ensure the actual commit contains the exact P/I. A runner must have Python3 with stdlib lzma and Git access to fixed e0665e. The original internal index schema, selected control identities, source console fit and extraction time can be confirmed only by that new authorized run. A new real native image and fresh original-population acceptance remain later prerequisites; this extraction grants no native, ABI, numeric or full-PyTorch qualification.

## Independent mode-domain correction

The initial candidate aea562 omitted legal source mode 0700 from its emitter tuple. Independent source33 review identified this interface gap. The final YAML changes only that tuple to the extractor's complete original domain (0600, 0644, 0700, 0755). The old complete candidate is preserved under before-mode-domain/workflow-candidate.yml and the full one-literal forward/inverse is recorded in workflow-source-contract.json. P/I and every size/time bound are unchanged. Actual control modes remain unknown; no prior execution failure is inferred.
