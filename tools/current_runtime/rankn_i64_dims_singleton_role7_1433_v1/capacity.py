#!/usr/bin/env python3
"""A separately declared capacity-aware resource fixture, never a change to native semantics."""
import hashlib
import json
from pathlib import Path
import re
import stat
import struct

SOURCE = "87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685"
NATIVE = "d0d3186aa178d03c45b9f89425ae5dcb4cf7e2bbb9e010f5d10e1700773c2817"
OWNERS = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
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
    "step_impl": "1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"
}
FIXED_MARGIN = 65536
SCRATCH_BYTES = 5056
NATIVE_PAGE_SIZE = 4096
BUFFER_HEADER_BYTES = 16
ALLOCATOR_OFFSET = 6032349
FREE_OFFSET = 6032498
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
    expected={"source_sha256":SOURCE,"native_sha256":NATIVE,"functions":1433,
              "build_directory":str(Path(__file__).resolve().parents[4]/"rankn152-singleton-copy1433-draft-v1/native-build-recovery-v3"),
              "build_sha256":"4d7e44d78c7a12df32cfae3df4c62a2be8aeb9878503bb3cc7e126198945ccea"}
    need(profile==expected,"only the exact single complete independently admitted own1433 build")
    root=Path(__file__).resolve().parents[4]
    original=json.loads(bind(root/"rankn152-singleton1433-role7-allocation-authority-v2/allocator-authority.json",
        "e8753ec1abb8bdc4076098d76ff5296feb9d5ebf73e898e8e060a95cae83a8b3"))
    need(original["source_sha256"]==SOURCE and original["native_sha256"]==NATIVE
         and original["owners_sha256"]==OWNERS and original["functions"]==1433
         and original["actual_cold_builds"]==1 and original["two_cold_builds_claimed"] is False
         and original["allocation_failure_site_observed"] is original["new_native_executed"] is False,
         "complete existing source-derived allocator authority; no site or two-build inference")
    directory=Path(profile["build_directory"]);receipt=json.loads(bind(directory/"build.json",profile["build_sha256"]))
    need(receipt["status"]=="PASS_NATIVE_BUILD_ONLY"and receipt["source_sha256"]==SOURCE
         and receipt["native_sha256"]==NATIVE and receipt["functions"]==1433,
         "exact actual cold source/build identity after complete core admission")
    source_rows=[(Path(p),r)for p,r in receipt["inputs"].items()if Path(p).name=="runtime.hepta"]
    owner_rows=[(Path(p),r)for p,r in receipt["inputs"].items()if Path(p).name=="owners.hepta"]
    need(len(source_rows)==len(owner_rows)==1,"one complete runtime and one actual owners module")
    native=bind(directory/"heptatorch",NATIVE)
    need(native[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",native,18)[0]==62,
         "actual admitted ELF64 x86_64 little endian")
    for code,offset in((ALLOCATOR_CODE,ALLOCATOR_OFFSET),(FREE_CODE,FREE_OFFSET),
                      (ALLOCATOR_CODE+FREE_CODE,ALLOCATOR_OFFSET)):
        need(native.find(code)==offset and native.find(code,offset+1)==-1
             and native[offset:offset+len(code)]==code,"each complete149/47/adjacent196 body uniquely matched")
    need(FREE_OFFSET==ALLOCATOR_OFFSET+len(ALLOCATOR_CODE),"entire adjacent emitted allocation/free body")
    phoff=struct.unpack_from("<Q",native,32)[0];entsize=struct.unpack_from("<H",native,54)[0];count=struct.unpack_from("<H",native,56)[0]
    need(entsize==56 and count>0 and phoff+count*entsize<=len(native),"whole ELF program-header extent")
    executable=[]
    for i in range(count):
        values=struct.unpack_from("<IIQQQQQQ",native,phoff+i*entsize)
        kind,flags,offset,vaddr,paddr,size,memsize,alignment=values
        need(offset+size<=len(native),"whole ELF segment file bound")
        if kind==1 and flags&1 and offset<=ALLOCATOR_OFFSET and FREE_OFFSET+len(FREE_CODE)<=offset+size:
            executable.append(dict(offset=offset,bytes=size,virtual_address=vaddr,flags=flags))
    need(executable==[original["executable_segment"]],"complete allocator lies in exactly one actual executable PT_LOAD")
    table={}
    for rows,digest,wanted in((source_rows,SOURCE,CORE_PINS),(owner_rows,OWNERS,OWNER_PINS)):
        path,row=rows[0];need(row["sha256"]==digest,"whole source owner identity")
        raw=bind(path,digest);need(len(raw)==row["bytes"],"whole source owner length")
        bodies=functions(raw)
        for name,pin in wanted.items():
            need(name in bodies and sha(bodies[name])==pin,"complete actual allocation/accounting body: "+name)
            saved=original["source_bodies"][name]
            need(saved["sha256"]==pin and bind(Path(saved["path"]),pin)==bodies[name]
                 and len(bodies[name])==saved["bytes"],"whole actual authority source body")
            table[name]=pin
    need(original["allocator_offset"]==ALLOCATOR_OFFSET and original["free_offset"]==FREE_OFFSET
         and original["allocator_sha256"]==sha(ALLOCATOR_CODE)and original["free_sha256"]==sha(FREE_CODE)
         and original["adjacent_code_sha256"]==sha(ALLOCATOR_CODE+FREE_CODE)
         and original["policy"]==POLICY and original["fixed_margin"]==FIXED_MARGIN
         and original["scratch_bytes"]==SCRATCH_BYTES and original["buffer_header_bytes"]==BUFFER_HEADER_BYTES
         and original["page_bytes"]==NATIVE_PAGE_SIZE,"all original fixed window and complete emitted allocation values")
    return dict(source_sha256=SOURCE,native_sha256=NATIVE,owners_module_sha256=OWNERS,functions=1433,
                actual_cold_builds=1,two_cold_builds_claimed=False,source_function_sha256=table,
                allocator_offset=ALLOCATOR_OFFSET,free_offset=FREE_OFFSET,arithmetic_scope=POLICY,
                allocation_syscalls_in_failure_observed=False,
                whole_original_budget_formula_preserved=True)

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
