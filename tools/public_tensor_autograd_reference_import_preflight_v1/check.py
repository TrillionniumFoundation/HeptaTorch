#!/usr/bin/env python3
"""Execute only the three complete Autograd reference helper import paths."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
SCHEMA = "heptatorch.autograd-reference-helper-import-preflight.v1"


def need(ok, reason):
    if not ok:
        raise ValueError("Autograd helper import preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=constant)


def whole(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path == path.resolve(strict=True) and stat.S_ISREG(before.st_mode),
         "canonical regular source")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS),
             "source opened without a physical change")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) == getattr(final, key)
             for key in FIELDS), "source unchanged during complete read")
    measured = identity(raw)
    if expected is not None:
        need(measured == dict(bytes=expected["bytes"], sha256=expected["sha256"]),
             "whole source identity: " + str(path))
    return raw, dict(path=str(path), **measured,
                     physical={key: getattr(final, key) for key in FIELDS})


def under(root, relative):
    need(isinstance(relative, str) and relative and "\\" not in relative,
         "relative source path")
    item = Path(relative)
    need(not item.is_absolute() and ".." not in item.parts and "." not in item.parts,
         "confined source path")
    path = root / item
    need(path.resolve(strict=True).is_relative_to(root), "source stays within root")
    return path


def bootstrap_common(path, expected, name):
    raw, receipt = whole(path, expected)
    need(name not in sys.modules, "fresh preflight common module name")
    spec = importlib.util.spec_from_file_location(name, path)
    need(spec is not None and spec.loader is not None, "complete common module spec")
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    finally:
        sys.modules.pop(name, None)
        after, after_receipt = whole(path, expected)
        need(after == raw and after_receipt == receipt, "common bootstrap source custody")
    need(Path(value.__file__).resolve() == path and value.HERE == path.parent,
         "complete common module physical origin")
    return value, receipt


def invoke_import(common, source_root, relative, expected, action, name, common_expected):
    path = under(source_root, relative)
    raw, before = whole(path, expected)
    try:
        module = common.module(path, name, dict(bytes=expected["bytes"], sha256=expected["sha256"]))
        need(module.__name__ == name and name != "__main__", "real module import without main")
        if action == "helper":
            helper = module.helper()
        elif action == "top-level-C":
            helper = module.C
        else:
            raise ValueError("unknown fixed importer action")
        common_path = source_root / "tests/public_tensor_autograd_reference_v1/common.py"
        common_raw, helper_receipt = whole(common_path, common_expected)
        need(Path(helper.__file__).resolve() == common_path and
             helper.HERE == common_path.parent and helper.ROOT == source_root,
             "real helper resolves to the exact source tree")
        need(helper.identity(common_raw) ==
             dict(bytes=common_expected["bytes"], sha256=common_expected["sha256"]),
             "real helper complete identity function")
        return dict(source=before, action=action, imported_module=name,
                    helper=helper_receipt, helper_root=str(helper.ROOT),
                    main_invoked=False)
    finally:
        again, after = whole(path, expected)
        need(again == raw and after == before, "importer unchanged after actual load")


def execute(root, lock, report):
    need(__debug__ and sys.flags.isolated == 1 and sys.flags.no_site == 1 and
         sys.dont_write_bytecode and sys.implementation.name == "cpython" and
         tuple(sys.version_info[:2]) == (3, 12),
         "actual CPython 3.12 with -I -S -B")
    need(lock["schema"] == SCHEMA and len(lock["candidate_files"]) == 9 and
         len(lock["before_files"]) == 4 and len(lock["importers"]) == 3,
         "fixed complete candidate, before-tree and three importer inventory")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "Torch absent before import preflight")
    report["before"] = {}
    for relative, expected in sorted(lock["input_files"].items()):
        _, receipt = whole(under(root, relative), expected)
        report["before"][relative] = receipt
    candidate_root = under(root, lock["candidate_root"])
    before_root = under(root, lock["before_root"])
    reference_path = "tests/public_tensor_autograd_reference_v1/"
    common_expected = lock["candidate_files"][reference_path + "common.py"]
    contract_raw, _ = whole(candidate_root / (reference_path + "source-contract.json"),
                            lock["candidate_files"][reference_path + "source-contract.json"])
    reference_contract = decode(contract_raw)
    need(len(reference_contract["complete_reference_files"]) == 5,
         "original five complete reference file pins")
    for relative, expected in reference_contract["complete_reference_files"].items():
        need(dict(bytes=expected["bytes"], sha256=expected["sha256"]) ==
             {key: lock["candidate_files"][relative][key] for key in ("bytes", "sha256")},
             "candidate helper/importer/fixture equals the real reference contract")
    before_common, before_receipt = bootstrap_common(
        before_root / (reference_path + "common.py"), common_expected,
        "autograd_import_preflight_before_common")
    candidate_common, candidate_receipt = bootstrap_common(
        candidate_root / (reference_path + "common.py"), common_expected,
        "autograd_import_preflight_candidate_common")
    report["complete_common_custody"] = dict(before=before_receipt, candidate=candidate_receipt)
    report["original_importer_rejections"] = []
    report["corrected_importer_observations"] = []
    for ordinal, item in enumerate(lock["importers"]):
        relative = item["path"]
        old_raw, _ = whole(before_root / relative, lock["before_files"][relative])
        new_raw, _ = whole(candidate_root / relative, lock["candidate_files"][relative])
        before_word = lock["old_common_sha256"].encode("ascii")
        after_word = lock["current_common_sha256"].encode("ascii")
        need(old_raw.count(before_word) == 1 and new_raw.count(after_word) == 1 and
             new_raw == old_raw.replace(before_word, after_word, 1) and
             old_raw == new_raw.replace(after_word, before_word, 1),
             "one exact helper identity edit and complete inverse")
        try:
            invoke_import(before_common, before_root, relative, lock["before_files"][relative],
                          item["action"], "autograd_import_before_" + str(ordinal), common_expected)
        except ValueError as error:
            need(type(error) is ValueError and str(error) == item["original_error"],
                 "original exact importer refusal")
            report["original_importer_rejections"].append(dict(
                path=relative, action=item["action"], exception_type=type(error).__name__,
                exception=str(error), traceback=traceback.format_exc(), expected_refusal=True))
        else:
            raise ValueError("old importer did not preserve its exact helper identity refusal")
        observed = invoke_import(
            candidate_common, candidate_root, relative, lock["candidate_files"][relative],
            item["action"], "autograd_import_candidate_" + str(ordinal), common_expected)
        report["corrected_importer_observations"].append(dict(path=relative, **observed))
    need(len(report["original_importer_rejections"]) == 3 and
         len(report["corrected_importer_observations"]) == 3,
         "all three old refusals and all three corrected real imports")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "Torch absent after import preflight")
    report["after"] = {}
    for relative, expected in sorted(lock["input_files"].items()):
        _, receipt = whole(under(root, relative), expected)
        need(receipt == report["before"][relative], "all complete candidate inputs unchanged")
        report["after"][relative] = receipt
    report["status"] = "PASS_ACTUAL_CPYTHON_THREE_REFERENCE_IMPORTERS_ONLY"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.source_root.resolve(strict=True)
    output = args.output.absolute()
    need(not output.resolve().is_relative_to(root), "output separated from complete source tree")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema=SCHEMA, status="FAIL_ACTUAL_CPYTHON_REFERENCE_IMPORTERS",
                  python=dict(version=sys.version, implementation=sys.implementation.name,
                              isolated=sys.flags.isolated, no_site=sys.flags.no_site,
                              dont_write_bytecode=sys.dont_write_bytecode),
                  actual_CI=dict(run_id=os.environ.get("GITHUB_RUN_ID"),
                                 run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),
                                 head_sha=os.environ.get("GITHUB_SHA"),
                                 workflow=os.environ.get("GITHUB_WORKFLOW"),
                                 workflow_ref=os.environ.get("GITHUB_WORKFLOW_REF"),
                                 event=os.environ.get("GITHUB_EVENT_NAME")),
                  scope=dict(full_module_imports_required_for_pass=True,
                             original_three_helper_refusals_required=True,
                             run_main_invoked=False, reference_main_invoked=False,
                             pure_read_invoked=False, Torch_executed=False,
                             native_executed=False, numeric_qualification=False,
                             original_failed_run_preserved=True))
    passed = False
    try:
        source_raw, source_receipt = whole(Path(__file__).resolve())
        lock_raw, lock_receipt = whole(HERE / "source-lock.json")
        lock = decode(lock_raw)
        need(identity(source_raw) == lock["check_source"], "complete preflight source binding")
        report["complete_check_source"] = source_receipt
        report["complete_source_lock"] = lock_receipt
        report["historical_failure"] = lock["historical_failure"]
        report["seven_production_candidates"] = lock["production_targets"]
        execute(root, lock, report)
        passed = True
    except Exception as error:
        report["status"] = "FAIL_ACTUAL_CPYTHON_REFERENCE_IMPORTERS"
        report["failure"] = dict(type=type(error).__name__, message=str(error),
                                traceback=traceback.format_exc())
    raw = (json.dumps(report, sort_keys=True, ensure_ascii=True, allow_nan=False,
                      separators=(",", ":")) + "\n").encode("utf-8")
    path = output / "report.json"
    temporary = output / "report.json.new"
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    stored, _ = whole(path, identity(raw))
    need(stored == raw, "complete actual report readback")
    sys.stdout.write("AUTOGRAD_IMPORT_PREFLIGHT_RESULT " + raw.decode("utf-8"))
    sys.stdout.flush()
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
