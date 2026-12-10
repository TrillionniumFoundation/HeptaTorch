#!/usr/bin/env python3
"""Additional mixed backward pressure predicates around the unchanged frozen mixed gate."""
import hashlib
import json
import re
import struct

FROZEN_CASES = "6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
FROZEN_GATE = "d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e"
SOURCE_CASES = (702, 18)
GRAPH_NAMES = ("duplicate-edge-silu", "diamond-silu-softsign-tanhshrink-mul")
OS_FILES = ("limits-before.txt", "status-before.txt", "limits-restricted.txt", "limits-after.txt")
PRESSURE_FILLER_ELEMENTS = 65536
OWNER_WINDOW_ALIGNMENT = 65536
TRAILING_PRESSURE_HEADROOM = 65536

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def data(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def budget_specification():
    return dict(schema="heptatorch.complete-owner-pressure-window.v4",
        owner_alignment_bytes=OWNER_WINDOW_ALIGNMENT, transaction_owner_copies=1,
        trailing_headroom_bytes=TRAILING_PRESSURE_HEADROOM,
        pressure_filler_elements=PRESSURE_FILLER_ELEMENTS,
        pressure_min_successful_allocations=1, pressure_max_allocations=128,
        bound_to_complete_owner_before_restriction=True)

def owner_budget(owner):
    need(type(owner) is dict and set(owner) == {"pointer", "length", "live", "bytes"},
         "complete physical Owner descriptor for the transaction allocation window")
    need(type(owner["pointer"]) is int and owner["pointer"] > 0
         and type(owner["length"]) is int and owner["length"] > 0
         and type(owner["live"]) is int and owner["live"] == 1
         and type(owner["bytes"]) is bytes and len(owner["bytes"]) == owner["length"],
         "actual entire live Owner bytes and descriptor length")
    count = len(owner["bytes"])
    aligned = ((count + OWNER_WINDOW_ALIGNMENT - 1) // OWNER_WINDOW_ALIGNMENT) * OWNER_WINDOW_ALIGNMENT
    return dict(specification=budget_specification(), owner_bytes=count,
        owner_sha256=sha(owner["bytes"]), aligned_owner_bytes=aligned,
        extra_window_bytes=aligned + TRAILING_PRESSURE_HEADROOM)

def cases(frozen_cases):
    original = frozen_cases.cases()
    values = (-2.0, -0.75, -0.125, 0.25, 0.5, 1.5, 4.0)
    seeds = (-0.75, 0.5, 1.25, 2.0)
    count = 256 * 256
    geometry = dict(name="resource-dense-singleton-65536", shape=[256, 1, 256],
        input_strides=[1, 100000, 256], input_offset=0,
        seed_strides=[1, 100000, 256], seed_offset=0, direct_leaf=False,
        root_shape=[count],
        root_hex=b"".join(struct.pack("<f", values[i % len(values)]) for i in range(count)).hex(),
        seed_root_hex=b"".join(struct.pack("<f", seeds[i % len(seeds)]) for i in range(count)).hex())
    rows = []
    for index, (source_index, name) in enumerate(zip(SOURCE_CASES, GRAPH_NAMES)):
        source = original[source_index]
        need(source["index"] == source_index and source["family"] == "matrix"
             and source["graph"]["name"] == name and source["geometry"]["name"] == "dense-singleton",
             "exact frozen original graph chosen for the additional resource fixture")
        rows.append(dict(index=index, family="matrix", graph=source["graph"], geometry=geometry,
            backward_rounds=2, hold_first_gradient_aliases=True,
            additional_resource_fixture=True, original_graph_case=source_index))
    return json.loads(data(rows))

def parse_limits(raw):
    lines = [line for line in raw.decode("ascii").splitlines() if line.startswith("Max address space")]
    need(len(lines) == 1, "one actual address-space limit")
    match = re.fullmatch(r"Max address space\s+(unlimited|\d+)\s+(unlimited|\d+)\s+bytes\s*", lines[0])
    need(match is not None, "complete address-space limit format")
    return tuple(-1 if field == "unlimited" else int(field) for field in match.groups())

def os_record(files, pid, initial_owner):
    need(set(files) == set(OS_FILES), "all four original OS observations")
    need(files["limits-before.txt"] == files["limits-after.txt"], "exact complete native limits restored")
    original = parse_limits(files["limits-before.txt"])
    restricted = parse_limits(files["limits-restricted.txt"])
    status = files["status-before.txt"].decode("ascii")
    pids = re.findall(r"^Pid:\s+(\d+)\s*$", status, re.M)
    vms = re.findall(r"^VmSize:\s+(\d+)\s+kB\s*$", status, re.M)
    need(len(pids) == len(vms) == 1 and int(pids[0]) == pid and pid > 0,
         "the actual native PID and VmSize are bound to this child")
    vm = int(vms[0]) * 1024
    budget = owner_budget(initial_owner)
    need(restricted == (vm + budget["extra_window_bytes"], original[1]),
         "actual VmSize plus the complete initial Owner window and unchanged hard limit")
    return dict(pid=pid, original_limit=list(original), restricted_limit=list(restricted),
        native_vm_bytes=vm, native_limit_bytes=restricted[0], initial_owner_budget=budget,
        files={name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in sorted(files.items())},
        complete_original_limits_restored=True)

def gradient_snapshot(state, native, handles):
    ctx = state["ctx"]
    rows = {}
    for handle in sorted(handles):
        metadata = ctx["prod"].meta(ctx["wire"], native, handle)
        physical, _ = ctx["prod"].physical(native, ctx["Memory"], handle, metadata)
        rows[str(handle)] = dict(metadata=metadata, physical_bytes=len(physical),
                                  physical_sha256=sha(physical))
    return rows

def pressure(state, native, commands, handles, limits):
    """Actual producer and pure replay execute these identical wire predicates."""
    strict, ctx = state["strict"], state["ctx"]
    wire, prod, memory = (ctx[key] for key in ("wire", "prod", "Memory"))
    need(len(commands) == 1 and len(commands[0]) == 3 and commands[0][0] == 29,
         "pressure wraps the exact second seeded backward")
    need(len(handles) >= 4, "all first-round mixed gradient aliases are already public")
    phase = native.phase
    native.phase = phase + "-resource-create"
    marker = prod.create(wire, native, 0, (1,), struct.pack("<f", 3.0), 0)
    marker_meta = prod.meta(wire, native, marker)
    filler = prod.create(wire, native, 0, (PRESSURE_FILLER_ELEMENTS,),
                         struct.pack("<f", 0.5) * PRESSURE_FILLER_ELEMENTS, 0)
    prior = gradient_snapshot(state, native, handles)
    request = wire.packet(commands)
    transaction = [(95, marker, 0x3f800000), commands[0]]
    mutation_request = wire.packet(transaction)
    held = []
    pressure_refusal = standalone_refusal = transaction_refusal = None
    try:
        limits.enter()
        native.phase = phase + "-resource-pressure"
        for attempt in range(1, 129):
            before = native.owner()
            status, records = wire.parse(native.exchange(wire.packet([(3, 65548, filler)])))
            if status:
                need(status == 3 and records == [] and native.owner() == before,
                     "actual pressure allocation refuses with full Owner rollback")
                pressure_refusal = dict(attempt=attempt, frame=native.frames, status=status,
                    owner_sha256=sha(before["bytes"]), complete_owner_rollback=True)
                break
            need(len(records) == 1 and records[0]["opcode"] == 3, "actual pressure allocation")
            held.append(records[0]["value"])
        need(pressure_refusal is not None and len(held) >= 1,
             "at least one successful pressure allocation precedes the real allocation refusal")
        native.phase = phase + "-resource-standalone-backward-refusal"
        before = native.owner()
        status, records = wire.parse(native.exchange(request))
        need(status == 3 and records == [] and native.owner() == before,
             "the exact second backward refuses with complete Owner rollback")
        standalone_refusal = dict(frame=native.frames, status=status, request_sha256=sha(request),
                                  owner_sha256=sha(before["bytes"]), complete_owner_rollback=True)
        native.phase = phase + "-resource-transaction-backward-refusal"
        before = native.owner()
        status, records = wire.parse(native.exchange(mutation_request))
        need(status == 3 and records == [] and native.owner() == before,
             "earlier in-place mutation plus backward refuses with full Owner rollback")
        transaction_refusal = dict(frame=native.frames, status=status,
            request_sha256=sha(mutation_request), owner_sha256=sha(before["bytes"]), complete_owner_rollback=True)
    finally:
        limits.restore()
    native.phase = phase + "-resource-rollback-check"
    need(prod.meta(wire, native, marker) == marker_meta
         and prod.physical(native, memory, marker, marker_meta)[0] == struct.pack("<f", 3.0),
         "earlier marker mutation and its Version both rolled back")
    after = gradient_snapshot(state, native, handles)
    need(after == prior, "all previously held gradients retain complete data, metadata and identity after OOM")
    native.phase = phase + "-resource-release-pressure"
    strict.release(native, *reversed(held), filler, marker)
    need(gradient_snapshot(state, native, handles) == prior,
         "releasing pressure holds preserves every old gradient alias")
    native.phase = phase
    return dict(status="PASS_ACTUAL_PRESSURE_AND_BACKWARD_REFUSALS",
        pressure_refusal=pressure_refusal, standalone_refusal=standalone_refusal,
        transaction_refusal=transaction_refusal, pressure_allocations=len(held),
        first_gradient_handles=sorted(handles), prior_gradient_snapshots=prior,
        restored_limits=limits.result(), exact_recovery_request_sha256=sha(request),
        prior_gradient_data_metadata_and_identity_preserved=True,
        in_place_marker_data_and_version_rollback=True, real_allocation_refusals=3)

class ResourceProxy:
    """Only insert resource frames; the original gate and comparison code remain unchanged."""
    def __init__(self, state, native, limits):
        self.state = state
        self.native = native
        self.limits = limits
        self.backward_runs = 0
        self.gradient_handles = set()
        self.resource = None
    @property
    def phase(self):
        return self.native.phase
    @phase.setter
    def phase(self, value):
        self.native.phase = value
    def __getattr__(self, name):
        return getattr(self.native, name)
    def run(self, commands):
        is_backward = len(commands) == 1 and isinstance(commands[0], tuple) and commands[0][0] == 29
        if is_backward:
            self.backward_runs += 1
            need(self.backward_runs <= 2, "exactly two successful original mixed backward calls")
            if self.backward_runs == 2:
                self.resource = pressure(self.state, self.native, commands, self.gradient_handles, self.limits)
        records = self.native.run(commands)
        if len(commands) == 1 and isinstance(commands[0], tuple) and commands[0][0] == 91:
            need(len(records) == 1 and records[0]["value"] != 0, "original live retained gradient lookup")
            if self.backward_runs == 1:
                self.gradient_handles.add(records[0]["value"])
        if is_backward and self.backward_runs == 2:
            need(len(records) == 1 and records[0]["value"] == 1 and self.resource is not None,
                 "the exact previously refused seeded backward succeeds after limit restoration")
            self.resource.update(exact_standalone_backward_recovery=True, recovery_frame=self.native.frames)
        return records
