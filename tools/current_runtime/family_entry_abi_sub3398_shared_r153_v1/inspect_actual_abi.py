"""Read-only exact shared-Version sub3398 ELF/object mapping; executes no inspected image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import struct

PINS = {
    "f64subunit3398_00.hepta": (449768, "fb9a95eb389de2bed14dc5b453cbf9ee05dfc7dda9e122ac5c657dd155830b39"),
    "f64subunit3398_00.o": (478792, "351141ce128ac04244533e0c8570b12d12752fa8dc9e5abf1be9791c9c4f641b"),
    "f64subunit3398_01.hepta": (409397, "530cd600286440e47c3aa416af0d0813f99c0b2189bfe4f77f81a79467edae9e"),
    "f64subunit3398_01.o": (505288, "9662e1c14daa0872126aff0f0c70f57db7e8fd5f896f53d2fe12a170652caf07"),
    "f64subunit3398_02.hepta": (429245, "a34c497a61b5fafa1ce2c173c7aab052b7b047bd96163ecbd0fef68f2f88ea1f"),
    "f64subunit3398_02.o": (524488, "ec54a2d499405d1cbb59675e7b3af28a151d8d2711dd24adb6f0763e9e4dc4c1"),
    "f64subunit3398_03.hepta": (444452, "60cc45d0733b66f0a41e3451050df1d441d4b08394f24d02c13833dc409a1195"),
    "f64subunit3398_03.o": (620888, "00388c143afeb66d30edbb9ddf3ebd605a5da70413165c647eddde56ad79ad54"),
    "f64subunit3398_04.hepta": (413398, "400b4aa4f9bb2da8e8b48797dc649c4f191e87b55f781f32d8dfa8e5b7607564"),
    "f64subunit3398_04.o": (540776, "249c406d2975d5a31232faed0d3e579c52a22844d485f4491eda30e993994af4"),
    "f64subunit3398_05.hepta": (411222, "dbfd487a303dc98f9606ec2c821c6c772add0a1c3af37564257da5ff6c6c5d98"),
    "f64subunit3398_05.o": (545432, "1dcdf01f6c1560db171697b3e21e189cfe4bc5543130d7e77934bd37a19d4f68"),
    "f64subunit3398_06.hepta": (401444, "3a9fa0c5a7b4456c511bc4f6d8658935b2850a3e78317d5f324f8e4f5f3164af"),
    "f64subunit3398_06.o": (529168, "b2b84eb764a54300345a9ef16500aa289f3c5d7c4fbab1ca2e6aefcfd6ba3484"),
    "f64subunit3398_07.hepta": (436794, "464d53f6ef83289288d77323de9b69f28c0d379d41c89105019eb4a319a7c6c3"),
    "f64subunit3398_07.o": (572224, "49ce240cf791e3a07f75b70cfea187d5f91e6e0a1189c4280a1af4332461c0df"),
    "f64subunit3398_08.hepta": (633067, "3e6d30e2858068e7a730db24474c475ea2b03410764946e02b8158a68ad9f9db"),
    "f64subunit3398_08.o": (740984, "c747baffa910f40212879994cfb6aa5a74904642616e24e78e60877fbd063ac1"),
    "f64subunit3398_09.hepta": (585138, "239851f362f650116b16aa9bba07082d5cce08084790fac31f5176e6ca63b386"),
    "f64subunit3398_09.o": (686064, "3b03f1051dd44097cc5a70ad18c01ba0dcb0b79b119c8b33952d86da97d026df"),
    "f64subunit3398_10.hepta": (562459, "3f900e404a23d87b9111bde39c9701956132c1ff615beaf0d02980fd2ee3969d"),
    "f64subunit3398_10.o": (837672, "a8fc87e2ac9f15ceb6462b7ce7c850c3fb93b17dc80d7b08bbaac3914af65838"),
    "f64subunit3398_11.hepta": (384268, "19c960ac189cbd585b6bc179a26e3920e7805ba7472232d9b8d7f48e0f38ec2e"),
    "f64subunit3398_11.o": (603912, "31db170149c8dd449108931fe422cd0815af41bb9b090814b499c8626727b5ff"),
    "f64subunit3398_12.hepta": (345821, "3c224966722ee7ad2589b588da4c5500ab5a9f76b7a6df6d3e94f0bb4234aef7"),
    "f64subunit3398_12.o": (510088, "1130ab5046943b959fc2bf01dbd0b781b86f161b23907a9844cdc26d9a9beebf"),
    "f64subunit3398_13.hepta": (492175, "c4687be651e4e2ea105c1c8e2cacaa47556eee1bcc68b2c7bd41a83cf275b6b2"),
    "f64subunit3398_13.o": (575424, "51b91a2a1d6e4e1f2346956f9aec3bda808aa8752947dc5211c833ea734e0e16"),
    "f64subunit3398_14.hepta": (459116, "3c6cad183be32c625686aedad5a19ce2ab86b7db19d53658d26636560b9773a1"),
    "f64subunit3398_14.o": (475192, "63650efd83cb13d029de54fa3b87d526ee92be16ff005546ec6f43fe46e99355"),
    "f64subunit3398_15.hepta": (410013, "9f7a0c2df2bb4df27c90807edba918668cb246fe177b8687b5d0cf43145bb6a0"),
    "f64subunit3398_15.o": (584864, "e2b901a26cb196077b24c9740d3cdfb2c87e33d2312e3389b6c90c64c6c05fcf"),
    "f64subunit3398_16.hepta": (524486, "77f3ccbb9cf70a9e33e65410f57e69b5ac219d2b63a209eba0e64fc04fb4930d"),
    "f64subunit3398_16.o": (836456, "dc616895dd93e7a5e3dcd7878b75ddad465a86b4a8dc5a46c8c85410ae141e5a"),
    "f64subunit3398_17.hepta": (359920, "3b36eee9c5b04e629c181f090b328b39e3479c35a5f5232fda0f9eb408aa5718"),
    "f64subunit3398_17.o": (477248, "bc9dcd1191df979b094198b62c0443961e4b77740a53035299f03a2e0dbe9af1"),
    "f64subunit3398_18.hepta": (460965, "059043804010858c3310cbb6c57bc1c99287d61e6922464d5fdcf5394db5fc2a"),
    "f64subunit3398_18.o": (706776, "9d89e3ba96f8037e575204a0770cdc49b58fcd182289b01b4c33fe00316dde85"),
    "f64subunit3398_19.hepta": (255445, "0e9f059b9882f7bcb0211ce702d61f44c8ca2bc326103d495ec537bae60dbdef"),
    "f64subunit3398_19.o": (492560, "7508ffb7b7608aaf5d92e5d24443fd9ec10dde4c0bc2b139d117702c05dda6ca"),
    "f64subunit3398_20.hepta": (314076, "3f48019cffa0a18df007f01850e0d306216c22773003b69a49bfbcae58b55fce"),
    "f64subunit3398_20.o": (491408, "4817cbfd8531766c99f79bf67c452e3cf155c70ecac3310749dce13959c955b0"),
    "f64subunit3398_21.hepta": (435923, "8d15f10480b3c67b8a906273082e4c89c5dc4b799557d0da17df8d5c1a2ee6ae"),
    "f64subunit3398_21.o": (781504, "75e290c6b2458f15ebc6dc5899bd6b4ac750094ce77efe9bbfe70a1ff8b31a96"),
    "f64subunit3398_22.hepta": (573111, "b52927152631ae0786946af39e0db5c9c7fd5ecd506e850be630e8cf3e8b38f3"),
    "f64subunit3398_22.o": (1012208, "262566a387e32628341ea27f6eaffa686eba6b293241dc7cd605f47b1f4bf4ce"),
    "f64subunit3398_23.hepta": (425886, "43e49b1f28e86f644984618b2bee38a221e40b9a37fc9b3decdcac9282a17f55"),
    "f64subunit3398_23.o": (498560, "74881dc1ecf50e8c5b17b7b3a93b75d42b8b4465d2e3211eef8b9c60c77dac1b"),
    "f64subunit3398_24.hepta": (487904, "c14c6a1074f05136842074209fc5a93f4a8a2563dbf2bc07bf7fca6b2d45e45f"),
    "f64subunit3398_24.o": (562760, "8d139f8c9dcf2d983e40595a61d52edf24b8316f2baeb513ef6b03208602bd5d"),
    "f64subunit3398_25.hepta": (351451, "ceca8b62325c2c91327a4bbd0f66d8f624e928d9883f13a0ed4e82c50c483596"),
    "f64subunit3398_25.o": (456048, "49d2e48498bf291881eac9d1140d8b1947185e55d025b9eefbffa676391cc025"),
    "f64subunit3398_26.hepta": (26753, "b31de72315b1a02503de84199738737c96f002050398dbc50215ad4c48bbbee6"),
    "f64subunit3398_26.o": (33368, "b5594e1134ab8ce1e8750b6e51f77b3db30280b345d6a54f5b37d07c49085f07"),
    "heptatorch": (12541952, "feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819"),
    "owners.hepta": (21232, "deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67"),
    "owners.o": (38488, "c2ca59e5588a177c0087d6ea576ea5fdf42146a5fdadb0d088d82594f1b934d5"),
    "rng03.hepta": (23515, "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"),
    "rng03.o": (29384, "d462d241e7c3082167b61ccb7b4e6a60eeb94c242dbb69e242fd57b822b9f2a1"),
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
    result = dict(schema="heptatorch.actual-sub3398-shared-entry-elf-map.r153.v1", status="PASS_COMPLETE_OBJECT_IMAGE_MAPPING",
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
