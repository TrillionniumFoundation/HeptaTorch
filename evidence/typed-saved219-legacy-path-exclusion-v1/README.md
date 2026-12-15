# Saved219 test-path separation for legacy workflows

The three original native-extensions, combined2044 and transpose2026 workflow files gain exactly four literal path-list entries: !tests/typed_saved219_v1/**. Each follows the existing ninth exclusion. All original nine exclusions, every complete job body and all remaining YAML semantics stay identical.

[master.json](master.json), [complete-review.json](complete-review.json), [check.py](check.py), [result.json](result.json) and [original-execution.json](original-execution.json) preserve all complete before/after bodies and the actual full-file/YAML checker exit 0. [root-parent-binding.json](root-parent-binding.json) additionally binds each whole before body to publication parent 8169c2167e59a93cdee255d5ee7d61ec19e91408 and verifies all four full inverses.

Only the listed test path is excluded. Editing a workflow file itself or another eligible path can still trigger its original workflow. No jobs, numerical predicates or runtime behavior were removed or changed.
