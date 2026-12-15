#!/usr/bin/env python3
"""Retain every complete CI record, including a partial ledger on inventory failure."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ci_admission

SOURCE = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
IMAGE = "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d"


def need(ok, message):
    if not ok:
        raise ValueError("original76 CI inventory: " + message)


def identity(path):
    before = path.lstat()
    need(not path.is_symlink() and stat.S_ISREG(before.st_mode), "ordinary physical evidence")
    digest = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        while True:
            block = stream.read(1 << 20)
            if not block:
                break
            digest.update(block)
            count += len(block)
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after) and count == after.st_size, "complete stable physical read")
    return dict(bytes=count, sha256=digest.hexdigest(), mode=stat.S_IMODE(after.st_mode))



def same_complete_bytes(left, right):
    """Compare the two explicitly selected regular files through both EOFs."""
    total = 0
    with left.open("rb") as a, right.open("rb") as b:
        while True:
            first, second = a.read(1 << 20), b.read(1 << 20)
            need(first == second, "explicit original and captured input bytes differ")
            if not first:
                break
            total += len(first)
    return total


def bound_physical_path(path, external_copies):
    original = Path(path).resolve(strict=True)
    alias = external_copies.get(str(original))
    return original if alias is None else Path(alias["captured_path"])


def capture_declared_external_inputs(groups, roots, files, external_copies):
    """Copy only full, explicitly declared inputs outside the retained roots.

    Destination names derive from the original path, never from a search for
    equal content. Both copies are compared in full and retain their modes.
    """
    declared = {}
    for label, rows in groups:
        need(isinstance(rows, dict), "complete declared input mapping")
        for name, pin in rows.items():
            need(isinstance(name, str) and isinstance(pin, dict)
                 and {"bytes", "sha256"} <= set(pin)
                 and set(pin) <= {"path", "bytes", "sha256", "mode"},
                 "understood whole input identity")
            original = Path(name)
            need(original.is_absolute() and not original.is_symlink()
                 and str(original.resolve(strict=True)) == name,
                 "explicit canonical ordinary original input path")
            need("path" not in pin or pin["path"] == name,
                 "declared original path agrees with its mapping key")
            current = identity(original)
            need(current["bytes"] == pin["bytes"] and current["sha256"] == pin["sha256"]
                 and ("mode" not in pin or current["mode"] == pin["mode"]),
                 "complete declared input bytes and mode before capture")
            if name in files:
                need(files[name] == current, "complete retained input is unchanged")
                continue
            need(all(original != root and not original.is_relative_to(root)
                     for root in roots.values()),
                 "an omitted in-tree file cannot be disguised as an external input")
            row = declared.setdefault(name, dict(identity=current, declared_by=[]))
            need(row["identity"] == current, "all declarations bind the same complete original input")
            if label not in row["declared_by"]:
                row["declared_by"].append(label)
    for name, declaration in sorted(declared.items()):
        need(name not in external_copies, "one explicit external mapping per original path")
        original = Path(name)
        pin = declaration["identity"]
        destination = roots["external-bound-inputs"] / hashlib.sha256(name.encode()).hexdigest() / original.name
        destination.parent.mkdir(parents=True, exist_ok=False)
        before = identity(original)
        need(before == pin, "whole original remains unchanged immediately before copying")
        digest, total = hashlib.sha256(), 0
        with original.open("rb") as source_stream, destination.open("xb") as captured_stream:
            while True:
                block = source_stream.read(1 << 20)
                if not block:
                    break
                need(captured_stream.write(block) == len(block), "complete external input write")
                digest.update(block)
                total += len(block)
        os.chmod(destination, pin["mode"])
        need(dict(bytes=total, sha256=digest.hexdigest(), mode=pin["mode"]) == pin
             and identity(original) == identity(destination) == pin
             and same_complete_bytes(original, destination) == pin["bytes"]
             and identity(original) == identity(destination) == pin,
             "full stable original/copy bytes, mode and both EOFs")
        files[str(destination)] = pin
        external_copies[name] = dict(original_path=name, captured_path=str(destination),
                                    **pin, declared_by=sorted(declaration["declared_by"]))


def recheck_external_copies(external_copies, files):
    for name, row in external_copies.items():
        original, captured = Path(name), Path(row["captured_path"])
        expected = {key: row[key] for key in ("bytes", "sha256", "mode")}
        need(row["original_path"] == name and str(captured) in files
             and files[str(captured)] == expected
             and identity(original) == identity(captured) == expected
             and same_complete_bytes(original, captured) == expected["bytes"]
             and identity(original) == identity(captured) == expected,
             "all explicit external originals and physical artifact copies are unchanged")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "fixed-original", "upstream", "work-root", "output"):
        ap.add_argument("--" + name, type=Path, required=True)
    ap.add_argument("--pipeline-status", choices=("success", "failure", "cancelled", "skipped"), required=True)
    args = ap.parse_args()
    repo, old, upstream, work = (getattr(args, name).resolve() for name in
                                 ("repository", "fixed_original", "upstream", "work_root"))
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    roots = {
        "application": work / "application", "toolchain": work / "toolchain",
        "linker32": work / "linker32", "linker-image16": work / "linker-image16",
        "qualification": work / "qualification", "preflight": work / "preflight",
        "final-build-recheck": work / "build-after.json",
        "source-tools": repo / "tools", "source-tests": repo / "tests",
        "source-compatibility": repo / "compatibility", "source-validation": repo / "validation",
        "source-workflow": repo / ".github/workflows/hia-original76-integrated2322.yml",
        "fixed-original-checkout": old, "fixed-hepta-checkout": upstream,
    }
    roots["external-bound-inputs"] = work / "external-bound-inputs"
    roots["external-bound-inputs"].mkdir(parents=True, exist_ok=False)
    files, links, missing = {}, {}, []
    external_copies = {}
    report = dict(schema="heptatorch.integrated2322.original76.ci-complete-file-inventory.v1",
        status="RUNNING", workflow_pipeline_status=args.pipeline_status,
        roots={key: str(value) for key, value in roots.items()},
        git_object_stores_in_inventory=False,
        all_regular_file_contents_read_completely=False, complete_root_census=False,
        symlink_targets_recorded_without_dereferencing=True,
        stage_process_streams_preserved_separately_in_artifact=True,
        native_executed_by_inventory=False, Torch_executed_by_inventory=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False,
        full_pytorch_rewrite_complete=False)

    def read(path, expected=None):
        path = bound_physical_path(path, external_copies)
        need(str(path) in files, "every bound file belongs to the complete artifact census: " + str(path))
        current = identity(path)
        need(current == files[str(path)] and (expected is None or current["sha256"] == expected),
             "whole inventoried file unchanged: " + str(path))
        raw = path.read_bytes()
        need(len(raw) == current["bytes"] and hashlib.sha256(raw).hexdigest() == current["sha256"],
             "same complete bytes used for semantic review")
        return raw

    def check_bound_map(rows, description):
        for path, pin in rows.items():
            raw = read(path, pin["sha256"])
            need(len(raw) == pin["bytes"], description + ": whole byte length")

    try:
        for root_name, root in roots.items():
            if root.is_symlink():
                links[str(root)] = dict(target=os.readlink(root), mode=stat.S_IMODE(root.lstat().st_mode))
                continue
            if not root.exists():
                missing.append(root_name)
                continue
            if root.is_file():
                files[str(root)] = identity(root)
                continue
            for folder, directories, basenames in os.walk(root, followlinks=False):
                kept = []
                for name in sorted(directories):
                    path = Path(folder) / name
                    if name == ".git":
                        continue
                    if path.is_symlink():
                        links[str(path)] = dict(target=os.readlink(path), mode=stat.S_IMODE(path.lstat().st_mode))
                    else:
                        kept.append(name)
                directories[:] = kept
                for basename in sorted(basenames):
                    path = Path(folder) / basename
                    if path.is_symlink():
                        links[str(path)] = dict(target=os.readlink(path), mode=stat.S_IMODE(path.lstat().st_mode))
                    elif path.name != ".git":
                        files[str(path)] = identity(path)
        report.update(status="COMPLETE_FILE_INVENTORY_ONLY",
                      all_regular_file_contents_read_completely=True, complete_root_census=True)
        if args.pipeline_status == "success":
            need(not missing, "all complete successful source and evidence roots")
            preflight = json.loads(read(work / "preflight/report.json"))
            need(preflight["status"] == "PASS_SOURCE_AND_ALL_BASH_PREFLIGHT_ONLY", "complete source preflight")
            for path, pin in preflight["inputs"].items():
                need(path in files and files[path] == pin,
                     "every preflight source byte and mode unchanged after all gates")
            native = json.loads(read(work / "qualification/native/report.json"))
            readback = json.loads(read(work / "qualification/readback/report.json"))
            suite = json.loads(read(work / "qualification/report.json"))
            config = json.loads(read(work / "qualification/config.json"))
            fresh_path = work / "qualification/complete-build-recheck.json"
            fresh_raw = read(fresh_path)
            fresh = json.loads(fresh_raw)
            final = json.loads(read(work / "build-after.json"))
            need(suite["status"] == "PASS_ORIGINAL76_EXPLICIT_GETTER_ON_INTEGRATED2322"
                 and suite["source_sha256"] == SOURCE and suite["native_sha256"] == IMAGE
                 and suite["actual_cases"] == 76,
                 "same final image and complete new qualification stage")
            need(native["status"] == "PASS" and native["cases"] == native["passed_cases"] == 76
                 and native["failed_cases"] == 0, "all original native cases")
            need(readback["status"] == "PASS_ORIGINAL76_EXPLICIT_GETTER_AND_ALL_CAPTURED_OWNER_RECORDS"
                 and readback["counts"]["cases"] == 76 and readback["counts"]["frames"] == native["frames"]
                 and readback["all_captured_Owner_payloads_fully_read_and_structurally_checked"] is True,
                 "complete captured-Owner readback")
            whole = lambda path: {key: files[str(path)][key] for key in ("bytes", "sha256")}
            need(suite["native_report"] == whole(work / "qualification/native/report.json")
                 and suite["readback_report"] == whole(work / "qualification/readback/report.json")
                 and suite["native_frames"] == native["frames"]
                 and suite["native_assertions"] == native["assertions"]
                 and suite["captured_owner_counts"] == readback["counts"],
                 "all complete suite/native/pure report and population joins")
            fresh_pin = dict(path=str(fresh_path), **whole(fresh_path))
            need(config["ci_admission"] == ci_admission.KIND
                 and config["complete_build_recheck"] == fresh_pin
                 and suite["complete_build_recheck"] == fresh_pin
                 and suite["inputs"][str(fresh_path)] == whole(fresh_path),
                 "exact same-run fresh build recheck bound by native and pure admission")
            paired = work / "application/report.json"
            need(config["paired_build_report"] == dict(path=str(paired), **whole(paired))
                 and config["build_directory"] == str(work / "application/native-first"),
                 "same-run default paired build selected explicitly")
            need(final == fresh, "entire independent final recheck equals this run's fresh pre-gate recheck")
            capture_declared_external_inputs([
                ("final.inputs", final["inputs"]),
                ("recursive-parent.complete_file_inventory", final["parent_result"]["complete_file_inventory"]),
                ("suite.inputs", suite["inputs"]),
                ("native.inputs", native["inputs"]),
                ("pure.inputs", readback["inputs"]),
                ("preflight.inputs", preflight["inputs"]),
            ], roots, files, external_copies)
            default_contract = ci_admission.validate_default(final, paired, read)
            need(default_contract == suite["default_parent_admission"],
                 "complete default parent census/count contract remained unchanged")
            for rows, label in ((suite["inputs"], "suite"), (native["inputs"], "native"),
                                (readback["inputs"], "pure reader")):
                check_bound_map(rows, "every complete " + label + " input")
            recheck_external_copies(external_copies, files)
            report.update(status="PASS_ORIGINAL76_EXPLICIT_GETTER_CI_AND_COMPLETE_FILE_INVENTORY",
                source_sha256=SOURCE, native_sha256=IMAGE, cases=76,
                native_assertions=native["assertions"], native_frames=native["frames"],
                captured_owner_counts=readback["counts"], default_parent_admission=default_contract,
                same_run_fresh_and_final_rechecks_identical=True,
                original_expected_values_modified=False, unadapted_failure_reclassified=False,
                fresh_Torch_execution_claimed=False,
                per_frame_two_endpoint_Owner_capture_claimed=False,
                final_reports={str(work / relative): files[str(work / relative)] for relative in
                               ("qualification/report.json", "qualification/native/report.json",
                                "qualification/readback/report.json", "qualification/complete-build-recheck.json",
                                "build-after.json")})
    except BaseException as error:
        report.update(status="FAIL_INVENTORY", error=dict(type=type(error).__name__,
                      message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        report.update(external_input_copies=external_copies,
            external_input_copy_count=len(external_copies),
            external_input_copy_policy="explicit-original-path-full-bytes-and-mode",
            originals_inferred_from_matching_hashes=False,
            files=files, symlinks=links, missing_roots=missing,
            complete_files=len(files), complete_file_bytes=sum(row["bytes"] for row in files.values()))
        with (output / "report.json").open("x") as stream:
            json.dump(report, stream, sort_keys=True, indent=2)
            stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "workflow_pipeline_status",
                                                  "complete_files", "complete_file_bytes")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
