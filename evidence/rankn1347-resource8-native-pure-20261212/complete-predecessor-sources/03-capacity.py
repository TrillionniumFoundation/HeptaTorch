#!/usr/bin/env python3
"""A separately declared capacity-aware resource fixture, never a change to native semantics."""
import hashlib
import json
from pathlib import Path
import re
import stat
import struct

SOURCE = "ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"
NATIVE = "934fd5e51bf6adae90fe6d5c4275b3cebcfd0aa8c9e59cd799d740f91dbabe71"
OWNERS = "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
CORE_PINS = {
    "object_size": "c8f644cc42ccab77c05f686ef10454e506cb68ccf93bceb56032a7e19c643ce9",
    "so_state_size": "48848091fbd7683051aba74a68cdff5a6a1a1b49f8c92cbd8a84c2e2243de835",
    "so_data_base": "e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5",
    "so_uget": "41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf",
    "clone_state": "ee7301418272b6c7c38e3183d3bf7461790aa5c6ded1d3df0b7532fc49a4ffb8",
}
OWNER_PINS = {
    "make_trial": "ef9304b5e6f8909aa9a9f38bb86db4a001bdac39630cc3c601b75fae501b0643",
    "tensor_step": "b49b1976bcef58e247e3c65673fcc224ff082c24a0e01336ab5680bb98a2dc4f",
    "step_impl": "66f462758208d64b7c090392359c2cecba47328cc0d730de2796a9e15acc1d0c"
}
FIXED_MARGIN = 65536
SCRATCH_BYTES = 5056
NATIVE_PAGE_SIZE = 4096
BUFFER_HEADER_BYTES = 16
ALLOCATOR_OFFSET = 0x501e86
FREE_OFFSET = 0x501f1b
ALLOCATOR_CODE = bytes.fromhex("4889f848f7e64885d20f85820000004885c00f84790000004881c0100000000f826c0000004885c00f88630000004889c648bf000000000000000048ba030000000000000049ba220000000000000049b8ffffffffffffffff49b9000000000000000048b809000000000000000f0548b901f0ffffffffffff4839c80f830f0000004889b0000000004881c010000000c34831c0c3")
FREE_CODE = bytes.fromhex("4885ff0f84250000004881ef10000000488bb70000000048b80b000000000000000f054885c00f84020000000f0bc3")
OWNER_PREFIX = 139264
POLICY = "VmSize + page_up(object_size(actual_slots,actual_pool)+16) + page_up(5056+16) + 65536"


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular source or evidence file")
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and len(raw) == before.st_size
         and (expected is None or sha(raw) == expected), "complete stable source or evidence identity")
    return raw


