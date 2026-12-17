#!/usr/bin/env python3
"""Finite source/transport checks only; never a native/Torch qualification."""
import argparse
import io
import json
import lzma
from pathlib import Path
import resource
import struct
import sys
import traceback
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import capture
import derive


def controls(output):
    rows = []
    def accepts(name, call):
        call()
        rows.append(dict(name=name, accepted=True))
    def rejects(name, call):
        try:
            call()
        except (ValueError, lzma.LZMAError):
            rows.append(dict(name=name, refused=True))
        else:
            raise AssertionError("control unexpectedly accepted: " + name)
    body = b"literal-original-frame"
    good = b"HTOWNR01" + struct.pack("<Q", len(body)) + body
    def frame_ok():
        stream = io.BytesIO(good)
        b.need(capture.framed(stream, b"HTOWNR01") == body and stream.read() == b"", "entire framed round trip")
    accepts("complete-original-frame", frame_ok)
    rejects("truncated-original-frame", lambda: capture.framed(io.BytesIO(good[:-1]), b"HTOWNR01"))
    rejects("wrong-original-frame-magic", lambda: capture.framed(io.BytesIO(good), b"HTOWNS01"))
    rawroot = output / "owner-controls"
    archives = rawroot / "complete-owner-capture"
    archives.mkdir(parents=True)
    raw = b"source-only-control-owner-bytes"
    compressed = lzma.compress(raw, preset=1)
    digest = b.sha(raw)
    path = archives / (digest + ".xz")
    path.write_bytes(compressed)
    row = dict(sequence=0, frame=0, pointer=4096, length=len(raw), live=1, owner_sha256=digest,
               archive=dict(path=path.name, **b.identity(compressed), mode=path.stat().st_mode & 0o7777))
    decoder = capture.Replay(output)
    wire = decoder.wrap_wire(SimpleNamespace(Session=object))
    session = wire.Session.__new__(wire.Session)
    session.source_root, session.capture = rawroot, dict(owners=[row])
    session.owner_cursor = 0
    session.frames = 0
    def owner_ok():
        session.owner_cursor = 0
        value = session.owner()
        b.need(value == dict(pointer=4096, length=len(raw), bytes=raw, live=1), "complete observed Owner round trip")
    accepts("complete-captured-owner", owner_ok)
    session.owner_cursor = 0
    row["frame"] = 1
    rejects("owner-at-wrong-frame", session.owner)
    row["frame"] = 0
    bad = compressed + b"trailing-data"
    path.write_bytes(bad)
    row["archive"].update(b.identity(bad))
    rejects("owner-trailing-compressed-bytes", session.owner)
    path.write_bytes(compressed)
    row["archive"].update(b.identity(compressed))
    row["owner_sha256"] = "0" * 64
    rejects("owner-raw-sha-changed", session.owner)
    row["owner_sha256"] = digest
    accepts("restored-complete-owner", owner_ok)
    fake = SimpleNamespace(pid=123456, exit_code=None, resource_cursor=0,
                           capture=dict(resource_calls=[dict(category=resource.RLIMIT_AS, limits=None,
                                                            result=[-1, -1])]))
    decoder.sessions["source-only-control"] = fake
    proxy = decoder.resource(resource)
    def resource_ok():
        b.need(proxy.prlimit(fake.pid, resource.RLIMIT_AS) == (-1, -1), "original recorded resource query")
    accepts("recorded-resource-query-without-syscall", resource_ok)
    rejects("extra-unrecorded-resource-call", resource_ok)
    b.need(len(rows) == 10, "all ten finite source/transport controls")
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.common2699.logical147.source-preflight.v1",
                  status="RUNNING", native_executed=False, Torch_executed=False,
                  resource_syscalls_executed=False)
    try:
        b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
               "isolated complete original assertions")
        before = b.source_census()
        derivations = []
        for name, replay in (("qualify", False), ("native", False), ("native", True)):
            raw, proof = derive.derive(name, replay=replay)
            compile(raw, str(b.OLD / (name + ".py")), "exec", dont_inherit=True, optimize=0)
            suffix = name + ("-pure" if replay else "")
            (out / (suffix + "-derived.py")).write_bytes(raw)
            b.dump(out / (suffix + "-inverse.json"), proof)
            derivations.append(dict(name=suffix, body=b.identity(raw), proof=proof))
        reference_root = b.ROOT / "validation/logical-reductions-reference"
        manifest_raw = b.read(reference_root / "manifest.json",
                             "8c9ec07dd94637fc7f1bd3dfc2f24728e4da6d19ab21a0287a05342c3d2f5256")
        manifest = json.loads(manifest_raw)
        archive = b.read(reference_root / "report.json.xz",
                         "ef98c25d7fc8455e59737a70fa90de4e7ce62294648642a81c3f9d7dce314bcb")
        raw = lzma.decompress(archive)
        b.need(len(archive) == 9704 and len(raw) == 223897
               and b.sha(raw) == "e2874986d52e62725d54767ea5824a76d066e948b5d54a99e3b24f9e32c0e425",
               "complete exact actual147 frozen reference")
        cases = b.module(b.original("tests/logical_reductions/cases.py"), b.OLD / "cases.py", "cases")
        observed = json.loads(raw)
        b.need([x["spec"] for x in observed["rows"]] == list(cases.CASES)
               and len(cases.CASES) == 147 and manifest["accepted_cases"] == 120
               and manifest["observed_error_cases"] == 27, "all complete original cases and observed errors")
        for item in (manifest["previous_reference"]["archive"], manifest["previous_reference"]["execution"],
                     manifest["execution"]):
            b.read(reference_root / item["path"], item["sha256"])
        checks = controls(out)
        process_path = b.ROOT / "tests/current_runtime_process.py"
        supervisor = b.module(b.original("tests/current_runtime_process.py"), process_path,
                              "logical147_source_only_original_process")
        processes = []
        commands = [[sys.executable, "-I", "-S", "-B", str(b.HERE / name), "--help"]
                    for name in ("entry.py", "native.py", "read.py", "run.py")]
        commands.append([sys.executable, "-I", "-S", "-B", str(b.HERE / "run.py"), "--plan",
            "--build-report", "/source-only/2699/build.json", "--base-build-report", "/source-only/2678/build.json",
            "--common-build-report", "/source-only/2671/build.json", "--donor-parent-source", "/source-only/donor.hepta",
            "--output", "/source-only/never-created"])
        runner = b.module(b.read(b.HERE / "run.py"), b.HERE / "run.py", "logical147_source_only_cli_checker")
        for i, command in enumerate(commands):
            directory = out / ("process-%02d" % i)
            directory.mkdir()
            receipt = supervisor.execute(command, directory, 90, cwd=b.ROOT, mirror_stderr=False)
            runner.complete(receipt, directory)
            processes.append(receipt)
        b.need(b.source_census() == before, "whole source census unchanged after finite preflight")
        report.update(status="PASS_SOURCE_INVERSES_FIXED_REFERENCE_AND_FINITE_TRANSPORT_CONTROLS",
                      derivations=derivations, controls=checks, processes=processes, inputs=before,
                      actual_original_cases=147, observed_errors=27, accepted_observations=120,
                      reference=dict(manifest=b.identity(manifest_raw), archive=b.identity(archive), report=b.identity(raw)),
                      all_inputs_unchanged=True, actual_image_admission_executed=False,
                      original_native_qualification_granted=False, all35_groups_qualified=False)
        code = 0
    except BaseException as error:
        report.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error),
                                                traceback=traceback.format_exc()))
        code = 1
    b.dump(out / "report.json", report)
    print(json.dumps({k: report.get(k) for k in ("status", "actual_original_cases", "error")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())

