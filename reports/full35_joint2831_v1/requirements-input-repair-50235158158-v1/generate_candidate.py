#!/usr/bin/env python3
"""Derive the exact controller fix for the observed missing reference input."""
from pathlib import Path
import difflib
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent
RELATIVE = 'tools/ci/full35_joint2831_v1/run.py'
LOCK = 'tools/ci/full35_joint2831_v1/inputs.json'
BASIS_SHA = '35b0fd96d329eb647d665073cb72dbb9c57c0f3230d6ceb66bb6c2020cb833b9'
sha = lambda raw: hashlib.sha256(raw).hexdigest()
git = lambda raw: hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
encoded = lambda value: (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

HELPER = '''def materialize_candidate_reference_requirements(repository, candidate, output, lock, inputs):
    """Add the original reference data file before the new shared source gate."""
    relative = "compatibility/pytorch-reference-requirements.txt"
    expected = lock["files"][relative]
    need({key: expected[key] for key in ("bytes", "sha256", "mode", "git_sha1")} == dict(
        bytes=447, sha256="cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89",
        mode=0o644, git_sha1="ca2a75b08583618df47b76febea18e00bf104e80"),
        "the complete original fixed reference requirements, never a generated replacement")
    need(repository.resolve(strict=True) == repository and candidate.resolve(strict=True) == candidate
         and repository.is_dir() and candidate.is_dir() and repository != candidate
         and not repository.is_relative_to(candidate) and not candidate.is_relative_to(repository),
         "separate canonical driver and candidate source roots")
    source, target = repository / relative, candidate / relative
    need(not target.exists() and not target.is_symlink(), "fresh reference input without overwriting any candidate file")
    raw = inputs.bind(source, expected)
    write(target, raw, expected["mode"])
    need(inputs.bind(target, expected) == raw == inputs.bind(source, expected),
         "the whole original requirement is identical in both independently read trees")
    before, after = inputs.records[str(source)], inputs.records[str(target)]
    need((before["physical"]["st_dev"], before["physical"]["st_ino"])
         != (after["physical"]["st_dev"], after["physical"]["st_ino"]),
         "independently created candidate reference input")
    result = dict(status="PASS_COMPLETE_ORIGINAL_CANDIDATE_REFERENCE_REQUIREMENTS_ONLY",
        relative=relative, source=dict(path=str(source), **before), candidate=dict(path=str(target), **after),
        original_git_sha1=expected["git_sha1"], original_source_ref=expected.get("source_commit"),
        before_same_source33=True, existing_candidate_files_modified=False,
        original_reference_sources_modified=False, candidate_configuration_modified=False,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)
    save(output / "candidate-reference-requirements.json", result)
    return result


'''

def main():
    basis = ROOT / 'basis-driver'
    raw = (basis / RELATIVE).read_bytes()
    assert sha(raw) == BASIS_SHA and len(raw) == 35328
    text = raw.decode()
    edits = [
        ('def reference_source(repository, candidate, output, lock, inputs):\n',
         HELPER + 'def reference_source(repository, candidate, output, lock, inputs):\n'),
        ('            final_config_raw = inputs.bind(config)\n',
         '            report["candidate_reference_requirements"] = materialize_candidate_reference_requirements(\n'
         '                repository, candidate, output, lock, inputs)\n'
         '            final_config_raw = inputs.bind(config)\n'),
    ]
    records = []
    for old, new in edits:
        assert text.count(old) == 1
        text = text.replace(old, new)
        records.append(dict(before=old, after=new, occurrences=1))
    candidate_raw = text.encode()
    inverse = text
    for row in reversed(records):
        assert inverse.count(row['after']) == 1
        inverse = inverse.replace(row['after'], row['before'])
    assert inverse.encode() == raw
    target = ROOT / 'candidate-driver'
    shutil.copytree(basis, target)
    (target / RELATIVE).write_bytes(candidate_raw)
    lock_raw = (basis / LOCK).read_bytes()
    lock = json.loads(lock_raw)
    assert len(lock['files']) == 71
    before_pin = lock['files'][RELATIVE]
    assert before_pin == dict(bytes=len(raw), sha256=sha(raw), mode=0o644, git_sha1=git(raw))
    lock['files'][RELATIVE] = dict(bytes=len(candidate_raw), sha256=sha(candidate_raw), mode=0o644, git_sha1=git(candidate_raw))
    actual_lock = encoded(lock)
    restored = json.loads(actual_lock)
    restored['files'][RELATIVE] = before_pin
    assert encoded(restored) == lock_raw
    (target / LOCK).write_bytes(actual_lock)
    proof = dict(schema='heptatorch.joint50235158158.reference-requirements-source-fix.v1',
        status='PASS_COMPLETE_CONTROLLER_AND_SINGLE_LOCK_ROW_INVERSE_ONLY',
        actual_original_failure_run=50235158158, original_diagnostic_run=50247011799,
        basis=dict(bytes=len(raw), sha256=sha(raw), git_sha1=git(raw)),
        candidate=dict(bytes=len(candidate_raw), sha256=sha(candidate_raw), git_sha1=git(candidate_raw)),
        edits=records, full_controller_inverse_equal=True, all_other_original_controller_functions_unchanged=True,
        lock=dict(before=dict(bytes=len(lock_raw), sha256=sha(lock_raw), git_sha1=git(lock_raw)),
                  after=dict(bytes=len(actual_lock), sha256=sha(actual_lock), git_sha1=git(actual_lock)),
                  changed_rows=[RELATIVE], untouched_rows=70, total_rows=71, full_inverse_equal=True),
        workflow_unchanged=True, reference_source_group_fix_preserved=True, original_33_35_F64_budgets_unchanged=True,
        original_reference_numerical_sources_unchanged=True, native_executed=False, Torch_executed=False)
    (ROOT / 'source-derivation.json').write_bytes(encoded(proof))
    (ROOT / 'controller.diff').write_text(''.join(difflib.unified_diff(raw.decode().splitlines(True), text.splitlines(True),
        fromfile='basis/' + RELATIVE, tofile='candidate/' + RELATIVE)))
    print(json.dumps(dict(status=proof['status'], candidate=proof['candidate'], lock=proof['lock'])))

if __name__ == '__main__':
    main()
