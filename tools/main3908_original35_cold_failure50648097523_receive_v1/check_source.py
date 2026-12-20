#!/usr/bin/env python3
"""Bounded synthetic controls for the real cold-failure reader; no original artifact I/O."""
import argparse
import copy
import gzip
import importlib.util
import io
import json
from pathlib import Path
import stat
import tempfile
import traceback

HERE = Path(__file__).resolve(strict=True).parent

def load_receive():
    path = HERE / "receive.py"
    spec = importlib.util.spec_from_file_location("cold35_exact_control_reader", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def controls(M, R, contract):
    checks = []
    def check(ok, name):
        M.need(ok, "synthetic control: " + name)
        checks.append(dict(name=name, status="PASS", NON_NATIVE=True))
    def refusal(name, action):
        try:
            action()
        except (ValueError, OSError, EOFError, M.zlib.error) as error:
            check(True, name)
            return dict(name=name, exception_type=type(error).__name__, complete_exception=str(error))
        raise ValueError("synthetic control unexpectedly accepted: " + name)
    bodies = {
        "arguments/child.stderr":bytes([0, 255, 128, 10, 13, 0]),
        "arguments-process/stdout":b"",
        "long/" + "unicode-\u03bb/" * 20 + "file.bin":b"original PAX bytes\0\xff",
        "large.bin":b"\x00\x01\x80\xff" * 262144 + b"tail",
        "tail.bin":b"final body"}
    files = {}
    for index, (name, body) in enumerate(bodies.items()):
        physical = dict(st_dev=7, st_ino=100+index, st_mode=stat.S_IFREG | 0o640,
            st_size=len(body), st_mtime_ns=1771234567890123456,
            st_ctime_ns=1771234567890123457, st_nlink=2 if index == 0 else 1)
        files[name] = dict(identity=M.identity(body), physical=physical, mode=0o640)
    order = sorted(files, key=lambda name:M.PurePosixPath(name).parts)
    check(order != sorted(files), "producer Path-component order differs from flat string order")
    source = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=source, mtime=0) as compressed:
        with M.tarfile.open(fileobj=compressed, mode="w|", format=M.tarfile.PAX_FORMAT) as tar:
            for name in order:
                member = M.tarfile.TarInfo("evidence/" + name)
                member.size, member.mode = len(bodies[name]), 0o640
                member.uid = member.gid = member.mtime = 0
                member.uname = member.gname = ""
                tar.addfile(member, io.BytesIO(bodies[name]))
    compressed = source.getvalue()
    tar_raw = gzip.decompress(compressed)
    fake = copy.deepcopy(contract)
    fake["required_original_paths"] = list(bodies)
    fake["optional_original_paths"] = ["missing-optional.json"]
    selected, missing = M.selection(fake, files)
    check(selected == order and missing == ["missing-optional.json"], "all required files and explicit optional absence")
    with tempfile.TemporaryDirectory(prefix="cold35-non-native-") as temporary:
        root = Path(temporary).resolve()
        def run_case(label, zipped=compressed, current_files=None, current_selected=()):
            directory = root / label
            directory.mkdir()
            path = directory / "fixture.gz"
            R.write_raw(path, zipped)
            output = directory / "output"
            output.mkdir()
            manifest = dict(complete_files=files if current_files is None else current_files,
                            archive=dict(identity=M.identity(zipped)))
            R.write_raw(output / "original-manifest.json",
                        (json.dumps(manifest, sort_keys=True, allow_nan=False)+"\n").encode())
            return M.tar_receive(R, fake, manifest, path, output, current_selected), output
        result, output = run_case("positive", current_selected=selected)
        check(result["complete_computed_TAR"] == M.identity(tar_raw), "entire independently computed TAR identity")
        check(result["complete_member_count"] == len(bodies), "complete synthetic original census")
        for name, body in bodies.items():
            check((output / "original" / name).read_bytes() == body, "arbitrary full bytes: " + name)
            check(result["complete_selected"][name]["original_physical"] == files[name]["physical"],
                  "all original physical integer values: " + name)
        check(result["exact_gzip_CRC_ISIZE_single_member_EOF"] is True
              and result["exact_TAR_EOF"] is True, "complete gzip/TAR EOF and CRC")
        rejected = []
        for label, altered in (
                ("gzip-crc", compressed[:-8] + bytes([compressed[-8] ^ 1]) + compressed[-7:]),
                ("gzip-isize", compressed[:-1] + bytes([compressed[-1] ^ 1])),
                ("gzip-truncated", compressed[:-1]),
                ("gzip-trailing", compressed + b"x"),
                ("gzip-second-member", compressed + compressed)):
            rejected.append(refusal(label, lambda label=label, altered=altered:run_case(label, altered)))
        altered = bytearray(tar_raw)
        altered[100] ^= 1
        rejected.append(refusal("header-mode", lambda:run_case("header-mode", gzip.compress(bytes(altered), mtime=0))))
        wrong = copy.deepcopy(files)
        wrong[order[0]]["identity"]["sha256"] = "0" * 64
        rejected.append(refusal("payload-sha", lambda:run_case("payload-sha", current_files=wrong)))
        altered = bytearray(tar_raw)
        padding_at = len(M.original_header(order[0], files[order[0]])) + len(bodies[order[0]])
        altered[padding_at] = 1
        rejected.append(refusal("nonzero-payload-padding",
            lambda:run_case("nonzero-payload-padding", gzip.compress(bytes(altered), mtime=0))))
        altered = bytearray(tar_raw)
        altered[-1] = 1
        rejected.append(refusal("nonzero-final-padding",
            lambda:run_case("nonzero-final-padding", gzip.compress(bytes(altered), mtime=0))))
        rejected.append(refusal("additional-TAR-record",
            lambda:run_case("additional-TAR-record", gzip.compress(tar_raw + b"\0" * 10240, mtime=0))))
        missing_files = {key:row for key,row in files.items() if key != order[0]}
        rejected.append(refusal("missing-required", lambda:M.selection(fake, missing_files)))
        limited = copy.deepcopy(fake)
        limited["limits"]["maximum_selected_member_bytes"] = 0
        rejected.append(refusal("whole-member-cap", lambda:M.selection(limited, files)))
        limited = copy.deepcopy(fake)
        limited["limits"]["maximum_selected_total_bytes"] = 0
        rejected.append(refusal("whole-selection-cap", lambda:M.selection(limited, files)))
        # These are synthetic selection facts; no original log or archive is opened.
        inner_contract = copy.deepcopy(fake)
        phase_report = "native/admission/result.json"
        inner_contract["optional_original_paths"].append(phase_report)
        inner_files = copy.deepcopy(files)
        added = ["native/processes/source/runner.json", "native/processes/source/runner.stdout",
                 "native/processes/source/runner.stderr", "native/processes/source/controller-failure.txt",
                 "native/streamed-linker/toolchain/processes/bootstrap/runner.stderr", phase_report]
        ignored = ["outside/native/processes/source/runner.stderr",
                   "native/processes/source/not-a-runner.stderr",
                   "native-sibling/processes/source/runner.json"]
        for number, name in enumerate(added + ignored):
            body = b"" if name.endswith("runner.stderr") else b"synthetic\0\xff diagnostic"
            physical = dict(st_dev=7, st_ino=900+number, st_mode=stat.S_IFREG | 0o640,
                st_size=len(body), st_mtime_ns=1771234567890123456,
                st_ctime_ns=1771234567890123457, st_nlink=1)
            inner_files[name] = dict(identity=M.identity(body), physical=physical, mode=0o640)
        inner_selected, inner_missing = M.selection(inner_contract, inner_files)
        expected_selected = sorted(set(order) | set(added), key=lambda name:M.PurePosixPath(name).parts)
        check(inner_selected == expected_selected, "all nested original supervisor leaves and exact optional phase report")
        check(not set(ignored) & set(inner_selected), "no sibling root or approximate diagnostic basename")
        check(inner_missing == ["missing-optional.json"], "nested selector preserves explicit original optional absence")
        check(M.nested_process_paths(inner_contract, files) == [], "absent nested receipts are not invented")
        too_large = copy.deepcopy(inner_files)
        key = added[0]
        too_large[key]["identity"]["bytes"] = inner_contract["limits"]["maximum_selected_member_bytes"] + 1
        too_large[key]["physical"]["st_size"] = too_large[key]["identity"]["bytes"]
        rejected.append(refusal("nested-whole-member-cap", lambda:M.selection(inner_contract, too_large)))
        missing_required_inner = dict(inner_files)
        del missing_required_inner[order[0]]
        rejected.append(refusal("nested-does-not-waive-required", lambda:M.selection(inner_contract, missing_required_inner)))
        altered_selector = copy.deepcopy(inner_contract)
        altered_selector["nested_process_selector"]["root"] = "outside"
        rejected.append(refusal("nested-root-fixed", lambda:M.selection(altered_selector, inner_files)))
        for name in ("../escape", "/absolute", "double//slash", "trailing/", "back\\slash"):
            rejected.append(refusal("path:"+name, lambda name=name:M.canonical_name(name)))
        def make_zip(names):
            value = io.BytesIO()
            with M.zipfile.ZipFile(value, "w", compression=M.zipfile.ZIP_STORED) as archive:
                for name in names:
                    archive.writestr(name, b"")
            return value.getvalue()
        exact = contract["required_ZIP_members"]
        check(M.zip_names(make_zip(exact), contract) == exact, "two original upload roots with four mandatory members")
        rejected.append(refusal("bare-archive-template", lambda:M.zip_names(
            make_zip(["complete-evidence.tar.gz", "complete-archive.json", "archive-summary.json", "report.json"]), contract)))
        rejected.append(refusal("unexpected-ZIP-member", lambda:M.zip_names(make_zip(exact + ["other.bin"]), contract)))
    return dict(schema=M.SCHEMA+".synthetic-controls.v1",
        status="PASS_BOUNDED_SYNTHETIC_READER_CONTROLS_ONLY", checks=checks,
        check_count=len(checks), negative_control_count=len(rejected), complete_refusals=rejected,
        original_archive_bytes_read=False, original_job_log_read=False,
        original_program_executed=False, native_executed=False, Torch_executed=False,
        original_failure_reclassified=False, numerical_qualification=False)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    M = load_receive()
    M.isolated()
    unused_lock, unused_value, raw = M.inputs(args.source_lock_sha256)
    R = M.load_module("original_controller.py", raw["original_controller.py"])
    D = M.load_module("original_download.py", raw["original_download.py"])
    contract = D.parse_json(raw["contract.json"])
    M.need(args.output.is_absolute() and args.output.resolve() == args.output
           and not args.output.exists(), "fresh complete control report")
    try:
        result = controls(M, R, contract)
        R.save(args.output, result)
        print(json.dumps(dict(status=result["status"], checks=result["check_count"],
              refusals=result["negative_control_count"]), sort_keys=True), flush=True)
    except BaseException as error:
        R.save(args.output, dict(status="FAIL_BOUNDED_SYNTHETIC_READER_CONTROLS",
            exception_type=type(error).__name__, exception=str(error),
            complete_traceback=traceback.format_exc(), original_archive_bytes_read=False,
            native_executed=False, Torch_executed=False))
        raise

if __name__ == "__main__":
    main()
