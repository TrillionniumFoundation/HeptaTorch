#!/usr/bin/env python3
"""Read the complete Sum32 CI census and retain failures with their partial ledger."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import source
sys.path.insert(0, str(source.COMMON))
import ci_admission


def need(ok, rule):
    if not ok:
        raise ValueError("original Sum32 CI inventory: " + rule)


def identity(path):
    before = path.lstat()
    need(not path.is_symlink() and stat.S_ISREG(before.st_mode), "ordinary complete physical evidence")
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while True:
            block = stream.read(1 << 20)
            if not block:
                break
            digest.update(block)
            size += len(block)
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after) and size == after.st_size, "whole stable file read")
    return dict(bytes=size, sha256=digest.hexdigest(), mode=stat.S_IMODE(after.st_mode))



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
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "fixed-original", "upstream", "work-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--pipeline-status", choices=("success", "failure", "cancelled", "skipped"), required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized complete inventory")
    repo, old, upstream, work = (getattr(args, key).resolve() for key in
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
        "source-workflow": repo / ".github/workflows/hia-sum32-integrated2322.yml",
        "original-build-workflow": repo / ".github/workflows/hia-original76-integrated2322.yml",
        "fixed-original-checkout": old, "fixed-hepta-checkout": upstream,
    }
    roots["external-bound-inputs"] = work / "external-bound-inputs"
    roots["external-bound-inputs"].mkdir(parents=True, exist_ok=False)
    files, links, missing = {}, {}, []
    external_copies = {}
    report = dict(schema="heptatorch.integrated2322.original-sum32.ci-complete-file-inventory.v1",
        status="RUNNING", workflow_pipeline_status=args.pipeline_status,
        roots={key: str(value) for key, value in roots.items()},
        git_object_stores_in_inventory=False, all_regular_file_contents_read_completely=False,
        complete_root_census=False, symlink_targets_recorded_without_dereferencing=True,
        stage_process_streams_preserved_separately_in_artifact=True,
        native_executed_by_inventory=False, Torch_executed_by_inventory=False,
        all35_groups_qualified=False, default_runtime_promotion_qualified=False,
        full_pytorch_rewrite_complete=False)

    def read(path, pin=None):
        path = bound_physical_path(path, external_copies)
        need(str(path) in files, "every consumed file belongs to this complete artifact census: " + str(path))
        row = identity(path)
        need(row == files[str(path)] and (pin is None or row["sha256"] == pin), "unchanged full inventoried file")
        raw = path.read_bytes()
        need(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"],
             "the same complete bytes used by semantic review")
        return raw

    def whole(path):
        return {key: files[str(path)][key] for key in ("bytes", "sha256")}

    def bound(rows, label):
        for path, pin in rows.items():
            raw = read(path, pin["sha256"])
            need(len(raw) == pin["bytes"], "complete bound " + label + " byte length")
            if "path" in pin:
                need(pin["path"] == path, "complete bound " + label + " original path")
            if "mode" in pin:
                need(pin["mode"] == files[str(bound_physical_path(path, external_copies))]["mode"], "complete bound " + label + " original mode")
            need(set(pin) <= {"path", "bytes", "sha256", "mode"}, "complete understood input identity fields")

    try:
        for name, root in roots.items():
            if root.is_symlink():
                links[str(root)] = dict(target=os.readlink(root), mode=stat.S_IMODE(root.lstat().st_mode))
                continue
            if not root.exists():
                missing.append(name)
                continue
            if root.is_file():
                files[str(root)] = identity(root)
                continue
            for folder, directories, basenames in os.walk(root, followlinks=False):
                kept = []
                for child in sorted(directories):
                    path = Path(folder) / child
                    if child == ".git":
                        continue
                    if path.is_symlink():
                        links[str(path)] = dict(target=os.readlink(path), mode=stat.S_IMODE(path.lstat().st_mode))
                    else:
                        kept.append(child)
                directories[:] = kept
                for child in sorted(basenames):
                    path = Path(folder) / child
                    if path.is_symlink():
                        links[str(path)] = dict(target=os.readlink(path), mode=stat.S_IMODE(path.lstat().st_mode))
                    elif child != ".git":
                        files[str(path)] = identity(path)
        report.update(status="COMPLETE_FILE_INVENTORY_ONLY", all_regular_file_contents_read_completely=True,
                      complete_root_census=True)
        if args.pipeline_status == "success":
            need(not missing, "every source and evidence root of a successful run exists")
            preflight = json.loads(read(work / "preflight/report.json"))
            need(preflight["status"] == "PASS_SOURCE_AND_ALL_BASH_PREFLIGHT_ONLY", "complete AST and Bash preflight")
            bound(preflight["inputs"], "preflight")
            suite = json.loads(read(work / "qualification/report.json"))
            native = json.loads(read(work / "qualification/native/report.json"))
            replay = json.loads(read(work / "qualification/readback/report.json"))
            preparation = json.loads(read(work / "qualification/preparation/report.json"))
            config = json.loads(read(work / "qualification/config.json"))
            before_path, after_path = (work / "qualification" / filename for filename in
                                      ("complete-build-before.json", "complete-build-after.json"))
            before = json.loads(read(before_path))
            after = json.loads(read(after_path))
            final = json.loads(read(work / "build-after.json"))
            need(suite["status"] == "PASS_FULL_ORIGINAL_SUM32_AND_COMPLETE_OWNER_REPLAY_ON_INTEGRATED2322"
                and suite["source_sha256"] == source.admission.SOURCE
                and suite["native_sha256"] == source.admission.IMAGE
                and suite["actual_cases"] == 32 and suite["reference_events"] == 626,
                "complete actual Sum32 qualification on the exact common2322 image")
            build_sha = hashlib.sha256(read(work / "application/native-first/build.json")).hexdigest()
            gate, unused, qualifier_proof = source.original_gate(old, read)
            qualified = gate.qualify_sum32(native, build_sha)
            need(replay["status"] == "PASS_COMPLETE_ORIGINAL_SUM32_OWNER_REPLAY"
                and replay["counts"]["cases"] == 32 and replay["counts"]["events"] == 626
                and replay["counts"]["frames"] == native["frames"] == native["complete_frame_count"]
                and replay["counts"]["endpoint_checks"] == 2 * native["frames"]
                and replay["counts"]["original_owner_frame_predicates"] == native["frames"]
                and replay["all_original_owner_frame_predicates_reexecuted"] is True
                and replay["every_captured_endpoint_consumed"] is True
                and replay["complete_case_report_and_all_snapshot_fields_joined"] is True,
                "all original frames, both complete Owner endpoints and original Owner assertions")
            need(preparation["status"] == "PASS_COMPLETE_ORIGINAL_SUM32_PREPARATION_ONLY"
                and preparation["cases"] == 32 and preparation["reference_events"] == 626,
                "full original source, byte-inverse and independent reference preparation")
            need(suite["native_report"] == dict(path=str(work / "qualification/native/report.json"),
                                               **whole(work / "qualification/native/report.json"))
                and suite["readback_report"] == dict(path=str(work / "qualification/readback/report.json"),
                                                    **whole(work / "qualification/readback/report.json"))
                and suite["native_frames"] == native["frames"] and suite["native_assertions"] == native["assertions"]
                and suite["owner_counts"] == replay["counts"]
                and suite["original_final_qualifier"] == replay["original_final_qualifier"] == qualified,
                "all full native, pure and coordinator population/report joins")
            before_pin = dict(path=str(before_path), **whole(before_path))
            need(config["ci_admission"] == ci_admission.KIND and config["complete_build_recheck"] == before_pin
                and suite["complete_build_before"] == before_pin
                and suite["complete_build_after"] == dict(path=str(after_path), **whole(after_path)),
                "the complete same-run before/after build readers bound by every gate")
            paired = work / "application/report.json"
            need(config["paired_build_report"] == dict(path=str(paired), **whole(paired))
                and config["build_directory"] == str(work / "application/native-first"),
                "both native and pure select the first complete same-run cold image")
            need(before == after == final, "entire input and report census unchanged across all three fresh build readers")
            capture_declared_external_inputs([
                ("final.inputs", final["inputs"]),
                ("recursive-parent.complete_file_inventory", final["parent_result"]["complete_file_inventory"]),
                ("suite.inputs", suite["inputs"]),
                ("native.checked_inputs", native["checked_inputs"]),
                ("pure.inputs", replay["inputs"]),
                ("preparation.inputs", preparation["inputs"]),
                ("preflight.inputs", preflight["inputs"]),
            ], roots, files, external_copies)
            contract = ci_admission.validate_default(final, paired, read)
            need(contract == suite["default_parent_admission"], "same complete default parent route and all products")
            for rows, label in ((suite["inputs"], "suite"), (native["checked_inputs"], "native"),
                                (replay["inputs"], "pure"), (preparation["inputs"], "preparation")):
                bound(rows, label)
            native_files = json.loads(read(work / "qualification/readback/native-files.json"))
            native_root = work / "qualification/native"
            actual_native = {str(Path(path).relative_to(native_root)): {key: row[key] for key in ("bytes", "sha256")}
                             for path, row in files.items() if Path(path).is_relative_to(native_root)}
            need(native_files == actual_native and len(actual_native) == replay["complete_native_files"]
                and sum(row["bytes"] for row in actual_native.values()) == replay["complete_native_bytes"],
                "every retained original native file is identical to the complete pure replay census")
            recheck_external_copies(external_copies, files)
            report.update(status="PASS_ORIGINAL_SUM32_CI_AND_COMPLETE_FILE_INVENTORY",
                source_sha256=source.admission.SOURCE, native_sha256=source.admission.IMAGE,
                cases=32, events=626, native_frames=native["frames"], native_assertions=native["assertions"],
                owner_counts=replay["counts"], default_parent_admission=contract,
                original_final_qualifier=qualified, original_qualifier_source=qualifier_proof,
                same_run_three_complete_build_rechecks_identical=True,
                original_cases_or_expected_values_modified=False, fresh_Torch_execution_claimed=False,
                previous_native_PASS_transferred=False, both_complete_Owner_endpoints_per_frame=True,
                final_reports={str(work / path): files[str(work / path)] for path in
                    ("qualification/report.json", "qualification/native/report.json", "qualification/readback/report.json",
                     "qualification/complete-build-before.json", "qualification/complete-build-after.json", "build-after.json")})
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
        source.dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "workflow_pipeline_status",
                                                  "complete_files", "complete_file_bytes")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
