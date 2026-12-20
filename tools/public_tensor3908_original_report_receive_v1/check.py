#!/usr/bin/env python3
"""Small explicit file-backed ZIP controls; no original archive or native code is executed."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import resource
import stat
import struct
import sys
import traceback
import zipfile

HERE = Path(__file__).resolve(strict=True).parent

def need(value, why):
    if not value:
        raise ValueError("Tensor3908 disk ZIP control: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(name, raw):
    path = HERE / name
    spec = importlib.util.spec_from_file_location("tensor3908_zip_controls_" + name.replace(".", "_"), path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def main():
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "the exact unoptimized isolated CPython host")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    limit = 512 << 20
    need(all(v == resource.RLIM_INFINITY or v >= limit
             for v in resource.getrlimit(resource.RLIMIT_AS)), "do not raise an earlier memory limit")
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    lock_raw = (HERE / "source-lock.json").read_bytes()
    need(identity(lock_raw)["sha256"] == args.source_lock_sha256, "complete fixed source lock")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.public.tensor3908.receiver-source-lock.v1"
         and {p.name for p in HERE.iterdir() if p.is_file()} == set(lock["files"]) | {"source-lock.json"},
         "exact complete receiver source population")
    controller_raw = (HERE / "original_controller.py").read_bytes()
    need(identity(controller_raw) == lock["files"]["original_controller.py"],
         "whole original physical reader before loading its code")
    R = load("original_controller.py", controller_raw)
    sources = {}
    for name, pin in lock["files"].items():
        raw, state = R.stable(HERE / name, pin)
        sources[name] = dict(identity=identity(raw), physical=state)
        if name.endswith(".py"):
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    old_raw = R.stable(HERE / "original_zip.py", lock["files"]["original_zip.py"])[0]
    new_raw = R.stable(HERE / "disk_zip.py", lock["files"]["disk_zip.py"])[0]
    old, new = load("original_zip.py", old_raw), load("disk_zip.py", new_raw)
    output = args.output.absolute()
    need(output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) /
         "hia-public-tensor3908-zip-controls" and not output.exists(),
         "fixed fresh control directory separate from the original receipt/cache")
    output.mkdir()
    report = dict(schema="heptatorch.public.tensor3908.disk-ZIP-controls.v1",
        status="FAIL_INCOMPLETE_DISK_ZIP_CONTROLS", complete_sources=sources,
        original_archive_received=False, native_executed=False, Tensor_executed=False,
        original_codec_generic_controls_reexecuted=False, positives=[], rejections=[],
        address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)))
    def save():
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
        path = output / "result.json"
        temporary = output / "result.new"
        with temporary.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(path)
        need(R.stable(path, identity(raw))[0] == raw, "entire control result readback")
    save()
    class NonSeekable(io.BytesIO):
        def seek(self, *args):
            raise io.UnsupportedOperation("explicit synthetic streaming ZIP fixture")
    def build(payload, streaming=False, force64=False, stored=False):
        sink = NonSeekable() if streaming else io.BytesIO()
        fixture = {"a.bin": payload, "empty.stderr": b"", "sub/metadata.json": b"{}\n"}
        with zipfile.ZipFile(sink, "w", compression=zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED) as writer:
            for name, body in fixture.items():
                info = zipfile.ZipInfo(name, date_time=(2020, 1, 2, 3, 4, 6))
                info.compress_type = zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | 384) << 16
                with writer.open(info, "w", force_zip64=force64) as member:
                    member.write(body)
        return sink.getvalue(), list(fixture), {name: identity(body) for name, body in fixture.items()}
    try:
        small = b"complete original bounded byte fixture\n" * 7
        cases = [
            ("ordinary-deflate", small, False, False, False),
            ("streaming-descriptors", small, True, False, False),
            ("streaming-ZIP64-descriptors", small, True, True, False),
            ("high-expansion-bounded-output", bytes(6 << 20), False, False, False),
            ("stored-block-boundary", b"x" * ((1 << 20) + 1), False, False, True),
        ]
        retained = {}
        for name, payload, streaming, force64, stored in cases:
            raw, names, pins = build(payload, streaming, force64, stored)
            path = output / (name + ".zip")
            R.write_raw(path, raw)
            original = old.whole_zip(raw, names, pins, 8 << 20)
            with new.FileBytes(path, identity(raw), len(raw)) as opened:
                actual = new.whole_zip(opened, names, pins, 8 << 20)
            bounded = actual.pop("bounded_disk_readback")
            need(actual == original, "all complete original ZIP fields identical: " + name)
            need(bounded["raw_ZIP_memory_mapped"] is False
                 and bounded["raw_ZIP_read_into_one_buffer"] is False
                 and bounded["actual_largest_disk_request"] <= 1 << 20
                 and bounded["actual_largest_expanded_block"] <= 1 << 20,
                 "bounded actual synthetic disk and inflate reads: " + name)
            if name == "high-expansion-bounded-output":
                need(bounded["actual_largest_expanded_block"] == 1 << 20,
                     "actual six-MiB member was delivered in bounded expanded blocks")
            report["positives"].append(dict(name=name, complete_ZIP=identity(raw),
                complete_original_result=original, complete_bounded_readback=bounded,
                original_archive_fixture=False, complete_original_result_equal=True))
            retained[name] = (path, raw, names, pins)
            save()
        path, raw, names, pins = retained["ordinary-deflate"]
        rows, unused = old.zip_directory(raw, names, 8 << 20)
        first = rows[0]
        corrupt = bytearray(raw)
        corrupt[first["data_start"]] = (corrupt[first["data_start"]] & 248) | 7
        mutations = [
            ("whole-fixed-ZIP-identity", raw, dict(bytes=len(raw), sha256="0" * 64), names, pins, 8 << 20),
            ("trailing-whole-ZIP-byte", raw + b"\0", identity(raw + b"\0"), names, pins, 8 << 20),
            ("truncated-final-ZIP-record", raw[:-1], identity(raw[:-1]), names, pins, 8 << 20),
            ("reserved-raw-DEFLATE-block", bytes(corrupt), identity(bytes(corrupt)), names, pins, 8 << 20),
            ("wrong-complete-member-name", raw, identity(raw), ["different.bin"] + names[1:], pins, 8 << 20),
            ("original-expanded-extent-limit", raw, identity(raw), names, pins, 2),
        ]
        for name, value, fixed, expected_names, fixed_members, maximum in mutations:
            mutated = output / (name + ".zip")
            R.write_raw(mutated, value)
            try:
                with new.FileBytes(mutated, fixed, len(value)) as opened:
                    new.whole_zip(opened, expected_names, fixed_members, maximum)
            except (ValueError, AssertionError, zipfile.BadZipFile, new.zlib.error) as error:
                report["rejections"].append(dict(name=name, complete_input=identity(value),
                    rejected=True, type=type(error).__name__, message=str(error),
                    original_archive_fixture=False))
            else:
                raise AssertionError("new disk reader admitted negative fixture " + name)
            save()
        stored_path, stored_raw, unused_names, unused_pins = retained["stored-block-boundary"]
        try:
            with new.FileBytes(stored_path, identity(stored_raw), len(stored_raw)) as opened:
                opened[0:(1 << 20) + 1]
        except ValueError as error:
            report["rejections"].append(dict(name="single-disk-read-over-one-MiB",
                complete_input=identity(stored_raw), rejected=True,
                type=type(error).__name__, message=str(error), original_archive_fixture=False))
        else:
            raise AssertionError("disk reader admitted an oversized single read")
        need(len(report["positives"]) == 5 and len(report["rejections"]) == 7,
             "all five interface controls and seven precise disk/stream refusals")
        for name, before in sources.items():
            need(R.stable(HERE / name, before["identity"])[1] == before["physical"],
                 "every whole source unchanged after the finite controls")
        report["status"] = "PASS_ACTUAL_CPYTHON_BOUNDED_DISK_ZIP_CONTROLS_ONLY"
        report["complete_positive_count"] = 5
        report["complete_rejection_count"] = 7
        save()
        print(json.dumps(report, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
        return report
    except BaseException as error:
        report["failure"] = dict(type=type(error).__name__, message=str(error),
                                 complete_traceback=traceback.format_exc())
        try:
            save()
        except BaseException as reporting:
            error.add_note("complete source control failure write also failed: " + repr(reporting))
        raise

if __name__ == "__main__":
    main()
