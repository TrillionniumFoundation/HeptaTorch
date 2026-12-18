"""Read-only exact a38 ELF/object mapping; executes no inspected image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import struct

PINS = {
    "heptatorch": (12533760, "37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3"),
    "joint3397_00.o": (478792, "351141ce128ac04244533e0c8570b12d12752fa8dc9e5abf1be9791c9c4f641b"),
    "joint3397_00.hepta": (449763, "00df5d31437feb365af57b5b81fc13748a35159661b3eb57b93598eb6930b49f"),
    "owners.o": (38488, "c2ca59e5588a177c0087d6ea576ea5fdf42146a5fdadb0d088d82594f1b934d5"),
    "owners.hepta": (21232, "deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67"),
}
STAT = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def need(test, message):
    if not test:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path, expected):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular source " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, k) == getattr(after, k) for k in STAT), "stable file " + str(path))
    need((len(raw), hashlib.sha256(raw).hexdigest()) == expected, "complete pin " + str(path))
    return raw

def u(raw, fmt, at):
    need(at >= 0 and at + struct.calcsize(fmt) <= len(raw), "bounded record")
    return struct.unpack_from(fmt, raw, at)

def elf(raw, kind):
    need(raw[:16] == b"\x7fELF\x02\x01\x01" + bytes(9), "ELF64 little-endian header")
    need(u(raw, "<HHI", 16) == (kind, 62, 1), "x86-64 ELF type")
    need(u(raw, "<H", 52)[0] == 64, "ELF header size")
    return u(raw, "<Q", 32)[0], u(raw, "<Q", 40)[0]

def parse_object(source, raw):
    _, shoff = elf(raw, 1)
    need(u(raw, "<HH", 58) == (64, 9), "nine complete ELF sections")
    sections = [u(raw, "<IIQQQQIIQQ", shoff + i * 64) for i in range(9)]
    for section in sections[1:]:
        need(section[4] + section[5] <= len(raw), "bounded ELF section")
    text_at, text_len = sections[1][4:6]
    sym_at, sym_len = sections[2][4:6]
    string_at, string_len = sections[3][4:6]
    rela_at, rela_len = sections[6][4:6]
    stack_at, stack_len = sections[8][4:6]
    need(sym_len % 24 == rela_len % 24 == 0, "whole symbol/relocation records")
    symbols = []
    for at in range(sym_at, sym_at + sym_len, 24):
        name_at, info, other, shndx, value, size = u(raw, "<IBBHQQ", at)
        need(name_at < string_len, "symbol string bounds")
        end = raw.find(b"\0", string_at + name_at, string_at + string_len)
        need(end >= 0, "complete symbol name")
        symbols.append(dict(name=raw[string_at + name_at:end].decode("ascii"), info=info,
                            other=other, section=shndx, value=value, size=size))
    declarations = re.findall(rb"^fn ([A-Za-z_]\w*)\([^\n]*\n", source, re.M)
    bodies = {}
    for match in re.finditer(rb"^fn ([A-Za-z_]\w*)\([^\n]* entry\([^\n]*\n.*?^end\n", source, re.M | re.S):
        name = match[1].decode("ascii")
        need(name not in bodies, "unique source body")
        bodies[name] = match[0]
    header = u(raw, "<8Q", stack_at)
    need(raw[stack_at:stack_at + 8] == b"HIASTK03" and header[1] == 1, "fixed HIA stack format")
    count, local_count, record_size, width = header[2:6]
    need(count == len(declarations) and local_count == len(bodies) and record_size == 64,
         "complete declaration population")
    need(width == (count + 7) // 8 and 64 + count * 64 + count * width <= stack_len,
         "complete call matrix")
    names = [name.decode("ascii") for name in declarations]
    need(len(names) == len(set(names)), "unique declaration names")
    index = {name: i for i, name in enumerate(names)}
    records = []
    next_offset = 0
    for i, name in enumerate(names):
        ordinal, offset, size, frame, symbol, imported, slots, reserved = u(raw, "<8Q", stack_at + 64 + i * 64)
        need(ordinal == i and reserved == 0 and imported in (0, 1), "canonical stack row")
        if imported:
            need(name not in bodies and offset == size == frame == slots == 0, "exact imported row")
        else:
            need(name in bodies and offset == next_offset and offset + size <= text_len,
                 "complete contiguous local function")
            code = raw[text_at + offset:text_at + offset + size]
            need(code[:4] == bytes.fromhex("55 48 89 e5"), "fixed native function prologue")
            cursor = 4
            actual_frame = 0
            while code[cursor:cursor + 3] == bytes.fromhex("48 81 ec"):
                amount = u(code, "<I", cursor + 3)[0]
                need(1 <= amount <= 4096 and code[cursor + 7:cursor + 11] == bytes.fromhex("48 8b 04 24"),
                     "bounded page stack probe")
                actual_frame += amount
                cursor += 11
            need(actual_frame == frame == (slots + 2) * 16 + 576, "exact actual function frame")
            next_offset = offset + size
        if symbol:
            need(symbol < len(symbols) and symbols[symbol]["name"] == name, "exact stack-to-symbol name")
            need(symbols[symbol]["section"] == (0 if imported else 1), "exact symbol section")
            if not imported:
                need(symbols[symbol]["value"] == offset, "exact symbol text offset")
        called = {index[m.decode("ascii")] for m in re.findall(rb'\{"function":"([A-Za-z_]\w*)"\}', bodies.get(name, b""))
                  if m.decode("ascii") != name}
        matrix_at = stack_at + 64 + count * 64 + i * width
        actual = {j for j in range(count) if raw[matrix_at + j // 8] & (1 << (j % 8))}
        need(called == actual, "exact whole source call matrix for " + name)
        records.append(dict(name=name, ordinal=i, offset=offset, size=size, frame=frame,
                            symbol=symbol, imported=bool(imported), slots=slots))
    relocations = []
    previous_end = 0
    for at in range(rela_at, rela_at + rela_len, 24):
        offset, info, addend = u(raw, "<QQq", at)
        symbol, kind = info >> 32, info & 0xffffffff
        need(kind == 4 and addend == -4 and symbol < len(symbols), "fixed PLT32 call relocation")
        need(previous_end <= offset and 0 < offset < text_len - 3 and raw[text_at + offset - 1] == 0xe8,
             "nonoverlapping sorted call operands")
        previous_end = offset + 4
        relocations.append(dict(offset=offset, symbol=symbol, name=symbols[symbol]["name"], kind=kind, addend=addend))
    return dict(source=pin(source), object=pin(raw), text_at=text_at, text_bytes=text_len,
                records=records, relocations=relocations, symbols=symbols)

def map_text(image, raw, obj):
    code = raw[obj["text_at"]:obj["text_at"] + obj["text_bytes"]]
    spans = []
    at = 0
    for relocation in obj["relocations"]:
        spans.append((at, relocation["offset"]))
        at = relocation["offset"] + 4
    spans.append((at, len(code)))
    anchors = sorted(spans, key=lambda span: span[1] - span[0], reverse=True)
    location = None
    selected = None
    for start, end in anchors:
        if end - start < 64:
            continue
        needle = code[start:end]
        candidate = image.find(needle)
        if candidate >= 0 and image.find(needle, candidate + 1) < 0:
            location, selected = candidate - start, (start, end)
            break
    need(location is not None and location >= 4096 and location + len(code) <= len(image),
         "unique entire-text native mapping anchor")
    for start, end in spans:
        need(image[location + start:location + end] == code[start:end],
             "every non-relocation object text byte preserved in image")
    return dict(file_offset=location, bytes=len(code), unchanged_bytes=sum(end - start for start, end in spans),
                relocation_bytes=4 * len(obj["relocations"]), unique_anchor_offset=selected[0],
                unique_anchor=pin(code[selected[0]:selected[1]]), complete_nonrelocation_text_equal=True)

def va(programs, offset, size=1):
    matches = [p for p in programs if p["type"] == 1 and p["flags"] & 1 and
               p["offset"] <= offset and offset + size <= p["offset"] + p["filesz"]]
    need(len(matches) == 1, "unique executable PT_LOAD mapping")
    return matches[0]["vaddr"] + offset - matches[0]["offset"]

def run(build, output):
    need(not output.exists(), "fresh read-only analysis output")
    raw = {name: read(build / name, expected) for name, expected in PINS.items()}
    image = raw["heptatorch"]
    phoff, _ = elf(image, 2)
    phentsize, phnum = u(image, "<HH", 54)
    need(phentsize == 56 and 0 < phnum <= 16, "bounded program header table")
    programs = []
    for i in range(phnum):
        typ, flags, off, vaddr, paddr, filesz, memsz, align = u(image, "<IIQQQQQQ", phoff + i * 56)
        need(off + filesz <= len(image) and filesz <= memsz, "bounded program image")
        programs.append(dict(type=typ, flags=flags, offset=off, vaddr=vaddr, paddr=paddr,
                             filesz=filesz, memsz=memsz, align=align))
    objects = {name: parse_object(raw[name + ".hepta"], raw[name + ".o"])
               for name in ("joint3397_00", "owners")}
    mapping = {name: map_text(image, raw[name + ".o"], obj) for name, obj in objects.items()}
    entry = [r for r in objects["joint3397_00"]["records"] if r["name"] == "entry" and not r["imported"]]
    step = [r for r in objects["owners"]["records"] if r["name"] == "step_impl" and not r["imported"]]
    need(len(entry) == len(step) == 1, "unique actual entry and Owner step_impl")
    entry, step = entry[0], step[0]
    entry_offset = mapping["joint3397_00"]["file_offset"] + entry["offset"]
    step_offset = mapping["owners"]["file_offset"] + step["offset"]
    calls = [r for r in objects["owners"]["relocations"] if r["name"] == "entry"]
    need(len(calls) == 1, "one complete Owner-to-entry relocation")
    relocation = calls[0]
    need(step["offset"] < relocation["offset"] < step["offset"] + step["size"] - 3,
         "entry call belongs to original step_impl")
    operand = mapping["owners"]["file_offset"] + relocation["offset"]
    target = operand + 4 + u(image, "<i", operand)[0]
    need(target == entry_offset and image[operand - 1] == 0xe8, "actual native call binds exact entry start")
    before = max(step_offset, operand - 1025)
    after = min(step_offset + step["size"], operand + 260)
    result = dict(schema="heptatorch.actual-a38-entry-elf-map.r152.v1", status="PASS_COMPLETE_OBJECT_IMAGE_MAPPING",
                  native_executed=False, original_runtime_modified=False, debugger_attached=False,
                  inputs={str(build / n): pin(v) for n, v in raw.items()}, programs=programs,
                  mappings=mapping, objects=objects,
                  entry=dict(record=entry, file_offset=entry_offset, virtual_address=va(programs, entry_offset, entry["size"]),
                             complete_machine_code_hex=image[entry_offset:entry_offset + entry["size"]].hex()),
                  owner_call=dict(record=step, file_offset=operand - 1, virtual_address=va(programs, operand - 1, 5),
                                  return_file_offset=operand + 4, return_virtual_address=va(programs, operand + 4),
                                  window_file_offset=before, window_virtual_address=va(programs, before, after - before),
                                  machine_window_hex=image[before:after].hex()),
                  actual_abi_argument_semantics_verified=False, hardware_permission_verified=False)
    for name, expected in PINS.items():
        need(read(build / name, expected) == raw[name], "all complete bytes unchanged after inspection")
    result["all_complete_inputs_reread_equal"] = True
    output.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    with output.open("xb") as stream:
        stream.write(data)
    need(output.read_bytes() == data, "whole report readback")
    print(json.dumps(dict(status=result["status"], output=str(output), report=pin(data),
                          entry_virtual_address=result["entry"]["virtual_address"],
                          owner_call_virtual_address=result["owner_call"]["virtual_address"],
                          owner_return_virtual_address=result["owner_call"]["return_virtual_address"],
                          all_complete_inputs_reread_equal=True)), flush=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    run(options.build, options.output)
