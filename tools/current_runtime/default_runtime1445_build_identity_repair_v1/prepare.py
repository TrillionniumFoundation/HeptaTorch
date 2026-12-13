#!/usr/bin/env python3
"""Copy an already completed206 tree and bind the exact actual portable builder.

This executes source readers only: no compiler, linker, Tensor, Torch, generator,
reference producer, runtime gate, or default-entry modification is performed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
CHUNK = 1 << 20


def need(value, message):
    if not value:
        raise ValueError("build-identity source preparation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(value):
    return (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns,
            value.st_ctime_ns, value.st_mode, value.st_nlink)


class Files:
    """Keep identities and digests, never retain the whole source byte dictionary."""
    def __init__(self):
        self.records = {}
        self.identities = {}
        self.git_blobs = {}

    def open_input(self, path):
        path = Path(path)
        need(path.is_absolute() and path.resolve(strict=True) == path, "canonical physical input " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link input " + str(path))
        source = path.open("rb")
        need(identity(os.fstat(source.fileno())) == identity(before), "same opened input")
        return path, before, source

    def finish(self, path, before, count, digest, git_digest, expected):
        after = path.lstat()
        need(identity(before) == identity(after) and count == before.st_size, "complete stable input " + str(path))
        need(expected is None or digest == expected, "complete expected input SHA256 " + str(path))
        key = str(path)
        row = dict(bytes=count, sha256=digest, mode=stat.S_IMODE(after.st_mode))
        if key in self.records:
            need(row == self.records[key] and identity(after) == self.identities[key]
                 and git_digest == self.git_blobs[key], "input changed after first binding " + key)
        self.records[key] = row
        self.identities[key] = identity(after)
        self.git_blobs[key] = git_digest
        return row

    def bind(self, path, expected=None):
        path, before, stream = self.open_input(path)
        with stream:
            raw = stream.read()
        git_digest = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        self.finish(path, before, len(raw), sha(raw), git_digest, expected)
        return raw

    def digest(self, path, expected=None):
        path, before, stream = self.open_input(path)
        total, digest = 0, hashlib.sha256()
        git_digest = hashlib.sha1(b"blob " + str(before.st_size).encode() + b"\0")
        with stream:
            while True:
                raw = stream.read(CHUNK)
                if not raw:
                    break
                total += len(raw)
                digest.update(raw)
                git_digest.update(raw)
        return self.finish(path, before, total, digest.hexdigest(), git_digest.hexdigest(), expected)

    def expect(self, path, row):
        actual = self.digest(path, row["sha256"])
        need(actual["bytes"] == row["bytes"] and ("mode" not in row or actual["mode"] == row["mode"]),
             "complete expected bytes and mode " + str(path))
        return actual

    def recheck(self):
        for path in list(self.records):
            self.digest(path, self.records[path]["sha256"])


def module(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def save(path, raw):
    path = Path(path)
    with path.open("xb") as out:
        out.write(raw)
    need(path.read_bytes() == raw, "complete create-only output " + str(path))


def tree(root, files):
    root = Path(root)
    need(root.resolve(strict=True) == root and stat.S_ISDIR(root.lstat().st_mode), "one real source root")
    directories, rows = {}, {}
    for base, names, leaves in os.walk(root, followlinks=False):
        names.sort()
        leaves.sort()
        base = Path(base)
        info = base.lstat()
        need(stat.S_ISDIR(info.st_mode), "ordinary directory, no symlink")
        directories[base.relative_to(root).as_posix()] = stat.S_IMODE(info.st_mode)
        for name in names:
            need(stat.S_ISDIR((base / name).lstat().st_mode), "no linked directory")
        for name in leaves:
            path = base / name
            relative = path.relative_to(root).as_posix()
            row = files.digest(path)
            rows[relative] = dict(row, git_blob_sha1=files.git_blobs[str(path)])
    return dict(directories=directories, files=rows,
                file_count=len(rows), total_bytes=sum(row["bytes"] for row in rows.values()))


def clone(original, destination, census, replacements, files):
    """One independent copy; unchanged files are compared byte-for-byte in chunks."""
    original, destination = Path(original), Path(destination)
    need(not destination.exists() and set(replacements) <= census["files"].keys(), "fresh complete destination")
    destination.mkdir(mode=0o700)
    for relative in sorted(census["directories"], key=lambda s: (s.count("/"), s)):
        if relative != ".":
            (destination / relative).mkdir(mode=0o700)
    for relative, row in census["files"].items():
        source, target = original / relative, destination / relative
        if relative in replacements:
            files.expect(source, row)
            save(target, replacements[relative])
        else:
            path, before, stream = files.open_input(source)
            digest, git_digest, total = hashlib.sha256(), hashlib.sha1(b"blob " + str(before.st_size).encode() + b"\0"), 0
            with stream, target.open("xb") as out:
                while True:
                    raw = stream.read(CHUNK)
                    if not raw:
                        break
                    out.write(raw)
                    total += len(raw)
                    digest.update(raw)
                    git_digest.update(raw)
            files.finish(path, before, total, digest.hexdigest(), git_digest.hexdigest(), row["sha256"])
        os.chmod(target, row["mode"])
        first, second = source.lstat(), target.lstat()
        need((first.st_dev, first.st_ino) != (second.st_dev, second.st_ino)
             and first.st_nlink == second.st_nlink == 1, "independent physical file, never a hard link")
        if relative not in replacements:
            with source.open("rb") as a, target.open("rb") as b:
                while True:
                    x, y = a.read(CHUNK), b.read(CHUNK)
                    need(x == y, "whole unchanged copy bytes " + relative)
                    if not x:
                        break
    for relative, mode in sorted(census["directories"].items(), key=lambda x: (-x[0].count("/"), x[0])):
        os.chmod(destination / relative, mode)


def verify_parent(files, dependency, original):
    need(dependency["job_id"] == "1a26cb1367c-10ced-10357"
         and dependency["prepared"] == str(original), "one completed206 predecessor")
    raw = {}
    for key in ("controller", "intent", "inputs_manifest", "derivation", "report", "terminal", "stdout", "preparation"):
        row = dependency[key]
        raw[key] = files.bind(row["path"], row["sha256"])
        need(len(raw[key]) == row["bytes"], "complete actual predecessor " + key)
    terminal = json.loads(raw["terminal"])
    need(terminal["job_id"] == dependency["job_id"] and terminal["state"] == "succeeded"
         and type(terminal["exit_code"]) is int and terminal["exit_code"] == 0, "real predecessor success")
    for key in ("audit_recorded", "output_complete", "output_durable", "terminal_publication_confirmed"):
        need(terminal[key] is True, "durable original terminal")
    for key in ("cancelled", "timed_out", "automatic_retry"):
        need(terminal[key] is False, "no cancellation, timeout, or retry")
    for channel in ("stdout", "stderr"):
        need(terminal["log_bytes"][channel]["stored"] == terminal["log_bytes"][channel]["seen"]
             and terminal["log_synced"][channel] is True and terminal["log_truncated"][channel] is False
             and terminal["log_errors"][channel] is None, "whole original logs")
    need(terminal["log_bytes"]["stderr"]["stored"] == 0, "original predecessor stderr empty")
    report = json.loads(raw["report"])
    need(len(report["processes"]) == 1, "one actual complete206 child")
    process = report["processes"][0]
    start = dict(stage=process["name"], status="RUNNING", argv=process["argv"])
    summary = {k: v for k, v in report.items() if k not in ("inputs", "processes")}
    expected = (json.dumps(start) + "\n" + json.dumps(process, sort_keys=True) + "\n"
                + json.dumps(summary, sort_keys=True) + "\n").encode()
    need(raw["stdout"] == expected and len(expected) == terminal["log_bytes"]["stdout"]["stored"],
         "all three original emitted records equal the physical report")
    need(report["status"] == "PREPARED_ACTUAL1445_ALL206_AND_FULL_VALIDATION_ONLY"
         and report["prepared"] == str(original) and report["full206_preparation_executed"] is True
         and report["all_original_inputs_unchanged"] is True and report["source_preparation_only"] is True
         and report["dtype_and_resource_bindings_executed"] is False,
         "only the completed original source preparation is reused")
    for key in ("native_executed", "Torch_executed", "numerical_qualification_transferred", "default_entry_modified",
                "original_deadlines_and_denominators_changed", "full_pytorch_rewrite_complete"):
        need(report[key] is False, "predecessor does not grant execution " + key)
    need(process["name"] == "all206-original-inverses-and-full-validation-tree"
         and process["exit_code"] == 0 and process["timed_out"] is False and process["timeout_seconds"] == 7200
         and process["stdout_EOF"] is process["stderr_EOF"] is True and process["stderr_bytes"] == 0,
         "original child completed within its unchanged budget")
    base = json.loads(raw["preparation"])
    need(report["base_preparation_sha256"] == sha(raw["preparation"])
         and report["base_preparation_bytes"] == len(raw["preparation"]), "whole physical base report")
    need(len(report["inputs"]) == 15474 and len(base["inputs"]) == 14801
         and all(report["inputs"].get(path) == row for path, row in base["inputs"].items()),
         "all14801 source origins remain in the actual15474 wrapper inventory")
    for path, row in report["inputs"].items():
        files.expect(path, row)
    return base, report


def verify_failure(files, contract):
    row = contract["failed10651_authority"]
    raw = files.bind(row["path"], row["sha256"])
    need(len(raw) == row["bytes"], "complete immutable10651 authority")
    authority = json.loads(raw)
    terminal = json.loads(authority["terminal_raw"])
    launch = json.loads(authority["launch_raw"])
    need(authority["job_id"] == terminal["job_id"] == launch["job"]["id"] == "1a26ceaa7b8-10ced-10651"
         and authority["request"] == contract["failed10651_request"]
         and terminal["state"] == "failed" and terminal["exit_code"] == 1
         and not terminal["cancelled"] and not terminal["timed_out"], "the unchanged genuine failed predecessor")
    need(terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
         and len(authority["output_pages_raw"]) == 1, "complete original failure publication")
    page = json.loads(authority["output_pages_raw"][0])
    need(page["job_id"] == terminal["job_id"], "same original failure output")
    for channel, count in (("stdout", 2850), ("stderr", 1401)):
        stream = page[channel]
        data = stream["text"].encode()
        need(data == bytes.fromhex(stream["bytes_hex"]) and stream["offset"] == 0
             and stream["next_offset"] == stream["size"] == len(data) == count
             and stream["eof"] is True and terminal["log_bytes"][channel]["stored"] == count
             and terminal["log_bytes"][channel]["seen"] == count and terminal["log_synced"][channel] is True
             and terminal["log_truncated"][channel] is False and terminal["log_errors"][channel] is None,
             "whole failed original stream")
    physical = {}
    for name, row in contract["failed10651_physical"].items():
        data = files.bind(row["path"], row["sha256"])
        need(len(data) == row["bytes"], "complete original failure file " + name)
        physical[name] = data
    process = json.loads(physical["process.json"])
    failed = json.loads(physical["failure.json"])
    need(process["name"] == "bind-dtype" and process["exit_code"] == 1
         and process["stdout_bytes"] == 0 and process["stderr_bytes"] == len(physical["bind-dtype.stderr"])
         and sha(physical["bind-dtype.stderr"]) == process["stderr_sha256"]
         and len(failed["processes"]) == 1 and failed["processes"][0] == process
         and b"ValueError: changed pinned support unit: owners" in physical["bind-dtype.stderr"],
         "one actual failing source binder, no tail or numerical credit")


def run(contract_path, expected_contract):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12), "isolated Python3.12 source reader")
    files, start = Files(), time.monotonic()
    c = json.loads(files.bind(contract_path, expected_contract))
    need(c["schema"] == "heptatorch.default1445.build-identity-source-contract.v1", "exact independent contract")
    need(HERE == Path(c["directory"]), "one isolated source namespace")
    output, original, destination = map(Path, (c["output"], c["predecessor_root"], c["successor_root"]))
    need(not output.exists() and not destination.exists() and original != destination, "fresh independent source outputs")
    output.mkdir()
    try:
        for name, row in c["local_inputs"].items():
            files.expect(HERE / name, row)
        need({p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
             == set(c["local_inputs"]) | {"source-contract.json"}, "complete local source census")
        p = module(HERE / "project.py", files.bind(HERE / "project.py"), "identity_project")
        rewrite = module(HERE / "origin/rewrite.py", files.bind(HERE / "origin/rewrite.py"), "original_identity_rewrite")
        old_prepare = module(HERE / "origin/prepare.py", files.bind(HERE / "origin/prepare.py"), "original206_inverse")
        derivation = json.loads(files.bind(HERE / "derivation.json"))
        manifest_row = c["original_post206_manifest"]
        raw_manifest = files.bind(manifest_row["path"], manifest_row["sha256"])
        need(len(raw_manifest) == manifest_row["bytes"], "complete frozen post206 manifest")
        manifest = json.loads(raw_manifest)
        need(manifest["prepared"] == str(original) and len(manifest["fixed_inputs"]) == 749
             and len(manifest["fixed_input_groups"]["original646"]) == 646,
             "the entire original749 union and646 fixed predecessor source identities")
        for path, row in manifest["fixed_inputs"].items():
            files.expect(path, row)
        base, predecessor = verify_parent(files, manifest["complete206"], original)
        verify_failure(files, c)
        need((base["source_sha256"], base["native_sha256"], base["functions"], base["units"])
             == (p.SOURCE, p.IMAGE, 1445, 28), "unchanged actual candidate")
        need((base["original_files"], base["whole_file_inverse_files"], base["original_groups"], base["original_cases"],
              base["additional_f64_cases"], base["additional_f64_sessions"], base["fixed_validation_files"], base["fixed_validation_bytes"])
             == (206, 206, 35, 16365, 1124, 1175, 2829, 708963896), "every complete original denominator")
        for name in ("unique-reference-preparation.json", "resource-preparation.json", "f64-successor-preparation.json", "unified-preparation.json"):
            need(not (original / name).exists(), "no original tail has been executed")
        before = {name: files.bind(original / name, c["changed_files"][name]["before_sha256"])
                  for name in p.PATCHED}
        qualification, stage = p.qualification(before["candidate/" + p.QUALIFICATION],
            files.bind(original / "candidate/tools/current_runtime/build.py", p.OLD_BUILDER_SHA),
            files.bind(p.BUILDER, p.BUILDER_SHA), derivation, rewrite)
        fixture, fixture_stage = p.f64_fixture(before["candidate/" + p.F64_FIXTURE], derivation, rewrite)
        need(qualification == files.bind(HERE / "qualification.template.py", p.NEW_QUALIFICATION)
             and fixture == files.bind(HERE / "f64-fixtures.template.py", p.NEW_F64_FIXTURE), "whole declared successor source bytes")
        originals, derived = {}, {}
        for name, pin in base["original_files_sha256"].items():
            originals[name] = files.bind(original / "original" / name, pin)
            derived[name] = files.bind(original / "candidate" / name, base["derived_files_sha256"][name])
        records = json.loads(before["derivations.json"])
        old_prepare.verify_derivations(originals, derived, records)
        literal_hits = {name: raw.count(p.OLD_QUALIFICATION.encode()) for name, raw in derived.items()
                        if p.OLD_QUALIFICATION.encode() in raw}
        need(literal_hits == {p.F64_FIXTURE: 1}, "complete206 dependent current-reader literal closure")
        need(not any(p.OLD_F64_FIXTURE.encode() in raw for raw in derived.values()),
             "no undeclared dependent literal of the current F64 fixture")
        replacements = p.metadata(before, qualification, stage, fixture, fixture_stage, original, destination)
        for name, raw in replacements.items():
            row = c["changed_files"][name]
            need(sha(raw) == row["after_sha256"] and len(raw) == row["after_bytes"]
                 and len(before[name]) == row["before_bytes"], "all nine exact predicted complete outputs")
        census = tree(original, files)
        need(set(replacements) == p.PATCHED, "only the nine explicitly inverse-bound files may differ")
        clone(original, destination, census, replacements, files)
        copied = tree(destination, files)
        need(copied["directories"] == census["directories"] and copied["files"].keys() == census["files"].keys(),
             "whole original directory and file census copied independently")
        for name, row in census["files"].items():
            expected = dict(row)
            if name in replacements:
                raw = replacements[name]
                expected.update(bytes=len(raw), sha256=sha(raw),
                    git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
            need(copied["files"][name] == expected, "no undeclared copied-byte or mode difference " + name)
        new_base = json.loads(replacements["preparation.json"])
        new_derived = {name: files.bind(destination / "candidate" / name, pin)
                       for name, pin in new_base["derived_files_sha256"].items()}
        old_prepare.verify_derivations(originals, new_derived, json.loads(replacements["derivations.json"]))
        validation = json.loads(replacements["fixture-inputs.json"])
        need(validation["candidate"] == str(destination / "candidate"), "new physical validation root")
        for name, row in validation["files"].items():
            actual = copied["files"]["candidate/validation/" + name]
            need(all(actual[k] == row[k] for k in ("bytes", "sha256", "mode", "git_blob_sha1")),
                 "all2829 complete SHA256/Git-blob/mode validation inputs")
        reader_path = destination / "candidate" / p.QUALIFICATION
        reader = module(reader_path, files.bind(reader_path, p.NEW_QUALIFICATION), "new_actual_builder_reader")
        build_results = []
        for row in c["cold_builds"]:
            built = reader.admit_build(row["directory"], files.bind, row["build_sha256"])
            need(built["source_sha256"] == p.SOURCE and built["native_sha256"] == p.IMAGE
                 and built["functions"] == 1445 and len(built["units"]) == 28 and len(built["processes"]) == 29,
                 "the complete original source/object/stack/link/EOF reader on each real cold")
            build_results.append(dict(directory=row["directory"], build_sha256=row["build_sha256"],
                                      native_sha256=built["native_sha256"], object_count=len(built["units"])))
        controls = module(HERE / "source_controls.py", files.bind(HERE / "source_controls.py"), "identity_source_controls")
        control_report = controls.run(p, derivation, rewrite, before, replacements, reader,
                                      c["cold_builds"][0], files.bind, original, destination)
        save(output / "source-controls.json", encoded(control_report))
        need(tree(original, files) == census, "whole frozen predecessor tree remains byte-and-mode identical")
        need(tree(destination, files) == copied, "whole new source tree remains unchanged after all readers")
        files.recheck()
        inventory_raw = encoded(files.records)
        save(output / "input-inventory.json", inventory_raw)
        save(output / "predecessor-tree.json", encoded(census))
        save(output / "successor-tree.json", encoded(copied))
        result = dict(status="PASS_EXPLICIT1445_ACTUAL_BUILDER_AND_COMPLETE206_SOURCE_EXTENSION_ONLY",
            source_sha256=p.SOURCE, native_sha256=p.IMAGE, functions=1445, units=28,
            source_contract_sha256=expected_contract,
            source_controller_sha256=c["local_inputs"]["source_controller.py"]["sha256"],
            complete_source_derivation_sha256=c["local_inputs"]["derivation.json"]["sha256"],
            predecessor_job=manifest["complete206"]["job_id"], failed_predecessor_job="1a26ceaa7b8-10ced-10651",
            predecessor_root=str(original), prepared=str(destination),
            predecessor_preparation_sha256=sha(before["preparation.json"]),
            base_preparation_sha256=sha(replacements["preparation.json"]),
            changed_files=c["changed_files"], original_files=206, whole_original_source_inverses=206,
            original_groups=35, original_cases=16365, F64_cases=1124, F64_sessions=1175,
            fixed_validation_files=2829, fixed_validation_bytes=708963896,
            original749_fixed_inputs=len(manifest["fixed_inputs"]), original646_fixed_inputs=646,
            unchanged_predecessor_inputs=14801, unchanged_wrapper_inputs=15474,
            copied_files=copied["file_count"], copied_bytes=copied["total_bytes"],
            dependent_literal_census=literal_hits, actual_cold_readers=build_results,
            source_controls=control_report, input_files=len(files.records), input_inventory_sha256=sha(inventory_raw),
            source_controls_report_sha256=sha(encoded(control_report)),
            source_controls_source_sha256=c["local_inputs"]["source_controls.py"]["sha256"],
            predecessor_tree_sha256=sha(encoded(census)), successor_tree_sha256=sha(encoded(copied)),
            complete_source_file_changes=[p.QUALIFICATION, p.F64_FIXTURE],
            qualification_edits=3, F64_identity_assignment_edits=1,
            builder_original_complete_definitions_unchanged=14, F64_complete_definitions_unchanged=30,
            elapsed_seconds=time.monotonic()-start, native_executed=False, Torch_executed=False,
            compiler_executed=False, linker_executed=False, complete206_generator_reexecuted=False,
            original_source_modified=False, original_validation_modified=False, canonical_default_changed=False,
            numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
        raw_result = encoded(result)
        save(output / "report.json", raw_result)
        print(raw_result.decode(), end="", flush=True)
    except BaseException:
        save(output / "failure.json", encoded(dict(status="FAIL", traceback=traceback.format_exc(),
            elapsed_seconds=time.monotonic()-start, input_files=len(files.records),
            partial_source_preparation_qualified=False, automatic_retry=False,
            native_executed=False, Torch_executed=False)))
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-contract-sha256", required=True)
    args = parser.parse_args()
    run(HERE / "source-contract.json", args.expected_contract_sha256)
