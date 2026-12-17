#!/usr/bin/env python3
"""Capture complete unchanged typed, retained and layout references and failures."""
import gzip
import hashlib
import importlib.util
import io
import json
import lzma
import os
from pathlib import Path
import stat
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORKSPACE = ROOT.parent
REFERENCES = {
    "typed_reference": (WORKSPACE / "typed-classify2560-reference-v2", "tests/rankn_typed_classify_v1", 48, 731, 2193),
    "retained_reference": (WORKSPACE / "common2671-retained-reference-v1", "tests/unified_retained_unary_coexistence_v1", 17, 8, 40),
    "layout_reference": (WORKSPACE / "common2699-layout240-reference-v1", "tests/unified_retained_layout_population_v1", 22, 240, 1200),
}
WARNING_LOCK = ROOT / "tests/unified_retained_layout_population_v2/warning-lock.json"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields), "complete input remains stable")
    return dict(bytes=before.st_size, sha256=digest, mode=stat.S_IMODE(before.st_mode))


def collect():
    paths, invocations = {}, {}
    for prefix, (directory, package, count, cases, calls) in REFERENCES.items():
        need(directory.is_dir() and not directory.is_symlink(), "literal complete original reference")
        members = {}
        for path in sorted(directory.rglob("*")):
            need(not path.is_symlink(), "original reference contains no symlinks")
            if path.is_file():
                members[prefix + "/" + path.relative_to(directory).as_posix()] = path
        need(len(members) == count, "complete original reference file census: " + prefix)
        paths.update(members)
        report = json.loads((directory / "report.json").read_bytes())
        process = json.loads((directory / "process.json").read_bytes())
        need(report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
             and report["cases"] == cases and report["calls"] == calls
             and report["success_calls"] == calls and report["error_calls"] == 0,
             "complete actual reference population")
        extra = []
        if prefix == "typed_reference":
            source = ROOT / "tests/rankn_typed_classify_v1/installation_readback.py"
            spec = importlib.util.spec_from_file_location("capture2699_complete_installation_reader", source)
            reader = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(reader)
            installation = reader.read(directory, report)
            need(installation["immutable_files"] == 12567 and installation["before_after_equal"] is True,
                 "entire original typed installation and RECORD reader")
            extra = installation["actual_arguments"]
        expected_argv = ["-I", "-B", str(ROOT / package / "reference.py"), "--output", str(directory), *extra]
        need(process["argv"][1:] == expected_argv
             and str(Path(process["argv"][0]).resolve(strict=True)) == report["interpreter"],
             "literal original collector arguments and physically resolved interpreter")
        need(process["exit_code"] == 0 and process["timed_out"] is False
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True,
             "successful actual worker and two complete EOFs")
        for channel in ("stdout", "stderr"):
            value = identity(directory / ("process." + channel))
            need(value["bytes"] == process[channel + "_bytes"]
                 and value["sha256"] == process[channel + "_sha256"], "whole actual worker stream")
        need(report["loaded_members_before"] == report["loaded_members_after"]
             and len(report["loaded_members_before"]) == 3, "complete original loaded-member census")
        loaded = {}
        for name, row in report["loaded_members_before"].items():
            current = identity(row["path"])
            need(all(current[k] == row[k] for k in ("bytes", "sha256")), "entire original loaded member still matches")
            loaded[name] = current
        for name, expected in report["source_files"].items():
            raw = (ROOT / name).read_bytes()
            need(sha(raw) == expected and (directory / "producer" / name).read_bytes() == raw,
                 "every complete original/current/captured reference producer")
        invocations[prefix] = dict(argv=process["argv"], original_repository=str(ROOT),
            original_reference_directory=str(directory), original_package=package,
            original_collector=str(ROOT / package / "reference.py"), resolved_interpreter=report["interpreter"],
            actual_additional_arguments=extra, original_path_relation_physically_rechecked=True,
            process=identity(directory / "process.json"), report=identity(directory / "report.json"),
            collector=identity(ROOT / package / "reference.py"), loaded_members_physically_rehashed=loaded,
            cases=cases, calls=calls, original_reference_files=count)
    warning = json.loads(WARNING_LOCK.read_bytes())
    for name, pin in warning["Torch_source_files"].items():
        source = Path(pin["path"])
        need(all(identity(source)[k] == pin[k] for k in ("bytes", "sha256")), "whole original warning source")
        paths["warning_sources/torch/" + name] = source
    strict = Path(warning["first_strict_capture"]["path"]).parent
    strict_files = sorted(path for path in strict.rglob("*") if path.is_file())
    need(len(strict_files) == 4 and all(not path.is_symlink() for path in strict_files),
         "all four complete original strict collector failure and process files")
    for path in strict_files:
        paths["strict_layout_capture/" + path.relative_to(strict).as_posix()] = path
    failed = json.loads((strict / "process.json").read_bytes())
    need(failed["status"] == "FAIL_STAGE_ATTEMPT_PRESERVED" and failed["exit_code"] == 1,
         "the original strict collector failure remains failed")
    need((REFERENCES["layout_reference"][0] / "process.stderr").read_bytes()
         == bytes.fromhex(warning["whole_stderr_hex"]), "all original warning bytes retained")
    members = {name: dict(identity(path), original_path=str(path)) for name, path in sorted(paths.items())}
    need(len(members) == 94, "all87 reference files, three warning sources and four strict failure files")
    return paths, members, invocations


