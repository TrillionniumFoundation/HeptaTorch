#!/usr/bin/env python3
"""Read-only ELF and exact image16-linker layout review; never invokes a linker."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct

LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
ORIGINAL = "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"
DERIVED = "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"
LIMIT = 16777216
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def string(raw, offset):
    need(0 <= offset < len(raw), "string-table offset")
    end = raw.find(b"\0", offset)
    need(end >= offset, "terminated string-table entry")
    return raw[offset:end].decode("ascii")


def parse_elf(raw, name):
    h = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    need(h[0][:7] == b"\x7fELF\x02\x01\x01" and h[1:4] == (1, 62, 1), "ELF64 LE AMD64 ET_REL")
    need(h[8] == 64 and h[11] == 64 and h[6] + h[11] * h[12] <= len(raw), "complete section table")
    need(0 < h[13] < h[12], "section name table index")
    fields = ("name_offset", "type", "flags", "address", "offset", "size", "link", "info", "alignment", "entry_bytes")
    sections = [dict(zip(fields, struct.unpack_from("<IIQQQQIIQQ", raw, h[6] + i * 64)), index=i)
                for i in range(h[12])]
    names = sections[h[13]]
    names_raw = raw[names["offset"]:names["offset"] + names["size"]]
    for section in sections:
        section["name"] = string(names_raw, section["name_offset"])
        need(section["type"] == 8 or section["offset"] + section["size"] <= len(raw), "section file extent")
        alignment = section["alignment"] or 1
        need(alignment <= 4096 and alignment & (alignment - 1) == 0, "linker section alignment")
    tables = {}
    for section in sections:
        if section["type"] != 2:
            continue
        need(section["entry_bytes"] == 24 and section["size"] % 24 == 0, "complete symbol table")
        need(0 < section["link"] < len(sections), "symbol string table index")
        strings = sections[section["link"]]
        need(strings["type"] == 3, "symbol strings are STRTAB")
        values = raw[strings["offset"]:strings["offset"] + strings["size"]]
        table = []
        for i, offset in enumerate(range(section["offset"], section["offset"] + section["size"], 24)):
            n, info, other, shndx, value, size = struct.unpack_from("<IBBHQQ", raw, offset)
            row = dict(index=i, name=string(values, n), binding=info >> 4, type=info & 15,
                       visibility=other, section=shndx, value=value, size=size)
            need(shndx < len(sections), "ordinary symbol section index")
            if shndx:
                need(value + size <= sections[shndx]["size"], "complete symbol extent")
            table.append(row)
        tables[section["index"]] = table
    relocs = []
    for section in sections:
        if section["type"] != 4:
            continue
        need(section["entry_bytes"] == 24 and section["size"] % 24 == 0, "complete RELA table")
        need(section["link"] in tables and 0 < section["info"] < len(sections), "RELA links")
        for offset in range(section["offset"], section["offset"] + section["size"], 24):
            at, info, addend = struct.unpack_from("<QQq", raw, offset)
            symbol, kind = info >> 32, info & 0xffffffff
            need(symbol < len(tables[section["link"]]), "relocation symbol index")
            need(kind == 4, "this complete object set uses only R_X86_64_PLT32")
            need(at + 4 <= sections[section["info"]]["size"], "relocation patch extent")
            relocs.append(dict(section=section["info"], offset=at, type=kind, addend=addend,
                               table=section["link"], symbol=symbol))
    return dict(name=name, pin=pin(raw), sections=sections, symbol_tables=tables, relocations=relocs)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--linker-audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh independent review receipt")
    inputs = {}

    def read(path):
        raw = path.read_bytes()
        inputs[str(path.resolve())] = pin(raw)
        return raw

    original = read(args.linker_audit / "original-linker.hepta")
    derived = read(args.linker_audit / "image16-linker.hepta")
    lock = json.loads(read(args.linker_audit / "native-lock.json"))
    tool = read(args.native / "toolchain/stack-linker-session")
    need(pin(original)["sha256"] == ORIGINAL and pin(derived)["sha256"] == DERIVED, "exact linker source pins")
    need(pin(tool) == lock["native"] and pin(tool)["sha256"] == LINKER, "selected exact linker tool")
    need(lock["entropy_source_sha256"] == DERIVED and lock["original_entropy_source_sha256"] == ORIGINAL,
         "published source/native identity lock")
    functions = {m[1].decode(): m[0] for m in FUNCTION.finditer(original)}
    need(len(functions) == 44, "all complete original linker functions")
    edits = (("f0", "v5", 16777216, 33554432), ("f0", "v29", 8388608, 33554432),
             ("f0", "v205", 8388608, 16777216), ("f0", "v223", 8388608, 16777216),
             ("f0", "v553", 3145728, 16777216), ("f0", "v554", 8388608, 16777216),
             ("f1", "v938", 8388608, 16777216), ("f5", "v555", 3145728, 16777216),
             ("f5", "v596", 3145728, 16777216))
    modified = dict(functions)
    for name, variable, old, new in edits:
        a = ('  ' + variable + ':u64 = const() {"value":' + str(old) + '}\n').encode()
        b = ('  ' + variable + ':u64 = const() {"value":' + str(new) + '}\n').encode()
        need(modified[name].count(a) == 1 and b not in modified[name], "unique bounded source edit")
        modified[name] = modified[name].replace(a, b, 1)
    reconstructed = original
    for name, body in functions.items():
        if body != modified[name]:
            need(reconstructed.count(body) == 1, "whole linker function replacement")
            reconstructed = reconstructed.replace(body, modified[name], 1)
    need(reconstructed == derived, "independent complete nine-edit source derivation")
    fragments = {}
    for name, block in (("f0", "b24"), ("f1", "b67"), ("f1", "b68"), ("f1", "b69")):
        match = re.search(rb"^block " + block.encode() + rb"\([^\n]*\n.*?(?=^block |^end\n)", modified[name], re.M | re.S)
        need(match is not None, "exact source predicate fragment")
        fragments[name + ":" + block] = match[0].decode()
    fragments["f11"] = modified["f11"].decode()
    need('v180:u64 = const() {"value":4096}' in fragments["f0:b24"], "initial RX cursor 4096")
    need('v938:u64 = const() {"value":16777216}' in fragments["f1:b67"], "unchanged 16 MiB bound")
    manifest_raw = read(args.native / "manifest.json")
    manifest = json.loads(manifest_raw)
    request = read(args.native / "link.request.bin")
    build = json.loads(read(args.native / "build.json"))
    need(request[:8] == b"HIACGS01" and struct.unpack_from("<3Q", request, 8) == (64, 4, 0)
         and request[32:36] == b"step", "original complete linker request header")
    need(len(request) <= 33554432 and len(manifest["units"]) == 64, "original link and object limits")
    need(build["limits"]["image_bytes"] == LIMIT and build["linker_sha256"] == LINKER, "original build limits and tool")
    objects, offset, cursor, payload, layout = [], 36, 4096, 0, []
    for index, unit in enumerate(manifest["units"]):
        raw = read(args.native / (unit["name"] + ".o"))
        size = struct.unpack_from("<Q", request, offset)[0]
        offset += 8
        need(size == len(raw) <= 1048576 and request[offset:offset + size] == raw, "complete ordered object custody")
        offset += size
        obj = parse_elf(raw, unit["name"])
        for section in obj["sections"]:
            if not section["flags"] & 2:
                continue
            need(section["name"] == ".text" and section["type"] == 1 and section["flags"] == 6,
                 "this complete object set has RX PROGBITS text only")
            align = section["alignment"] or 1
            start = (cursor + align - 1) & -align
            end = start + section["size"]
            section["modeled_image_offset"] = start
            row = dict(object_index=index, name=unit["name"], section=section["index"], cursor=cursor,
                       alignment=align, start=start, bytes=section["size"], end=end,
                       remaining_at_start=LIMIT - start, bound_refusal=start > LIMIT or section["size"] > LIMIT - start)
            layout.append(row)
            payload += section["size"]
            cursor = end
        objects.append(obj)
    need(offset == len(request), "entire request consumed without trailing bytes")
    globals_ = collections.defaultdict(list)
    for obj in objects:
        for table in obj["symbol_tables"].values():
            for symbol in table:
                if symbol["binding"] == 1 and symbol["section"]:
                    section = obj["sections"][symbol["section"]]
                    need("modeled_image_offset" in section, "all global definitions in allocated text")
                    globals_[symbol["name"]].append(dict(object=obj["name"], symbol=symbol,
                        image_offset=section["modeled_image_offset"] + symbol["value"]))
    duplicate = {name: rows for name, rows in globals_.items() if len(rows) != 1}
    need(not duplicate and len(globals_.get("step", [])) == 1, "unique globals and entry")
    undefined, patch_ranges, relocations = set(), [], []
    for obj in objects:
        for table in obj["symbol_tables"].values():
            undefined.update(symbol["name"] for symbol in table if symbol["binding"] == 1 and not symbol["section"])
        for relocation in obj["relocations"]:
            symbol = obj["symbol_tables"][relocation["table"]][relocation["symbol"]]
            if symbol["section"]:
                target = obj["sections"][symbol["section"]]["modeled_image_offset"] + symbol["value"]
            else:
                need(symbol["name"] in globals_, "every external relocation resolved")
                target = globals_[symbol["name"]][0]["image_offset"]
            place = obj["sections"][relocation["section"]]["modeled_image_offset"] + relocation["offset"]
            displacement = target + relocation["addend"] - place
            need(-(1 << 31) <= displacement < 1 << 31, "every PLT32 signed displacement fits")
            patch_ranges.append((place, place + 4))
            relocations.append(dict(object=obj["name"], symbol=symbol["name"], place=place,
                target=target, addend=relocation["addend"], displacement=displacement))
    patch_ranges.sort()
    need(all(a[1] <= b[0] for a, b in zip(patch_ranges, patch_ranges[1:])), "nonoverlapping relocation patch ranges")
    need(not undefined.difference(globals_), "all undefined globals resolved")
    failures = [row for row in layout if row["bound_refusal"]]
    report = dict(schema="heptatorch.integrated-highcomplex.independent-object-link-review.r53.v1",
        status="CONFIRMED_ORIGINAL_IMAGE_BOUND_REFUSAL" if failures else "PASS_STATIC_OBJECT_LAYOUT",
        actual_link=build["processes"][-1], inputs=inputs, linker_source_blocks=fragments,
        source_derivation_complete=True, source_native_binding="published content lock; no independent tool rebuild in this review",
        objects=objects, layout=layout, global_symbols=dict(globals_), relocations=relocations,
        summary=dict(objects=len(objects), alloc_text_bytes=payload, initial_cursor=4096,
            inter_section_padding=cursor - payload - 4096, image_limit=LIMIT, modeled_text_end=cursor,
            text_layout_overflow=max(0, cursor - LIMIT), page_aligned_image_end=(cursor + 4095) & -4096,
            first_failing_section=failures[0] if failures else None, global_definitions=len(globals_),
            duplicate_globals=0, unresolved_globals=0, relocation_count=len(relocations),
            all_relocations="R_X86_64_PLT32", all_relocation_ranges_and_signed_displacements_valid=True,
            minimum_displacement=min(row["displacement"] for row in relocations),
            maximum_displacement=max(row["displacement"] for row in relocations)),
        native_invoked=False, source_or_limits_modified=False, whole_pytorch_rewrite_complete=False,
        controller=pin(Path(__file__).read_bytes()))
    changed = [path for path, identity in inputs.items() if pin(Path(path).read_bytes()) != identity]
    need(not changed, "every bound input unchanged after review")
    report["all_inputs_unchanged"] = True
    args.output.write_bytes(gzip.compress(encoded(report), compresslevel=9, mtime=0))
    print(json.dumps(dict(status=report["status"], summary=report["summary"], output=pin(args.output.read_bytes())), sort_keys=True))


if __name__ == "__main__":
    main()
