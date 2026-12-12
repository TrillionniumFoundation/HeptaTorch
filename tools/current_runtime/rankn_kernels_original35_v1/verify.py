#!/usr/bin/env python3
"""Recheck both complete adapter inverses without granting native admission."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SNAPSHOT = "a82ddc7468afd888518d16ea8efea3164bb3f592341a284b60afabb068cc343f"
DERIVATIONS = "5efa576f31df34525022cfb0462a583f1691870452ca7bc33a878905551da41e"
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"
SCRIPTS = {"prepare.py", "run.py", "scope.py", "check_local.py", "stage_predecessor.py", "build_binding.py"}
SUPPORT = ("verify.py", "source_chain.py", "rebuild_adapter.py", "stage_recovered.py", "custody.py", "recover_custody.py", "marker_adapter.py", "resource_saved_get.py", "typed_detach_successors.py", "typed_detach_integration.py", "typed_detach_preparation.py", "resource_rank_guards.py", "resource_rank_guards_preparation.py")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("rankn1466 exact adapter: " + message)


def stable(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "canonical unique regular source input")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda item: (item.st_dev, item.st_ino, item.st_size, item.st_mode,
                             item.st_mtime_ns, item.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "stable complete source bytes")
    need(expected is None or sha(raw) == expected, "complete pinned identity: " + str(path))
    return raw


def loaded(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def verify(bind=None):
    bind = stable if bind is None else bind
    captured = {}

    def read(relative, expected=None):
        raw = bind(HERE / relative, expected)
        row = dict(bytes=len(raw), sha256=sha(raw))
        need(captured.setdefault(relative, row) == row, "one fixed complete adapter input")
        return raw

    snapshot = json.loads(read("original1434-manifest.json", SNAPSHOT))
    need(len(snapshot["files"]) == 15 and snapshot["source_origin_commit_provenance"] is False,
         "all retained1434 sources are explicitly byte-pinned, without invented commit provenance")
    for relative, row in snapshot["files"].items():
        need(len(read("original1434/" + relative, row["sha256"])) == row["bytes"],
             "complete retained1434 snapshot")
    prior_path = HERE / "original1434/verify.py"
    prior = loaded(prior_path, read("original1434/verify.py"), "kernels_original1434_verifier")
    prior_proof = prior.verify(bind)
    need(prior_proof["status"] == "PASS_ADAPTER_SOURCE_ONLY"
         and prior_proof["complete_three_script_inverses"] is True,
         "all preceding1434-to1347 whole-script inverses executed again")
    derivations = json.loads(read("adapter-derivations.json", DERIVATIONS))
    need(set(derivations["files"]) == SCRIPTS
         and derivations["preceding1434_snapshot_sha256"] == SNAPSHOT,
         "every current executable derivation names the exact complete predecessor")
    need((derivations["source_sha256"], derivations["native_sha256"],
          derivations["functions"], derivations["units"], derivations["module_prefix"])
         == (SOURCE, IMAGE, 1466, 28, "rankn_kernels1466"), "frozen actual combined subject")
    need((derivations["original_files"], derivations["original35_groups"], derivations["original35_cases"],
          derivations["mandatory_F64_cases"], derivations["mandatory_F64_sessions"],
          derivations["original_resource_groups"], derivations["original76_cases"])
         == (206, 35, 16365, 1124, 1175, 7, 76), "all original qualification denominators retained")
    need(derivations["original_numerical_coordinators_changed"] is False
         and derivations["original_numerical_stage_budgets_changed"] is False,
         "no changed numerical coordinator or lowered execution budget")
    counts = {}
    for name in sorted(SCRIPTS):
        row = derivations["files"][name]
        before = read("original1434/" + name, snapshot["files"][name]["sha256"])
        after = read(name, row["derived_sha256"])
        need(row["original_sha256"] == sha(before) and row["whole_file_inverse_exact"] is True,
             "entire fixed preceding script")
        derived = before
        for edit in row["replacements"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and derived.count(old) == 1 and new not in derived,
                 "one declared forward anchor")
            derived = derived.replace(old, new, 1)
        need(derived == after, "all current script bytes equal the declared derivation")
        restored = after
        for edit in reversed(row["replacements"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(restored.count(new) == 1, "one declared inverse anchor")
            restored = restored.replace(new, old, 1)
        need(restored == before, "complete original1434 script recovered")
        counts[name] = len(row["replacements"])
    for relative in SUPPORT:
        read(relative)
    for relative, row in captured.items():
        need(len(bind(HERE / relative, row["sha256"])) == row["bytes"], "all executable inputs unchanged")
    return dict(schema="heptatorch.rankn1466-original35.verified-adapter.v1",
        status="PASS_ADAPTER_SOURCE_ONLY", derivations_sha256=DERIVATIONS,
        preceding1434_snapshot_sha256=SNAPSHOT, complete_current_script_inverses=True,
        preceding1434_to1347_inverses=prior_proof, declared_edits=counts, source_files=captured,
        original_numerical_coordinators_changed=False, original_numerical_stage_budgets_changed=False,
        native_executed=False, numerical_qualification_transferred=False)


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, indent=2))
