# Independent review of the Float32 scheduled SOURCE and workflow interfaces

## Result and boundary

The sealed hosted reviewer passed 3,482 predicates over 45 whole immutable bodies totaling 5,291,926 bytes. Its final input is the exact 24322a0f96c12705f34df60fb8e4ccee8a8f2dc3 workflow and b3be4bc893d24dfc76d6edf59db056d5b41b20e7 completion consumer. The review found three deterministic producer/consumer errors in the earlier candidate; all three are corrected in these final bytes.

This is source and workflow interface review. No CPython, Bash, HIA compiler, native image, Torch process, CI job, historical log, archive, or artifact was executed or reopened by this peer. The actual 25 SOURCE controls, 51-file/26-directory stopped readback, two cold builds, seven collectors, and additional 21 native cases per cold still require fresh execution. The earlier native failures and numerical qualification remain unchanged.

## Three corrected producer/consumer errors

### 1. The original guard report is an object containing the 18 controls

The complete original `original_guard_controls` function in the fixed 547aaf0eb1c9af14cc3fa9aea9afa6bf5c8743ea program returns an 11-field dictionary; its `controls` field contains the 18 rows. The original main stores that entire dictionary under `report["guard_controls"]`. The withdrawn 81433cfb5d5ff0759abbde8ee30c1087ab49a7a3 consumer incorrectly required the dictionary itself to have length 18.

Final consumer:
```python
assert len(value["guard_controls"]["controls"]) == 18 and len(value["report_binding_controls"]) == 12
```

The full guard dictionary, all original 30 controls, all original Owner/ELF/stack predicates, and its separate ancestral SOURCE scope remain intact.

### 2. The complete predecessor file identity is a flat four-field pin

The actual b236643526b168b2df923104a1a6e4dbfec36be4 writer returns `dict(path=str(path), **identity(raw))`; the resulting keys are `path`, `blob_sha`, `bytes`, and `sha256`. The whole 2fc3047bfbe34c218619b871fed1e415bff28c35 pipeline independently requires that exact complete pin. The earlier workflow instead accessed a nonexistent nested `identity` field and would raise `KeyError` after a successful SOURCE run.

Final workflow:
```python
assert current_owner["complete_original_SOURCE_report_file"]==dict(
    path=str(directory/"owner-controls/predecessor-source/source-report.json"),**identity(previous_raw))
```

The corrected comparison retains the exact full path and all three identities. It does not drop the predecessor file or replace its complete original JSON with a digest-only claim.

### 3. Five prerequisites produce six complete observed report records

The fixed bffbf7a9dd28ff16bbd6774cf4f1b49ebb8c13e7 scheduled gate loops over five `same_job_reports` prerequisites. Its public-probe branch also retains the complete original public SOURCE report as `original-public-SOURCE`. That gives six physical records in its output. The earlier completion consumer incorrectly asserted five output rows.

The final completion consumer checks their exact ordered roles:
```text
original-public-SOURCE
public-probe
bounded-scheduler
seven-source
readback-source
additional-float32-hook
```

The five input prerequisites and the sixth complete original source fact are both retained. The entire completion body differs from the withdrawn body only by this ordered-role correction and the nested-control correction above.

## Actual contracts reviewed

- The current 782-file/323-Python source coordinator invokes seven current SOURCE processes plus one separate original ancestral public SOURCE process. The original 26 complete definitions and seven full literal edits were independently replayed.
- The original numeric verifier remains a complete prefix and is invoked before the current verifier. All four current numerical fixtures contain the entire 656-file current public closure; original scalar annotation controls still call their original scoped entry.
- The current public fixture has 656 files and 260 Python inputs. The ancestral fixture has 624 files and 246 Python inputs. Their physical report paths remain separate. Thirty ancestral controls plus twelve current controls remain 42, with no transferred native qualification.
- The new 25-control command reaches the actual argument parser, current arg fixture loader, physical mutated fixture files, and final binding validator. Its stdout, stderr, and exit file remain outside the fresh output root. The scheduled gate independently reads every one of the 51 files and 26 directories twice, preserving full physical facts.
- Full Owner SOURCE uses 131 inputs/19 Python files and the original 202 plus current 141 controls. The actual False graph-readback mode preserves complete source validation but has zero control results; the original full-SOURCE function is invoked and rejects that False report. Pipeline counts are 525/176, 17 complete routes, 112 literal groups, two input refusals, three family refusals, and one mode refusal.
- The two common build commands retain the actual `.native-active` root and fixed three program pins. The 1,800-second supervisor, 130 cold tool processes plus two original probe preparations, 31,889 normal relocations and 31,896 probe relocations, strict limit, and whole child report remain unchanged.
- After removing the three new SOURCE steps at ordinals 23, 29, and 31, all 75 original workflow steps occur in the same order. Fifty-seven are whole-byte equal. All 21 embedded Python bodies were extracted directly from both whole workflows; 19 remain whole-byte equal, with only the Owner and diagnostic bodies changed.
- Both full coordinator routes were replayed forward and inverse. All seven full original call bodies differ only in exact fixed path/hash pin substitutions. The entire 3,254-byte root bounded-two tail remains equal; original 600/3,600/30/60-second and 75-minute bounds remain.
- One original 2 MiB complete-or-index emitter handles the 48 SOURCE and 96 native roles. Both native sides retain their separate additional 21-case reports. The normal archive selects the entire UNION_SCOPE and object output root; its selected-path fallback and setup-failure fallback preserve those same complete outputs.

## Reproduce the sealed review

Read the exact reviewer pin from READY, then call:
```javascript
const review = Function('return ' + await IO.read(ready.reviewer))();
const finding = await review(H, IO, ready.review_input);
const raw = JSON.stringify(finding, null, 2) + '\n';
// Require exact equality to the complete pinned review-finding.json body.
```

The review input contains all 45 exact four-field pins, including the withdrawn producer/consumer examples used to prove the three corrections. Root remains the sole ref publisher and actual-run controller.
