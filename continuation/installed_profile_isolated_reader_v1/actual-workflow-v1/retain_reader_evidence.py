"""Retain every isolated-reader original after the original stage has stopped."""
import gzip
import os
from pathlib import Path
import stat
import traceback

NAMES = ("request.json", "reader.stdout", "reader.stderr", "complete-profile-readback.json",
         "child-report.json", "supervisor/runner.json", "supervisor/runner.stdout",
         "supervisor/runner.stderr", "reader-proof.json")
EXPECTED = {"install": 3, "functional": 2}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def error_record(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback=traceback.format_exc(), notes=list(getattr(error, "__notes__", ())))


def candidates():
    root = Path("/tmp")
    need(root.resolve(strict=True) == root and root.is_dir() and not root.is_symlink(),
         "original isolated-reader evidence parent")
    return sorted(str(path) for path in root.iterdir()
                  if path.name.startswith("heptatorch-profile-reader-"))


def begin(A, scope, label):
    need(label in EXPECTED, "only original installation and ordinary example reader phases")
    root = scope / "isolated-readers"
    root.mkdir(mode=0o700, exist_ok=True)
    report = dict(schema="heptatorch.installed-profile.reader-directory-before.v1",
                  label=label, existing_paths=candidates())
    A.put_report(root / (label + "-before.json"), report)
    return report


def copy_whole(A, custody, path, output):
    raw = custody.read(path, limit=64 << 20)
    output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "complete retained reader original")
        stream.flush()
        os.fsync(stream.fileno())
    check = A.Custody()
    need(check.read(output, A.identity(raw), 64 << 20) == raw,
         "complete reader original and retained copy are byte-identical")
    return raw, dict(original=dict(path=str(path), **A.identity(raw)),
                     retained_copy=dict(path=str(output), **A.identity(raw)),
                     original_file=custody.files[str(path)])


