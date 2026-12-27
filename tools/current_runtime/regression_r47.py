#!/usr/bin/env python3
"""Run the exact 19 retained Torch-reference populations on a paired native build."""
import argparse, base64, gc, gzip, hashlib, json, os, re, shutil, signal, subprocess, sys, tarfile, time, traceback, types, zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

REPO = Path(__file__).absolute().parents[2]
PACKAGE = REPO / "tools/current_runtime/ordinary_current96_mish_saved_history_r46_v1"
ARCHIVE_PIN = {"bytes": 578856, "sha256": "9a0e6abfca9c3965d9157d40adbe304bcfcc1f0de06a6986c34b671d78847d5e"}
GROUP_INDEX = "r0386_ALL19_COMPLETE_COMPARISONS_AND_BOUNDARIES.json"
QUALIFIER = REPO / "tests/current96_live_dtype_audit_r47_v1/qualify.py"
QUALIFIER_SHA256 = "dcb14ab33405907ee4c3190b5d2461515b509d535ddef4a3822f3d2de5d3a022"
TORCH_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
HELPERS = {"owner_client.py": "r0458_owner_client.py", "owner_observer.py": "r0459_owner_observer.py"}
MODULE_PIN = {"bytes": 1686, "sha256": "2a4daf2b91a540983dfbf25e2695097e1b372a537b746ccaad5278cb71201c87"}
MODULE_GROUPS = {"hardsigmoid160", "hardsigmoid32", "hardswish160", "hardswish32"}
STDIN_GROUPS = {"mish152", "normalization494"}
OWNER_EXPRESSIONS = (b'Path(P["owner"]["path"])', b'pathlib.Path(P["owner"]["path"])', b'pathlib.Path(plan["owner_path"])')
OWNER_PATTERN = re.compile(rb'(?<![\w.])(?:pathlib\.)?Path\((?:P\["owner"\]\["path"\]|plan\["owner_path"\])\)')
COMPLEX_PACKAGE = REPO / "tools/current_runtime/ordinary_current96_complex32_float8_r46_v1"
COMPLEX_ARCHIVE_PIN = {"bytes": 30040, "sha256": "2858bba8ca02f03246ba75863baa3b2726cef6130decf737f4fa57cdb5d9cd33"}
COMPLEX_READER_PIN = {"bytes": 6306, "sha256": "bfb81910965361071322aacdb8ccd73b91682fb97001cbcf3c6f3f37de8d88fc"}
MESSAGES_REFERENCE = {"path": "/home/qq/HeptaTorch-work/r46-remaining-dtype-final-item-original3918-numeric-v1/actual-v1/capture-messages42-v3/actual/torch/REPORT.json", "bytes": 401720, "sha256": "6693a4ac841961f17fb6b0417ffcb49e9f3cac05393897d926af086ee567ca5f"}
MESSAGES_COMPARATOR_PIN = {"bytes": 8811, "sha256": "9b8a3373988238551b0c097d34f43dcc50f0fc4ed43764e955668fbe492a750e"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def identity(value):
    return {key: value[key] for key in ("bytes", "sha256")}


def nonsymlink(path):
    require(not any(item.is_symlink() for item in (path, *path.parents)), "symlink path refused: " + str(path))


def read(path, expected=None):
    nonsymlink(path)
    require(path.is_file(), "regular file required: " + str(path))
    raw = path.read_bytes()
    if expected is not None:
        require(pin(raw) == identity(expected), "input identity mismatch: " + str(path))
    return raw


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_object)


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".writing")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def write_exact(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    require(read(path) == raw, "write/readback mismatch: " + str(path))


def stream_pin(stream):
    digest, size = hashlib.sha256(), 0
    while True:
        block = stream.read(1 << 20)
        if not block:
            return {"bytes": size, "sha256": digest.hexdigest()}
        digest.update(block)
        size += len(block)


def file_pin(path):
    nonsymlink(path)
    require(path.is_file(), "regular file required: " + str(path))
    with path.open("rb") as stream:
        return stream_pin(stream)


def relative(name):
    require(isinstance(name, str) and name, "archive member must be a nonempty string")
    path = PurePosixPath(name)
    require(str(path) == name and not path.is_absolute() and ".." not in path.parts and "\\" not in name,
            "invalid archive member")
    return path


class Records:
    """Restore selected original records with all encoded and raw pins checked."""

    def __init__(self, output, raw_directory):
        self.output, self.raw_directory = output, raw_directory
        self.archive_raw = read(PACKAGE / "ARTIFACTS.json", ARCHIVE_PIN)
        self.archive = decode(self.archive_raw)
        require(self.archive["schema"] == "heptatorch.current96.mish-records.v1"
                and self.archive["encoding"] == "per-logical-file-zlib9-base64", "unexpected retained archive format")
        self.restored = {}
        self.extended_archive = None

    def extended(self, descriptor):
        if self.extended_archive is None:
            source = read(COMPLEX_PACKAGE / "archive.py", COMPLEX_READER_PIN)
            module = types.ModuleType("retained_complex32_archive")
            exec(compile(source, str(COMPLEX_PACKAGE / "archive.py"), "exec", dont_inherit=True, optimize=0), module.__dict__)
            envelope = decode(read(COMPLEX_PACKAGE / "ARCHIVE.json", COMPLEX_ARCHIVE_PIN))
            self.extended_archive = module.Archive(envelope, lambda name: read(COMPLEX_PACKAGE / relative(name)))
        raw = self.extended_archive.read(descriptor)
        require(pin(raw) == identity(descriptor), "extended original identity mismatch")
        return raw

    def get(self, name):
        require(len(relative(name).parts) == 1, "logical record must be a filename")
        expected = self.archive["files"][name]
        if name in self.restored:
            return read(self.output / name, expected)
        if self.raw_directory is not None:
            raw = read(self.raw_directory / name, expected)
        else:
            parts = []
            for part in expected["parts"]:
                require(part["bytes"] <= self.archive["maximum_physical_part_bytes"], "oversize archive part")
                parts.append(read(PACKAGE / relative(part["path"]), part))
            packed = b"".join(parts)
            require(pin(packed) == expected["base64_identity"], "base64 identity mismatch: " + name)
            compressed = base64.b64decode(packed, validate=True)
            require(pin(compressed) == expected["zlib_identity"], "zlib identity mismatch: " + name)
            decoder = zlib.decompressobj()
            raw = decoder.decompress(compressed, expected["bytes"] + 1)
            require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
                    "incomplete or trailing zlib data: " + name)
            require(pin(raw) == identity(expected), "raw record identity mismatch: " + name)
        write_exact(self.output / name, raw)
        self.restored[name] = identity(expected)
        return raw

    def original(self, descriptor):
        entry = self.archive["source_paths"][descriptor["path"]]
        require(identity(entry) == identity(descriptor), "original-path identity mismatch")
        require(identity(self.archive["files"][entry["logical"]]) == identity(descriptor), "logical record identity mismatch")
        return entry["logical"], self.get(entry["logical"])


