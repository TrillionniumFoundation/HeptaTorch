#!/usr/bin/env python3
"""Replay the complete original975 reference readers from the fixed CI archive.

This is an archive audit, not a new Torch execution or native qualification.
The recorded source paths are restored only inside one fixed, closed directory
so that the original readers keep their complete invocation predicates.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import time
import traceback
import zipfile
import zlib

ARCHIVE = {"bytes": 41255611, "sha256": "37ad4607a1cc532e91216b1e7f383530811f204a04c20841a408f41f8d7f40e4"}
RECORDED = Path("/home/runner/work/_temp/heptatorch-original975-references-52869744747-1")
HEAD = "a8bf38d6e453ad5eb686d424a63303173fa20a2f"
DTYPES = {"torch.float16": (2, "float"), "torch.bfloat16": (2, "float"),
          "torch.float32": (4, "float"), "torch.float64": (8, "float"),
          "torch.complex64": (8, "complex"), "torch.complex128": (16, "complex"),
          "torch.bool": (1, "integer"), "torch.uint8": (1, "integer"),
          "torch.int8": (1, "integer"), "torch.int16": (2, "integer"),
          "torch.int32": (4, "integer"), "torch.int64": (8, "integer")}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def read_gzip(raw):
    decoder = zlib.decompressobj(31)
    data = decoder.decompress(raw, 64 * 1024 * 1024 + 1)
    need(len(data) <= 64 * 1024 * 1024 and decoder.eof
         and not decoder.unused_data and not decoder.unconsumed_tail,
         "one complete bounded gzip stream with no trailing member")
    need(decoder.flush() == b"", "entire gzip output already consumed")
    return data


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def snapshot(raw):
    need(type(raw) is dict and raw["dtype"] in DTYPES, "known fixed snapshot dtype")
    width, kind = DTYPES[raw["dtype"]]
    shape, strides = raw["shape"], raw["strides"]
    need(type(shape) is list and len(shape) == len(strides)
         and all(type(x) is int and x >= 0 for x in shape)
         and all(type(x) is int for x in strides)
         and type(raw["offset"]) is int and raw["width"] == width,
         "complete snapshot geometry")
    physical, logical = bytes.fromhex(raw["physical_hex"]), bytes.fromhex(raw["logical_hex"])
    count = math.prod(shape)
    need(count == raw["numel"] and len(logical) == count * width
         and len(physical) == raw["storage_bytes"], "complete physical and logical storage")
    reconstructed = bytearray()
    for indices in itertools.product(*(range(x) for x in shape)):
        offset = (raw["offset"] + sum(i * s for i, s in zip(indices, strides))) * width
        need(0 <= offset <= len(physical) - width, "every nonempty logical address is in storage")
        reconstructed.extend(physical[offset:offset + width])
    need(bytes(reconstructed) == logical, "all shape/stride/offset logical bytes independently reconstructed")
    return logical, width, kind


def is_zero(word, kind):
    if kind == "integer":
        return int.from_bytes(word, "little") == 0
    if kind == "complex":
        half = len(word) // 2
        return is_zero(word[:half], "float") and is_zero(word[half:], "float")
    mask = (1 << (8 * len(word) - 1)) - 1
    return (int.from_bytes(word, "little") & mask) == 0


def numeric_check(samples, observations):
    rows, total = [], 0
    for sample in samples:
        actual = observations[sample["id"]]
        sources = [snapshot(x) for x in actual["sources"]]
        source, width, kind = sources[0]
        expected = bytes(int(is_zero(source[i:i + width], kind))
                         for i in range(0, len(source), width))
        need(len(actual["results"]) == 1 and actual["calls"] == 1,
             "one exact original logical-not call per case")
        result = actual["results"][0]
        output, out_width, out_kind = snapshot(result["snapshot"])
        need(result["operation"] == "logical_not" and result["status"] == "success"
             and result["native_status"] == 0 and result["snapshot"]["dtype"] == "torch.bool"
             and result["snapshot"]["shape"] == actual["sources"][0]["shape"]
             and out_width == 1 and out_kind == "integer" and output == expected,
             "every observed Bool equals independent bit-level zero classification")
        total += len(output)
        rows.append({"id": sample["id"], "dtype": actual["sources"][0]["dtype"],
                     "logical_values": len(output), "input": pin(source), "output": pin(output),
                     "complete_physical_layout_reconstructed": True})
    return {"cases": len(rows), "logical_values": total, "rows": rows}


def audit(archive, output):
    began, cpu = time.monotonic(), time.process_time()
    raw = archive.read_bytes()
    need(pin(raw) == ARCHIVE, "entire API-pinned original archive")
    inventory, refs = {}, {}
    with zipfile.ZipFile(archive) as z:
        need(len(z.infolist()) == 352, "complete fixed archive inventory")
        for info in z.infolist():
            p = PurePosixPath(info.filename)
            need(not p.is_absolute() and ".." not in p.parts and "\\" not in info.filename
                 and str(p) == info.filename and not info.is_dir()
                 and info.filename not in inventory and not info.flag_bits & 1
                 and stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)
                 and info.file_size <= 32 * 1024 * 1024,
                 "closed unique regular-file archive inventory")
            data = z.read(info)
            need(len(data) == info.file_size, "whole archive member and CRC")
            inventory[info.filename] = pin(data)
            if info.filename.startswith("references/"):
                refs[info.filename[len("references/"):]] = data
    need(sum(x["bytes"] for x in inventory.values()) == 56331691,
         "all352 original member bytes consumed")
    need(len(refs) == 245 and sum(map(len, refs.values())) == 21416681,
         "complete original reference subtree")
    if RECORDED.exists():
        existing = {p.relative_to(RECORDED).as_posix(): p for p in RECORDED.rglob("*") if p.is_file()}
        need(set(existing) == set(refs), "existing replay directory has exactly the original245 files")
        for name, data in refs.items():
            need(not existing[name].is_symlink() and existing[name].read_bytes() == data,
                 "existing replay input remains complete and exact")
    else:
        need(shutil.disk_usage("/workspace").free > sum(map(len, refs.values())) + 12 * 1024 * 1024,
             "space for complete source-only restoration and unique reports")
        RECORDED.mkdir(parents=True)
        for name, data in refs.items():
            path = RECORDED / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
    pipeline = parse(refs["REPORT.json"])
    need(pipeline["head"] == HEAD and pipeline["run_id"] == "52869744747"
         and pipeline["status"] == "PASS_COMPLETE975_GENUINE_INDEPENDENT_TORCH_REFERENCES"
         and pipeline["cases"] == pipeline["calls"] == 975 and pipeline["error_calls"] == 0,
         "complete actual original pipeline")
    plan = parse(refs["reference-binding/SOURCE_PLAN.json"])
    repository = Path(plan["files"]["repository/tests/rankn_logical_not_v2/run.py"]["path"]).parents[2]
    need(repository == RECORDED / "reference-binding/reference-inputs/repository",
         "fixed original source namespace")
    for name, row in plan["files"].items():
        path = Path(row["path"])
        need(path.is_relative_to(RECORDED) and pin(path.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")},
             "all92 complete original source plan members")
    need(len(plan["files"]) == 92, "complete original source plan")
    gzip_rows = []
    for name, data in refs.items():
        if name.endswith(".gz"):
            expanded = read_gzip(data)
            gzip_rows.append({"name": name, "compressed": pin(data), "expanded": pin(expanded)})
            if name.endswith(".json.gz"):
                parse(expanded)
            elif name.endswith(".jsonl.gz"):
                need(expanded.endswith(b"\n"), "complete final JSONL newline")
                for line in expanded.splitlines():
                    parse(line)
    active = [True]
    attempts = []
    def guard(event, args):
        if not active[0]:
            return
        blocked = (event == "import" and (args[0] == "torch" or str(args[0]).startswith("torch.")))
        blocked |= event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp")
        blocked |= event.startswith("os.exec") or event.startswith("socket.connect")
        if event == "open":
            _, mode, flags = args
            blocked |= isinstance(flags, int) and bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            blocked |= isinstance(mode, str) and any(x in mode for x in "wax+")
        blocked |= event in ("os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.link", "os.symlink", "os.chmod", "os.utime", "os.truncate")
        if blocked:
            attempts.append(event)
            raise ValueError("archive reader attempted forbidden external effect: " + event)
    sys.dont_write_bytecode = True
    sys.addaudithook(guard)
    roles, complete_returns = {}, {}
    try:
        for role, folder, expected_count in (("original731", "rankn_logical_not_v2", 731),
                                             ("additional244", "r54_logical_not_smallint_v1", 244)):
            directory = RECORDED / ("reference-binding/actual-" + role)
            source = repository / "tests" / folder / ("run.py" if role == "original731" else "reference_readback.py")
            reader = load(source, "_archive_original_reader_" + role)
            samples, observations, report = reader.read_reference(directory)
            need(len(samples) == len(observations) == expected_count,
                 "all complete fixed reference cases")
            need(reader.read_reference(directory) == (samples, observations, report),
                 "both complete original reader returns identical")
            complete = encode({"samples": samples, "references": observations, "report": report})
            recorded = parse(refs["stage-" + role + "/COMPLETE_REFERENCE_READBACK.json"])
            need(pin(complete) == recorded["lossless_complete_python_result"],
                 "entire original Python return exactly matches live CI identity")
            install = load(repository / "tests" / folder / "installation_readback.py",
                           "_archive_original_installation_" + role).read(directory, report)
            need(install == recorded["full_immutable_installation"],
                 "whole unchanged original installation reader result")
            numeric = numeric_check(samples, observations)
            roles[role] = {"original_complete_reader_source": pin(source.read_bytes()),
                           "complete_python_return": pin(complete), "installation": install,
                           "numeric": numeric, "gradient_descriptor_cases": sum("gradient" in s for s in samples),
                           "original_reader_replayed_twice": True}
            complete_returns[role] = zlib.compress(complete, 9)
        for name, data in refs.items():
            need((RECORDED / name).read_bytes() == data, "all245 restored inputs unchanged after full replay")
    finally:
        active[0] = False
    need(not attempts and sum(r["numeric"]["cases"] for r in roles.values()) == 975
         and sum(r["numeric"]["logical_values"] for r in roles.values()) == 170396,
         "all975 calls and170396 Bool values without external effects")
    need(pin(archive.read_bytes()) == ARCHIVE, "complete original ZIP unchanged")
    output.mkdir(parents=True)
    returns = {}
    for role, compressed in complete_returns.items():
        path = output / (role + ".complete-reader-result.json.zlib")
        path.write_bytes(compressed)
        returns[role] = {"path": str(path), **pin(compressed)}
    result = {"schema": "heptatorch.root.original975-archive-audit.v2",
              "status": "PASS_COMPLETE_ORIGINAL975_READERS_AND170396_BOOL_VALUES",
              "archive": ARCHIVE, "original_head": HEAD, "original_run": 52869744747,
              "archive_members": inventory, "reference_members": len(refs),
              "strict_single_gzip_streams": gzip_rows, "roles": roles,
              "complete_reader_returns": returns, "forbidden_effect_attempts": attempts,
              "Torch_executed": False, "native_executed": False, "native_qualification": None,
              "full_SOURCE_admission": None, "full_pytorch_rewrite_complete": False,
              "new_archive_audit_not_recovered_historical_report": True,
              "cpu_seconds": time.process_time() - cpu, "elapsed_seconds": time.monotonic() - began}
    encoded = encode(result)
    (output / "REPORT.json").write_bytes(encoded)
    print(json.dumps({"status": result["status"], "report": pin(encoded), "roles": list(roles),
                      "cpu_seconds": result["cpu_seconds"], "elapsed_seconds": result["elapsed_seconds"]}))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    need(args.output.is_absolute() and not args.output.exists(), "fresh absolute output directory")
    audit(args.archive, args.output)


if __name__ == "__main__":
    main()
