#!/usr/bin/env python3
"""Archive-only, independent request and physical replay of opcode159 controls.

This reader imports no controller, transport client, Torch or HIA executor.
Only SHA-pinned byte decoders and the complete cold-build reader are loaded.
"""
import argparse
import collections
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

MASK = (1 << 64) - 1
WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
RANKS = (0, 1, 4, 5, 63, 64)
CONTROLLER = "21d1a2f8f2076499e62caaf737b96b12c57def3e372e11b595e20008d1311f44"
PINS = {
    "tests/rankn_views/support.py": "e4f99af41555710b991521a1eb0134eae4018d3a62774cab87ce0c2d70da094f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_views/build_binding.py": "6a851e1e46f688e0753b6ba6a197fe78c2fbf56fc61768fd14997d58f5982891",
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


def read(path):
    need(path.is_file() and not path.is_symlink(), "regular evidence file " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
         (after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns) and len(raw) == before.st_size,
         "stable full evidence read")
    return raw


def document(path):
    return json.loads(read(path))


def lines(path):
    return [json.loads(line) for line in read(path).splitlines()]


def load(path, digest, name):
    need(sha(read(path)) == digest, "pinned pure reader " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


class Payload:
    def __init__(self, raw, alignment=8):
        self.raw, self.alignment = raw, alignment


def packet(commands):
    offset = 32 + 64 * len(commands)
    table, tail = bytearray(), bytearray()
    for command in commands:
        row = []
        for word in command:
            if isinstance(word, Payload):
                tail.extend(b"\0" * (-(offset + len(tail)) % word.alignment))
                row.append(offset + len(tail)); tail.extend(word.raw)
            else:
                row.append(word & MASK)
        need(1 <= len(row) <= 8, "whole command width")
        table.extend(struct.pack("<8Q", *row, *([0] * (8 - len(row)))))
    return b"HTORCH03" + struct.pack("<3Q", len(commands), offset + len(tail), 0) + table + tail


def frames(path, magic):
    raw = read(path); cursor = 0; result = []
    while cursor < len(raw):
        need(cursor + 16 <= len(raw), "complete outer frame header")
        actual, size = struct.unpack_from("<8sQ", raw, cursor); cursor += 16
        need(actual == magic and 32 <= size <= 1048576 and cursor + size <= len(raw), "bounded complete outer frame")
        result.append(raw[cursor:cursor + size]); cursor += size
    return result


def decode(raw):
    need(len(raw) >= 32, "complete reply prefix")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORSP03" and version == 3, "literal reply schema")
    if status:
        need(count == 0 and len(raw) == 32, "refusal has no partial result")
        return status, []
    cursor, result = 32, []
    for _ in range(count):
        need(cursor + 32 <= len(raw), "complete reply record")
        opcode, error, value, size = struct.unpack_from("<4Q", raw, cursor); cursor += 32
        need(error == 0 and cursor + size <= len(raw), "complete successful result payload")
        result.append(dict(opcode=opcode, value=value, payload=raw[cursor:cursor + size])); cursor += size
    need(cursor == len(raw), "no unparsed reply tail")
    return 0, result


def ref(number):
    need(1 <= number <= 16383, "reference ordinal domain")
    return 0xFE000000 | number


def source(dtype, rank):
    dimensions, strides, storage = ([], [], 3) if rank == 0 else ([3], [2], 7) if rank == 1 else (
        [2, 3] + [1] * (rank - 2), [7, 2] + [1] * (rank - 2), 14)
    width = WIDTH[dtype]
    data = b"".join(struct.pack("<Q", 2 + 37 * i)[:width] for i in range(storage))
    # Bool has a one-byte physical representation with literal modulo wrap.
    if width == 1:
        data = bytes((2 + 37 * i) & 255 for i in range(storage))
    return dict(dtype=dtype, shape=dimensions, strides=strides, offset=1,
                storage_elements=storage, physical_hex=data.hex())


def creation(row):
    geometry = [row["dtype"], len(row["shape"]), row["offset"], row["storage_elements"], *row["shape"], *row["strides"]]
    raw = struct.pack("<" + "Q" * len(geometry), *geometry); data = bytes.fromhex(row["physical_hex"])
    return (147, 1, 1, Payload(raw), len(raw), Payload(data), len(data), 0)


def transpose(handle, a=0, b=0):
    return (159, 1, 1, handle, a, b, 0, 0)


def permute(handle, dimensions):
    axes = list(dimensions)
    raw = b"".join(struct.pack("<Q", dim & MASK) for dim in axes)
    return (159, 1, 2, handle, Payload(raw), len(axes), 0, 0)


def reorder(row, axes):
    return dict(row, shape=[row["shape"][i] for i in axes], strides=[row["strides"][i] for i in axes])


def swap(row, a, b):
    order = list(range(len(row["shape"])))
    if order:
        a %= len(order); b %= len(order); order[a], order[b] = order[b], order[a]
    return reorder(row, order)


def tensor(memory, token, row, query, logical, base=0):
    actual = memory.tensor(token)
    width, physical = WIDTH[row["dtype"]], bytes.fromhex(row["physical_hex"])
    wanted = bytearray()
    for indices in itertools.product(*(range(length) for length in row["shape"])):
        element = row["offset"] + sum(index * stride for index, stride in zip(indices, row["strides"]))
        need(0 <= element < row["storage_elements"], "literal physical address domain")
        wanted += physical[element * width:(element + 1) * width]
    expected = dict(dtype=row["dtype"], shape=row["shape"], strides=row["strides"], offset=row["offset"],
                    numel=math.prod(row["shape"]), width=width, storage_bytes=len(physical),
                    physical_hex=physical.hex(), logical_hex=wanted.hex(), version=0,
                    is_view=bool(base), base_handle=base)
    for name, value in expected.items():
        need(actual[name] == value, "physical literal result " + name)
    words = [1, row["dtype"], len(row["shape"]), expected["numel"], row["offset"], row["storage_elements"],
             actual["storage"], actual["version_handle"], 0, 0, int(bool(base)), base,
             actual["geometry_hold"], actual["geometry_bytes"], *row["shape"], *row["strides"]]
    need(query["opcode"] == logical["opcode"] == 147 and query["value"] == logical["value"] == token,
         "public query/read identify the actual Tensor")
    need(query["payload"] == struct.pack("<" + "Q" * len(words), *words) and logical["payload"] == wanted,
         "every query word and every logical read byte")
    return actual


class Session:
    def __init__(self, root, bound, observer, cas, expected):
        self.path, self.observer, self.cas = root, observer, cas
        self.requests = frames(root / "transport/requests.frames.bin", b"HTOWNR01")
        self.responses = frames(root / "transport/responses.frames.bin", b"HTOWNS01")
        self.rows = lines(root / "frames.jsonl"); self.owners = lines(root / "owners.jsonl")
        self.transport = document(root / "transport/transport.json"); self.terminal = document(root / "termination.json")
        self.pid = self.terminal["pid"]
        self.at = self.owner_at = self.rollback = self.readonly = self.observed_bytes = self.refusals = 0
        need(dict(self.terminal, name=root.name) == expected, "complete session report binding")
        need(self.pid == self.transport["pid"] > 0 and self.terminal["exit_code"] == self.transport["exit_code"] == 0,
             "actual child PID and clean exit")
        need(self.terminal["stdin_EOF"] is self.terminal["stdout_EOF"] is self.terminal["stderr_EOF"] is True
             and self.terminal["stderr_bytes"] == self.terminal["extra_stdout_bytes"] == 0
             and self.terminal["owner_session_finish_returned"] is True, "complete EOF and empty stderr")
        need(self.terminal["owner_client_sha256"] == PINS["tests/differentiable_view_native_review/owner_client.py"],
             "pinned executed EOF observer")
        need(self.transport["executable_sha256"] == bound["native_sha256"]
             and self.transport["responses_before_stdin_eof"] is True
             and self.terminal["transport_sha256"] == sha(read(root / "transport/transport.json")), "native image and transport identity")
        need(len(self.requests) == len(self.responses) == len(self.rows) == len(self.transport["rows"])
             == self.transport["frames"] == self.terminal["frames"], "all original frames retained")
        need(len(self.owners) == self.terminal["owner_observations"], "all original Owner observations retained")

    def owner(self, label):
        need(self.owner_at < len(self.owners), "missing full Owner")
        row = self.owners[self.owner_at]; self.owner_at += 1
        need(set(row) == {"label", "frame", "pid", "pointer", "length", "live", "sha256"}
             and row["label"] == label and row["frame"] == self.at and row["pid"] == self.pid,
             "independent Owner label/frame/PID binding")
        need(row["pointer"] > 0 and 0 < row["length"] <= 64 << 20 and row["live"] == 1, "owned process memory range")
        raw = self.cas.get(row["sha256"], row["length"])
        self.observed_bytes += len(raw)
        return row, raw

    def memory(self, label):
        row, raw = self.owner(label)
        return self.observer.Memory(raw)

    def call(self, commands, label, error=0, readonly=False):
        before = self.owner(label + "-before") if error or readonly else None
        need(self.at < len(self.rows), "missing raw transaction")
        request, reply, row = self.requests[self.at], self.responses[self.at], self.rows[self.at]
        transport = self.transport["rows"][self.at]; self.at += 1
        need(request == packet(commands), "every original request byte independently reconstructed: " + label)
        need(transport == dict(frame=self.at, pid=self.pid, response_bytes=len(reply), stdin_open=True),
             "complete actual transport frame row")
        status, values = decode(reply)
        need(status == error, (label, "literal expected transaction status", status, error))
        expected = dict(frame=self.at, pid=self.pid, label=label, expected_status=error, observed_status=status,
                        commands=len(commands), request_sha256=sha(request), response_sha256=sha(reply),
                        request_bytes=len(request), response_bytes=len(reply))
        if error or readonly:
            after = self.owner(label + "-after")
            b, a = before[0], after[0]
            need(before[1] == after[1] and b["length"] == a["length"], "all committed Owner bytes unchanged")
            if error:
                need(b["pointer"] == a["pointer"] and b["live"] == a["live"], "refusal preserves actual Owner pointer/liveness")
                self.rollback += b["length"]; self.refusals += 1
            else:
                self.readonly += b["length"]
            expected.update(owner_before_sha256=b["sha256"], owner_after_sha256=a["sha256"], owner_length=b["length"],
                            rollback=bool(error), readonly=readonly, owner_before_pointer=b["pointer"],
                            owner_after_pointer=a["pointer"], complete_owner_unchanged=True)
        need(row == expected, "entire recorded frame attestation derived from raw bytes")
        if not error:
            need(len(values) == len(commands) and [v["opcode"] for v in values] == [c[0] for c in commands],
                 "complete ordered successful results")
        return values

    def finish(self):
        need(self.at == len(self.rows) and self.owner_at == len(self.owners), "no unused original frame or Owner")
        need(self.rollback == self.terminal["rollback_bytes"] and self.readonly == self.terminal["readonly_bytes"],
             "whole-Owner rollback/readonly byte census")


def chain(session, dtype, rank):
    label, row = f"chain-d{dtype}-r{rank:02d}", source(dtype, rank)
    created = session.call([creation(row), (147, 1, 2, ref(1)), (147, 1, 3, ref(1))], label + "-create")
    root = created[0]["value"]; need(not created[0]["payload"], "source response schema")
    memory = session.memory(label + "-created")
    tensor(memory, root, row, created[1], created[2]); memory.population([root], [root])
    before = session.observer.source_witness(memory, root)
    first = swap(row, 0, rank - 1); second = reorder(first, list(reversed(range(rank))))
    commands = [transpose(root, 0, rank - 1), (147, 1, 2, ref(1)), (147, 1, 3, ref(1)),
                permute(ref(1), reversed(range(rank))), (147, 1, 2, ref(4)), (147, 1, 3, ref(4)),
                transpose(ref(4)), (147, 1, 2, ref(7)), (147, 1, 3, ref(7))]
    results = session.call(commands, label + "-views")
    live = session.memory(label + "-all-live"); handles = []
    for i, expected in enumerate((first, second, second)):
        result, query, logical = results[3 * i:3 * i + 3]
        need(not result["payload"], "view-only result schema")
        handles.append(result["value"])
        tensor(live, handles[-1], expected, query, logical, root)
    need(len(set([root] + handles)) == 4, "four fresh physical Tensor identities")
    live.population([root] + handles, [root] + handles)
    session.observer.unchanged_source(before, session.observer.source_witness(live, root), 3)
    session.call(commands + [(159, 1, 0, root, 0, 0, 0, 0)], label + "-late-rollback", 7)
    released = session.call([(147, 1, 5, root), (147, 1, 5, handles[0])], label + "-release-root-intermediate")
    need(all(v["value"] == 1 and not v["payload"] for v in released), "root/intermediate public releases")
    kept = session.memory(label + "-root-retained")
    population = kept.population([root] + handles[1:], handles[1:])
    need(population[root]["public_count"] == 0 and population[root]["view_children"] == 2, "two flattened root owners")
    expected_before = dict(before); node = list(before["node"]); node[25] = 0; expected_before["node"] = tuple(node)
    session.observer.unchanged_source(expected_before, session.observer.source_witness(kept, root), 2)
    session.call([transpose(root)], label + "-stale-root", 1)
    queries = [(147, 1, a, h) for h in handles[1:] for a in (2, 3)]
    survivors = session.call(queries, label + "-survivors", readonly=True)
    physical = session.memory(label + "-survivors-physical"); physical.population([root] + handles[1:], handles[1:])
    for i, handle in enumerate(handles[1:]):
        tensor(physical, handle, second, survivors[2 * i], survivors[2 * i + 1], root)
    final = session.call([(147, 1, 5, h) for h in handles[1:]], label + "-cleanup")
    need(all(v["value"] == 1 and not v["payload"] for v in final), "last view releases")
    session.memory(label + "-empty").population([], [])
    return dict(id=label, dtype=dtype, rank=rank, root=root, views=handles,
                literal_bytes=True, true_flattened_root=True, all_owners_reclaimed=True)


def protocol(session):
    row = source(2, 5)
    created = session.call([creation(row), (147, 1, 2, ref(1)), (147, 1, 3, ref(1))], "protocol-create")
    root = created[0]["value"]
    memory = session.memory("protocol-created")
    value = tensor(memory, root, row, created[1], created[2]); memory.population([root], [root])
    witness = session.observer.source_witness(memory, root)
    failures = []

    def reject(label, commands, status):
        session.call(commands, label, status); failures.append(dict(label=label, status=status))

    for action in (1, 2):
        original = transpose(root, 0, 1) if action == 1 else permute(root, range(5))
        for version in (0, 2, MASK):
            command = list(original); command[1] = version
            reject(f"protocol-version-a{action}-{version}", [command], 7)
        for word in (6, 7):
            for reserved in (1, MASK):
                command = list(original); command[word] = reserved
                reject(f"protocol-reserved-a{action}-w{word}-{reserved}", [command], 7)
        invalid = [0, MASK, value["storage"], value["version_handle"], value["geometry_hold"], value["geometry_storage"], ref(1)]
        for number, bad in enumerate(invalid):
            command = list(original); command[3] = bad
            reject(f"protocol-handle-a{action}-{number}", [command], 1)
    for action in (0, 3, MASK):
        reject(f"protocol-action-{action}", [(159, 1, action, root, 0, 0, 0, 0)], 7)
    transpose_axes = [(-6, 0), (5, 0), (0, -6), (0, 5),
                      (-(1 << 63), 0), ((1 << 63) - 1, 0), (0, -(1 << 63)), (0, (1 << 63) - 1)]
    for number, axes in enumerate(transpose_axes):
        reject(f"protocol-transpose-domain-{number}", [transpose(root, *axes)], 2)
    for number, axes in enumerate(([-6, 1, 2, 3, 4], [5, 1, 2, 3, 4],
                                   [0, 1, 2, 3, -(1 << 63)], [0, 1, 2, 3, (1 << 63) - 1])):
        reject(f"protocol-permute-domain-{number}", [permute(root, axes)], 2)
    for number, axes in enumerate(([0, 0, 2, 3, 4], [0, -5, 2, 3, 4], [4, 3, 2, 1, -1], [0, 1, 2, 3, -2])):
        reject(f"protocol-permute-duplicate-{number}", [permute(root, axes)], 7)
    for count in (0, 4, 6, MASK):
        command = list(permute(root, range(5))); command[5] = count
        reject(f"protocol-permute-count-{count}", [command], 7)
    for pointer in (0, 32, 95, 96, 97, 1 << 63, MASK - 7, MASK):
        reject(f"protocol-payload-{pointer}", [(159, 1, 2, root, pointer, 5, 0, 0)], 100)
    short = list(permute(root, range(4))); short[5] = 5
    reject("protocol-payload-short", [short], 100)
    reject("protocol-payload-before-entire-table", [(159, 1, 2, root, 96, 5, 0, 0), (147, 1, 2, root)], 100)
    precedence = [
        ("version-before-handle", (159, 0, 1, 0, MASK, MASK, 0, 0), 7),
        ("action-before-handle", (159, 1, 0, 0, MASK, MASK, 0, 0), 7),
        ("reserved-before-handle", (159, 1, 1, 0, 0, 0, 1, 0), 7),
        ("handle-before-count", (159, 1, 2, 0, 0, 0, 0, 0), 1),
    ]
    for name, command, status in precedence:
        reject("protocol-" + name, [command], status)
    reject("protocol-axis-before-duplicate", [permute(root, [5, 0, 0, 3, 4])], 2)
    reject("protocol-duplicate-before-axis", [permute(root, [0, 0, 5, 3, 4])], 7)
    scalar = session.call([creation(source(2, 0))], "protocol-scalar-create")[0]["value"]
    session.memory("protocol-scalar-live").population([root, scalar], [root, scalar])
    for name, command, status in (
        ("scalar-count", permute(scalar, [0]), 7),
        ("scalar-empty-payload", (159, 1, 2, scalar, 0, 0, 0, 0), 100),
        ("scalar-first-axis", transpose(scalar, 1, 0), 2),
        ("scalar-second-axis", transpose(scalar, 0, -2), 2),
    ): reject("protocol-" + name, [command], status)
    legacy_create = (1, 1, 1, 2, 0, 0, 0, Payload(struct.pack("<ff", 2., -3.), 4))
    grad = session.call([legacy_create], "protocol-grad-create")[0]["value"]
    grad_memory = session.memory("protocol-grad-live")
    grad_node = grad_memory.node(grad_memory.row(1, grad)[6])
    need(grad_node[4] == 1 and grad_node[72] == 0 and grad_node[0:2] == (1, 2), "physical requires-grad F32 leaf")
    need(grad_memory.storage(grad_node[27])[1] == struct.pack("<ff", 2., -3.), "original AD leaf data")
    reject("protocol-noAD-transpose", [transpose(grad)], 7)
    reject("protocol-noAD-permute", [permute(grad, [0])], 7)
    reject("protocol-noAD-before-axis", [transpose(grad, MASK >> 1, 0)], 7)
    seventeen = struct.unpack("<I", struct.pack("<f", 17.))[0]
    late = [
        ("view-version", [transpose(root), (159, 0, 1, root)], 7),
        ("new-root-view-action", [creation(source(2, 64)), transpose(ref(1)), (159, 1, 0, root)], 7),
        ("release-root-use", [(147, 1, 5, root), transpose(root)], 1),
        ("view-release-use", [transpose(root), (147, 1, 5, ref(1)), transpose(ref(1))], 1),
        ("legacy-mutation-axis", [(12, grad, 0, seventeen), transpose(root), transpose(root, 5, 0)], 2),
        ("forward-reference", [transpose(ref(2)), creation(row)], 1),
        ("absent-reference", [transpose(root), transpose(ref(16383))], 1),
        ("view-reserved-opcode", [transpose(root), (155, 1, 1, root)], 4),
        ("view-bad-payload", [transpose(root), (159, 1, 2, root, 0, 5, 0, 0)], 100),
    ]
    for name, commands, status in late:
        reject("protocol-late-" + name, commands, status)
    query, logical = session.call([(147, 1, 2, root), (147, 1, 3, root)], "protocol-source-survives", readonly=True)
    physical = session.memory("protocol-source-physical")
    tensor(physical, root, row, query, logical)
    need(session.observer.source_witness(physical, root) == witness, "every original source byte survives protocol failures")
    recovery = [transpose(root, -1, 0), (147, 1, 2, ref(1)), (147, 1, 3, ref(1)),
                permute(ref(1), [-1, -2, -3, -4, -5]), (147, 1, 2, ref(4)), (147, 1, 3, ref(4))]
    values = session.call(recovery, "protocol-recovery"); physical = session.memory("protocol-recovery-physical")
    first = swap(row, -1, 0); second = reorder(first, list(reversed(range(5))))
    a, b = values[0]["value"], values[3]["value"]
    tensor(physical, a, first, values[1], values[2], root); tensor(physical, b, second, values[4], values[5], root)
    need(len({root, scalar, grad, a, b}) == 5 and not values[0]["payload"] and not values[3]["payload"],
         "fresh genuine views recover in the same child")
    session.observer.unchanged_source(witness, session.observer.source_witness(physical, root), 2)
    released = session.call([(147, 1, 5, h) for h in (a, b, grad, scalar, root)], "protocol-cleanup")
    need(all(row["value"] == 1 and not row["payload"] for row in released), "complete protocol releases")
    session.memory("protocol-empty").population([], [])
    need(len(failures) == 83, "complete fixed protocol refusal population")
    return dict(refusals=failures, status_counts=dict(collections.Counter(str(row["status"]) for row in failures)),
                recovery_views=2, all_owners_reclaimed=True)


def limit_values(raw):
    rows = [line.split() for line in raw.decode().splitlines() if line.startswith("Max address space")]
    need(len(rows) == 1 and len(rows[0]) == 6 and rows[0][-1] == "bytes", "one whole Linux address-space limit row")
    return [-1 if x == "unlimited" else int(x) for x in rows[0][3:5]]


def vm_size(raw, pid):
    rows = raw.decode().splitlines()
    need([row.split()[1:] for row in rows if row.startswith("Pid:")] == [[str(pid)]], "actual /proc snapshot PID")
    fields = [row.split()[1:] for row in rows if row.startswith("VmSize:")]
    need(len(fields) == 1 and len(fields[0]) == 2 and fields[0][1] == "kB", "native VmSize measurement")
    return int(fields[0][0]) * 1024


def resource_case(session, dtype, action):
    recorded = document(session.path / "resource.json")
    need(set(recorded["proc_observations"]) == {"before", "restricted", "baseline", "refused", "restored"},
         "all five original memory-pressure phases")
    observations, process = {}, {}
    for stage in ("before", "restricted", "baseline", "refused", "restored"):
        process[stage] = {}; observations[stage] = {}
        for kind in ("status", "limits", "maps"):
            filename = f"resource-{stage}-{kind}.txt"
            raw = read(session.path / filename); process[stage][kind] = raw
            observations[stage][kind] = dict(file=filename, bytes=len(raw), sha256=sha(raw))
        vm_size(process[stage]["status"], session.pid)
        need(process[stage]["maps"] and b"heptatorch" in process[stage]["maps"], "actual native mappings retained")
    need(recorded["proc_observations"] == observations, "all complete /proc stream identities")
    original = limit_values(process["before"]["limits"])
    need(limit_values(process["restored"]["limits"]) == original, "original soft/hard limits restored")
    auxv = read(session.path / "resource-auxv.bin")
    need(len(auxv) % 16 == 0, "whole native auxiliary vector")
    pairs = list(struct.iter_unpack("<QQ", auxv))
    need(pairs[-1] == (0, 0) and all(k for k, _ in pairs[:-1])
         and len({k for k, _ in pairs[:-1]}) == len(pairs) - 1
         and [v for k, v in pairs if k == 6] == [4096], "actual native page-size authority")
    session.call([], "resource-initialize")
    row = source(dtype, 64)
    initial = session.call([creation(row), (147, 1, 2, ref(1)), (147, 1, 3, ref(1))], "resource-create")
    root = initial[0]["value"]
    owner, raw = session.owner("resource-created"); memory = session.observer.Memory(raw)
    tensor(memory, root, row, initial[1], initial[2]); memory.population([root], [root])
    witness = session.observer.source_witness(memory, root)
    operation = transpose(root, 0, 63) if action == 1 else permute(root, reversed(range(64)))
    commands = [operation for _ in range(512)]; request = packet(commands)
    vm = vm_size(process["before"]["status"], session.pid)
    page = lambda size: (size + 4095) // 4096 * 4096
    allowance = page(owner["length"]) + page(len(request)) + page(32 + 512 * 32) + page(5056) + 65536
    restricted = page(vm + allowance)
    need((original[0] == -1 or restricted < original[0]) and (original[1] == -1 or restricted <= original[1]),
         "native pressure lowers only this child's soft limit")
    for stage in ("restricted", "baseline", "refused"):
        need(limit_values(process[stage]["limits"]) == [restricted, original[1]]
             and vm_size(process[stage]["status"], session.pid) <= restricted, "actual pressure retained through failure")
    query, logical = session.call([(147, 1, 2, root), (147, 1, 3, root)], "resource-baseline-query", readonly=True)
    tensor(memory, root, row, query, logical)
    session.call(commands, "resource-allocation-refusal", 3)
    refused_frame = session.at
    results = session.call(commands, "resource-identical-request-recovery")
    need(session.at == refused_frame + 1 and session.requests[refused_frame - 1] == session.requests[refused_frame],
         "identical valid request succeeds directly after restored limit in same PID")
    handles = [value["value"] for value in results]
    need(len(set([root] + handles)) == 513 and all(not value["payload"] for value in results), "512 fresh recovered view identities")
    grown_owner, grown_raw = session.owner("resource-recovered"); live = session.observer.Memory(grown_raw)
    live.population([root] + handles, [root] + handles)
    session.observer.unchanged_source(witness, session.observer.source_witness(live, root), 512)
    need(grown_owner["length"] > restricted - vm, "actual recovered Owner exceeds all restricted allocation headroom")
    reads = session.call([(147, 1, a, h) for h in handles for a in (2, 3)], "resource-recovered-read", readonly=True)
    expected = swap(row, 0, 63) if action == 1 else reorder(row, list(reversed(range(64))))
    for i, handle in enumerate(handles):
        tensor(live, handle, expected, reads[2 * i], reads[2 * i + 1], root)
    released = session.call([(147, 1, 5, h) for h in [root] + handles], "resource-cleanup")
    need(all(value["value"] == 1 and not value["payload"] for value in released), "all resource-case releases")
    session.memory("resource-empty").population([], [])
    expected_record = dict(dtype=dtype, action=action, rank=64, bulk_views=512, pid=session.pid,
                           source=root, views=handles, original_limit=original, restricted_soft_limit=restricted,
                           vm_size_before=vm, initial_owner_bytes=owner["length"], allowance_bytes=allowance,
                           response_bytes=32 + 512 * 32, request_bytes=len(request), request_sha256=sha(request),
                           larger_owner_bytes=grown_owner["length"], auxiliary_vector_sha256=sha(auxv),
                           actual_limited_query_succeeded=True, observed_allocation_status=3,
                           identical_request_recovered=True, allocation_syscall_trace_captured=False,
                           proof_scope="actual child RLIMIT_AS refusal and same-process recovery, not an immutable admission bound",
                           proc_observations=observations, all_owners_reclaimed=True)
    need(recorded == expected_record, "entire resource record independently reconstructed")
    need(session.at == 7 and session.owner_at == 9 and session.refusals == 1, "complete resource-case population")
    return expected_record


def verify(execution, build_report):
    report, inputs = document(execution / "report.json"), document(execution / "inputs.json")
    need(report["schema"] == "heptatorch.rankn-views-controls.v1"
         and report["status"] == "PASS_RANKN_VIEWS_NATIVE_CONTROLS" and report["native_executed"] is True,
         "literal native control execution")
    need(report["torch_executed"] is report["actual_torch_reference_used"] is report["runtime_fallback_used"]
         is report["full_pytorch_rewrite_complete"] is False,
         "no actual Torch, fallback or full PyTorch completion claim")
    expected_pins = {name: digest for name, digest in PINS.items() if name.startswith("tests/rankn_views/") and not name.endswith("cases.py")}
    need(inputs["pinned_helpers"] == expected_pins and inputs["literal_oracle"] is True
         and inputs["actual_torch_reference_used"] is False, "frozen pure helper population and literal scope")
    sources = dict(PINS, **{"tests/rankn_views/controls.py": CONTROLLER,
                           "tests/rankn_views/controls_replay.py": sha(read(Path(__file__)))})
    need(inputs["sources"] == sources, "exact executed source population and identities")
    producer = execution / "producer"
    for relative, digest in sources.items():
        need(sha(read(producer / relative)) == digest, "all retained source bytes " + relative)
    binder = load(producer / "tests/rankn_views/build_binding.py", PINS["tests/rankn_views/build_binding.py"], "controls_pure_binding")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    need(inputs["build"] == report["build"] and set(bound) == set(report["build"]), "selected complete cold build")
    for key in bound:
        if key != "report_path":
            need(bound[key] == report["build"][key], "actual complete build binding " + key)
    observer = load(producer / "tests/rankn_views/observer.py", PINS["tests/rankn_views/observer.py"], "controls_pure_physical")
    cas_module = load(producer / "tests/rankn_views/owner_cas.py", PINS["tests/rankn_views/owner_cas.py"], "controls_pure_cas")
    cas = cas_module.Reader(execution / "owner-cas")
    names = ["regular"] + [f"resource-d{dtype}-a{action}" for dtype in WIDTH for action in (1, 2)]
    need([row["name"] for row in report["sessions"]] == names, "complete fixed 13-process population")
    sessions = [Session(execution / name, bound, observer, cas, terminal) for name, terminal in zip(names, report["sessions"])]
    regular = sessions[0]; regular.call([], "initialize")
    chains = [chain(regular, dtype, rank) for dtype in WIDTH for rank in RANKS]
    controls = protocol(regular); regular.finish()
    need(chains == report["chains"] and controls == report["protocol"], "all literal chain/protocol records derived")
    need((regular.at, regular.owner_at, regular.refusals) == (342, 570, 155), "complete regular control census")
    resources = []
    for session, (dtype, action) in zip(sessions[1:], itertools.product(WIDTH, (1, 2))):
        resources.append(resource_case(session, dtype, action)); session.finish()
    need(resources == report["resources"], "all observed memory-pressure cases")
    counts = dict(frames=sum(s.at for s in sessions), owner_observations=sum(s.owner_at for s in sessions),
                  rollback_bytes=sum(s.rollback for s in sessions), readonly_bytes=sum(s.readonly for s in sessions),
                  literal_view_chains=36, resource_cases=12, actual_allocation_refusals=12,
                  same_process_recoveries=12, recovered_bulk_views=6144)
    need(all(report[key] == value for key, value in counts.items())
         and counts["frames"] == 426 and counts["owner_observations"] == 678,
         "complete physical/semantic control census")
    owners = {p.stem for p in (execution / "owner-cas/owners").iterdir()}
    blocks = list((execution / "owner-cas/blocks").iterdir())
    need(owners == cas.used_owners and {p.stem for p in blocks} == cas.used_blocks, "every retained Owner and block consumed")
    cumulative_bytes = sum(s.observed_bytes for s in sessions)
    expected_store = dict(schema="heptatorch.whole-owner-cas.v1", block_bytes=65536,
                          unique_blocks=len(blocks), unique_owners=len(owners),
                          actual_observations=counts["owner_observations"], cumulative_raw_bytes=cumulative_bytes,
                          stored_compressed_block_bytes=sum(p.stat().st_size for p in blocks), full_raw_owner_bytes_retained=True)
    need(report["owner_cas"] == expected_store, "complete lossless physical evidence census")
    return dict(status="PASS_RANKN_VIEWS_CONTROLS_PURE_REPLAY", **counts, native_children=13,
                refusals=167, successful_literal_views=6254, cumulative_owner_bytes=cumulative_bytes,
                unique_owners=len(owners), unique_raw_blocks=len(blocks), all_requests_reconstructed=True,
                all_owner_bytes_verified=True, all_lifetimes_reclaimed=True, source_sha256=bound["source_sha256"],
                native_sha256=bound["native_sha256"], native_executed=False, torch_executed=False,
                controller_imported=False, execution_report_sha256=sha(read(execution / "report.json")),
                reader_sha256=sha(read(Path(__file__))), full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args(); need(__debug__, "assertions must be enabled")
    need(not args.output.exists(), "fresh replay output")
    result = verify(args.execution.resolve(), args.build_report.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
