"""Native-only test transport helpers; no Torch import or tensor execution model."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MASK = (1 << 64) - 1
DTYPE = {"torch.float32": 0, "torch.bool": 1, "torch.int64": 2,
         "torch.float64": 4, "torch.float16": 5, "torch.bfloat16": 6}
PINS = {
    "tests/rankn_shape_views/cases.py": "4773eedf20dcec661f4340af6d0acc769d9973d76f1706d010cc8d9b6451e384",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_tensor/cases.py": "9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432",
    "tests/rankn_views/cases.py": "3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1",
}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(relative, name):
    path = REPO / relative
    if relative in PINS:
        need(sha(path.read_bytes()) == PINS[relative], "frozen helper identity " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def pin_helpers():
    for relative, digest in PINS.items():
        need(sha((REPO / relative).read_bytes()) == digest, "frozen helper identity " + relative)


def references(reference):
    with gzip.open(reference / "observations.jsonl.gz", "rt") as stream:
        for line in stream:
            yield json.loads(line)


def geometry(row):
    values = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"],
              *row["shape"], *row["strides"]]
    return struct.pack("<" + "Q" * len(values), *values)


def create(wire, row):
    shape = geometry(row)
    data = bytes.fromhex(row["physical_hex"])
    return (147, 1, 1, wire.Payload(shape), len(shape), wire.Payload(data), len(data), 0)


def operation(wire, source, row):
    action, dimensions = row["action"], row["dims"]
    need(action in (1, 2, 3, 4), "declared shape-view action")
    if action in (1, 3):
        need(len(dimensions) == 1, "one ordinary axis argument")
        return (161, 1, action, source, dimensions[0], 0, 0, 0)
    if action == 2:
        need(dimensions == [], "all-axis squeeze has no arguments")
        return (161, 1, action, source, 0, 0, 0, 0)
    axes = struct.pack("<" + "q" * len(dimensions), *dimensions)
    return (161, 1, action, source, wire.Payload(axes), len(dimensions), 0, 0)


def refusal(row):
    if row["status"] == "error":
        need(row["exception_type"] in ("IndexError", "RuntimeError"), "actual ordinary API exception mapping")
        return 2 if row["exception_type"] == "IndexError" else 7
    need(row["status"] == "success", "literal reference result status")
    result = row["result"]
    need(len(result["shape"]) <= 64 and all(value >= 0 for value in result["shape"] + result["strides"]),
         "this ordinary reference contains only admitted nonnegative geometry")
    return 0


def observed_tensor(memory, handle, expected, query, read, *, is_view, base_handle):
    tensor = memory.tensor(handle)
    for key in ("shape", "strides", "offset", "numel", "width", "storage_bytes", "physical_hex", "logical_hex"):
        need(tensor[key] == expected[key], ("literal actual Torch result", key, handle))
    need(tensor["dtype"] == DTYPE[expected["dtype"]] and tensor["version"] == 0,
         "literal dtype and unmodified Version")
    need(tensor["is_view"] is is_view and tensor["base_handle"] == base_handle,
         "actual view flag and diagnostic root Tensor identity")
    raw = query["payload"]
    need(len(raw) % 8 == 0, "whole metadata words")
    words = struct.unpack("<" + "Q" * (len(raw) // 8), raw)
    expected_query = (1, tensor["dtype"], tensor["rank"], tensor["numel"], tensor["offset"],
                      tensor["storage_bytes"] // tensor["width"], tensor["storage"], tensor["version_handle"],
                      0, 0, int(is_view), base_handle, tensor["geometry_hold"], tensor["geometry_bytes"],
                      *expected["shape"], *expected["strides"])
    need(words == expected_query and query["opcode"] == read["opcode"] == 147
         and query["value"] == read["value"] == handle,
         "complete public query binds physical Tensor, Storage, Version, base and geometry")
    need(read["payload"].hex() == expected["logical_hex"], "literal actual Torch logical bytes")
    return tensor


class Run:
    def __init__(self, binary, path, cas, wire, observer):
        self.path, self.cas, self.wire, self.observer = path, cas, wire, observer
        path.mkdir()
        self.session = wire.Session(binary, directory=path / "transport")
        self.frames = (path / "frames.jsonl").open("x")
        self.owners = (path / "owners.jsonl").open("x")
        self.frame_count = self.owner_count = self.rollback_bytes = self.readonly_bytes = 0
        self.closed = False

    def owner(self, label):
        state = self.session.owner()
        digest = self.cas.put(state["bytes"])
        row = dict(label=label, frame=self.session.frames, pid=self.session.pid,
                   pointer=state["pointer"], length=state["length"], live=state["live"], sha256=digest)
        self.owners.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
        self.owners.flush()
        self.owner_count += 1
        return state

    def call(self, commands, *, label, error=0, readonly=False):
        before = self.owner(label + "-before") if error or readonly else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, results = self.wire.parse(response)
        row = dict(frame=self.session.frames, pid=self.session.pid, label=label, expected_status=error,
                   observed_status=status, commands=len(commands), request_sha256=sha(request),
                   response_sha256=sha(response), request_bytes=len(request), response_bytes=len(response))
        if error or readonly:
            after = self.owner(label + "-after")
            row.update(owner_before_sha256=sha(before["bytes"]), owner_after_sha256=sha(after["bytes"]),
                       owner_length=before["length"], rollback=bool(error), readonly=readonly,
                       owner_before_pointer=before["pointer"], owner_after_pointer=after["pointer"])
            same = before["length"] == after["length"] and before["bytes"] == after["bytes"]
            if error:
                same = same and before == after
                self.rollback_bytes += before["length"]
            else:
                self.readonly_bytes += before["length"]
            row["complete_owner_unchanged"] = same
        self.frames.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
        self.frames.flush()
        self.frame_count += 1
        need(status == error, (label, "native transaction status", status, error))
        if error or readonly:
            need(row["complete_owner_unchanged"], (label, "complete actual Owner bytes unchanged"))
        if error:
            need(not results, (label, "rejected transaction publishes no partial result"))
        else:
            need(len(results) == len(commands) and [r["opcode"] for r in results] == [c[0] for c in commands],
                 (label, "complete successful response count and opcode order"))
        return results

    def finish(self):
        self.session.finish()
        self.frames.close()
        self.owners.close()
        self.closed = True
        transport = (self.path / "transport/transport.json").read_bytes()
        result = dict(pid=self.session.pid, exit_code=self.session.exit_code, frames=self.frame_count,
                      owner_observations=self.owner_count, rollback_bytes=self.rollback_bytes,
                      readonly_bytes=self.readonly_bytes, stdin_EOF=True, stdout_EOF=True, stderr_EOF=True,
                      extra_stdout_bytes=0, stderr_bytes=0, owner_session_finish_returned=True,
                      owner_client_sha256=PINS["tests/differentiable_view_native_review/owner_client.py"],
                      transport_sha256=sha(transport))
        save(self.path / "termination.json", result)
        return result

    def failure(self):
        if not self.closed:
            self.frames.close()
            self.owners.close()
            self.closed = True
        self.session.close_input()
        until = time.monotonic() + 5
        while self.session.poll() is None and time.monotonic() < until:
            time.sleep(.005)
        save(self.path / "failed-termination.json", dict(pid=self.session.pid, exit_code=self.session.poll(),
                                                        frames=self.frame_count, successful_termination=False))
