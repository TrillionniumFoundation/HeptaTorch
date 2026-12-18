"""Recompute the actual sub3398 shared-Version entry ABI from complete source/object/image bytes."""
import hashlib
from pathlib import Path
import re
import stat
import struct
import types

INSPECTOR = dict(bytes=18900, sha256="b5b7cbf7b1a2fbf936ac3f91454e379a0d0fd47101e30825b1e94982d29bf730")
NATIVE = dict(bytes=12541952, sha256="feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819")
ENTRY, CALL, RETURN = 0xEEC514, 0xFEFC82, 0xFEFC87
STAT = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def need(value, message):
    if not value:
        raise ValueError("actual sub3398 shared-Version entry ABI: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def stable(path, bind, expected):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular input " + str(path))
    raw = bind(path)
    need(type(raw) is bytes and pin(raw) == expected, "complete pinned input " + str(path))
    after = path.lstat()
    need(all(getattr(before, k) == getattr(after, k) for k in STAT), "stable input " + str(path))
    return raw

def verify(build_directory, bind):
    build = Path(build_directory)
    tool = Path(__file__).resolve().parent / "inspect_actual_abi.py"
    source = stable(tool, bind, INSPECTOR)
    m = types.ModuleType("fixed_actual_sub3398_shared_elf_mapping_inspector")
    exec(compile(source, str(tool), "exec"), m.__dict__)
    unit = "f64subunit3398_23"
    names = ("heptatorch", unit + ".o", unit + ".hepta", "owners.o", "owners.hepta")
    expected = {name: dict(bytes=m.PINS[name][0], sha256=m.PINS[name][1]) for name in names}
    need(expected["heptatorch"] == NATIVE, "fixed actual ELF identity")
    raw = {name: stable(build / name, bind, expected[name]) for name in names}
    image = raw["heptatorch"]
    phoff, _ = m.elf(image, 2)
    phentsize, phnum = m.u(image, "<HH", 54)
    need(phentsize == 56 and phnum == 2, "complete fixed ELF program headers")
    programs = []
    for i in range(phnum):
        typ, flags, offset, vaddr, paddr, filesz, memsz, align = m.u(image, "<IIQQQQQQ", phoff + i * 56)
        need(offset + filesz <= len(image) and filesz <= memsz, "bounded actual segment")
        programs.append(dict(type=typ, flags=flags, offset=offset, vaddr=vaddr, paddr=paddr,
                             filesz=filesz, memsz=memsz, align=align))
    need(programs[0] == dict(type=1, flags=5, offset=0, vaddr=4194304, paddr=4194304,
                             filesz=12541952, memsz=12541952, align=4096), "actual non-PIE load mapping")
    objects = {name: m.parse_object(raw[name + ".hepta"], raw[name + ".o"]) for name in (unit, "owners")}
    mapping = {name: m.map_text(image, raw[name + ".o"], obj) for name, obj in objects.items()}
    entries = [r for r in objects[unit]["records"] if r["name"] == "entry" and not r["imported"]]
    steps = [r for r in objects["owners"]["records"] if r["name"] == "step_impl" and not r["imported"]]
    need(len(entries) == len(steps) == 1, "unique exact local entry and step_impl")
    entry, step = entries[0], steps[0]
    entry_offset = mapping[unit]["file_offset"] + entry["offset"]
    need(m.va(programs, entry_offset, entry["size"]) == ENTRY and entry["size"] == 3509
         and entry["frame"] == 1696 and step["frame"] == 3600, "actual entry and caller frame")
    declarations = re.findall(rb"^fn entry\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\([^\n]*\)", raw[unit + ".hepta"], re.M)
    need(len(declarations) == 1 and [p.split(b":")[1] for p in declarations[0][0].split(b",")]
         == [b"readbuf", b"mutbuf", b"mutbuf", b"mutbuf"] and declarations[0][1] == b"u32",
         "complete actual source entry signature")
    calls = [r for r in objects["owners"]["relocations"] if r["name"] == "entry"]
    need(len(calls) == 1, "single exact Owner entry relocation")
    relocation = calls[0]
    need(step["offset"] < relocation["offset"] < step["offset"] + step["size"] - 3,
         "Owner entry relocation lies within step_impl")
    operand = mapping["owners"]["file_offset"] + relocation["offset"]
    need(image[operand - 1] == 0xE8 and operand + 4 + m.u(image, "<i", operand)[0] == entry_offset,
         "actual direct call operand resolves exact entry")
    need(m.va(programs, operand - 1, 5) == CALL and m.va(programs, operand + 4) == RETURN,
         "actual call and normal return virtual addresses")
    # Exact ABI3 function_start: save RSI, then copy all eight argument words.
    prologue = bytes.fromhex("55 48 89 e5 48 81 ec") + struct.pack("<I", entry["frame"])
    prologue += bytes.fromhex("48 8b 04 24 48 89 b5 f8 ff ff ff")
    for argument in range(4):
        for word in range(2):
            prologue += bytes.fromhex("48 8b 87") + struct.pack("<I", argument * 16 + word * 8)
            prologue += bytes.fromhex("48 89 85") + struct.pack("<i", -32 - argument * 16 + word * 8)
    need(len(prologue) == 134 and image[entry_offset:entry_offset + len(prologue)] == prologue,
         "every byte of actual argument-copy prologue")
    # Complete request, reply, trial and RNG descriptor staging. The result
    # area starts 512 bytes above the caller's private argument-area base.
    source_displacements = (-1056, -1048, -1072, -1064, -1168, -1160, -1152, -1144)
    preparation = b""
    for word, source_at in enumerate(source_displacements):
        preparation += bytes.fromhex("48 8b 85") + struct.pack("<i", source_at)
        preparation += bytes.fromhex("48 89 85") + struct.pack("<i", -3600 + word * 8)
    preparation += bytes.fromhex("48 8d bd") + struct.pack("<i", -3600)
    preparation += bytes.fromhex("48 8d b5") + struct.pack("<i", -3088)
    need(len(preparation) == 126 and image[operand - 1 - len(preparation):operand - 1] == preparation,
         "every byte of actual Owner argument and result preparation")
    need(raw["owners.hepta"].count(b'call(s8,o8,m8,rw_execute) {"function":"entry"}') == 1
         and raw["owners.hepta"].count(b'm8:mutbuf = borrow.mut(trial8)') == 1,
         "actual source trial borrow is the third argument")
    report = dict(schema="heptatorch.actual-sub3398-shared-entry-abi-binding.r153.v1", status="PASS_COMPLETE_ACTUAL_SUB3398_SHARED_ENTRY_ABI",
                  native=NATIVE, inspector=INSPECTOR, entry_virtual_address=ENTRY,
                  owner_call_virtual_address=CALL, return_virtual_address=RETURN,
                  arguments_register="rdi", result_register="rsi", argument_slot_bytes=16,
                  argument_pointer_offsets=[0, 16, 32, 48], argument_length_offsets=[8, 24, 40, 56],
                  request_pointer_offset=0, request_length_offset=8, state_pointer_offset=32,
                  state_length_offset=40, return_address_at_entry="u64[RSP]", state_argument_index=2,
                  native_entry_bytes=entry["size"], native_entry_code=pin(image[entry_offset:entry_offset + entry["size"]]),
                  exact_prologue=pin(prologue), exact_caller_preparation=pin(preparation),
                  exact_call_bytes=image[operand - 1:operand + 4].hex(), mappings=mapping,
                  complete_object_call_matrices_checked=True, every_nonrelocation_text_byte_equal=True,
                  single_entry_owner_call=True, saved_summary_used_as_authority=False,
                  complete_inputs={str(build / name): expected[name] for name in names})
    need(stable(tool, bind, INSPECTOR) == source, "unchanged whole fixed inspector")
    for name in names:
        need(stable(build / name, bind, expected[name]) == raw[name], "unchanged complete actual input")
    report["all_complete_inputs_reread_equal"] = True
    return report
