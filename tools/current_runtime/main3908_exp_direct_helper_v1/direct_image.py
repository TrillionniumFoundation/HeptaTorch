"""SOURCE candidate: exact unchanged-image private descriptor ABI admission.

This is a test adapter, not a public production entry or a new HIA image.
It has no import-time execution. A caller must first run the unchanged complete
same-workspace application build admission, then explicitly authorize this
separate native helper test. Missing native qualification is a refusal.
"""
import collections
import ctypes
import hashlib
import os
from pathlib import Path
import platform
import struct
import sys

SOURCE = {"bytes":12837451, "sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
BASE = 4194304
PAGE = 4096
STACK = 8388608
RESERVE = 4096
MIB = 1048576
TYPES = {"u64":1,"usize":2,"u32":3,"u8":4,"bool":5,"readbuf":6,"mutbuf":7,
         "buffer":8,"chain":9,"u16":10,"i64":11,"isize":12,"i32":13,"i8":14,"i16":15,"unit":16}
EFFECTS = {"alloc":1,"read":2,"write":4,"trap":8}
MODULES = {
 "common":{"bytes":6283,"sha256":"255623cf937d030066452c5df1d074cbaa2cbe26d6ef4ec54418b7577863d9d3"},
 "relocations":{"bytes":19878,"sha256":"18a4f6c6b118893f61d94c680586c6d412862b7d41b58ec7be151b0ee6b2259b"},
 "builder":{"bytes":18770,"sha256":"d5bf98ca77428f406e35b99d12726f90e19d7fd80a1f75c2038c6ac4555b0e20"},
 "stack":{"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},
}
HELPER = "native_softmin_protocol_nograd_softmax"
REQUIRED_ABI = {
 "step":(["readbuf","mutbuf","buffer","readbuf"],["buffer","u32"],["alloc","read","trap","write"]),
 "close":(["buffer"],[],["alloc","trap"]),
 "public_node":(["mutbuf","u64"],["u64"],["read","trap","write"]),
 "getw":(["mutbuf","u64"],["u64"],["read","trap","write"]),
 "publish_tensor":(["mutbuf","u64"],["u64"],["read","trap","write"]),
 "finish_command":(["mutbuf","u64"],["u64"],["read","trap","write"]),
 "state_header":(["mutbuf"],["u64"],["read","trap","write"]),
 HELPER:(["mutbuf","u64","u64","u64"],["u64"],["read","trap","write"]),
}
# The wrapper preserves all six SysV callee-saved registers independently of
# private HIA register usage. Its old RSP lives on the new stack above the
# call-frame, not in a register that native code must preserve.
BRIDGE = (
 ("push rbp","55"), ("push rbx","53"), ("push r12","4154"), ("push r13","4155"),
 ("push r14","4156"), ("push r15","4157"), ("mov r11,rsp","4989e3"),
 ("mov rax,rdi","4889f8"), ("mov rdi,rsi","4889f7"), ("mov rsi,rdx","4889d6"),
 ("mov rsp,rcx","4889cc"), ("push r11","4153"), ("sub rsp,8","4883ec08"),
 ("cld","fc"), ("call rax","ffd0"), ("cld","fc"), ("add rsp,8","4883c408"),
 ("mov rsp,[rsp]","488b2424"), ("pop r15","415f"), ("pop r14","415e"),
 ("pop r13","415d"), ("pop r12","415c"), ("pop rbx","5b"), ("pop rbp","5d"),
 ("ret","c3"),
)
BRIDGE_BYTES = b"".join(bytes.fromhex(row[1]) for row in BRIDGE)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest()}


def align(value, boundary):
    return (value + boundary - 1) & -boundary


def signature_text(signature):
    need(type(signature) is tuple and len(signature) == 3
         and all(type(group) is tuple and all(type(item) is bytes for item in group)
                 for group in signature), "entire original parser bytes ABI shape")
    return tuple(tuple(item.decode("ascii", "strict") for item in group) for group in signature)


def typed_interfaces(raw, parsed, detail, machine):
    sections = detail["complete_sections"]
    at, size = sections[7][4:6]
    words = struct.unpack_from("<8Q", raw, at)
    n = len(parsed["exports"]) + len(parsed["imports"])
    need(words == (int.from_bytes(b"HIAOBJ01","little"),3,n,len(parsed["signatures"]),
                   len(parsed["exports"]),len(parsed["imports"]),256,0)
         and size == 64 + n * 256, "entire ABI3 interface header and EOF")
    rows = []
    names = detail["complete_symbol_names"]
    order = list(parsed["signatures"])
    for i in range(n):
        values = struct.unpack_from("<32Q", raw, at + 64 + i * 256)
        symbol = i + 2
        name = names[str(symbol)]
        args, results, effects = signature_text(parsed["signatures"][name])
        imported = int(i >= len(parsed["exports"]))
        want = [0] * 32
        want[:6] = [symbol, imported, len(args), len(results),
                    sum(EFFECTS[v] for v in effects), TYPES[results[0]] if results else 0]
        want[6:6+len(args)] = [TYPES[t] for t in args]
        for j in range(1,len(results)):
            want[21+j] = TYPES[results[j]]
        want[24] = order.index(name)
        need(list(values) == want, "all 32 words of typed interface: " + name)
        record = machine["records"][want[24]]
        need(record["name"] == name and record["symbol"] == symbol
             and record["imported"] is bool(imported), "typed interface and actual machine frame")
        rows.append({"name":name,"words":list(values)})
    return rows


def admit(binding, side, contract, plan, modules, prefix_template):
    """Pure file/ELF reader. Does not map or execute any native bytes."""
    C, E, B, S = (modules[k] for k in ("common","relocations","builder","stack"))
    for role, module in modules.items():
        need(role in MODULES and identity(C.read(Path(module.__file__))[0]) == MODULES[role],
             "complete fixed native admission module: " + role)
    need(set(modules) == set(MODULES), "exact admission module population")
    need(binding["status"] == "PASS_CURRENT3908_EXP_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY"
         and binding["source"] == C.SOURCE == SOURCE and binding["current_numeric_qualification"] is False,
         "complete unchanged new-Exp image admission, not inherited old qualification")
    need(side in ("a","b") and contract["native_execution_enabled"] is True
         and isinstance(contract["source_preflight_actual_receipt"],dict)
         and bool(contract["source_preflight_actual_receipt"]),
         "separate current native build only after actual source qualification")
    need(binding["fresh_linker_children"] == 8 and binding["runtime_compiler_linker_children"] == 130
         and binding["units_per_cold"] == 64 and len(binding["complete_compared_files"]) == 132
         and binding["complete_prior_ELF_and_stack_audits_revalidated"] is True,
         "all original independent cold-image, source and actual ELF gates")
    need(plan["source"] == SOURCE and plan["global_exports"] == 3919
         and plan["complete_function_count"] == 3908 and plan["total_native_defined_functions"] == 3936
         and plan["complete_import_declarations_checked"] == 6085
         and len(plan["unit_roster"]) == 64 and plan["total_call_sites"] == 43561
         and plan["predicted_external_call_sites"] == 32729,
         "entire frozen current source plan")
    need(contract["limits"]["image_bytes"] == 16777216
         and contract["limits"]["object_bytes"] == MIB
         and contract["limits"]["objects"] == 64
         and contract["limits"]["stack_bytes"] == STACK
         and contract["limits"]["stack_reserve_bytes"] == RESERVE
         and contract["limits"]["stack_path_bytes"] == STACK-RESERVE,
         "all original native size and stack limits")
    root = Path(binding["gate_root"])
    directory = root / "cold" / side / "native"
    image_path = directory / "heptatorch"
    build = binding["complete_build_reports"][side]
    image, image_fact = C.read(image_path, binding["images"][side]["identity"])
    need(len(image) == build["native_bytes"] <= 16777216
         and identity(image)["sha256"] == build["native_sha256"]
         and str(image_path) == binding["images"][side]["path"],
         "same complete newly built executable")
    expected_audit = binding["complete_actual_ELF_and_stack_audits"][side]
    E.readback(directory, contract, plan, build, expected_audit)
    audit_raw, audit_fact = C.read(directory / "relocation-audit.json", expected_audit["report"])
    audit = C.decode(audit_raw)
    need(len(audit["complete_objects"]) == 64, "all current whole ELF records")
    cursor, exports, units, typed, snapshots = PAGE, {}, [], [], {}
    for ordinal, (unit, old) in enumerate(zip(plan["unit_roster"],audit["complete_objects"])):
        name = unit["name"]
        source, source_fact = C.read(directory / (name+".hepta"), unit["source"])
        raw, object_fact = C.read(directory / (name+".o"), old["object"])
        parsed = B.parse_source(source, unit=True)
        expected = collections.Counter()
        for body in parsed["definitions"].values():
            expected.update(c.decode("ascii") for c in B.CALL.findall(body)
                            if c.decode("ascii") in parsed["imports"])
        detail = E.audit_object(raw, parsed, expected)
        machine = S.inspect(source, raw)
        need(detail == old["complete_ELF_relocations"]
             and machine == old["complete_original_machine_frame_inspection"],
             "entire current canonical object and actual stack rows")
        actual_typed = typed_interfaces(raw, parsed, detail, machine)
        typed.append({"unit":name,"complete_typed_rows":actual_typed})
        sections = detail["complete_sections"]
        text_at, text_bytes = sections[1][4:6]
        start = align(cursor,16)
        need(start+text_bytes <= len(image) and image[cursor:start] == b"\0"*(start-cursor),
             "exact original object placement and zero alignment")
        symbol_at = detail["symbol_table_bytes"]["offset"]
        for symbol_text, exported_name in detail["complete_symbol_names"].items():
            symbol = int(symbol_text)
            fields = struct.unpack_from("<IBBHQQ",raw,symbol_at+symbol*24)
            if fields[3] == 1:
                need(exported_name not in exports, "unique original global export")
                values = next(v["words"] for v in actual_typed if v["name"] == exported_name)
                exports[exported_name] = {"unit":name,"object_ordinal":ordinal,"symbol":symbol,
                    "image_offset":start+fields[4],"bytes":fields[5],
                    "ABI":[list(v) for v in signature_text(parsed["signatures"][exported_name])],
                    "complete_typed_words":values,
                    "complete_machine_frame":machine["records"][values[24]]}
        units.append({"name":name,"source":unit["source"],"object":old["object"],
                      "text_image_offset":start,"text_bytes":text_bytes,"detail":detail,
                      "complete_import_ABIs":{n:[list(v) for v in signature_text(sig)] for n,sig in parsed["imports"].items()}})
        snapshots[name] = (source_fact,object_fact)
        cursor = start+text_bytes
    need(len(exports) == 3919 and len(typed) == 64
         and sum(len(r["complete_typed_rows"]) for r in typed) == 3919+6085,
         "complete original global and typed import/export populations")
    need(align(cursor,PAGE) == len(image)
         and image[cursor:] == b"\0"*(len(image)-cursor), "whole image padding and EOF")
    relocations = 0
    for row in units:
        for target, abi in row["complete_import_ABIs"].items():
            need(target in exports and exports[target]["ABI"] == abi,
                 "every complete imported typed ABI equals its actual provider")
        raw, fact = C.read(directory/(row["name"]+".o"), row["object"])
        need(fact == snapshots[row["name"]][1], "same complete current object")
        section = row["detail"]["complete_sections"][1]
        code = bytearray(raw[section[4]:section[4]+section[5]])
        for _, _, offset, _, kind, addend, target in row["detail"]["complete_relocation_rows"]:
            need(kind == 4 and addend == -4 and target in exports, "only original full PLT32/-4 call")
            displacement = exports[target]["image_offset"] - (row["text_image_offset"]+offset) - 4
            need(-(1<<31) <= displacement < (1<<31), "original signed rel32 range")
            code[offset:offset+4] = struct.pack("<i",displacement)
            relocations += 1
        start = row["text_image_offset"]
        need(image[start:start+len(code)] == code, "every original object byte and patched call equals image")
    need(relocations == 32729 < 32768, "whole original strict relocation population")
    need(type(prefix_template) is bytes and len(prefix_template) == PAGE,
         "fixed entire original session startup template")
    prefix = bytearray(prefix_template)
    struct.pack_into("<QQ",prefix,96,len(image),len(image))
    for hole, name in ((875,"step"),(1357,"close")):
        need(prefix[hole-1] == 0xe8 and prefix[hole:hole+4] == b"\0"*4,
             "exact unchanged original startup call hole")
        struct.pack_into("<i",prefix,hole,exports[name]["image_offset"]-(hole+4))
    path = audit["complete_original_stack"]
    need(path["maximum_path_bytes"] <= STACK-RESERVE
         and path["required_stack_bytes"] == path["maximum_path_bytes"]+RESERVE <= STACK,
         "unchanged complete original stack bound")
    struct.pack_into("<Q",prefix,372,path["maximum_path_bytes"]+RESERVE)
    need(image[:PAGE] == prefix, "complete original startup and ELF headers unchanged")
    for name, abi in REQUIRED_ABI.items():
        need(name in exports and exports[name]["ABI"] == [list(v) for v in abi],
             "complete typed direct test entry: " + name)
        row = exports[name]
        need(0 < row["bytes"] and PAGE <= row["image_offset"]
             and row["image_offset"]+row["bytes"] <= cursor,
             "complete actual exported helper code extent")
    for row in plan["unit_roster"]:
        name = row["name"]
        need(C.read(directory/(name+".hepta"))[1] == snapshots[name][0]
             and C.read(directory/(name+".o"))[1] == snapshots[name][1],
             "all complete source/object physical states remain unchanged")
    need(C.read(image_path) == (image,image_fact)
         and C.read(directory/"relocation-audit.json") == (audit_raw,audit_fact),
         "unchanged whole actual image and original full audit")
    return {"schema":"heptatorch.exp.same-image-private-entry-admission.v1",
        "status":"PASS_COMPLETE_BYTE_AND_ABI_ADMISSION_ONLY","source":SOURCE,
        "side":side,"image_path":str(image_path),"image":identity(image),"image_physical":image_fact,
        "full_prior_image_binding":binding,"original_audit":identity(audit_raw),
        "complete_exports":exports,"complete_typed_interfaces":typed,
        "complete_object_placements":units,"complete_original_stack":path,
        "mapping_base":BASE,"prefix":identity(bytes(prefix)),"bridge":identity(BRIDGE_BYTES),
        "native_executed_here":False,"production_entry_coverage":False,
        "direct_helper_executed":False,"overall_qualification":"HOLD"}


class MappedImage:
    """New private test process only; exact address or refusal, never MAP_FIXED."""
    def __init__(self, admission, authorization, common, save_call):
        need(authorization == {"execute_unchanged_image_private_helper":True},
             "separate explicit native helper authorization")
        need(sys.platform == "linux" and platform.machine() == "x86_64"
             and ctypes.sizeof(ctypes.c_void_p) == 8 and os.sysconf("SC_PAGE_SIZE") == PAGE,
             "exact supported Linux x86-64/page ABI")
        need(admission["status"] == "PASS_COMPLETE_BYTE_AND_ABI_ADMISSION_ONLY"
             and admission["source"] == SOURCE and admission["mapping_base"] == BASE,
             "complete source-bound image admission")
        need(callable(save_call), "durable per-call journal callback")
        self.C, self.admission, self.calls, self.save_call = common, admission, [], save_call
        self.blocked = False
        self.closed, self.busy, self.owners = False, False, 0
        self.image = self.stack = self.bridge = None
        self.libc = ctypes.CDLL(None,use_errno=True)
        self.libc.mmap.argtypes = [ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int,
                                  ctypes.c_int,ctypes.c_int,ctypes.c_long]
        self.libc.mmap.restype = ctypes.c_void_p
        self.libc.mprotect.argtypes = [ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int]
        self.libc.mprotect.restype = ctypes.c_int
        self.libc.munmap.argtypes = [ctypes.c_void_p,ctypes.c_size_t]
        self.libc.munmap.restype = ctypes.c_int
        try:
            raw, fact = common.read(Path(admission["image_path"]),admission["image"])
            need(fact == admission["image_physical"], "same physical image before mapping")
            descriptor = os.open(admission["image_path"],os.O_RDONLY|os.O_NOFOLLOW)
            try:
                need(common.state(os.fstat(descriptor)) == fact["stat"], "same opened admitted image")
                # MAP_PRIVATE | MAP_FIXED_NOREPLACE: retain every original address.
                pointer = self.libc.mmap(BASE,len(raw),1|4,2|0x100000,descriptor,0)
                errno = ctypes.get_errno()
                need(pointer not in (None,ctypes.c_void_p(-1).value), "exact image mmap errno "+str(errno))
                if pointer != BASE:
                    self.libc.munmap(pointer,len(raw))
                    raise ValueError("MAP_FIXED_NOREPLACE unsupported or wrong address; no alternate mapping")
                self.image = pointer
                need(common.state(os.fstat(descriptor)) == fact["stat"], "opened image unchanged while mapping")
            finally:
                os.close(descriptor)
            self.stack = self._anonymous(STACK+2*PAGE,0)
            need(self.libc.mprotect(self.stack+PAGE,STACK,1|2) == 0, "guarded original-size native stack")
            self.bridge = self._anonymous(PAGE,1|2)
            ctypes.memmove(self.bridge,BRIDGE_BYTES,len(BRIDGE_BYTES))
            need(ctypes.string_at(self.bridge,len(BRIDGE_BYTES)) == BRIDGE_BYTES,
                 "whole separately identified ABI/stack bridge")
            need(self.libc.mprotect(self.bridge,PAGE,1|4) == 0, "bridge becomes read/execute only")
            self.invoke = ctypes.CFUNCTYPE(None,ctypes.c_void_p,ctypes.c_void_p,
                                           ctypes.c_void_p,ctypes.c_void_p)(self.bridge)
            self.verify_image()
        except BaseException as error:
            self.initialization_failure = {"type":type(error).__name__,"message":str(error)}
            try:
                self._release_mappings()
            except BaseException as secondary:
                self.initialization_failure["cleanup_failure"] = {
                    "type":type(secondary).__name__,"message":str(secondary)}
                error.add_note("Secondary mapping cleanup failure: "+repr(secondary))
            raise

    def _anonymous(self, size, protection):
        pointer = self.libc.mmap(None,size,protection,2|32,-1,0)
        errno = ctypes.get_errno()
        need(pointer not in (None,ctypes.c_void_p(-1).value), "bounded mmap errno "+str(errno))
        return pointer

    def verify_image(self):
        raw, fact = self.C.read(Path(self.admission["image_path"]),self.admission["image"])
        need(fact == self.admission["image_physical"], "admitted image physical identity unchanged")
        digest = hashlib.sha256()
        for at in range(0,len(raw),MIB):
            part = ctypes.string_at(self.image+at,min(MIB,len(raw)-at))
            need(part == raw[at:at+len(part)], "all mapped image bytes equal original file")
            digest.update(part)
        need(digest.hexdigest() == self.admission["image"]["sha256"], "whole immutable image mapping")

    def call(self, name, arguments):
        need(not self.closed and not self.busy and not self.blocked and name in REQUIRED_ABI,
             "fixed nonreentrant private entry only")
        row = self.admission["complete_exports"][name]
        types, results, _ = REQUIRED_ABI[name]
        need(len(arguments) == len(types), "all typed ABI arguments")
        words = (ctypes.c_uint64*(16*2))()
        for i,(kind,value) in enumerate(zip(types,arguments)):
            if kind in ("readbuf","mutbuf","buffer"):
                need(type(value) is tuple and len(value)==2
                     and all(type(v) is int and 0<=v<(1<<64) for v in value)
                     and (value[0]!=0 or value[1]==0), "whole borrowed/owned descriptor")
                words[2*i],words[2*i+1] = value
            else:
                need(type(value) is int and 0<=value<(1<<64), "exact unsigned scalar argument")
                words[2*i] = value
        output = (ctypes.c_uint64*8)()
        record = {"ordinal":len(self.calls),"entry":name,"ABI":[list(x) for x in REQUIRED_ABI[name]],
                  "image_offset":row["image_offset"],"arguments":[list(x) if type(x) is tuple else x for x in arguments],
                  "status":"STARTED","result_words":None}
        self.calls.append(record)
        try:
            self.save_call(record)
        except BaseException as error:
            self.blocked = True
            record.update(status="NOT_ENTERED_START_JOURNAL_FAILED",
                          error={"type":type(error).__name__,"message":str(error)})
            raise
        self.busy = True
        try:
            self.invoke(self.image+row["image_offset"],ctypes.addressof(words),
                        ctypes.addressof(output),self.stack+PAGE+STACK)
            values=[]
            for i,kind in enumerate(results):
                values.append((int(output[2*i]),int(output[2*i+1]))
                              if kind in ("buffer","chain") else int(output[2*i]))
            record.update(status="RETURNED",result_words=[int(x) for x in output])
        except BaseException as error:
            self.blocked = True
            record.update(status="UNKNOWN_NATIVE_CALL_OUTCOME",
                          error={"type":type(error).__name__,"message":str(error)})
            try:
                self.save_call(record)
            except BaseException as secondary:
                record["journal_error"] = {"type":type(secondary).__name__,"message":str(secondary)}
            raise
        finally:
            self.busy = False
        # A post-return journal failure does not erase the known native return.
        try:
            self.save_call(record)
        except BaseException as secondary:
            self.blocked = True
            record["journal_error"] = {"type":type(secondary).__name__,"message":str(secondary)}
            raise
        return tuple(values)

    def _release_mappings(self):
        failures=[]
        for name,size in (("bridge",PAGE),("stack",STACK+2*PAGE),
                          ("image",self.admission["image"]["bytes"])):
            pointer=getattr(self,name,None)
            if pointer is not None:
                status=self.libc.munmap(pointer,size);error=ctypes.get_errno()
                setattr(self,name,None)
                if status!=0:failures.append({"mapping":name,"errno":error})
        need(not failures,"complete mapping cleanup: "+str(failures))

    def close(self):
        need(not self.closed and not self.busy and not self.blocked and self.owners==0,
             "all original native Owners closed before unmapping")
        self.verify_image()
        self._release_mappings()
        self.closed=True
