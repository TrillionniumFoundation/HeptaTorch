"""Read-only exact a38 ELF/object mapping; executes no inspected image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import struct

PINS = {'heptatorch': (12533760, '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'),
 'joint3397_00.hepta': (449763, '00df5d31437feb365af57b5b81fc13748a35159661b3eb57b93598eb6930b49f'),
 'joint3397_00.o': (478792, '351141ce128ac04244533e0c8570b12d12752fa8dc9e5abf1be9791c9c4f641b'),
 'joint3397_01.hepta': (409226, '3b2564e9c480e523c91eaccae7134d5a72df67cdd69e866de13a78574366af2b'),
 'joint3397_01.o': (505216, 'cc4f4751349594694d8bfd5b5f7f9e631568977801ff7292bf3f4d2acc5c095c'),
 'joint3397_02.hepta': (429240, 'e0dbdc9bef3d6ae8eb01b1f999b47311eb8f9a77d41605e04fda25730c21c98a'),
 'joint3397_02.o': (524488, 'ec54a2d499405d1cbb59675e7b3af28a151d8d2711dd24adb6f0763e9e4dc4c1'),
 'joint3397_03.hepta': (444447, 'ef175fa8d0d0ec50083ce42a02cfc1c29c6d19f21cfb381d0b15296ee43472fb'),
 'joint3397_03.o': (620888, '00388c143afeb66d30edbb9ddf3ebd605a5da70413165c647eddde56ad79ad54'),
 'joint3397_04.hepta': (413393, '82eca0d283426e1ccd748cedce40b5673828d7d322a18a6c5e8182b49b4fde6a'),
 'joint3397_04.o': (540776, '249c406d2975d5a31232faed0d3e579c52a22844d485f4491eda30e993994af4'),
 'joint3397_05.hepta': (411217, '5d87f0e98087ab54343e470b0656cfbaeb341e2b13d003e11076cf9fa51ac2b2'),
 'joint3397_05.o': (545432, '1dcdf01f6c1560db171697b3e21e189cfe4bc5543130d7e77934bd37a19d4f68'),
 'joint3397_06.hepta': (401439, '63cfb464f75bce5a8d675f833c25f4e027581ac7f13604c7b5e38cabb188b8ca'),
 'joint3397_06.o': (529168, 'b2b84eb764a54300345a9ef16500aa289f3c5d7c4fbab1ca2e6aefcfd6ba3484'),
 'joint3397_07.hepta': (436789, '1390ac0f5366256786e7c44f4c277048180c31080c9e872ca5dcda658d6f27b6'),
 'joint3397_07.o': (572224, '49ce240cf791e3a07f75b70cfea187d5f91e6e0a1189c4280a1af4332461c0df'),
 'joint3397_08.hepta': (633062, '4490564a66366fc6900653194d98ba88caccaa153c7c93ee503d51b4a28767d4'),
 'joint3397_08.o': (740984, 'c747baffa910f40212879994cfb6aa5a74904642616e24e78e60877fbd063ac1'),
 'joint3397_09.hepta': (585133, '73c8141e1349c6bb53247f26c85d9eb32eedd0409c10156e7a8bb30dfa9fc3d8'),
 'joint3397_09.o': (686064, '3b03f1051dd44097cc5a70ad18c01ba0dcb0b79b119c8b33952d86da97d026df'),
 'joint3397_10.hepta': (562454, '764123072e1d9fffa01b3e1b7831b7a60fabf623b5651853258234b689613398'),
 'joint3397_10.o': (837672, 'a8fc87e2ac9f15ceb6462b7ce7c850c3fb93b17dc80d7b08bbaac3914af65838'),
 'joint3397_11.hepta': (384263, '21aca49e38cf4fd4f87c20cf36e4a38095ad26d588efe432131cae31b12d7f74'),
 'joint3397_11.o': (603912, '31db170149c8dd449108931fe422cd0815af41bb9b090814b499c8626727b5ff'),
 'joint3397_12.hepta': (345816, '7e6c929d55aec2415c544a57dbfc299bab6addff0183f6711aa226bd5d047444'),
 'joint3397_12.o': (510088, '1130ab5046943b959fc2bf01dbd0b781b86f161b23907a9844cdc26d9a9beebf'),
 'joint3397_13.hepta': (492170, '2f4351b0ff3a4ade175ea9a29bdf7f62dcc85b603eeee277d9fd3afb3ef9b72c'),
 'joint3397_13.o': (575424, '51b91a2a1d6e4e1f2346956f9aec3bda808aa8752947dc5211c833ea734e0e16'),
 'joint3397_14.hepta': (459111, '53ffdb3b2972bb4be8f7eb877c6067302b7ad26178fc4d4a946a28173164ee1e'),
 'joint3397_14.o': (475192, '63650efd83cb13d029de54fa3b87d526ee92be16ff005546ec6f43fe46e99355'),
 'joint3397_15.hepta': (405259, '208dd194bbf88c441e2b8339e97423ec0f392153e0f19049079e9276e3478678'),
 'joint3397_15.o': (580752, '9ce0ac3c2d9843a523f84e4ed0f1f2ae11734d6633b7bc6767ab3096bc91a8f0'),
 'joint3397_16.hepta': (523238, '0c5cbd7c72c493b7da50607e504e3fec1daeb5b7c96ec709fa59c092e4acc447'),
 'joint3397_16.o': (834584, '216c953852a26bbaa917e36f020e65fe81f59342602e1fb1caf8feebd1af5411'),
 'joint3397_17.hepta': (359915, '1527a0763fd28169744050a2468201723241be67719638367aa30f552225ed78'),
 'joint3397_17.o': (477248, 'bc9dcd1191df979b094198b62c0443961e4b77740a53035299f03a2e0dbe9af1'),
 'joint3397_18.hepta': (460960, '674bbf83138f1ac5cb192a1060479febfdd69ff2b40664a9bbd9ce0249066b2b'),
 'joint3397_18.o': (706776, '9d89e3ba96f8037e575204a0770cdc49b58fcd182289b01b4c33fe00316dde85'),
 'joint3397_19.hepta': (255440, '10c09e10ec9d2607feb668629e10ec8cf724dacc657eebd10d6352f1d72c1d20'),
 'joint3397_19.o': (492560, '7508ffb7b7608aaf5d92e5d24443fd9ec10dde4c0bc2b139d117702c05dda6ca'),
 'joint3397_20.hepta': (314071, 'c50f645fda0548bc1e258f80e3fd391d600322a205ebcc1345f081fd5112c2ef'),
 'joint3397_20.o': (491408, '4817cbfd8531766c99f79bf67c452e3cf155c70ecac3310749dce13959c955b0'),
 'joint3397_21.hepta': (435918, 'fc6363322a9103a2b1cdc5b4ecbf146b086cfed801c25d45ccb2a7b33accabf5'),
 'joint3397_21.o': (781504, '75e290c6b2458f15ebc6dc5899bd6b4ac750094ce77efe9bbfe70a1ff8b31a96'),
 'joint3397_22.hepta': (573106, 'ae51fcc8fb150761e7b5af0c24f53d639f4abe01db067a1599a62e1ba9756299'),
 'joint3397_22.o': (1012208, '262566a387e32628341ea27f6eaffa686eba6b293241dc7cd605f47b1f4bf4ce'),
 'joint3397_23.hepta': (425881, 'a4216cc19638af78a6bcad43dbbb192598a5cdd9f4653901ad57d1a1a7f06202'),
 'joint3397_23.o': (498560, '74881dc1ecf50e8c5b17b7b3a93b75d42b8b4465d2e3211eef8b9c60c77dac1b'),
 'joint3397_24.hepta': (487899, '6a082048dd5a2e0b44018a69638d519812648c388f55861b995fff386fc1e651'),
 'joint3397_24.o': (562760, '8d139f8c9dcf2d983e40595a61d52edf24b8316f2baeb513ef6b03208602bd5d'),
 'joint3397_25.hepta': (351446, '3dbd214c2ec8b1e76eac643dca7703cee41d9b2eefd471c3a78d0669b4f3daea'),
 'joint3397_25.o': (456048, '49d2e48498bf291881eac9d1140d8b1947185e55d025b9eefbffa676391cc025'),
 'joint3397_26.hepta': (26748, 'dee3d67f18ffefb9620033d30e5dbb1db1ef95467dc5e3341f652c04f686e88e'),
 'joint3397_26.o': (33368, 'b5594e1134ab8ce1e8750b6e51f77b3db30280b345d6a54f5b37d07c49085f07'),
 'owners.hepta': (21232, 'deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67'),
 'owners.o': (38488, 'c2ca59e5588a177c0087d6ea576ea5fdf42146a5fdadb0d088d82594f1b934d5'),
 'rng03.hepta': (23515, '7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'),
 'rng03.o': (29384, 'd462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1')}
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
    entry_units = [name[:-6] for name in PINS if name.endswith(".hepta") and
                   re.search(rb"^fn entry\([^\n]* entry\(", raw[name], re.M)]
    need(len(entry_units) == 1, "one actual local entry definition across all29 pinned units")
    entry_unit = entry_units[0]
    objects = {name: parse_object(raw[name + ".hepta"], raw[name + ".o"])
               for name in (entry_unit, "owners")}
    mapping = {name: map_text(image, raw[name + ".o"], obj) for name, obj in objects.items()}
    entry = [r for r in objects[entry_unit]["records"] if r["name"] == "entry" and not r["imported"]]
    step = [r for r in objects["owners"]["records"] if r["name"] == "step_impl" and not r["imported"]]
    need(len(entry) == len(step) == 1, "unique actual entry and Owner step_impl")
    entry, step = entry[0], step[0]
    entry_offset = mapping[entry_unit]["file_offset"] + entry["offset"]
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
    result = dict(schema="heptatorch.actual-a38-entry-elf-map.r152.v2", status="PASS_COMPLETE_OBJECT_IMAGE_MAPPING",
                  native_executed=False, original_runtime_modified=False, debugger_attached=False,
                  inputs={str(build / n): pin(v) for n, v in raw.items()}, programs=programs,
                  mappings=mapping, objects=objects,
                  entry=dict(unit=entry_unit, record=entry, file_offset=entry_offset, virtual_address=va(programs, entry_offset, entry["size"]),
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
