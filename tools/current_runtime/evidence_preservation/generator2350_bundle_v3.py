#!/usr/bin/env python3
"""Capture complete Generator2350 originals and every input bound by current full readers."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import tarfile
import traceback

SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
IMAGE = "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
CUSTODIAN = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
NAME = "HeptaTorch_Generator2350_Original131_Complete_20261216"

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def signature(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "canonical single-link original input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(signature(before) == signature(after) and len(raw) == before.st_size,
         "whole original remained stable: " + str(path))
    return raw, stat.S_IMODE(before.st_mode)

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o600)

def pin(raw, mode=None):
    result = dict(bytes=len(raw), sha256=sha(raw))
    if mode is not None:
        result["mode"] = mode
    return result

def files(root):
    result = set()
    for path in sorted(root.rglob("*")):
        value = path.lstat()
        need(not stat.S_ISLNK(value.st_mode), "no unbound evidence symlink")
        if stat.S_ISDIR(value.st_mode):
            continue
        need(stat.S_ISREG(value.st_mode), "ordinary complete evidence population")
        result.add(path)
    return result

def references(value):
    """Only the explicit current complete reader maps bind current executable inputs.

    Historical reports are retained as original bytes. Their embedded old-machine
    paths do not become current input assertions by recursively parsing their JSON.
    """
    result = {}
    need(isinstance(value, dict), "whole explicit current reader report")
    for label in ("inputs", "reports"):
        rows = value.get(label)
        if rows is None:
            continue
        need(isinstance(rows, dict), "entire direct reader input map")
        for name, row in rows.items():
            need(isinstance(name, str) and name.startswith("/") and isinstance(row, dict)
                 and "bytes" in row and "sha256" in row, "complete original reader input declaration")
            expected = {key: row[key] for key in ("bytes", "sha256", "mode") if key in row}
            need(type(expected["bytes"]) is int and expected["bytes"] >= 0
                 and isinstance(expected["sha256"], str) and len(expected["sha256"]) == 64,
                 "complete declared current bound file identity")
            prior = result.setdefault(name, expected)
            need(all(prior[k] == expected[k] for k in prior.keys() & expected.keys()),
                 "same exact declaration for every repeated current input")
            prior.update(expected)
    need(result, "nonempty whole current reader binding map")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    config_raw, config_mode = read(args.config.resolve(strict=True))
    config = json.loads(config_raw)
    need(set(config) == {"source_root", "records", "independent", "saved", "build_recheck",
                        "private_prefix", "copied_manifest", "output", "previous_failure", "previous_source",
                        "previous_config", "previous_custody", "previous_receipts"}, "explicit complete archive config")
    paths = {key: Path(value).resolve(strict=True) for key, value in config.items() if key != "output"}
    output = Path(config["output"]).absolute()
    roots = {key: paths[key] for key in ("source_root", "records", "independent", "saved", "private_prefix",
                                             "previous_custody", "previous_receipts")}
    need(not output.exists() and all(not output.is_relative_to(p) and not p.is_relative_to(output)
         for p in roots.values()), "fresh evidence archive outside every original tree")
    output.mkdir(parents=True, exist_ok=False)
    cache = output / "cas-cache"
    cache.mkdir()
    state = dict(status="RUNNING", source_sha256=SOURCE, native_sha256=IMAGE,
                 archive_saved_to_Git=False, Library_saved=False)
    try:
        top = json.loads(read(paths["records"] / "report.json")[0])
        independent = json.loads(read(paths["independent"] / "report.json")[0])
        saved = json.loads(read(paths["saved"] / "actual-v1/report.json")[0])
        need(top["status"] == "PASS_WRITE_VIEWS2350_ORIGINAL_GENERATOR131" and top["native_qualified"]
             and independent["status"] == "PASS_COMPLETE_ORIGINAL131_INDEPENDENT_PURE_READBACK"
             and independent["complete_original_files"] == 49487
             and independent["complete_original_bytes"] == 394218450
             and saved["status"] == "PASS_ORIGINAL131_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN",
             "all exact complete original numerical and replay results")
        need(top["source_sha256"] == independent["source_sha256"] == saved["source_sha256"] == SOURCE
             and top["native_sha256"] == independent["native_sha256"] == saved["native_sha256"] == IMAGE
             and top["counts"] == independent["counts"] == saved["counts"]
             and top["counts"]["cases"] == 131, "same exact native subject and whole case population")
        original_pure_path = paths["records"] / "pure-readback.json"
        pure = json.loads(read(original_pure_path)[0])
        build = json.loads(read(paths["build_recheck"])[0])
        need(pure["status"] == "PASS_COMPLETE_ORIGINAL131_PURE_READBACK"
             and set(pure["inputs"]) == set(pure["after"]) and all(v is True for v in pure["after"].values())
             and len(pure["inputs"]) == 42703
             and pure["counts"] == top["counts"], "whole unchanged original full131 reader map")
        need(set(saved["inputs"]) == set(saved["all_inputs_unchanged"])
             and all(v is True for v in saved["all_inputs_unchanged"].values())
             and len(saved["inputs"]) == 42711,
             "whole full131 replay and correct Saved reader map")
        need(build["status"] == "PASS_COMPLETE_TRIANGLE_WRITE_WITH_VIEWS_BUILD_RECORD_RECHECK"
             and build["source_sha256"] == SOURCE and build["native_sha256"] == IMAGE
             and len(build["inputs"]) == 355 and len(build["reports"]) == 9,
             "whole actual shared2350 complete construction reader")
        qualification_maps = {
            str(original_pure_path): references(pure),
            str(paths["saved"] / "actual-v1/report.json"): references(saved),
            str(paths["build_recheck"]): references(build),
        }
        failure = json.loads(read(paths["previous_failure"])[0])
        need(failure["status"] == "FAIL_COMPLETE_ARCHIVE_CAPTURE"
             and "FileNotFoundError" in failure["error"], "previous archive attempt remains failed")
        repository = paths["source_root"] / "repository"
        supervisor_path = repository / "tests/current_runtime_process.py"
        supervisor_raw = read(supervisor_path)[0]
        need(sha(supervisor_raw) == SUPERVISOR, "whole original durable process supervisor")
        spec = importlib.util.spec_from_file_location("generator2350_archive_original_supervisor", supervisor_path)
        supervisor = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(supervisor)
        custodian = repository / "tests/rankn_float_copysign_v1/reference_environment.py"
        need(sha(read(custodian)[0]) == CUSTODIAN, "whole original private installation custodian")
        prefix = paths["private_prefix"]
        command = ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1",
                   "MKL_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1", str(prefix / "bin/python3.12"), "-I", "-B"]
        expected_private = json.loads(read(paths["records"] / "installation-before.json")[0])
        need(expected_private == json.loads(read(paths["records"] / "installation-after.json")[0]),
             "original full before and after custody identical")
        processes = []
        def custody(label):
            destination = output / "capture" / label
            destination.mkdir(parents=True, exist_ok=False)
            report_path = output / "capture" / (label + ".json")
            argv = command + [str(custodian), "--prefix", str(prefix), "--wheel",
                str(prefix / "pytorch-reference-wheel.whl"), "--copied-manifest",
                str(paths["copied_manifest"]), "--output", str(report_path)]
            receipt = supervisor.execute(argv, destination, 900, cwd=repository)
            need(receipt["started"] and receipt["exit_code"] == 0 and receipt["stdout_EOF"]
                 and receipt["stderr_EOF"] and not receipt.get("timed_out") and not receipt.get("execution_error")
                 and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
                 and not receipt["running_descendants_after_cleanup"]
                 and read(destination / "runner.stderr")[0] == b"", "complete original custody process")
            value = json.loads(read(report_path)[0])
            need(value == expected_private, "every original private installation byte still equals actual131 custody")
            processes.append(dict(label=label, report=str(report_path), **pin(read(report_path)[0]),
                receipt=str(destination / "runner.json")))
        source_rows = {}
        objects = {}
        queue = []
        queued = set()
        bound = {}
        origins = {}
        def enqueue(path, origin, expected=None):
            path = Path(path).absolute()
            need("private-transfer" not in path.name and ".git" not in path.parts,
                 "transfer authorizations and Git credentials are outside qualified source inputs")
            key = str(path)
            origins.setdefault(key, set()).add(origin)
            if expected is not None:
                previous = bound.setdefault(key, dict(expected))
                need(all(previous[k] == expected[k] for k in previous.keys() & expected.keys()),
                     "all exact repeated bound identities agree")
                previous.update(expected)
                if key in source_rows:
                    need(all(source_rows[key][k] == v for k, v in expected.items()),
                         "late bound declaration matches entire captured source")
            if key not in queued:
                queued.add(key)
                queue.append(path)
        root_before = {}
        def process_queue():
            while queue:
                path = queue.pop()
                raw, mode = read(path)
                identity = pin(raw, mode)
                key = str(path)
                if key in bound:
                    need(all(identity[k] == v for k, v in bound[key].items()),
                         "every complete bound input matches its actual reader")
                digest = identity["sha256"]
                target = cache / digest
                if digest not in objects:
                    write(target, raw)
                    need(read(target)[0] == raw, "complete retained CAS bytes")
                    objects[digest] = dict(path=str(target), bytes=len(raw), sha256=digest)
                else:
                    need(objects[digest]["bytes"] == len(raw), "same complete object size")
                source_rows[key] = dict(original_path=key, object="objects/" + digest, **identity)
                if key in qualification_maps:
                    for dependency, expected in qualification_maps[key].items():
                        enqueue(Path(dependency), "whole current reader input map: " + key, expected)
        with (prefix / "strict-oracle.lock").open("r+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            custody("private-before-capture")
            for label, root in roots.items():
                population = files(root)
                root_before[label] = sorted(str(p) for p in population)
                for path in population:
                    enqueue(path, "complete root: " + label)
            for path in (paths["build_recheck"], paths["copied_manifest"], args.config.resolve(strict=True),
                         Path(__file__).resolve(strict=True), Path(__file__).with_name("scope-source-inverse.json").resolve(strict=True),
                         paths["previous_failure"],
                         paths["previous_source"], paths["previous_config"]):
                enqueue(path, "explicit full construction or archive source")
            process_queue()
            custody("private-after-capture")
            for path in files(output / "capture"):
                enqueue(path, "complete archive custody process")
            process_queue()
            for label, root in roots.items():
                need(sorted(str(p) for p in files(root)) == root_before[label],
                     "all original paths remain present without additions")
            for key, row in source_rows.items():
                raw, mode = read(Path(key))
                need(pin(raw, mode) == {k: row[k] for k in ("bytes", "sha256", "mode")},
                     "every full original source and bound input remains unchanged")
        rows = [dict(row, origins=sorted(origins[key])) for key, row in sorted(source_rows.items())]
        inventory = dict(schema="heptatorch.generator2350.original131.complete-cas.v2",
            source_sha256=SOURCE, native_sha256=IMAGE, counts=top["counts"],
            native_original_files=49487, native_original_bytes=394218450,
            input_roots={key: str(value) for key, value in roots.items()},
            complete_root_populations=root_before, files=rows, whole_declared_input_maps=bound,
            source_file_count=len(rows), source_logical_bytes=sum(row["bytes"] for row in rows),
            unique_objects=len(objects), unique_object_bytes=sum(row["bytes"] for row in objects.values()),
            all_original_roots_and_current_reader_input_maps_closed=True,
            complete_current_reader_binding_reports={key: pin(read(Path(key))[0])
                for key in qualification_maps},
            historical_report_bytes_preserved_without_rewriting=True,
            historical_embedded_path_census_reexecuted=False,
            earlier_overbroad_recursive_archive_failure_preserved=True,
            complete_private_installation_captured=True,
            private_before_and_after_capture_equal_actual131=True, private_custody_processes=processes,
            corrected_saved_domain=saved["corrected_domain"],
            no_native_or_reference_numerical_reexecution_by_archiver=True,
            independent_CI_qualified=False, full_pytorch_rewrite_complete=False)
        inventory_raw = encoded(inventory)
        archive = output / (NAME + ".tar.gz")
        with archive.open("xb") as stream:
            with gzip.GzipFile(fileobj=stream, mode="wb", compresslevel=6, mtime=0) as compressed:
                with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT) as tar:
                    def add(name, raw):
                        member = tarfile.TarInfo(name)
                        member.size = len(raw)
                        member.mode = 0o600
                        member.mtime = 0
                        tar.addfile(member, io.BytesIO(raw))
                    add("inventory.json", inventory_raw)
                    for digest, row in sorted(objects.items()):
                        raw, mode = read(Path(row["path"]))
                        need(len(raw) == row["bytes"] and sha(raw) == digest, "all exact cached object bytes")
                        add("objects/" + digest, raw)
        seen = set()
        ledger = []
        with archive.open("rb") as stream:
            with gzip.GzipFile(fileobj=stream, mode="rb") as compressed:
                with tarfile.open(fileobj=compressed, mode="r|") as tar:
                    for member in tar:
                        need(member.isfile() and member.name not in seen, "unique regular archive member")
                        seen.add(member.name)
                        digest = hashlib.sha256()
                        length = 0
                        payload = tar.extractfile(member)
                        while True:
                            block = payload.read(1048576)
                            if not block:
                                break
                            digest.update(block)
                            length += len(block)
                        actual = digest.hexdigest()
                        need(length == member.size, "complete member bytes and EOF")
                        if member.name == "inventory.json":
                            need(length == len(inventory_raw) and actual == sha(inventory_raw), "exact complete inventory")
                        else:
                            need(member.name == "objects/" + actual and actual in objects
                                 and length == objects[actual]["bytes"], "whole content-addressed member")
                        ledger.append(dict(name=member.name, bytes=length, sha256=actual))
                while True:
                    tail = compressed.read(1048576)
                    if not tail:
                        break
                    need(not any(tail), "only original zero TAR record padding after complete members")
        need(seen == {"inventory.json"} | {"objects/" + value for value in objects},
             "every and only complete CAS object read back")
        archive_raw, archive_mode = read(archive)
        readback = dict(status="PASS_ALL_GENERATOR131_ARCHIVE_MEMBERS_AND_INPUTS",
            gzip_complete_CRC_and_EOF_verified=True, complete_members=ledger,
            complete_member_count=len(ledger), all_original_inputs_rechecked=True,
            complete_current_reader_bound_input_maps_closed=True)
        write(output / "complete-readback.json", encoded(readback))
        manifest = dict(schema=inventory["schema"], status="PASS_COMPLETE_GENERATOR2350_ORIGINAL131_ARCHIVE",
            source_sha256=SOURCE, native_sha256=IMAGE, counts=top["counts"],
            source_file_count=len(rows), source_logical_bytes=inventory["source_logical_bytes"],
            unique_objects=len(objects), unique_object_bytes=inventory["unique_object_bytes"],
            embedded_inventory=pin(inventory_raw),
            archive=dict(file_name=archive.name, **pin(archive_raw, archive_mode)),
            complete_readback=dict(path=str(output / "complete-readback.json"), **pin(encoded(readback))),
            private_installation_and_all_current_reader_inputs_captured=True,
            historical_embedded_path_census_reexecuted=False,
            complete_current_reader_reports=len(qualification_maps),
            current_bound_input_files=len(bound),
            earlier_archive_attempt_retained_as_failed=True,
            all_original_processes_and_source_records_retained=True,
            independent_CI_qualified=False, full_pytorch_rewrite_complete=False,
            archive_saved_to_Git=False, Library_saved=False)
        write(output / (NAME + ".manifest.json"), encoded(manifest))
        print(json.dumps(manifest, sort_keys=True), flush=True)
        return 0
    except BaseException:
        state.update(status="FAIL_COMPLETE_ARCHIVE_CAPTURE", error=traceback.format_exc())
        write(output / "failure.json", encoded(state))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
