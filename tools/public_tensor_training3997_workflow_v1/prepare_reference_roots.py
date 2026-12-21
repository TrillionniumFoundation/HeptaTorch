"""Prepare independent original reference roles for a new source checkout.

This command copies the already prepared same-run raw wheel and pip reports,
then invokes the unchanged fixed helper for this checkout's own installed
snapshot. It executes no Torch or native operation and grants no qualification.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import stat
import sys
import traceback
import types

HELPER_BYTES = 52536
HELPER_SHA256 = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
HELPER_GIT = "bd8f02a22ebee134580e87781352fe9f00a06598"
ROLES = ("pytorch-reference-wheel.whl", "pytorch-install.json",
         "pytorch-reference-support-install.json")
STABLE = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns",
          "st_ctime_ns", "st_nlink")
CHUNK = 4 * 1024 * 1024


def need(condition, message):
    if not condition:
        raise ValueError(message)


def stable(info):
    return {key: getattr(info, key) for key in STABLE}


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def regular(path):
    need(path.is_file() and not path.is_symlink(), "regular complete role: " + str(path))
    info = path.stat()
    need(stat.S_ISREG(info.st_mode), "regular mode: " + str(path))
    return stable(info)


def small_read(path):
    before = regular(path)
    raw = path.read_bytes()
    need(before == regular(path) and len(raw) == before["st_size"],
         "complete stable small role: " + str(path))
    return raw, {"path": str(path), "physical": before, "identity": identity(raw)}


def write_new(path, raw):
    need(not path.exists() and not path.is_symlink(), "fresh output: " + str(path))
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = small_read(path)
    need(saved == raw, "whole output readback: " + str(path))
    return fact


def complete_identity(path):
    before = regular(path)
    digest = hashlib.sha256()
    total = 0
    with path.open("rb") as stream:
        while True:
            block = stream.read(CHUNK)
            if not block:
                break
            digest.update(block)
            total += len(block)
    need(before == regular(path) and total == before["st_size"],
         "complete stable role identity: " + str(path))
    return {"bytes": total, "sha256": digest.hexdigest()}


def copy_role(source, destination, expected=None):
    before = regular(source)
    need(not destination.exists() and not destination.is_symlink(),
         "fresh independent destination: " + str(destination))
    digest = hashlib.sha256()
    count = 0
    with source.open("rb") as incoming, destination.open("xb") as outgoing:
        while True:
            block = incoming.read(CHUNK)
            if not block:
                break
            outgoing.write(block)
            digest.update(block)
            count += len(block)
        outgoing.flush()
        os.fsync(outgoing.fileno())
        os.fchmod(outgoing.fileno(), stat.S_IMODE(before["st_mode"]))
    actual = {"bytes": count, "sha256": digest.hexdigest()}
    need(regular(source) == before and count == before["st_size"],
         "source identity and stable physical fields unchanged")
    if expected is not None:
        need(actual == expected, "exact original role identity")
    target_before = regular(destination)
    need((target_before["st_dev"], target_before["st_ino"]) !=
         (before["st_dev"], before["st_ino"]) and target_before["st_nlink"] == 1,
         "independent copy without any shared hardlink")
    readback = hashlib.sha256()
    readback_bytes = 0
    with destination.open("rb") as stream:
        while True:
            block = stream.read(CHUNK)
            if not block:
                break
            readback.update(block)
            readback_bytes += len(block)
    need(target_before == regular(destination) and
         {"bytes": readback_bytes, "sha256": readback.hexdigest()} == actual,
         "complete independently read target role")
    return {"source": str(source), "destination": str(destination),
            "identity": actual, "source_physical": before,
            "destination_physical": target_before, "shared_hardlink": False}


def run(args):
    source_root = args.source_repository.resolve(strict=True)
    target_root = args.repository.resolve(strict=True)
    output = args.output.resolve()
    need(source_root != target_root, "distinct active and immutable source checkouts")
    need(source_root.is_dir() and target_root.is_dir(), "two actual source directories")
    need(not output.exists() and not output.is_symlink(), "one fresh preparation scope")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.training3997.workflow-reference-roots.v1",
              "status": "ENTERED_ONCE", "source_repository": str(source_root),
              "repository": str(target_root), "copies": [], "source_facts": {},
              "original_prepare_return": None, "actual_native": False,
              "actual_Torch": False, "qualification_granted": False,
              "complete_primary_failure": None, "complete_secondary_failures": []}
    primary = None
    source_facts = {}
    source_identities = {}
    try:
        helper_path = target_root / "tests/pinned_reference_custody.py"
        helper_raw, helper_fact = small_read(helper_path)
        need(identity(helper_raw) == {"bytes": HELPER_BYTES, "sha256": HELPER_SHA256},
             "whole unchanged original helper")
        need(hashlib.sha1(b"blob " + str(len(helper_raw)).encode("ascii") + b"\0" +
                          helper_raw).hexdigest() == HELPER_GIT,
             "complete original helper Git identity")
        report["original_helper"] = helper_fact
        source_helper_raw, source_helper_fact = small_read(
            source_root / "tests/pinned_reference_custody.py")
        need(source_helper_raw == helper_raw, "same complete source and target helper")
        report["source_helper"] = source_helper_fact
        helper = types.ModuleType("training3997_original_reference_roles")
        helper.__file__ = str(helper_path)
        exec(compile(helper_raw, str(helper_path), "exec", dont_inherit=True, optimize=0),
             helper.__dict__)
        need("torch" not in sys.modules, "no Torch import during original preparation")
        build = target_root / "build"
        build.mkdir(exist_ok=True)
        need(build.is_dir() and not build.is_symlink(), "regular target build directory")
        need((source_root / "build").is_dir() and
             not (source_root / "build").is_symlink(), "regular active build directory")
        need(not (build / "pytorch-reference-installed").exists() and
             not (build / "pytorch-reference-installed").is_symlink(),
             "fresh original installed snapshot for this source root")
        for name in ROLES:
            path = source_root / "build" / name
            source_facts[name] = regular(path)
        install_raw, install_fact = small_read(source_root / "build/pytorch-install.json")
        support_raw, support_fact = small_read(
            source_root / "build/pytorch-reference-support-install.json")
        need(install_raw == support_raw, "same complete actual pip report in both roles")
        install = json.loads(install_raw)
        for distribution in ("torch", "numpy"):
            rows = [row for row in install["install"]
                    if row.get("metadata", {}).get("name", "").lower() == distribution]
            need(len(rows) == 1 and rows[0]["requested"] is True,
                 "complete actual requested distribution: " + distribution)
        report["same_execution_installation"] = {
            "pip_install": install_fact, "support_install": support_fact,
            "original_report_rewritten": False}
        expected = {"pytorch-reference-wheel.whl":
                    {"bytes": helper.WHEEL_BYTES, "sha256": helper.WHEEL_SHA256},
                    "pytorch-install.json": identity(install_raw),
                    "pytorch-reference-support-install.json": identity(support_raw)}
        source_identities.update(expected)
        for name in ROLES:
            report["copies"].append(copy_role(source_root / "build" / name,
                                              build / name, expected[name]))
        # The target wheel exists as an independent copy. Passing no snapshot
        # pool makes every installed destination the original helper's own pool.
        # Therefore neither branch that creates a shared hardlink is entered.
        report["original_prepare_return"] = helper.prepare_installed(
            target_root, wheel=build / "pytorch-reference-wheel.whl", snapshot_pool=None)
        need(report["original_prepare_return"]["Torch_executed"] is False and
             report["original_prepare_return"]["native_executed"] is False and
             "torch" not in sys.modules, "original non-executing preparation")
        need(regular(helper_path) == helper_fact["physical"] and
             helper_path.read_bytes() == helper_raw, "complete helper remains unchanged")
        for row in report["copies"]:
            destination = Path(row["destination"])
            need(regular(destination) == row["destination_physical"],
                 "prepared original role remains the same independent entity")
        report["status"] = "PASS_INDEPENDENT_SAME_RUN_REFERENCE_ROLES_AND_ORIGINAL_PREPARATION"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL"
        report["complete_primary_failure"] = traceback.format_exc()
    finally:
        for name, fact in source_facts.items():
            try:
                observed = regular(source_root / "build" / name)
                after_identity = complete_identity(source_root / "build" / name)
                report["source_facts"][name] = {"before": fact, "after": observed,
                                               "complete_after_identity": after_identity}
                need(observed == fact, "original active role physical fields unchanged")
                if name in source_identities:
                    need(after_identity == source_identities[name],
                         "complete original active role bytes unchanged")
            except BaseException as error:
                report["status"] = "FAIL"
                report["complete_secondary_failures"].append(traceback.format_exc())
                if primary is None:
                    primary = error
        try:
            raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) +
                   "\n").encode("utf-8")
            fact = write_new(output / "report.json", raw)
            print(json.dumps({"status": report["status"], "complete_report": fact},
                             sort_keys=True, allow_nan=False), flush=True)
        except BaseException:
            if primary is not None:
                print(report["complete_primary_failure"] or "", file=sys.stderr, flush=True)
                print(traceback.format_exc(), file=sys.stderr, flush=True)
                raise primary
            raise
    if primary is not None:
        raise primary
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-repository", type=Path, required=True)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