def verify_one(A, S, custody, repository, scope, W, label, source, raw, stage):
    need(set(raw) == set(NAMES), "all nine original isolated-reader files")
    request = A.decode(raw["request.json"])
    child = A.decode(raw["child-report.json"])
    proof = A.decode(raw["reader-proof.json"])
    request_pin = dict(path=str(source / "request.json"), **A.identity(raw["request.json"]))
    helper = W["programs"]["isolated_reader"]
    helper_path = (repository / helper["path"] if label == "install" else
                   scope / "installation/heptatorch_integrated/_isolated_reader.py")
    supervisor_path = helper_path.parent / "_supervisor.py"
    supervisor = W["programs"]["supervisor"]
    reader, input_pin = W["programs"]["build"], W["inputs"]["build"]
    need(set(request) == {"schema", "repository", "profile_root", "profile", "reader",
                         "input", "helper", "supervisor", "interpreter", "output", "read_seconds"}
         and request["schema"] == "heptatorch.installed-profile.reader-request.v1"
         and request["repository"] == str(repository)
         and request["profile_root"] == str(scope / "profile")
         and request["output"] == str(source) and request["profile"] == W["profile"]
         and A.same(request["reader"], reader) and A.same(request["input"], input_pin)
         and type(request["read_seconds"]) is int and request["read_seconds"] == 600,
         "complete reader request binds this actual phase and unchanged producer")
    need(A.same(request["helper"], dict(path=str(helper_path),
             **{key: helper[key] for key in ("blob_sha", "bytes", "sha256")}))
         and A.same(request["supervisor"], dict(path=str(supervisor_path),
             **{key: supervisor[key] for key in ("blob_sha", "bytes", "sha256")})),
         "actual complete installed or installer helper and original supervisor")
    interpreter = request["interpreter"]
    need(type(interpreter) is dict and set(interpreter) == {"path", "blob_sha", "bytes", "sha256"}
         and interpreter["path"] == stage["argv"][0], "same actual stage CPython executable")
    for path, pin in ((helper_path, request["helper"]),
                      (supervisor_path, request["supervisor"]),
                      (Path(interpreter["path"]), interpreter),
                      (repository / reader["path"], reader),
                      (repository / input_pin["path"], input_pin)):
        custody.read(path, pin, max(32 << 20, pin["bytes"]))
    child_argv = [str(helper_path), "--request", request_pin["path"],
                  "--request-sha256", request_pin["sha256"]]
    argv = [interpreter["path"], "-I", "-S", "-B", *child_argv]
    receipt = A.decode(raw["supervisor/runner.json"])
    check = A.Custody()
    stopped = A.stopped(A.api(), check, S, source / "supervisor", argv, 600, receipt, {0}, True)
    need(receipt["stdout_bytes"] == 0 and A.same(proof["complete_stop"], stopped),
         "original stopped reader receipt and both complete empty outer streams")
    need(child["schema"] == "heptatorch.installed-profile.reader-child.v1"
         and child["status"] == "PASS_COMPLETE_ISOLATED_PROFILE_READER"
         and "error" not in child and child["pid"] == receipt["pid"]
         and child["ppid"] == stage["pid"] and child["argv"] == child_argv
         and A.same(child["request"], request_pin)
         and child["repository"] == str(repository) and child["profile_root"] == str(scope / "profile")
         and child["profile"] == W["profile"] and child["cwd"] == str(repository)
         and A.same(child["flags"], dict(isolated=1, no_site=1, dont_write_bytecode=1, optimize=0))
         and A.same(child["environment"], {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"})
         and A.same(child["interpreter"], interpreter)
         and A.same(child["reader"], reader) and A.same(child["input"], input_pin)
         and A.same(child["helper"], request["helper"])
         and A.same(child["supervisor"], request["supervisor"]),
         "real isolated child is a direct descendant of this exact original phase")
    root_row = next(row for row in receipt["tracked_processes"] if row["pid"] == receipt["pid"])
    need(any(row["pid"] == root_row["pid"] and row["start_ticks"] == root_row["start_ticks"]
             for row in stage["tracked_processes"]),
         "outer original stage tracked the exact reader PID and start time")
    for name in ("stdout", "stderr"):
        member = "reader." + name
        need(raw[member] == b"" and A.same(child["complete_internal_streams"][name],
             dict(path=str(source / member), **A.identity(raw[member]))),
             "original successful SOURCE reader has both complete empty internal streams")
    readback_pin = dict(path=str(source / "complete-profile-readback.json"),
                        **A.identity(raw["complete-profile-readback.json"]))
    value = A.decode(raw["complete-profile-readback.json"])
    need(A.same(child["complete_profile_readback"], readback_pin)
         and raw["complete-profile-readback.json"] == A.encode(value)
         and value["repository"] == str(repository) and value["profile_root"] == str(scope / "profile")
         and value["profile"] == W["profile"]
         and raw["complete-profile-readback.json"] ==
             custody.read(scope / "installation/install-readback.json", limit=64 << 20),
         "complete fresh producer return equals the complete installation readback")
    need(proof["schema"] == "heptatorch.installed-profile.isolated-reader-proof.v1"
         and proof["status"] == "PASS_COMPLETE_ISOLATED_PROFILE_READER" and "error" not in proof
         and A.same(proof["request"], request_pin) and proof["argv"] == argv
         and type(proof["read_seconds"]) is int and proof["read_seconds"] == 600
         and proof["body_deadline_added"] is False
         and proof["producer_source_assertions_changed"] is False
         and proof["prior_report_used_as_new_read"] is False
         and A.same(proof["complete_child"], dict(path=str(source / "child-report.json"),
                  **A.identity(raw["child-report.json"]), value=child))
         and A.same(proof["complete_profile_readback"], readback_pin),
         "entire original reader proof and qualification boundaries")
    expected_files = {name: dict(path=str(source / name), **A.identity(raw[name]))
                      for name in NAMES if name != "reader-proof.json"}
    need(A.same(proof["complete_evidence_files"], expected_files),
         "complete original eight-file evidence roster without reconstructed contents")
    expected_custody = {str(path) for path in (
        helper_path, supervisor_path, Path(interpreter["path"]),
        repository / reader["path"], repository / input_pin["path"],
        source / "supervisor/runner.json", source / "supervisor/runner.stdout",
        source / "supervisor/runner.stderr", source / "child-report.json",
        source / "reader.stdout", source / "reader.stderr",
        source / "complete-profile-readback.json")}
    need(set(proof["complete_parent_custody"]) == expected_custody,
         "complete original twelve-file parent custody roster")
    original_custody = A.Custody()
    for path, fact in proof["complete_parent_custody"].items():
        original_custody.read(Path(path), fact["identity"], 64 << 20)
        need(A.same(original_custody.files[path], fact),
             "all original nine physical custody fields remain unchanged")
    original_custody.stable()
    check.stable()
    return dict(proof=dict(path=str(source / "reader-proof.json"),
                           **A.identity(raw["reader-proof.json"]), value=proof),
                fresh_reader_pid=receipt["pid"], stage_pid=stage["pid"],
                complete_stop=stopped, full_readback=readback_pin,
                original_parent_custody_unchanged=True,
                current_reader_source_executed_in_actual_isolated_child=True)


def retain(A, S, repository, scope, W, label, before, *, recovery=False):
    need(label in EXPECTED, "only the original two installed reader phases")
    destination = scope / "isolated-readers" / (label + "-outer-recovery" if recovery else label)
    need(not destination.exists(), "fresh stopped-reader retention destination")
    destination.mkdir(mode=0o700)
    census = candidates()
    newly_created = [name for name in census if name not in before["existing_paths"]]
    report = dict(schema="heptatorch.installed-profile.stopped-reader-retention.v1",
                  status="FAIL", label=label, expected_complete_reads=EXPECTED[label],
                  baseline=before, observed_new_paths=newly_created, readers=[],
                  unrelated_new_paths=[], errors=[], original_files_removed=False,
                  one_read_replaced_by_saved_report=False, qualification_transferred=False)
    custody = A.Custody()
    stage = None
    try:
        stage_path = scope / "stages" / label / "runner.json"
        stage = A.decode(custody.read(stage_path, limit=4 << 20))
        A.stopped(A.api(), custody, S, stage_path.parent, stage["argv"],
                  W["phase_seconds"][label], stage, {0, 1}, False)
    except BaseException as error:
        report["errors"].append(dict(scope="original-stage-stop", error=error_record(error)))
    selected = []
    for name in newly_created:
        source = Path(name)
        try:
            need(source.resolve(strict=True) == source and source.is_dir()
                 and not source.is_symlink() and stat.S_IMODE(source.stat().st_mode) == 0o700,
                 "fresh original private reader evidence directory")
            request_raw = custody.read(source / "request.json", limit=1 << 20)
            request = A.decode(request_raw)
            if (request.get("repository") != str(repository)
                    or request.get("profile_root") != str(scope / "profile")):
                report["unrelated_new_paths"].append(dict(path=name,
                    complete_request=dict(path=str(source / "request.json"), **A.identity(request_raw))))
                continue
            selected.append((source, request_raw))
        except BaseException as error:
            report["errors"].append(dict(path=name, scope="new-reader-request",
                                         error=error_record(error)))
            selected.append((source, None))
    selected.sort(key=lambda item: (
        (item[0] / "request.json").stat().st_mtime_ns if (item[0] / "request.json").exists() else 0,
        str(item[0])))
    for ordinal, (source, request_raw) in enumerate(selected):
        retained = destination / ("read-" + str(ordinal).zfill(3))
        retained.mkdir(mode=0o700)
        row = dict(ordinal=ordinal, original_root=str(source), retained_root=str(retained),
                   status="FAIL", files={}, errors=[])
        raw = {}
        try:
            names = A.inventory(source)
            for name in names:
                try:
                    raw[name], row["files"][name] = copy_whole(
                        A, custody, source / name, retained / name)
                except BaseException as error:
                    row["errors"].append(dict(path=name, error=error_record(error)))
            need(set(names) <= set(NAMES), "only the nine complete original reader members")
            need(stage is not None and not report["errors"] and not row["errors"],
                 "original stopped-stage and complete reader retention prerequisites")
            row["complete_verification"] = verify_one(
                A, S, custody, repository, scope, W, label, source, raw, stage)
            row["status"] = "PASS_COMPLETE_STOPPED_ISOLATED_READER"
        except BaseException as error:
            row["errors"].append(dict(scope="complete-reader-verification",
                                     error=error_record(error)))
        report["readers"].append(row)
    try:
        side_path = (scope / "installation/isolated-reader-evidence.json" if label == "install"
                     else scope / "ordinary-entry-report.json")
        side_raw = custody.read(side_path, limit=64 << 20)
        side = A.decode(side_raw)
        declared = side["complete_reads"] if label == "install" else side["complete_reader_evidence"]
        need(type(declared) is list and len(declared) == EXPECTED[label],
             "all original sequential reader calls are retained by the actual phase")
        observed = {}
        for row in report["readers"]:
            pin = row["complete_verification"]["proof"]
            observed[pin["path"]] = dict(pin={key: pin[key] for key in ("path", "blob_sha", "bytes", "sha256")},
                                         value=pin["value"])
        need(len(observed) == EXPECTED[label] and len({row["pin"]["path"] for row in declared}) == len(declared)
             and set(observed) == {row["pin"]["path"] for row in declared}
             and all(A.same(row, observed[row["pin"]["path"]]) for row in declared),
             "actual entry/exit sequence has all complete matching original proof bodies")
        report["actual_reader_order"] = [row["pin"] for row in declared]
        report["phase_evidence"] = dict(path=str(side_path), **A.identity(side_raw))
        need(len(report["readers"]) == EXPECTED[label] and report["errors"] == []
             and all(row["status"] == "PASS_COMPLETE_STOPPED_ISOLATED_READER"
                     for row in report["readers"]), "every current reader and whole proof passes")
        custody.stable()
        report["status"] = "PASS_COMPLETE_STOPPED_READER_RETENTION"
    except BaseException as error:
        report["errors"].append(dict(scope="actual-reader-order-and-completeness",
                                     error=error_record(error)))
    pin = A.put_report(destination / "report.json", report)
    return dict(**pin, value=report)


def recover_after_outer_stop(A, S, repository, scope, W):
    """Retain available originals after a failed outer process; never grant PASS."""
    records = []
    for label in EXPECTED:
        before_path = scope / "isolated-readers" / (label + "-before.json")
        report_path = scope / "isolated-readers" / label / "report.json"
        if not before_path.exists() or report_path.exists():
            continue
        try:
            before = A.decode(A.Custody().read(before_path, limit=1 << 20))
            # A killed writer's partial directory stays unchanged. Independently
            # retain every still-present original into a distinct recovery tree.
            recovery = report_path.parent.exists()
            recovery_report = scope / "isolated-readers" / (label + "-outer-recovery") / "report.json"
            if recovery and recovery_report.exists():
                body = A.Custody().read(recovery_report, limit=64 << 20)
                records.append(dict(path=str(recovery_report), **A.identity(body), value=A.decode(body)))
                continue
            records.append(retain(A, S, repository, scope, W, label, before, recovery=recovery))
        except BaseException as error:
            records.append(dict(label=label, status="FAIL", error=error_record(error)))
    return records


def seal_common_readback(A, scope, previous):
    """Store one whole compressed body only after all five original bytes agree."""
    custody = A.Custody()
    original = custody.read(scope / "installation/install-readback.json", limit=64 << 20)
    members = []
    for label, count in (("install", 3), ("functional", 2)):
        report = previous[label]["isolated_readers"]["value"]
        need(report["status"] == "PASS_COMPLETE_STOPPED_READER_RETENTION"
             and len(report["readers"]) == count, "all original five isolated reads passed")
        for row in report["readers"]:
            pair = row["files"]["complete-profile-readback.json"]
            left = custody.read(Path(pair["original"]["path"]), pair["original"], 64 << 20)
            right = custody.read(Path(pair["retained_copy"]["path"]), pair["retained_copy"], 64 << 20)
            need(left == right == original, "every complete original and retained readback is byte-identical")
            members.append(dict(phase=label, ordinal=row["ordinal"],
                                original=pair["original"], retained_copy=pair["retained_copy"]))
    need(len(members) == 5 and len({row["original"]["path"] for row in members}) == 5,
         "five distinct original reader outputs")
    compressed = gzip.compress(original, compresslevel=9, mtime=0)
    need(gzip.decompress(compressed) == original, "entire gzip body expands to the entire common JSON")
    path = scope / "isolated-readers/common-profile-readback.json.gz"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(compressed) == len(compressed), "complete compressed reader body")
        stream.flush()
        os.fsync(stream.fileno())
    pin = dict(path=str(path), **A.identity(compressed))
    need(custody.read(path, pin, 64 << 20) == compressed,
         "whole saved compressed readback")
    custody.stable()
    value = dict(
        schema="heptatorch.installed-profile.five-readback-complete-alias.v1",
        status="PASS_FIVE_COMPLETE_READBACKS_BYTE_IDENTICAL",
        members=members, common_uncompressed_identity=A.identity(original),
        compressed=pin, encoding="gzip", compression_level=9, gzip_mtime=0,
        complete_gzip_decompression_equals_original=True,
        complete_originals_and_copies_preserved=True, original_json_rewritten=False,
        complete_install_readback=dict(path=str(scope / "installation/install-readback.json"),
                                       **A.identity(original)),
        console_index_alone_is_not_full_body_evidence=True,
        qualification_transferred=False)
    report_pin = A.put_report(scope / "isolated-readers/common-readback-alias.json", value)
    return dict(**report_pin, value=value)