def functions(raw):
    marks = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)[(]", raw))
    result = {}
    for i, mark in enumerate(marks):
        name = mark[1].decode()
        need(name not in result, "unique whole HIA function")
        result[name] = raw[mark.start():marks[i + 1].start() if i + 1 < len(marks) else len(raw)]
    return result


def authority(profile, bind=read):
    need(profile["source_sha256"] == SOURCE and profile["native_sha256"] == NATIVE
         and profile["functions"] == 1173, "only the exact already-built1173 source and native image")
    observed = []
    for directory, pin in ((profile["build_directory"], profile["build_sha256"]),
                           (profile["second_build_directory"], profile["second_build_sha256"])):
        path = Path(directory) / "build.json"
        receipt_raw = bind(path, pin)
        receipt = json.loads(receipt_raw)
        need(receipt["source_sha256"] == SOURCE and receipt["native_sha256"] == NATIVE
             and receipt["functions"] == 1173 and receipt["status"] == "PASS_NATIVE_BUILD_ONLY",
             "the source accounting belongs to each exact admitted cold build")
        source_rows = [(Path(p), r) for p, r in receipt["inputs"].items()
                       if Path(p).name == "runtime.hepta"]
        owner_rows = [(Path(p), r) for p, r in receipt["inputs"].items()
                      if Path(p).name == "owners.hepta"]
        need(len(source_rows) == len(owner_rows) == 1, "one complete source and one executed owners module")
        native = bind(Path(directory) / "heptatorch", NATIVE)
        need(native[:5] == b"\x7fELF\x02" and native[5] == 1
             and struct.unpack_from("<H", native, 18)[0] == 62,
             "exact admitted Linux x86_64 little-endian ELF")
        need(native[ALLOCATOR_OFFSET:ALLOCATOR_OFFSET + len(ALLOCATOR_CODE)] == ALLOCATOR_CODE
             and native[FREE_OFFSET:FREE_OFFSET + len(FREE_CODE)] == FREE_CODE,
             "both exact complete emitted mmap payload+16 and munmap helper bodies")
        table = {}
        for rows, digest, expected in ((source_rows, SOURCE, CORE_PINS),
                                       (owner_rows, OWNERS, OWNER_PINS)):
            source_path, source_row = rows[0]
            need(source_row["sha256"] == digest, "exact source body owner")
            raw = bind(source_path, digest)
            need(len(raw) == source_row["bytes"], "complete source body length")
            bodies = functions(raw)
            for name, wanted in expected.items():
                need(name in bodies and sha(bodies[name]) == wanted,
                     "the entire actual allocation/accounting function: " + name)
                table[name] = wanted
        observed.append(dict(build=str(path), build_sha256=pin, source_function_sha256=table,
            allocator_offset=ALLOCATOR_OFFSET, allocator_bytes=len(ALLOCATOR_CODE),
            allocator_sha256=sha(ALLOCATOR_CODE), free_offset=FREE_OFFSET,
            free_bytes=len(FREE_CODE), free_sha256=sha(FREE_CODE), buffer_header_bytes=BUFFER_HEADER_BYTES))
    need(observed[0]["source_function_sha256"] == observed[1]["source_function_sha256"],
         "both cold builds use identical complete allocation/accounting bodies")
    return dict(source_sha256=SOURCE, native_sha256=NATIVE, owners_module_sha256=OWNERS,
                functions=1173, cold_builds=observed, arithmetic_scope=POLICY,
                allocation_syscalls_in_failure_observed=False)


def parse_status(raw, pid):
    need(type(raw) is bytes and type(pid) is int and pid > 0, "complete saved process status and PID")
    lines = raw.decode("utf-8", "strict").splitlines()
    pids = [line.split()[1:] for line in lines if line.startswith("Pid:")]
    vm = [line.split()[1:] for line in lines if line.startswith("VmSize:")]
    need(pids == [[str(pid)]] and len(vm) == 1 and len(vm[0]) == 2 and vm[0][1] == "kB",
         "the complete saved VmSize belongs to the exact native process")
    need(vm[0][0].isdigit(), "nonnegative exact VmSize")
    return int(vm[0][0]) * 1024


def parse_limits(raw):
    need(type(raw) is bytes, "whole limits file bytes")
    rows = [line.split() for line in raw.decode("utf-8", "strict").splitlines()
            if line.startswith("Max address space")]
    need(len(rows) == 1 and len(rows[0]) == 6 and rows[0][-1] == "bytes",
         "one complete Linux address-space limit row")
    result = tuple(-1 if field == "unlimited" else int(field) for field in rows[0][3:5])
    need(all(value >= -1 for value in result), "valid unchanged resource limits")
    return result


def page_size(auxv):
    need(type(auxv) is bytes and len(auxv) >= 32 and len(auxv) % 16 == 0,
         "whole Linux x86_64 native auxiliary vector")
    pairs = list(struct.iter_unpack("<QQ", auxv))
    need(pairs[-1] == (0, 0) and all(key != 0 for key, _ in pairs[:-1]),
         "exact complete auxiliary vector terminator")
    need(len({key for key, _ in pairs[:-1]}) == len(pairs) - 1, "unique actual auxiliary-vector keys")
    pages = [value for key, value in pairs if key == 6]
    need(pages == [NATIVE_PAGE_SIZE], "actual native AT_PAGESZ equals the declared4096-byte page")
    return pages[0]


def owner_capacity(owner):
    need(type(owner) is dict and set(owner) == {"bytes", "pointer", "length", "live"},
         "complete exact original Owner descriptor")
    raw = owner["bytes"]
    need(type(raw) is bytes and type(owner["length"]) is int and owner["length"] == len(raw)
         and type(owner["pointer"]) is int and owner["pointer"] > 0
         and type(owner["live"]) is int and owner["live"] == 1
         and len(raw) >= OWNER_PREFIX + 32, "the real live Owner length and all its bytes")
    q = lambda at: struct.unpack_from("<Q", raw, at)[0]
    need(q(64) == 3616483195992888392 and q(OWNER_PREFIX) == 3616476577615795272,
         "actual tensor core and backing Owner magic")
    slots, pool = q(OWNER_PREFIX + 16), q(OWNER_PREFIX + 24)
    need(4 <= slots <= 65536 and (slots & (slots - 1)) == 0
         and 16 <= pool <= 1073741824 and pool % 16 == 0,
         "unchanged original so_state_size admission domain")
    size = OWNER_PREFIX + slots * 552 + 144 + pool
    need(size == len(raw), "object_size(actual slots,pool) equals every captured Owner byte")
    return dict(owner_sha256=sha(raw), owner_bytes=len(raw), owner_pointer=owner["pointer"],
                owner_live=owner["live"], slots=slots, pool_bytes=pool,
                slots_byte_offset=OWNER_PREFIX + 16, pool_byte_offset=OWNER_PREFIX + 24,
                object_size_bytes=size)


def round_page(value, page):
    need(type(value) is type(page) is int and value >= 0 and page == NATIVE_PAGE_SIZE,
         "only the source-derived payload and actual page size are rounded")
    return ((value + page - 1) // page) * page


def derive(owner, status, auxv, pid, before_limits):
    observed = owner_capacity(owner)
    vm = parse_status(status, pid)
    page = page_size(auxv)
    old_soft, old_hard = parse_limits(before_limits)
    trial_request = observed["object_size_bytes"] + BUFFER_HEADER_BYTES
    scratch_request = SCRATCH_BYTES + BUFFER_HEADER_BYTES
    trial = round_page(trial_request, page)
    scratch = round_page(scratch_request, page)
    extra = trial + scratch + FIXED_MARGIN
    limit = vm + extra
    need(0 < limit < (1 << 63) and (old_hard == -1 or limit <= old_hard),
         "exact capacity-aware soft limit never raises the original hard limit")
    return dict(schema="heptatorch.actual-owner-capacity-resource-window.v1",
        policy=POLICY, pid=pid, **observed, vm_size_bytes=vm,
        native_status_sha256=sha(status), native_auxv_sha256=sha(auxv),
        original_limits_sha256=sha(before_limits), original_soft_limit=old_soft,
        original_hard_limit=old_hard, native_page_size=page,
        buffer_header_bytes=BUFFER_HEADER_BYTES,
        trial_mapping_request_bytes=trial_request, scratch_mapping_request_bytes=scratch_request,
        allocator_offset=ALLOCATOR_OFFSET, allocator_sha256=sha(ALLOCATOR_CODE),
        free_offset=FREE_OFFSET, free_sha256=sha(FREE_CODE),
        trial_page_aligned_bytes=trial, scratch_payload_bytes=SCRATCH_BYTES,
        scratch_page_aligned_bytes=scratch, fixed_original_margin_bytes=FIXED_MARGIN,
        additional_virtual_bytes=extra, native_limit_bytes=limit,
        native_source_sha256=SOURCE, native_sha256=NATIVE, owners_module_sha256=OWNERS,
        core_function_sha256=CORE_PINS, owner_function_sha256=OWNER_PINS,
        original_fixed_65536_window_changed=True,
        enough_to_succeed_in_actual_native_not_assumed=True)


def capture(native, directory, prefix, before_limits, before_status, original_limit):
    need(prefix in ("resource", "backward-resource"), "one explicit resource direction")
    need(tuple(original_limit) == parse_limits(before_limits),
         "actual prlimit original soft/hard pair equals the whole saved limits file")
    before = native.owner()
    auxv = Path("/proc/%d/auxv" % native.pid).read_bytes()
    need(native.owner() == before, "no native Owner change during capacity observation")
    budget = derive(before, before_status, auxv, native.pid, before_limits)
    directory = Path(directory)
    with (directory / (prefix + "-auxv-before.bin")).open("xb") as stream:
        stream.write(auxv)
    with (directory / (prefix + "-capacity.json")).open("x") as stream:
        stream.write(json.dumps(budget, sort_keys=True, indent=2, allow_nan=False) + "\n")
    return budget


def verify_record(owner, pid, budget, evidence):
    need(type(evidence) is dict and set(evidence) == {"before_limits", "restricted_limits",
         "after_limits", "before_status", "before_auxv"}, "all complete physical resource evidence")
    recomputed = derive(owner, evidence["before_status"], evidence["before_auxv"], pid,
                        evidence["before_limits"])
    need(type(budget) is dict and budget == recomputed,
         "entire capacity record, original bytes and exactly derived window")
    before = parse_limits(evidence["before_limits"])
    restricted = parse_limits(evidence["restricted_limits"])
    after = parse_limits(evidence["after_limits"])
    need(restricted == (recomputed["native_limit_bytes"], before[1]) and after == before
         and evidence["after_limits"] == evidence["before_limits"],
         "only the exactly derived soft limit changed and the full original limit file was restored")
    return recomputed


def replay_guard(replay_type, budget, evidence):
    """Preserve every old replay predicate; add one physical capacity check at its original request."""
    class GuardedReplay(replay_type):
        capacity_checks = 0
        def exchange(self, body):
            if self.phase.endswith("-resource-pressure"):
                if self.capacity_checks == 0:
                    verify_record(self.owner(), self.pid, budget, evidence)
                    self.capacity_checks = 1
            return super().exchange(body)
    return GuardedReplay
