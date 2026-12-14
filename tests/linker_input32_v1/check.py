#!/usr/bin/env python3
"""Verify two original linker32 cold builds and retain actual protocol controls."""
import argparse
import ast
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import stat
import struct
import subprocess
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
PRODUCTION = ROOT / "tools/current_runtime/linker_input32_v1"
PINS = {
    "builder": "ca2cf0082d1359c74c55eae45a26e1207623e65c6c218d6cbbe393dac7c02387",
    "portable": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a",
    "portable_parent": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "tool_linker": "fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b",
    "old_linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
    "candidate": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
    "bootstrap_source": "faf3210ae5125ae5f096cee573720ad83838b8ff56b2b9723ae2e76ab6082d9e",
    "bootstrap_image": "bbd6ed348bae703dd35c24a27f14fe7ca977f5a0114d85c3bfa20b7cfd77ef97",
    "entropy_source": "00cdc578c6a46df8ce744464a3633aa3bfeccdad9c2f016495004b76cdce2f1f",
    "entropy_parent": "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34",
    "authoring": "f11ad1ff2e5373c1fa976dbc5590693c196cb923c1734b0950f7fba76790cf90",
    "contract": "8cbf1595eeaef6280621120dd407066ae4f992ff9f9129f3404f8c36965a304c",
}
STAGES = ("compile-bootstrap", "link-bootstrap", "compile-entropy", "link-entropy")
ROOT_FILES = ("bootstrap-authoring.txt", "bootstrap-prefix.bin", "bootstrap-startup-authoring.txt",
              "bootstrap.hepta", "linker.hepta", "generator-session-linker32")
STREAM_FILES = tuple(stage + "/" + name for stage in STAGES for name in ("input.bin", "stdout.bin", "stderr.bin"))
PRODUCT_FILES = tuple(stage + ("/object.o" if stage.startswith("compile") else "/tool") for stage in STAGES)
INPUT_LIMIT = 32 << 20


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON value")))


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical original file: " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "regular complete file")
        raw = path.read_bytes()
        after = path.lstat()
        keys = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_nlink, s.st_mtime_ns, s.st_ctime_ns)
        need(keys(before) == keys(after) and len(raw) == before.st_size, "stable full file read")
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode),
            device=before.st_dev, inode=before.st_ino, links=before.st_nlink,
            mtime_ns=before.st_mtime_ns, ctime_ns=before.st_ctime_ns)
        need(expected is None or row["sha256"] == expected, "fixed complete source: " + str(path))
        need(self.records.setdefault(str(path), row) == row, "original input unchanged")
        return raw

    def recheck(self):
        for path, row in list(self.records.items()):
            self.bind(Path(path), row["sha256"])


def elf(raw, kind):
    need(len(raw) >= 64 and raw[:6] == b"\x7fELF\x02\x01"
         and struct.unpack_from("<H", raw, 16)[0] == kind
         and struct.unpack_from("<H", raw, 18)[0] == 62, "complete little-endian x86-64 ELF")


def clean_process(row):
    need(row["started"] is True and row["stdout_EOF"] is True and row["stderr_EOF"] is True
         and row["timed_out"] is False and type(row["exit_code"]) is int,
         "complete actual process with both EOFs and no timeout")
    need(type(row["elapsed_seconds"]) in (int, float) and math.isfinite(row["elapsed_seconds"])
         and row["elapsed_seconds"] > 0, "positive finite native execution observation")


def bootstrap_request(obj):
    return b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj


