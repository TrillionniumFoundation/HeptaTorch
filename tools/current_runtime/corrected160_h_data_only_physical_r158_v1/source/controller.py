"""Prepare one fresh, data-only replay of complete corrected160 artifacts.

All eight existing reader modules are immutable. This controller only copies,
decompresses, and reads captured data, then calls the unchanged physical reader.
It never starts native code, Torch, an observer, or a current installation scan.
"""
import argparse
import ast
import collections
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import runpy
import stat
import sys
import tarfile
import traceback
import zlib

ROOT = Path("/data/heptatorch-owner-corrected160-physical-r158-v1")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
BLOCK = 1048576
EXPECTED_STATUS = "PASS_SINGLE_LINEAR160_COMPLETE_ARCHIVE_PHYSICAL_OWNER_AND_FIXED_REFERENCE_JOIN"


def need(ok, why):
    if not ok:
        raise ValueError(why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def unique(items):
    value = {}
    for key, item in items:
        need(key not in value, "unique JSON keys")
        value[key] = item
    return value


def reject_constant(value):
    raise ValueError("nonfinite JSON constant: " + value)


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_int=int, parse_float=Decimal, parse_constant=reject_constant)


def encode(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def valid_pin(value):
    need(type(value) is dict and set(value) == {"bytes", "sha256"}
         and type(value["bytes"]) is int and value["bytes"] >= 0
         and type(value["sha256"]) is str
         and re.fullmatch("[0-9a-f]{64}", value["sha256"]), "whole file pin schema")


def relative(name):
    need(type(name) is str and name and not name.startswith("/"), "relative file name")
    value = PurePosixPath(name)
    need(str(value) == name and all(x not in ("", ".", "..") for x in value.parts),
         "canonical relative file name")
    return name


def identity(value):
    return {key: getattr(value, key) for key in FIELDS}


def checked_open(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "regular single-link file: " + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    stream = os.fdopen(fd, "rb")
    try:
        need(identity(os.fstat(stream.fileno())) == identity(before),
             "same exact opened file: " + str(path))
    except BaseException:
        stream.close()
        raise
    return stream, before


def check_end(path, stream, before):
    need(identity(os.fstat(stream.fileno())) == identity(before)
         and identity(Path(path).lstat()) == identity(before),
         "whole file identity stable: " + str(path))


def read(path, expected):
    valid_pin(expected)
    stream, before = checked_open(path)
    try:
        need(before.st_size == expected["bytes"], "fixed whole file extent: " + str(path))
        raw = stream.read(expected["bytes"] + 1)
        check_end(path, stream, before)
        need(pin(raw) == expected, "complete pinned bytes: " + str(path))
        return raw
    finally:
        stream.close()


def hash_file(path, expected):
    valid_pin(expected)
    stream, before = checked_open(path)
    try:
        need(before.st_size == expected["bytes"], "fixed streamed whole file extent: " + str(path))
        size = 0
        digest = hashlib.sha256()
        while True:
            block = stream.read(BLOCK)
            if not block:
                break
            size += len(block)
            need(size <= expected["bytes"], "stream stays inside full expected file")
            digest.update(block)
        check_end(path, stream, before)
        need(dict(bytes=size, sha256=digest.hexdigest()) == expected,
             "complete streamed pinned bytes: " + str(path))
        return dict(pin=expected, identity=identity(before))
    finally:
        stream.close()


def make_parent(root, name):
    relative(name)
    directory = root
    for component in PurePosixPath(name).parts[:-1]:
        directory = directory / component
        if directory.exists():
            need(stat.S_ISDIR(directory.lstat().st_mode), "real fresh output parent")
        else:
            directory.mkdir(mode=0o700)
    return root / name


def write_new(path, raw, mode=0o600):
    path = Path(path)
    need(type(mode) is int and 0 <= mode <= 0o777, "ordinary exact file mode")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fchmod(stream.fileno(), mode)
    need(read(path, pin(raw)) == raw and stat.S_IMODE(path.lstat().st_mode) == mode,
         "complete new file bytes and mode reread")


def inflate(source, destination, packed_pin, raw_pin):
    packed = read(source, packed_pin)
    valid_pin(raw_pin)
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    digest = hashlib.sha256()
    size = 0
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as output:
        pending = packed
        while True:
            previous = len(pending)
            fragment = decoder.decompress(pending, BLOCK)
            pending = decoder.unconsumed_tail
            size += len(fragment)
            need(size <= raw_pin["bytes"], "decompressed data within exact full extent")
            digest.update(fragment)
            output.write(fragment)
            if decoder.eof:
                break
            need(fragment or len(pending) < previous, "gzip decoder makes progress to EOF")
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
             "one whole gzip member, CRC, exact compressed EOF")
        tail = decoder.flush()
        size += len(tail)
        need(size <= raw_pin["bytes"], "gzip flush within exact full extent")
        digest.update(tail)
        output.write(tail)
        output.flush()
    need(dict(bytes=size, sha256=digest.hexdigest()) == raw_pin,
         "entire exact decompressed bytes and SHA256")
    hash_file(destination, raw_pin)
    need(read(source, packed_pin) == packed, "whole original compressed input reread")
    return dict(compressed=packed_pin, uncompressed=raw_pin, whole_EOF_checked=True)


def census(root):
    result = []
    need(stat.S_ISDIR(root.lstat().st_mode), "real restored artifact root")
    for base, directories, names in os.walk(root, followlinks=False):
        for name in directories:
            need(stat.S_ISDIR((Path(base) / name).lstat().st_mode),
                 "no symbolic restored directory")
        for name in names:
            path = Path(base) / name
            need(stat.S_ISREG(path.lstat().st_mode) and path.lstat().st_nlink == 1,
                 "only regular single-link restored files")
            result.append(relative(path.relative_to(root).as_posix()))
    return sorted(result)


def restore_tar(raw_path, artifacts, manifest, expected_raw):
    need(not artifacts.exists(), "fresh full artifact destination")
    artifacts.mkdir(mode=0o700)
    need(manifest["schema"] == "heptatorch.singlelinear160.complete-existing-artifact-manifest.r156.v1"
         and manifest["artifact_files"] == len(manifest["files"]) == 11348
         and manifest["artifact_bytes"] == 413211294
         and manifest["unique_owner_files"] == len(manifest["owners"]) == 3452
         and manifest["logical_owner_bytes"] == 2238272448,
         "complete original manifest population")
    expected = manifest["files"]
    for name, row in expected.items():
        relative(name)
        need(type(row) is dict and set(row) == {"bytes", "sha256", "mode"},
             "complete original artifact row")
        valid_pin({key: row[key] for key in ("bytes", "sha256")})
        need(type(row["mode"]) is int and 0 <= row["mode"] <= 0o777,
             "ordinary exact original artifact mode")
    need(sum(row["bytes"] for row in expected.values()) == 413211294,
         "entire exact artifact byte denominator")
    restored = {}
    raw_stream, before = checked_open(raw_path)
    try:
        need(before.st_size == expected_raw["bytes"], "whole raw tar extent")
        with tarfile.open(fileobj=raw_stream, mode="r:") as archive:
            last_end = 0
            for member in archive:
                name = relative(member.name)
                need(member.isfile() and name in expected and name not in restored
                     and not member.linkname, "unique expected regular tar member")
                row = expected[name]
                need(member.size == row["bytes"] and member.mode == row["mode"],
                     "entire tar member declared extent and original mode")
                source = archive.extractfile(member)
                need(source is not None, "complete regular member source")
                target = make_parent(artifacts, name)
                fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                size = 0
                digest = hashlib.sha256()
                with source, os.fdopen(fd, "wb") as output:
                    while True:
                        block = source.read(BLOCK)
                        if not block:
                            break
                        size += len(block)
                        need(size <= row["bytes"], "full member exact extent bound")
                        digest.update(block)
                        output.write(block)
                    output.flush()
                    os.fchmod(output.fileno(), row["mode"])
                actual = dict(bytes=size, sha256=digest.hexdigest(),
                              mode=stat.S_IMODE(target.lstat().st_mode))
                need(actual == row, "whole restored member bytes and mode")
                hash_file(target, {key: row[key] for key in ("bytes", "sha256")})
                restored[name] = actual
                last_end = (member.offset_data + member.size + 511) // 512 * 512
            raw_stream.seek(last_end)
            terminal_bytes = 0
            while True:
                block = raw_stream.read(BLOCK)
                if not block:
                    break
                terminal_bytes += len(block)
                need(not any(block), "only complete zero-filled tar terminal blocks")
            need(terminal_bytes > 0 and restored == expected,
                 "all complete original regular members and terminal blocks")
        check_end(raw_path, raw_stream, before)
    finally:
        raw_stream.close()
    hash_file(raw_path, expected_raw)
    need(census(artifacts) == sorted(expected), "all restored files and no extras")
    return dict(files=len(restored), bytes=sum(row["bytes"] for row in restored.values()),
                all_original_file_modes_preserved=True, complete_raw_tar=expected_raw,
                terminal_zero_bytes=terminal_bytes,
                directory_mode_provenance_claimed=False)


def same_complete_files(left, right, expected):
    a, sa = checked_open(left)
    b, sb = checked_open(right)
    try:
        need(sa.st_size == sb.st_size == expected["bytes"], "both complete custody extents")
        digest = hashlib.sha256()
        size = 0
        while True:
            x, y = a.read(BLOCK), b.read(BLOCK)
            need(x == y, "every byte of original before/after custody equal")
            if not x:
                break
            digest.update(x)
            size += len(x)
        check_end(left, a, sa)
        check_end(right, b, sb)
        need(dict(bytes=size, sha256=digest.hexdigest()) == expected,
             "entire original custody pair exact full pin")
    finally:
        a.close()
        b.close()
    return dict(complete_bytes=expected["bytes"], sha256=expected["sha256"],
                complete_before_and_after_bytes_equal=True,
                current_private_installation_scanned=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    config_path = args.config
    config_start = config_path.read_bytes()
    need(sha(config_start) == args.sha256, "complete controller config SHA256")
    config_pin = pin(config_start)
    need(read(config_path, config_pin) == config_start, "whole stable controller config")
    config = parse(config_start)
    need(config["schema"] == "heptatorch.corrected160.frozen-data-only-physical-controller.r158.v1"
         and config["root"] == str(ROOT), "exact isolated controller namespace")
    need(config_path == ROOT / "source/controller-config.json"
         and Path(__file__).resolve() == ROOT / "source/controller.py",
         "exact complete controller and config paths")
    source = ROOT / "source"
    frozen = config["frozen_files"]
    need(type(frozen) is dict and "controller.py" in frozen
         and "reader-config.json" in frozen and len(frozen) >= 16,
         "complete immutable controller, reader and basis closure")
    source_raw = {}
    for name, expected in sorted(frozen.items()):
        relative(name)
        source_raw[name] = read(source / name, expected)
        if name.endswith(".py"):
            ast.parse(source_raw[name], filename=name)
    work = ROOT / "work"
    need(not work.exists(), "single new immutable-data invocation")
    work.mkdir(mode=0o700)
    attempted = collections.Counter()
    def audit(event, values):
        if (event.startswith("socket.") or event.startswith("subprocess.")
                or event in ("os.system", "os.fork", "os.forkpty", "os.posix_spawn",
                             "os.posix_spawnp", "os.exec", "pty.spawn")):
            attempted[event] += 1
            raise RuntimeError("independent data-only join forbids processes and network")
        if event == "import" and values and str(values[0]).split(".")[0] == "torch":
            attempted["torch_import"] += 1
            raise RuntimeError("independent data-only join forbids Torch import")
    sys.addaudithook(audit)
    progress = dict(status="PREPARING_FROZEN_COMPLETE_DATA_ONLY_JOIN",
                    controller_config=config_pin, frozen_source_files=frozen,
                    original_workloads_restarted=False)
    try:
        old_runtime_raw = read(config["runtime_config"]["path"], config["runtime_config"]["pin"])
        need(old_runtime_raw == source_raw["basis/runtime-config.json"],
             "complete actual original runtime configuration equals frozen capsule bytes")
        old_runtime = parse(old_runtime_raw)
        old_outer = read(config["outer"]["path"], config["outer"]["pin"])
        need(old_outer == source_raw["basis/runtime-outer.json"],
             "complete actual original outer report equals frozen original bytes")
        archive_report = parse(source_raw["basis/archive-report.json"])
        need(archive_report["status"] == "PASS_COMPLETE_EXISTING160_ARTIFACTS_AND_LOSSLESS_GZIP_ONLY"
             and archive_report["original_runtime_job"] == "1a28a90fd62-774e-624e"
             and archive_report["archive"] == config["archive"]["pin"]
             and archive_report["uncompressed_tar"] == config["raw_tar"]
             and archive_report["compressed_reports"] == config["compressed_reports"],
             "whole original completed archive facts")
        need(config["archive"]["path"] == archive_report["output_root"] + "/complete-runtime.tar.gz"
             and config["outer"]["path"] == archive_report["original_root"] + "/report.json"
             and config["runtime_config"]["path"] == archive_report["original_root"] + "/probe/runtime-config.json",
             "exact existing captured archive and runtime paths")
        admission = parse(source_raw["basis/reader-source-admission.json"])
        need(admission["status"] == "PASS_CORRECTED160_COMPLETE_PHYSICAL_READER_SOURCE_ADMISSION"
             and admission["physical_data_join_executed"] is False
             and all(admission["input_pins"][name] == expected
                     for name, expected in frozen.items() if name.startswith("reader/")),
             "byte-identical modules from the actual original source admission; no new data result inferred")
        need(old_runtime["reference_root"] == config["reference_root"]
             and old_runtime["reference_files"] == config["reference_files"]
             and len(config["reference_files"]) == 11,
             "all eleven actual original reference bindings retained")
        before = {}
        for name, expected in sorted(config["reference_files"].items()):
            relative(name)
            before[name] = hash_file(Path(config["reference_root"]) / name, expected)
        custody = same_complete_files(
            Path(config["reference_root"]) / "actual/complete-private-before.json",
            Path(config["reference_root"]) / "actual/complete-private-after.json",
            config["reference_files"]["actual/complete-private-before.json"])
        reports = work / "reports"
        reports.mkdir(mode=0o700)
        decompression = {}
        for name in ("manifest", "native", "pure"):
            row = config["compressed_reports"][name]
            decompression[name] = inflate(row["path"], reports / (name + ".json"),
                                           row["gzip"], row["raw"])
        manifest = parse(read(reports / "manifest.json",
                              config["compressed_reports"]["manifest"]["raw"]))
        raw_tar = work / "complete-runtime.tar"
        decompression["archive"] = inflate(config["archive"]["path"], raw_tar,
                                           config["archive"]["pin"], config["raw_tar"])
        artifacts = work / "artifacts"
        restored = restore_tar(raw_tar, artifacts, manifest, config["raw_tar"])
        progress.update(status="PASS_COMPLETE_DATA_ONLY_EXTRACTION_BEFORE_ORIGINAL_READER",
                        decompression=decompression, restoration=restored,
                        reference_records_before=before, custody=custody)
        write_new(work / "pre-reader.json", encode(progress))
        raw_tar.unlink()
        reader_config_raw = source_raw["reader-config.json"]
        reader_config = parse(reader_config_raw)
        need(reader_config["artifacts"] == str(artifacts)
             and reader_config["reports"] == str(reports)
             and reader_config["output"] == str(work / "physical-readback"),
             "unchanged original reader bound to exact restored paths")
        need(reader_config["code"] == {
                 name.removeprefix("reader/"): expected
                 for name, expected in frozen.items() if name.startswith("reader/")},
             "all eight unchanged original reader modules bound")
        need(len(reader_config["code"]) == 8, "complete original eight-module reader")
        expected_reader_inputs = {
            "original_protocol": dict(path=str(source / "basis/original_protocol.py"),
                                      pin=frozen["basis/original_protocol.py"]),
            "original_refusal_engine": dict(path=str(source / "basis/original_refusal_engine.py"),
                                            pin=frozen["basis/original_refusal_engine.py"]),
            "manifest": dict(path=str(reports / "manifest.json"),
                             pin=config["compressed_reports"]["manifest"]["raw"]),
            "archive": config["archive"],
            "native": dict(path=str(reports / "native.json"),
                           pin=config["compressed_reports"]["native"]["raw"]),
            "pure": dict(path=str(reports / "pure.json"),
                         pin=config["compressed_reports"]["pure"]["raw"]),
            "reference": dict(
                path=str(Path(config["reference_root"]) / "actual/actual-provenance/native-reference.json"),
                pin=config["reference_files"]["actual/actual-provenance/native-reference.json"]),
            "cases": dict(path=str(source / "basis/cases.json"), pin=frozen["basis/cases.json"]),
            "outer": config["outer"],
            "custody": dict(path=str(Path(config["reference_root"]) / "actual/complete-private-before.json"),
                            pin=config["reference_files"]["actual/complete-private-before.json"]),
        }
        need(reader_config["inputs"] == expected_reader_inputs,
             "all ten original reader inputs derived from complete actual captured bindings")
        for name, row in reader_config["inputs"].items():
            valid_pin(row["pin"])
        reader = source / "reader/verify_physical.py"
        need(str(source / "reader") not in sys.path, "fresh reader module import namespace")
        sys.path.insert(0, str(source / "reader"))
        need(all(Path(name).stem not in sys.modules for name in reader_config["code"]),
             "no previously imported candidate reader modules")
        original_argv = list(sys.argv)
        try:
            sys.argv = [str(reader), "--config", str(source / "reader-config.json"),
                        "--config-sha256", sha(reader_config_raw)]
            runpy.run_path(str(reader), run_name="__main__")
        finally:
            sys.argv = original_argv
        reader_report_path = work / "physical-readback/report.json"
        reader_report_raw = reader_report_path.read_bytes()
        read(reader_report_path, pin(reader_report_raw))
        reader_report = parse(reader_report_raw)
        need(reader_report["status"] == EXPECTED_STATUS
             and reader_report["original_reference_or_native_or_replay_executed_here"] is False
             and reader_report["all_original_artifact_bytes_and_modes_reread"] is True
             and reader_report["all320_actual_individual_report_bytes_equal_aggregate"] is True
             and reader_report["artifact_files"] == 11348
             and reader_report["whole_physical_owner_files"] == 3452,
             "actual complete unchanged physical reader passed")
        after = {}
        for name, expected in sorted(config["reference_files"].items()):
            after[name] = hash_file(Path(config["reference_root"]) / name, expected)
        need(before == after, "all eleven complete original reference files and identities reread")
        same_complete_files(
            Path(config["reference_root"]) / "actual/complete-private-before.json",
            Path(config["reference_root"]) / "actual/complete-private-after.json",
            config["reference_files"]["actual/complete-private-before.json"])
        need(read(config["runtime_config"]["path"], config["runtime_config"]["pin"]) == old_runtime_raw
             and read(config["outer"]["path"], config["outer"]["pin"]) == old_outer,
             "whole actual original runtime configuration and report reread")
        for name, row in config["compressed_reports"].items():
            hash_file(row["path"], row["gzip"])
        hash_file(config["archive"]["path"], config["archive"]["pin"])
        for name, expected in frozen.items():
            need(read(source / name, expected) == source_raw[name],
                 "every complete frozen source and basis byte reread")
        need(read(config_path, config_pin) == config_start and not attempted,
             "complete config unchanged and no process/network/Torch attempts")
        result = dict(
            status="PASS_FROZEN_CORRECTED160_DATA_ONLY_EXTRACTION_AND_UNCHANGED_PHYSICAL_READER",
            controller_config=config_pin, frozen_source_files=frozen,
            complete_original_reader_report=pin(reader_report_raw),
            complete_original_reader_status=reader_report["status"],
            complete_original_reader_totals=reader_report["totals"],
            restoration=restored, decompression=decompression, custody=custody,
            reference_records_before=before, reference_records_after=after,
            all_frozen_code_and_captured_input_bytes_reread=True,
            network_process_Torch_attempts=dict(attempted),
            native_or_Torch_or_original_observer_executed=False,
            current_private_installation_scanned=False,
            directory_mode_provenance_claimed=False,
            interior_frame_family_invariance_claimed=False,
            full_pytorch_rewrite_complete=False)
        write_new(work / "report.json", encode(result))
        print(json.dumps(dict(status=result["status"],
                              physical_reader_report=result["complete_original_reader_report"],
                              totals=result["complete_original_reader_totals"]), sort_keys=True))
    except BaseException as exc:
        failure = dict(status="FAIL_PRESERVED", error=repr(exc),
                       traceback=traceback.format_exc(), progress=progress,
                       controller_config=config_pin, frozen_source_files=frozen,
                       network_process_Torch_attempts=dict(attempted),
                       original_workloads_restarted=False)
        write_new(work / "failure.json", encode(failure))
        raise


if __name__ == "__main__":
    main()
