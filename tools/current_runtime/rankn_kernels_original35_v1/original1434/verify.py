#!/usr/bin/env python3
"""Verify the complete reversible adapter and bind every executable input."""
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
DERIVATIONS = "1704452c7f86f226ca77388b1d7cc3f20e3c7c49ffde238e319f293df92c3724"
ORIGINAL = {
    "prepare.py": "c357e8d240d34710e4a9f63e46abf299810cbb0cc6467c88aca85bd12632efb4",
    "run.py": "372197c95e61585c9e652162c635941243975501b34f7bd87570e24861cae036",
    "scope.py": "631a7a75574477ea3bcef45a4bf68811bf260fb5a7c684e5770a640bd91ba03d",
}
SUPPORT = ("verify.py", "source_chain.py", "check_local.py", "stage_predecessor.py", "rebuild_adapter.py")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("rankn1434 adapter: " + message)


def stable(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete source input")
    raw = path.read_bytes()
    after = path.lstat()
    signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(signature(before) == signature(after), "source did not change while read")
    need(expected is None or sha(raw) == expected, "complete fixed source identity: " + str(path))
    return raw


def verify(bind=None):
    bind = stable if bind is None else bind
    captured = {}

    def read(relative, expected=None):
        raw = bind(HERE / relative, expected)
        captured[relative] = dict(bytes=len(raw), sha256=sha(raw))
        return raw

    derivations = json.loads(read("adapter-derivations.json", DERIVATIONS))
    need(set(derivations["files"]) == set(ORIGINAL), "all three complete script derivations")
    need((derivations["original_files"], derivations["original35_groups"], derivations["original35_cases"],
          derivations["mandatory_F64_cases"], derivations["mandatory_F64_sessions"],
          derivations["original_resource_groups"], derivations["original76_cases"])
         == (206, 35, 16365, 1124, 1175, 7, 76), "every original denominator unchanged")
    need(derivations["original_numerical_coordinators_changed"] is False
         and derivations["original_numerical_stage_budgets_changed"] is False,
         "original numerical coordinators and execution budgets unchanged")
    counts = {}
    for name, expected in ORIGINAL.items():
        row = derivations["files"][name]
        before = read("original/" + name, expected)
        after = read(name, row["derived_sha256"])
        need(row["original_sha256"] == expected and row["whole_file_inverse_exact"] is True,
             "fixed whole original script subject")
        derived = before
        for edit in row["replacements"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and derived.count(old) == 1 and new not in derived,
                 "one declared forward source anchor")
            derived = derived.replace(old, new, 1)
        need(derived == after, "every executable byte is in the declared derivation")
        restored = after
        for edit in reversed(row["replacements"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(restored.count(new) == 1, "one declared inverse source anchor")
            restored = restored.replace(new, old, 1)
        need(restored == before, "complete exact original script inverse")
        counts[name] = len(row["replacements"])
    for name in SUPPORT:
        read(name)
    for relative, row in captured.items():
        need(len(bind(HERE / relative, row["sha256"])) == row["bytes"], "all executable adapter bytes unchanged")
    return dict(schema="heptatorch.rankn1434-original35.verified-adapter.v1",
        status="PASS_ADAPTER_SOURCE_ONLY", derivations_sha256=DERIVATIONS, declared_edits=counts,
        complete_three_script_inverses=True, source_files=captured,
        original_numerical_coordinators_changed=False, native_executed=False,
        numerical_qualification_transferred=False)


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, indent=2))