def relocate_worker(raw):
    matches = list(OWNER_PATTERN.finditer(raw))
    require(len(matches) == 1 and matches[0].group() in OWNER_EXPRESSIONS,
            "worker must have exactly one supported owner-path expression")
    match = matches[0]
    old = match.group()
    namespace = b"pathlib.Path" if old.startswith(b"pathlib.") else b"Path"
    new = b'(' + namespace + b'(__file__).parent / "helpers" / "owner_observer.py")'
    require(new not in raw, "relocation expression already present")
    adapted = raw[:match.start()] + new + raw[match.end():]
    inverse = adapted.replace(new, old)
    require(adapted.count(new) == 1 and inverse == raw, "worker inverse is not byte-exact")
    return adapted, inverse, {"occurrences": 1, "before": old.decode(), "after": new.decode(),
                              "original": pin(raw), "adapted": pin(adapted), "inverse": pin(inverse),
                              "exact_inverse": True, "plan_changed": False}


def verified_checker():
    raw = read(QUALIFIER)
    require(pin(raw)["sha256"] == QUALIFIER_SHA256, "paired-build validator identity mismatch")
    module = types.ModuleType("retained_r47_input_validator")
    module.__file__ = str(QUALIFIER)
    exec(compile(raw, str(QUALIFIER), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module.check_inputs, pin(raw)


def run_process(command, directory, label, timeout, stdin_path=None):
    receipt_path = directory / (label + ".process.json")
    stdout_path, stderr_path = (directory / (label + suffix) for suffix in (".stdout.log", ".stderr.log"))
    receipt = {"command": command, "cwd": str(directory), "timeout_seconds": timeout,
               "stdin": None if stdin_path is None else {"path": str(stdin_path), **file_pin(stdin_path)},
               "started": False, "exit_code": None, "timed_out": False,
               "started_utc": datetime.now(timezone.utc).isoformat(), "status": "RUNNING"}
    save(receipt_path, receipt)
    start, process, input_stream = time.monotonic(), None, None
    try:
        with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
            if stdin_path is not None:
                input_stream = stdin_path.open("rb")
            process = subprocess.Popen(command, cwd=directory, stdin=input_stream or subprocess.DEVNULL,
                                       stdout=stdout, stderr=stderr, start_new_session=True)
            receipt.update(started=True, pid=process.pid)
            save(receipt_path, receipt)
            try:
                receipt["exit_code"] = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                receipt["timed_out"] = True
                os.killpg(process.pid, signal.SIGKILL)
                receipt["exit_code"] = process.wait()
    except BaseException as error:
        receipt.update(error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        if process is not None and process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
            receipt["exit_code"] = process.wait()
        if not isinstance(error, Exception):
            raise
    finally:
        if input_stream is not None:
            input_stream.close()
        receipt.update(elapsed_seconds=round(time.monotonic() - start, 6), finished_utc=datetime.now(timezone.utc).isoformat())
        receipt["stdout"] = {"path": stdout_path.name, **file_pin(stdout_path)} if stdout_path.exists() else None
        receipt["stderr"] = {"path": stderr_path.name, **file_pin(stderr_path)} if stderr_path.exists() else None
        receipt["status"] = "PASS" if (receipt["started"] and receipt["exit_code"] == 0
                                       and not receipt["timed_out"] and "error" not in receipt) else "FAIL"
        save(receipt_path, receipt)
    return receipt


def compare_module(arguments):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("plan", "reference", "actual", "comparator", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(arguments)
    plan, reference, actual = (decode(read(path)) for path in (args.plan, args.reference, args.actual))
    source = read(args.comparator, MODULE_PIN)
    module = types.ModuleType("frozen_comparison")
    exec(compile(source, str(args.comparator), "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.P = plan
    ids = [case["id"] for case in plan["cases"]]
    require(ids == [case["id"] for case in reference["cases"]]
            == [case["id"] for case in actual["cases"]], "same complete original case order")
    require(reference["backend"] == "torch" and reference["observed"] == len(ids), "complete original Torch reference")
    require(actual["backend"] == "native" and actual["native_imported_oracle_modules"] == [], "native execution without oracle imports")
    rows = []
    for expected, observed in zip(reference["cases"], actual["cases"]):
        differences, maximum, count = module.compare(expected.get("observation"), observed.get("observation"))
        complete = (observed["status"] == "PASS_OBSERVATION" and observed.get("audit") is True
                    and observed.get("owner", {}).get("only_descriptor_pages_remain") is True
                    and observed.get("replay", {}).get("all_wire_bytes_equal") is True)
        rows.append({"id": observed["id"], "passed": not differences and complete, "differences": differences,
                     "owner_and_fresh_replay": complete, "numerical_fields": count, "maximum_absolute_difference": maximum,
                     "runtime_errors": {key: observed[key] for key in ("stage", "error", "cleanup_error", "replay_error", "close_error") if key in observed}})
    report = {"cases": len(ids), "passed": sum(row["passed"] for row in rows), "rows": rows,
              "owner_and_fresh_replay": sum(row["owner_and_fresh_replay"] for row in rows),
              "numerical_fields": sum(row["numerical_fields"] for row in rows),
              "maximum_absolute_difference": max((row["maximum_absolute_difference"] for row in rows), default=0),
              "comparator": file_pin(args.comparator), "plan": file_pin(args.plan),
              "reference": file_pin(args.reference), "actual": file_pin(args.actual)}
    save(args.output, report)
    return 0 if report["passed"] == len(ids) else 1


def prepare_group(group, records, output, native_pin):
    name = group["group"]
    require(len(relative(name).parts) == 1, "simple group name required")
    directory = output / "groups" / name
    controls = directory / "controls"
    controls.mkdir(parents=True, exist_ok=False)
    logicals, original = {}, {}
    for field, filename in (("original_plan", "PLAN.json"), ("actual_worker", "worker.original.py"),
                            ("original_comparator", "compare.py")):
        logicals[field], original[field] = records.original(group[field])
        write_exact(controls / filename, original[field])
    plan = decode(original["original_plan"])
    require(len(plan["cases"]) == group["cases"], "complete original group plan required")
    if name == "messages42":
        reference_raw = records.extended(MESSAGES_REFERENCE)
        _, expected_raw = records.original(group["reference"])
        write_exact(controls / "EXPECTED.json", expected_raw)
        source = original["actual_worker"]
        old, new = b'P["native"]["sha256"]', repr(native_pin["sha256"]).encode()
        require(source.count(old) == 1 and new not in source, "one original messages native identity required")
        adapted = source.replace(old, new)
        inverse = adapted.replace(new, old)
        require(inverse == source, "messages worker inverse must be byte-exact")
        adaptation = {"original": pin(source), "adapted": pin(adapted), "inverse": pin(inverse),
                      "before": old.decode(), "after": new.decode(), "occurrences": 1,
                      "exact_inverse": True, "plan_changed": False}
        timeout = 240
        require(pin(original["original_comparator"]) == MESSAGES_COMPARATOR_PIN, "original messages comparison required")
    else:
        logicals["reference"], reference_raw = records.original(group["reference"])
        adapted, inverse, adaptation = relocate_worker(original["actual_worker"])
        helper_dir = controls / "helpers"
        helper_dir.mkdir()
        for filename, logical in HELPERS.items():
            write_exact(helper_dir / filename, records.get(logical))
        historical = group.get("worker_exact_adapter_inverse")
        if historical is not None:
            logicals["historical_worker_adapter"], historical_raw = records.original(historical)
            write_exact(controls / "HISTORICAL_WORKER_ADAPTER.json", historical_raw)
            adaptation["historical_worker_adapter"] = pin(historical_raw)
        timeout = group["authority"][group["capture_job"]]["resources"]["timeout_seconds"]
    require(type(timeout) is int and timeout > 0, "original capture timeout required")
    reference = decode(reference_raw)
    require(len(reference["cases"]) == group["cases"] and reference["backend"] == "torch", "complete original Torch population required")
    require([case["id"] for case in reference["cases"]] == [case["id"] for case in plan["cases"]], "original reference case order required")
    if reference.get("torch_git") is not None:
        require(reference["torch_git"] == TORCH_GIT, "original reference Torch git identity required")
    write_exact(controls / "REFERENCE.json", reference_raw)
    write_exact(controls / "worker.py", adapted)
    write_exact(controls / "worker.inverse.py", inverse)
    save(controls / "ADAPTATION.json", adaptation)
    pins = {path.relative_to(controls).as_posix(): file_pin(path) for path in controls.rglob("*") if path.is_file()}
    row = {"group": name, "cases": group["cases"], "status": "PREPARED", "controls": pins,
           "logical_records": logicals, "worker_adapter": adaptation, "worker_timeout_seconds": timeout,
           "plan_whole_byte_unchanged": True, "reference_reused_unchanged": True,
           "comparator_whole_byte_unchanged": True, "torch_executed": False, "reference_torch_git": TORCH_GIT,
           "comparator_entry": "original numerical module" if name in MODULE_GROUPS else
                               "original messages comparison block" if name == "messages42" else "original CLI"}
    save(directory / "GROUP.json", row)
    return directory, row


def comparison_counts(report):
    cases = report.get("cases")
    count = cases if type(cases) is int else report.get("count")
    if type(count) is not int:
        require(isinstance(cases, list), "comparison must report complete case cardinality")
        count = len(cases)
    require(type(report.get("passed")) is int, "comparison must report a passed count")
    require(not report.get("errors"), "comparison reported errors")
    if "status" in report:
        require(isinstance(report["status"], str) and report["status"].startswith("PASS"), "comparison did not pass")
    return count, report["passed"]


def archive_cases(directory, keep_raw=False):
    """Stream gzip traces and verify every member before removing duplicates."""
    actual = directory / "actual"
    if not actual.is_dir():
        return {"status": "NO_CASE_DIRECTORIES", "raw_case_directories_removed": False}
    case_directories = sorted(path for path in actual.iterdir() if path.is_dir())
    if not case_directories:
        return {"status": "NO_CASE_DIRECTORIES", "raw_case_directories_removed": False}
    manifest_path, archive_path = directory / "TRACE_ARCHIVE.json", directory / "actual-cases.tar.gz"
    temporary = directory / "actual-cases.tar.gz.writing"
    files, directories, sources = {}, [], []
    for case in case_directories:
        for path in (case, *sorted(case.rglob("*"))):
            nonsymlink(path)
            name = path.relative_to(actual).as_posix()
            relative(name)
            sources.append((name, path))
            if path.is_dir():
                directories.append(name)
            else:
                files[name] = file_pin(path)
    results = directory / "results"
    results.mkdir()
    retained_results = {}
    for case in case_directories:
        result = case / ("RESULT.json" if (case / "RESULT.json").is_file() else "REPORT.json")
        if result.is_file():
            name = case.name + ".json"
            raw = read(result, files[case.name + "/" + result.name])
            write_exact(results / name, raw)
            retained_results["results/" + name] = pin(raw)
    manifest = {"schema": "heptatorch.retained-case-trace-archive.r48.v1", "status": "PACKING",
                "archive_path": archive_path.name, "encoding": "tar+gzip", "original_root": "actual",
                "files": files, "directories": directories, "retained_case_results": retained_results,
                "case_directories": [path.name for path in case_directories],
                "raw_bytes": sum(value["bytes"] for value in files.values()),
                "all_members_verified": False, "raw_case_directories_removed": False}
    save(manifest_path, manifest)
    with temporary.open("xb") as stream:
        with gzip.GzipFile(fileobj=stream, mode="wb", compresslevel=3, mtime=0) as packed:
            with tarfile.open(fileobj=packed, mode="w|") as archive:
                for name, path in sources:
                    archive.add(path, arcname=name, recursive=False)
        stream.flush()
        os.fsync(stream.fileno())
    observed_files, observed_directories, names = {}, [], set()
    with tarfile.open(temporary, "r|gz") as archive:
        for member in archive:
            name = member.name
            relative(name)
            require(name not in names, "duplicate trace archive member")
            names.add(name)
            if member.isdir():
                require(name in directories, "unexpected archived directory")
                observed_directories.append(name)
            else:
                require(member.isfile() and name in files, "unexpected/nonregular archived file")
                require(member.size == files[name]["bytes"], "archived member size mismatch")
                with archive.extractfile(member) as stream:
                    observed_files[name] = stream_pin(stream)
                require(observed_files[name] == files[name], "archived member identity mismatch: " + name)
    require(observed_files == files and set(observed_directories) == set(directories), "trace archive membership mismatch")
    current_names = {path.relative_to(actual).as_posix() for case in case_directories for path in (case, *case.rglob("*"))}
    require(current_names == set(files) | set(directories), "raw trace membership changed during archival")
    require(all(file_pin(actual / name) == expected for name, expected in files.items()), "raw trace changed during archival")
    temporary.rename(archive_path)
    manifest.update(status="PASS_VERIFIED_ARCHIVE", archive=file_pin(archive_path), all_members_verified=True)
    save(manifest_path, manifest)
    if not keep_raw:
        for path in case_directories:
            shutil.rmtree(path)
        manifest["raw_case_directories_removed"] = True
        save(manifest_path, manifest)
    return {"status": "PASS", "path": archive_path.name, **manifest["archive"], "encoding": "tar+gzip",
            "manifest": {"path": manifest_path.name, **file_pin(manifest_path)}, "files": len(files),
            "case_directories": len(case_directories), "raw_bytes": manifest["raw_bytes"], "all_members_verified": True,
            "retained_case_results_directory": "results", "raw_case_directories_removed": not keep_raw}


def compare_messages(plan, reference, actual, source):
    require(pin(source) == MESSAGES_COMPARATOR_PIN, "original messages comparator required")
    start, end = source.index(b"import math\nerrors=[];"), source.index(b"traces=sorted(")
    block = source[start:end]
    ids = [case["id"] for case in plan["cases"]]
    require([case["id"] for case in reference["cases"]] == ids
            == [case["id"] for case in actual["cases"]], "messages case ID/order mismatch")
    require(reference["backend"] == "torch" and actual["backend"] == "native", "messages backend mismatch")
    namespace = {"reports": {"native": actual, "torch": reference}, "q": {"plan": plan}, "need": require}
    exec(compile(block, "retained_messages42_comparison", "exec", dont_inherit=True, optimize=0), namespace)
    return {"cases": len(ids), "passed": len(namespace["compared"]), "compared": namespace["compared"],
            "errors": namespace["errors"], "numerical_fields": namespace["checks"],
            "maximum_absolute_difference": namespace["max_abs"], "comparator_block": pin(block),
            "comparator_whole_byte_unchanged": True}


def finish_group(directory, row, keep_raw):
    try:
        row["controls_unchanged"] = all(file_pin(directory / "controls" / name) == expected
                                        for name, expected in row["controls"].items())
        require(row["controls_unchanged"], "original controls changed during execution")
        row["trace_archive"] = archive_cases(directory, keep_raw)
        require(row["trace_archive"]["status"] == "PASS", "complete original traces are required")
    except Exception as error:
        row.update(status="FAIL", archive_error=str(error), archive_traceback=traceback.format_exc())
    save(directory / "GROUP.json", row)
    print(json.dumps({key: row.get(key) for key in ("group", "status", "passed", "cases", "error")}), flush=True)
    return row


def run_messages_group(directory, row, assembly, native, native_pin, keep_raw):
    controls = directory / "controls"
    row["status"] = "RUNNING"
    save(directory / "GROUP.json", row)
    try:
        command = [sys.executable, "-I", "-S", "-B", str(controls / "worker.py"), "--backend", "native",
                   "--output", str(directory / "actual"), "--plan", str(controls / "PLAN.json"),
                   "--client14", str(assembly / "client14"), "--native", str(native)]
        row["worker"] = run_process(command, directory, "worker", row["worker_timeout_seconds"])
        plan = decode(read(controls / "PLAN.json"))
        actual_raw = read(directory / "actual/REPORT.json")
        row["actual_report"] = pin(actual_raw)
        result = compare_messages(plan, decode(read(controls / "REFERENCE.json")), decode(actual_raw), read(controls / "compare.py"))
        replays = []
        for case in plan["cases"]:
            trace = directory / "actual" / case["id"] / "trace"
            request, expected = read(trace / "requests.frames.bin"), read(trace / "responses.frames.bin")
            replay = {"case": case["id"], "request": pin(request), "expected_response": pin(expected)}
            replay_dir = trace.parent / "fresh-replay"
            replay_dir.mkdir()
            try:
                process = subprocess.run([str(native)], input=request, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                         timeout=120, env={"PATH": ""})
                write_exact(replay_dir / "stdout.bin", process.stdout)
                write_exact(replay_dir / "stderr.bin", process.stderr)
                replay.update(exit_code=process.returncode, stdout=pin(process.stdout), stderr=pin(process.stderr),
                              stdout_EOF=True, stderr_EOF=True,
                              passed=process.returncode == 0 and not process.stderr and process.stdout == expected)
                if not replay["passed"]:
                    result["errors"].append({"case": case["id"], "replay_error": "complete fresh native wire replay mismatch"})
            except Exception as error:
                replay.update(passed=False, error=str(error))
                result["errors"].append({"case": case["id"], "replay_error": str(error)})
            replays.append(replay)
        save(directory / "REPLAYS.json", replays)
        result.update(fresh_native_wire_replays=sum(item["passed"] for item in replays), torch_executed=False)
        save(directory / "COMPARISON.json", result)
        row.update(comparison_report=file_pin(directory / "COMPARISON.json"), passed=result["passed"], compared_cases=result["cases"])
        row["status"] = "PASS" if (row["worker"]["status"] == "PASS" and result["passed"] == row["cases"]
                                    and not result["errors"] and result["fresh_native_wire_replays"] == row["cases"]) else "FAIL"
    except Exception as error:
        row.update(status="FAIL", error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    return finish_group(directory, row, keep_raw)


def run_group(directory, row, assembly, native, native_pin, keep_raw=False):
    if row["group"] == "messages42":
        return run_messages_group(directory, row, assembly, native, native_pin, keep_raw)
    row["status"] = "RUNNING"
    save(directory / "GROUP.json", row)
    controls = directory / "controls"
    try:
        command = [sys.executable, "-I", "-S", "-B", str(controls / "worker.py"), "--backend", "native",
                   "--output", str(directory / "actual"), "--client", str(assembly / "client14"),
                   "--expected", native_pin["sha256"]]
        stdin_path = None
        if row["group"] in STDIN_GROUPS:
            command.extend(("--image", str(native)))
            stdin_path = controls / "PLAN.json"
        else:
            command.extend(("--native", str(native), "--plan", str(controls / "PLAN.json")))
        row["worker"] = run_process(command, directory, "worker", row["worker_timeout_seconds"], stdin_path)
        actual_path = directory / "actual/REPORT.json"
        row["actual_report"] = file_pin(actual_path)
        command = [sys.executable, "-I", "-S", "-B"]
        if row["group"] in MODULE_GROUPS:
            command.extend((str(Path(__file__).absolute()), "compare-module", "--comparator", str(controls / "compare.py")))
        else:
            command.append(str(controls / "compare.py"))
        command.extend(("--plan", str(controls / "PLAN.json"), "--reference", str(controls / "REFERENCE.json"),
                        "--actual", str(actual_path), "--output", str(directory / "COMPARISON.json")))
        row["comparison_process"] = run_process(command, directory, "compare", 300)
        comparison_raw = read(directory / "COMPARISON.json")
        row["comparison_report"] = pin(comparison_raw)
        count, passed = comparison_counts(decode(comparison_raw))
        row.update(compared_cases=count, passed=passed)
        row["status"] = "PASS" if (row["worker"]["status"] == row["comparison_process"]["status"] == "PASS"
                                    and count == passed == row["cases"]) else "FAIL"
    except Exception as error:
        row.update(status="FAIL", error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
    return finish_group(directory, row, keep_raw)


def main(arguments=None):
    """The recovery entry delegates whole-group coordination to the R48 binder."""
    import importlib.util
    path = Path(__file__).absolute().with_name("regression_r48.py")
    spec = importlib.util.spec_from_file_location("current_regression_coordinator", path)
    coordinator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(coordinator)
    return coordinator.main(arguments)


if __name__ == "__main__":
    raise SystemExit(compare_module(sys.argv[2:]) if sys.argv[1:2] == ["compare-module"] else main())
