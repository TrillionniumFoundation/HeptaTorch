"""New post-reset qualification helpers; frozen actual Torch rows are unchanged.

This file was reconstructed after the local temporary executor was lost. It is
not asserted to be byte-identical to the lost native/replay controllers.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_SHA = "01828128a8af7db4cd59c755b2cb8ad517594310a257531214b535045a99b5c2"
DTYPE = {"torch.float32": 0, "torch.bool": 1, "torch.int64": 2,
         "torch.float64": 4, "torch.float16": 5, "torch.bfloat16": 6}
PINS = {
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


inputs = module(HERE / "cases.py", "recovered_join_frozen_cases")


def pin_helpers():
    for name, digest in PINS.items():
        need(sha((ROOT / name).read_bytes()) == digest, "fixed helper " + name)


def reference(path):
    raw = (path / "observations.jsonl.gz").read_bytes()
    report = json.loads((path / "report.json").read_text())
    process = json.loads((path / "process.json").read_text())
    need(sha(raw) == report["observations_sha256"] == REFERENCE_SHA,
         "exact original actual Torch observations")
    need(report["status"] == "PASS_RANKN_JOIN_PINNED_TORCH_REFERENCE"
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2"
         and report["package_files_before"] == report["package_files_after"], "fixed reference backend")
    for name, digest in report["sources"].items():
        need(sha((HERE / name).read_bytes()) == digest, "exact executed reference source")
    need(sha((HERE / "collect_reference.py").read_bytes()) == process["collector_sha256"],
         "exact surviving original collector")
    for name in ("stdout", "stderr"):
        stream = (path / ("process." + name)).read_bytes()
        need(len(stream) == process[name + "_bytes"] and sha(stream) == process[name + "_sha256"]
             and process[name + "_EOF"] is True, "complete original reference stream " + name)
    need(process["exit_code"] == 0 and process["stderr_bytes"] == 0
         and json.loads((path / "process.stdout").read_text().splitlines()[-1]) == report,
         "actual reference child exit and terminal report")
    rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    recipes = list(inputs.cases())
    need(len(rows) == len(recipes) == report["cases"] == 3386
         and [row["input"] for row in rows] == recipes
         and inputs.digest(recipes) == report["cases_sha256"], "complete frozen input population")
    need(sum(row["status"] == "success" for row in rows) == report["successes"] == 2834
         and sum(row["status"] == "error" for row in rows) == report["errors"] == 552,
         "fixed success and error population")
    return report, rows


def metadata(query, read, handle, expected):
    raw = query["payload"]
    need(len(raw) % 8 == 0, "complete metadata words")
    q = struct.unpack("<" + "Q" * (len(raw) // 8), raw)
    rank = len(expected["shape"])
    need(query["opcode"] == read["opcode"] == 147 and query["value"] == read["value"] == handle,
         "query and read bind actual result handle")
    need(len(q) == 14 + 2 * rank
         and q[:6] == (1, DTYPE[expected["dtype"]], rank, expected["numel"], expected["offset"],
                      expected["storage_bytes"] // expected["width"])
         and q[8:12] == (0, 0, 0, 0)
         and list(q[14:14 + rank]) == expected["shape"]
         and list(q[14 + rank:]) == expected["strides"], "literal reference public metadata")
    need(read["payload"].hex() == expected["logical_hex"], "literal actual Torch logical bytes")
    need(handle >> 24 & 255 == 1 and q[6] >> 24 & 255 == 2 and q[7] >> 24 & 255 == 3,
         "typed public Tensor/Storage/Version")
    return q


def tensor(memory, handle, expected, query=None):
    value = memory.tensor(handle)
    need(value["dtype"] == DTYPE[expected["dtype"]] and value["version"] == 0,
         "same dtype and unchanged version")
    for field in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex"):
        need(value[field] == expected[field], "literal complete physical " + field)
    if query is not None:
        need(query[6:8] == (value["storage"], value["version_handle"])
             and query[12:14] == (value["geometry_hold"], value["geometry_bytes"]),
             "public metadata names actual physical Storage/Version/geometry owners")
    return value


def witness(memory, handle):
    public = memory.row(1, handle)
    node = memory.node(public[6])
    storage, data = memory.storage(node[27])
    version = memory.row(3, node[28])
    geometry = None
    if node[0] > 4:
        hold = memory.row(6, node[13])
        geometry = hold, memory.storage(hold[2])
    return public, node, storage, data, version, geometry


def empty(memory):
    need(memory.live_tensor_count() == 0 and not memory.geometry_holds(), "complete Tensor and geometry cleanup")


def frame_parts(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(len(raw) - offset >= 16, "complete transport header")
        found, size = struct.unpack_from("<8sQ", raw, offset)
        offset += 16
        need(found == magic and 32 <= size <= 1 << 20 and offset + size <= len(raw), "complete bounded frame")
        result.append(raw[offset:offset + size]); offset += size
    return result


def request(raw):
    magic, count, size, reserved = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORCH03" and size == len(raw) and reserved == 0
         and 32 + 64 * count <= size, "complete request records")
    return [struct.unpack_from("<8Q", raw, 32 + 64 * i) for i in range(count)]


def response(raw):
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORSP03" and version == 3, "object response format")
    if status:
        need(count == 0 and len(raw) == 32, "failure publishes no partial result")
        return status, []
    records, offset = [], 32
    for _ in range(count):
        need(offset + 32 <= len(raw), "complete response record")
        op, error, value, size = struct.unpack_from("<4Q", raw, offset); offset += 32
        need(error == 0 and offset + size <= len(raw), "complete successful payload")
        records.append(dict(opcode=op, value=value, payload=raw[offset:offset + size])); offset += size
    need(offset == len(raw), "no trailing response bytes")
    return 0, records