def main():
    targets = [HERE / name for name in ("payload.tar.xz", "capsule-manifest.json", "capture-readback.json")]
    need(not any(path.exists() for path in targets), "fresh capture without overwriting any original evidence")
    fs = os.statvfs(HERE)
    need(fs.f_bavail * fs.f_frsize >= (512 + 16) * (1 << 20), "retain512MiB workspace plus16MiB capture allowance")
    paths, members, invocations = collect()
    own = identity(Path(__file__))
    tar_digest, tar_bytes = hashlib.sha256(), 0

    class Writer:
        def __init__(self, destination): self.destination = destination
        def write(self, raw):
            nonlocal tar_bytes
            tar_digest.update(raw)
            tar_bytes += len(raw)
            self.destination.write(raw)
            return len(raw)

    with lzma.LZMAFile(targets[0], "xb", preset=6) as compressed:
        with tarfile.open(fileobj=Writer(compressed), mode="w|", format=tarfile.PAX_FORMAT) as archive:
            for name, row in members.items():
                member = tarfile.TarInfo(name)
                member.size, member.mode = row["bytes"], row["mode"]
                member.uid = member.gid = member.mtime = 0
                with paths[name].open("rb") as stream: archive.addfile(member, stream)
    need(targets[0].stat().st_size <= 16 * (1 << 20), "bounded complete capsule")
    packed = targets[0].read_bytes()
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = decoder.decompress(packed, max_length=tar_bytes + 1)
    need(decoder.eof and not decoder.unused_data and len(raw) == tar_bytes
         and sha(raw) == tar_digest.hexdigest(), "whole single XZ stream and complete tar EOF")
    seen = []
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for item in archive:
            need(item.name in members and item.isfile() and not item.islnk(), "complete ordinary captured member")
            expected = members[item.name]
            need((item.mode, item.size, item.uid, item.gid, item.mtime)
                 == (expected["mode"], expected["bytes"], 0, 0, 0), "every original mode and complete tar header")
            with archive.extractfile(item) as stream: data = stream.read()
            need(len(data) == expected["bytes"] and sha(data) == expected["sha256"], "every complete original byte")
            seen.append(item.name)
        need(not any(raw[archive.offset:]), "complete zero tar footer")
    need(seen == sorted(members), "entire unique94-member archive")
    after = collect()
    need((paths, members, invocations) == after and identity(Path(__file__)) == own,
         "all complete original sources, reference captures and failure bytes unchanged")
    manifest = dict(schema="heptatorch.common2699.complete-reused-input-capsule.v1",
        status="FROZEN_COMPLETE_REFERENCES_WARNING_SOURCES_AND_ORIGINAL_FAILURE",
        members=members, invocations=invocations,
        archive=dict(path="payload.tar.xz", xz=dict(bytes=len(packed), sha256=sha(packed)),
                     tar=dict(bytes=tar_bytes, sha256=tar_digest.hexdigest())),
        total_files=94, original_reference_files=87, warning_source_files=3, original_failed_stage_files=4,
        original_bytes=sum(row["bytes"] for row in members.values()), producer=own,
        original_warning_lock=identity(WARNING_LOCK), all_original_bytes_and_modes_preserved=True,
        original_reports_or_processes_rewritten=False, original_failed_capture_reclassified=False,
        Torch_executed_by_capture=False, native_executed_by_capture=False,
        fresh_Torch_reference_claimed=False, numerical_qualification_transferred=False)
    targets[1].write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    proof = dict(status="PASS_ALL94_MEMBERS_BYTES_MODES_XZ_EOF_AND_UNCHANGED_ORIGINALS",
        manifest=identity(targets[1]), payload=identity(targets[0]), files=94,
        original_bytes=manifest["original_bytes"], original_reference_files=87,
        original_failed_capture_reclassified=False, actual_Torch_reexecuted=False, native_executed=False)
    targets[2].write_text(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    print(json.dumps(proof, sort_keys=True))


if __name__ == "__main__": main()