def verify_portable(inputs):
    raw = inputs.bind(PRODUCTION / "portable.py", PINS["portable"])
    parent = inputs.bind(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py", PINS["portable_parent"])
    derivation = document(inputs.bind(PRODUCTION / "portable-derivation.json"))
    edits = [(b'LINKER = "' + PINS["old_linker"].encode() + b'"',
              b'LINKER = "' + PINS["candidate"].encode() + b'"'),
             (b'"link_bytes": 8388608', b'"link_bytes": 33554432')]
    inverse = raw
    for old, new in reversed(edits):
        need(inverse.count(new) == 1, "one exact portable replacement")
        inverse = inverse.replace(new, old, 1)
    need(inverse == parent and derivation["parent_sha256"] == sha(parent)
         and derivation["sha256"] == sha(raw) and derivation["whole_parent_inverse"] is True
         and derivation["unchanged_other_predicates"] is True
         and derivation["edits"] == [dict(before=a.decode(), after=b.decode()) for a, b in edits],
         "entire portable builder inverse; only linker identity and request limit differ")


def verify_cold(root, inputs):
    root = Path(root).absolute()
    report = document(inputs.bind(root / "build.json"))
    need(report["schema"] == "heptatorch.linker-input32.build.v1"
         and report["status"] == "PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY"
         and report["upstream_commit"] == "f33d8da316de8fdf27b504371f1a5310997ff548",
         "complete final original linker build receipt")
    for key in ("all_inputs_unchanged", "all_other_entropy_instructions_unchanged", "application_startup_unchanged",
                "complete_bootstrap_authoring_inverse", "complete_entropy_source_inverse"):
        need(report[key] is True, "original full source predicate: " + key)
    for key in ("candidate_executed", "application_executed", "acceptance_qualified", "full_pytorch_rewrite_complete"):
        need(report[key] is False, "original build-only claim")
    need(report["input_bytes"] == INPUT_LIMIT and report["application_image_limit"] == 8 << 20
         and report["workspace_bytes"] == 16 << 20 and report["stack_bytes"] == 8 << 20,
         "only native tool request capacity enlarged")
    need(report["bootstrap_changed_functions"] == ["headers"]
         and report["entropy_changed_instruction"] == "f0.v29 input length", "complete declared source delta")
    original = report["inputs"]
    need(len(original) == 412, "all 412 original source/tool inputs")
    for path, row in original.items():
        raw = inputs.bind(Path(path), row["sha256"])
        observed = inputs.records[path]
        need(set(row) == {"bytes", "sha256", "mode"}
             and all(observed[k] == v for k, v in row.items()), "every original byte extent, digest and mode")
    builder = str(PRODUCTION / "build.py")
    need(original[builder]["sha256"] == PINS["builder"], "both builds used the final frozen builder")
    def sole(digest):
        matches = [Path(path) for path, row in original.items() if row["sha256"] == digest]
        need(len(matches) == 1, "one complete fixed original input")
        return matches[0]
    authoring_path, contract_path = sole(PINS["authoring"]), sole(PINS["contract"])
    base, upstream = authoring_path.parents[2], contract_path.parents[1]
    contract = document(inputs.bind(contract_path, PINS["contract"]))
    expected = {builder, str(ROOT / "tools/stack_budget/startup.py"),
        str(ROOT / "tools/current_runtime/entropy_linker/source/linker.hepta"), str(contract_path),
        str(base / "native/stack-module-compiler"), str(base / "native/stack-linker-linker"),
        str(authoring_path), str(base / "sources/linker-linker/source.hepta"),
        str(base / "sources/linker-linker/startup-prefix.bin")}
    for name, digest in contract["source_identity"]["files"].items():
        if name.startswith(("hepta/", "tools/")) and name.endswith(".py"):
            path = str(upstream / name)
            need(original[path]["sha256"] == digest, "entire original independently pinned upstream module")
            expected.add(path)
    need(set(original) == expected, "exact complete producer input inventory")
    parent = inputs.bind(ROOT / "tools/current_runtime/entropy_linker/source/linker.hepta", PINS["entropy_parent"])
    entropy = inputs.bind(root / "linker.hepta", PINS["entropy_source"])
    old, new = b'  v29:u64 = const() {"value":8388608}\n', b'  v29:u64 = const() {"value":33554432}\n'
    need(parent.count(old) == 1 and parent.replace(old, new, 1) == entropy
         and entropy.replace(new, old, 1) == parent, "whole 44-function entropy source inverse")
    before = inputs.bind(authoring_path).decode()
    after = inputs.bind(root / "bootstrap-authoring.txt").decode()
    old_nodes, new_nodes = ast.parse(before).body, ast.parse(after).body
    need([n.name for n in old_nodes] == [n.name for n in new_nodes]
         and [a.name for a, b in zip(old_nodes, new_nodes)
              if ast.dump(a, include_attributes=False) != ast.dump(b, include_attributes=False)] == ["headers"],
         "every other bootstrap authoring function remains identical")
    old_header = ast.get_source_segment(before, next(n for n in old_nodes if n.name == "headers"))
    new_header = ast.get_source_segment(after, next(n for n in new_nodes if n.name == "headers"))
    need(after.count(new_header) == 1 and after.replace(new_header, old_header, 1) == before,
         "whole bootstrap authoring byte inverse")
    boot = inputs.bind(root / "bootstrap.hepta", PINS["bootstrap_source"])
    need(report["bootstrap_source_sha256"] == sha(boot) and report["entropy_source_sha256"] == sha(entropy),
         "entire source identity in receipt")
    need([row["name"] for row in report["processes"]] == list(STAGES), "all four native processes in order")
    stdout = {}
    expected_tools = (PINS["compiler"], PINS["tool_linker"], PINS["compiler"], PINS["bootstrap_image"])
    for stage, row, tool in zip(STAGES, report["processes"], expected_tools):
        clean_process(row)
        need(row["exit_code"] == 0 and row["tool_sha256"] == tool and len(row["argv"]) == 1,
             "successful actual fixed native tool")
        inputs.bind(Path(row["argv"][0]), tool)
        data = inputs.bind(root / stage / "input.bin")
        out = inputs.bind(root / stage / "stdout.bin")
        err = inputs.bind(root / stage / "stderr.bin")
        need((len(data), sha(data)) == (row["stdin_bytes"], row["stdin_sha256"])
             and (len(out), sha(out)) == (row["stdout_bytes"], row["stdout_sha256"])
             and (len(err), sha(err)) == (row["stderr_bytes"], row["stderr_sha256"])
             and err == b"", "every complete original process stream")
        elf(out, 1 if stage.startswith("compile") else 2)
        product = root / stage / ("object.o" if stage.startswith("compile") else "tool")
        need(inputs.bind(product) == out, "original produced file equals entire stdout")
        stdout[stage] = out
    need(inputs.bind(root / "compile-bootstrap/input.bin") == boot
         and inputs.bind(root / "compile-entropy/input.bin") == entropy
         and inputs.bind(root / "link-bootstrap/input.bin") == bootstrap_request(stdout["compile-bootstrap"])
         and inputs.bind(root / "link-entropy/input.bin") == bootstrap_request(stdout["compile-entropy"]),
         "exact compiler inputs and linker inputs contain the complete actual objects")
    image = inputs.bind(root / "generator-session-linker32", PINS["candidate"])
    need(image == stdout["link-entropy"] and len(image) == report["native_bytes"] == 450560
         and report["native_sha256"] == PINS["candidate"], "complete actual native linker image")
    exact_files = set(ROOT_FILES + STREAM_FILES + PRODUCT_FILES + ("build.json",))
    need({str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()} == exact_files,
         "all complete original cold outputs, no unobserved extra file")
    return report


def verify_pair(first, second, inputs):
    first, second = Path(first).absolute(), Path(second).absolute()
    need(first != second and not first.is_relative_to(second) and not second.is_relative_to(first),
         "distinct original cold output trees")
    verify_portable(inputs)
    reports = [verify_cold(root, inputs) for root in (first, second)]
    need(reports[0]["inputs"] == reports[1]["inputs"], "both actual cold builds bind all same original inputs")
    need(all(a != b for a, b in zip(reports[0]["processes"], reports[1]["processes"], strict=True)),
         "separate original observations for all four native processes")
    owned = set()
    for name in ROOT_FILES + STREAM_FILES + PRODUCT_FILES + ("build.json",):
        values = []
        for root in (first, second):
            values.append(inputs.bind(root / name))
            row = inputs.records[str(root / name)]
            identity = row["device"], row["inode"]
            need(row["links"] == 1 and identity not in owned, "unique independently owned original cold output")
            owned.add(identity)
        if name != "build.json":
            need(values[0] == values[1], "whole original file is reproduced: " + name)
        else:
            need(values[0] != values[1], "distinct complete original process receipts")
    return dict(status="PASS_TWO_ORIGINAL_LINKER32_COLD_BUILDS", input_files_per_build=412,
        primary_complete_files_compared=18, additional_product_copies_compared=4,
        native_processes_per_build=4, independent_original_outputs=len(owned),
        native_sha256=PINS["candidate"], restored_copies_counted_as_new_builds=False,
        cryptographic_process_attestation=False, application_executed=False)


def request(raw):
    need(raw[:8] == b"HIACGS01" and len(raw) >= 32, "actual generator request envelope")
    count, entry, reserved = struct.unpack_from("<3Q", raw, 8)
    need(1 <= count <= 64 and 1 <= entry <= 4096 and reserved == 0
         and raw[32:32 + entry] == b"step", "fixed actual request population and entry")
    cursor = 32 + entry
    for _ in range(count):
        need(cursor <= len(raw) - 8, "complete object extent")
        length = struct.unpack_from("<Q", raw, cursor)[0]
        cursor += 8
        need(64 <= length <= 1 << 20 and cursor <= len(raw) - length, "entire bounded actual object")
        elf(raw[cursor:cursor + length], 1)
        cursor += length
    need(cursor == len(raw), "exact complete request has no trailing byte")
    return count


def cases(small, large):
    yield "small", small, {"old": "small", "new": "small"}
    yield "large", large, {"old": None, "new": "large"}
    def word(offset, value):
        data = bytearray(small)
        struct.pack_into("<Q", data, offset, value)
        return bytes(data)
    wrong = b"__missing_linker_input32_entry__"
    bad = [
        ("empty-input", b""), ("bad-magic", b"X" + small[1:]), ("short-header", small[:31]),
        ("count-zero", word(8, 0)), ("count-65", word(8, 65)),
        ("entry-zero", word(16, 0)), ("entry-4097", word(16, 4097)),
        ("reserved-nonzero", word(24, 1)),
        ("wrong-entry", small[:16] + struct.pack("<Q", len(wrong)) + small[24:32] + wrong + small[36:]),
        ("truncated-object", small[:-1]), ("trailing-byte", small + b"\0")]
    for label, raw in bad:
        yield label, raw, {"old": None, "new": None}
    for size in (INPUT_LIMIT - 1, INPUT_LIMIT, INPUT_LIMIT + 1):
        yield "invalid-length-" + str(size), small + b"\0" * (size - len(small)), {"old": None, "new": None}


def execute(tool, data, path, label):
    path.mkdir()
    (path / "input.bin").write_bytes(data)
    row = dict(label=label, argv=[str(tool)], tool_sha256=sha(tool.read_bytes()),
        started=False, stdout_EOF=False, stderr_EOF=False, timed_out=False,
        started_wall_ns=time.time_ns(), stdin_bytes=len(data), stdin_sha256=sha(data))
    start = time.monotonic()
    child, stdout, stderr = None, b"", b""
    try:
        child = subprocess.Popen([str(tool)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, cwd=path, env={"PATH": ""}, start_new_session=True)
        row.update(started=True, pid=child.pid)
        try:
            stdout, stderr = child.communicate(data, timeout=30)
        except subprocess.TimeoutExpired:
            row["timed_out"] = True
            os.killpg(child.pid, signal.SIGKILL)
            stdout, stderr = child.communicate()
        row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
    finally:
        (path / "stdout.bin").write_bytes(stdout)
        (path / "stderr.bin").write_bytes(stderr)
        row.update(elapsed_seconds=time.monotonic() - start,
            stdout_bytes=len(stdout), stdout_sha256=sha(stdout), stderr_bytes=len(stderr), stderr_sha256=sha(stderr))
        save(path / "process.json", row)
    return row


def check_process(path, data, expected, tool_digest, inputs):
    row = document(inputs.bind(path / "process.json"))
    clean_process(row)
    need(type(row["pid"]) is int and row["pid"] > 0 and row["tool_sha256"] == tool_digest
         and type(row["started_wall_ns"]) is int and row["started_wall_ns"] > 0,
         "actual native process identity and exact tool bytes")
    need(inputs.bind(path / "input.bin") == data and row["stdin_bytes"] == len(data)
         and row["stdin_sha256"] == sha(data), "whole original explicit control input")
    stdout, stderr = inputs.bind(path / "stdout.bin"), inputs.bind(path / "stderr.bin")
    need((len(stdout), sha(stdout)) == (row["stdout_bytes"], row["stdout_sha256"])
         and (len(stderr), sha(stderr)) == (row["stderr_bytes"], row["stderr_sha256"]), "both entire original output streams")
    if expected is None:
        capacity = INPUT_LIMIT if tool_digest == PINS["candidate"] else 8 << 20
        refusal = 3 if len(data) > capacity else 2
        need(row["exit_code"] == refusal and stdout == stderr == b"",
             "original native filter refusal: space=3 or invalid=2, empty stdout and stderr")
    else:
        need(row["exit_code"] == 0 and stderr == b"" and stdout == expected, "entire linked ELF equals fixed original bytes")
        elf(stdout, 2)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "old-linker", "small-request", "small-elf", "large-request", "large-elf", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--replay", action="store_true")
    a = parser.parse_args()
    need(__debug__, "assertions enabled")
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    pair = verify_pair(a.first, a.second, inputs)
    small, large = inputs.bind(a.small_request), inputs.bind(a.large_request)
    expected = {"small": inputs.bind(a.small_elf), "large": inputs.bind(a.large_elf)}
    need(len(small) <= 8 << 20 and len(large) == 9025076 > 8 << 20, "actual old-limit and over-old-limit requests")
    counts = dict(small=request(small), large=request(large))
    for image in expected.values():
        elf(image, 2)
        need(len(image) <= 8 << 20, "application image limit remains eight MiB")
    original_tools = {"old": inputs.bind(a.old_linker, PINS["old_linker"]),
                      "new": inputs.bind(a.second / "generator-session-linker32", PINS["candidate"])}
    out = a.output.resolve()
    if not a.replay:
        out.mkdir(parents=True, exist_ok=False)
        (out / "tools").mkdir()
        for name, raw in original_tools.items():
            tool = out / "tools" / name
            tool.write_bytes(raw)
            tool.chmod(0o500)
    tools = {}
    for name, raw in original_tools.items():
        tools[name] = out / "tools" / name
        need(inputs.bind(tools[name]) == raw, "retained actual executable bytes")
    completed = []
    try:
        for label, data, expectations in cases(small, large):
            for name, expectation in expectations.items():
                path = out / (label + "-" + name)
                if not a.replay:
                    execute(tools[name], data, path, label + "-" + name)
                row = check_process(path, data, None if expectation is None else expected[expectation],
                    sha(original_tools[name]), inputs)
                completed.append(dict(label=label, tool=name, accepted=expectation is not None,
                    process_sha256=sha((path / "process.json").read_bytes()), input_bytes=len(data),
                    stdout_bytes=row["stdout_bytes"], exit_code=row["exit_code"]))
        need(len(completed) == 32 and sum(row["accepted"] for row in completed) == 3, "complete fixed 32-process matrix")
        expected_dirs = {row["label"] + "-" + row["tool"] for row in completed} | {"tools"}
        need({p.name for p in out.iterdir() if p.is_dir()} == expected_dirs, "all retained native control processes consumed")
        inputs.recheck()
        result = dict(schema="heptatorch.linker-input32.controls.v1",
            status="PASS_NATIVE_LINKER_INPUT32_CONTROLS" if not a.replay else "PASS_LINKER_INPUT32_FULL_STREAM_REPLAY",
            cold_pair=pair, controls=completed, native_processes=32, accepted_processes=3, clean_refusals=29,
            basic_refusal_classes=11, invalid_boundary_lengths=[INPUT_LIMIT - 1, INPUT_LIMIT, INPUT_LIMIT + 1],
            boundary_inputs_are_invalid_not_positive_capacity_proofs=True, actual_request_objects=counts,
            small_elf_sha256=sha(expected["small"]), large_elf_sha256=sha(expected["large"]),
            candidate_sha256=PINS["candidate"], inputs=inputs.records,
            all_complete_original_streams_rechecked=True, candidate_linker_executed=not a.replay,
            application_executed=False, native_runtime_qualified=False, full_pytorch_rewrite_complete=False)
        if a.replay:
            original = document((out / "report.json").read_bytes())
            need(original["controls"] == completed and original["inputs"] == inputs.records
                 and original["cold_pair"] == pair and original["candidate_linker_executed"] is True,
                 "complete original native result reconstructed from all literal streams")
        save(out / ("replay.json" if a.replay else "report.json"), result)
        print(json.dumps({key: value for key, value in result.items() if key not in ("controls", "inputs")}, sort_keys=True))
    except BaseException:
        save(out / ("replay-failure.json" if a.replay else "failure.json"),
            dict(completed=completed, traceback=traceback.format_exc(), inputs=inputs.records))
        raise


if __name__ == "__main__":
    main()
