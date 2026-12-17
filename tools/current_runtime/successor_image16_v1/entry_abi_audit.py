#!/usr/bin/env python3
"""Read fixed2831 ELF and every original relocatable; never execute or patch.

This binds the packed entry ABI for an external observer.  It does not replace
the complete cold-build reader or prove family preservation on any execution.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"


def need(ok, message):
    if not ok:
        raise ValueError("fixed2831 entry ABI: " + message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def zstring(raw, offset):
    need(0 <= offset < len(raw), "string offset")
    end = raw.index(0, offset)
    return raw[offset:end].decode("ascii")


def parse_elf(raw, kind):
    need(len(raw) >= 64, "ELF header length")
    h = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    need(h[0][:7] == b"\x7fELF\x02\x01\x01", "ELF64 little endian v1")
    need(h[1] == kind and h[2] == 62 and h[3] == 1, "ELF type/machine/version")
    need(h[8] == 64, "ELF header size")
    sections = []
    if h[12]:
        need(h[11] == 64 and h[6] + 64 * h[12] <= len(raw), "section bounds")
        sections = [struct.unpack_from("<IIQQQQIIQQ", raw, h[6] + 64 * i)
                    for i in range(h[12])]
        need(h[13] < len(sections), "section string index")
        strings = sections[h[13]]
        names = raw[strings[4]:strings[4] + strings[5]]
        named = {}
        for i, s in enumerate(sections):
            name = zstring(names, s[0])
            need(name not in named, "unique section name")
            need(s[1] == 8 or s[4] + s[5] <= len(raw), "section file bounds")
            named[name] = (i, s)
    else:
        named = {}
    return h, sections, named


def parse_object(raw):
    h, sections, named = parse_elf(raw, 1)
    ti, ts = named[".text"]
    need(ts[1] == 1 and ts[2] & 6 == 6, "executable .text")
    text = raw[ts[4]:ts[4] + ts[5]]
    _, sy = named[".symtab"]
    need(sy[9] == 24 and sy[5] % 24 == 0 and sy[6] < len(sections), "symbol table")
    st = sections[sy[6]]
    strings = raw[st[4]:st[4] + st[5]]
    symbols = []
    for i in range(sy[5] // 24):
        n, info, other, shndx, value, size = struct.unpack_from("<IBBHQQ", raw, sy[4] + 24 * i)
        symbols.append({"name": zstring(strings, n), "info": info,
                        "other": other, "section": shndx, "value": value, "size": size})
    relocations = []
    for _, s in named.values():
        if s[1] not in (4, 9):
            continue
        need(s[1] == 4 and s[7] == ti and s[9] == 24 and s[5] % 24 == 0,
             "all relocations are RELA for text")
        need(s[6] == named[".symtab"][0], "relocation symbol table")
        for i in range(s[5] // 24):
            off, info, addend = struct.unpack_from("<QQq", raw, s[4] + 24 * i)
            symbol_index, typ = info >> 32, info & 0xffffffff
            need(typ == 4 and off + 4 <= len(text) and symbol_index < len(symbols),
                 "R_X86_64_PLT32 relocation bounds")
            need(addend == -4 and off > 0 and text[off - 1] == 0xe8,
                 "relocation is relative CALL with -4 addend")
            relocations.append({"offset": off, "type": typ, "addend": addend,
                                "symbol_index": symbol_index, "symbol": symbols[symbol_index]["name"]})
    relocations.sort(key=lambda r: r["offset"])
    last = 0
    intervals = []
    for r in relocations:
        need(r["offset"] >= last, "no overlapping relocations")
        intervals.append((last, r["offset"]))
        last = r["offset"] + 4
    intervals.append((last, len(text)))
    return {"text": text, "text_section": ti, "symbols": symbols,
            "relocations": relocations, "intervals": intervals}


def source_function(raw, name):
    matches = list(re.finditer(rb"(?m)^fn " + re.escape(name.encode()) + rb"\(", raw))
    need(len(matches) == 1, "unique source function: " + name)
    start = matches[0].start()
    next_fn = re.search(rb"(?m)^fn ", raw[matches[0].end():])
    end = len(raw) if next_fn is None else matches[0].end() + next_fn.start()
    return raw[start:end]


def audit(cold):
    native = cold / "native"
    files = [native / "heptatorch", native / "manifest.json", native / "build.json",
             native / "runtime.hepta", cold / "aggregate.hepta"]
    manifest = json.loads((native / "manifest.json").read_bytes())
    build = json.loads((native / "build.json").read_bytes())
    need(len(manifest["units"]) == 54, "54 manifest units")
    unit_names = [x["name"] for x in manifest["units"]]
    need(len(set(unit_names)) == 54 and set(unit_names) == {p.stem for p in native.glob("*.o")},
         "complete original .o census")
    files += [native / (name + suffix) for name in unit_names for suffix in (".o", ".hepta")]
    files += [Path(__file__).resolve()]
    before = {str(p): identity(p.read_bytes()) for p in files}
    elf = (native / "heptatorch").read_bytes()
    aggregate = (cold / "aggregate.hepta").read_bytes()
    need(identity(elf) == {"bytes": 10674176, "sha256": NATIVE}, "fixed actual ELF")
    need(identity(aggregate) == {"bytes": 9255978, "sha256": SOURCE}, "fixed actual source")
    need((native / "runtime.hepta").read_bytes() == aggregate, "aggregate/native source equality")
    need(build["native_sha256"] == NATIVE and build["source_sha256"] == SOURCE
         and build["functions"] == 2831 and len(build["units"]) == build["units_planned"] == 54,
         "original build declared identities")
    build_units = {u["name"]: u for u in build["units"]}
    need(set(build_units) == set(unit_names), "complete native build unit census")
    h, _, _ = parse_elf(elf, 2)
    need(h[6] == 0 and h[12] == 0 and h[9] == 56, "fixed sectionless executable")
    need(h[5] + h[10] * 56 <= len(elf), "program-header bounds")
    programs = [struct.unpack_from("<IIQQQQQQ", elf, h[5] + 56 * i) for i in range(h[10])]
    loads = [p for p in programs if p[0] == 1]
    need(len(loads) == 1, "one static PT_LOAD")
    segment = loads[0]
    need(segment[1] == 5 and segment[2] == 0 and segment[3] == 0x400000
         and segment[5] == len(elf) and segment[6] == len(elf), "entire ELF RX load")
    need(not any(p[0] in (2, 3) for p in programs), "no dynamic/interpreter segment")
    load_bias = segment[3] - segment[2]
    objects = []
    symbols = {}
    for row in manifest["units"]:
        name = row["name"]
        src = (native / (name + ".hepta")).read_bytes()
        need(identity(src)["sha256"] == row["sha256"], "whole manifest source: " + name)
        object_raw = (native / (name + ".o")).read_bytes()
        need(identity(object_raw) == {"bytes": build_units[name]["object_bytes"],
                                      "sha256": build_units[name]["object_sha256"]},
             "whole original build object: " + name)
        obj = parse_object(object_raw)
        anchor = None
        for lo, hi in sorted(obj["intervals"], key=lambda p: p[1] - p[0], reverse=True):
            if hi - lo < 64:
                break
            candidate = obj["text"][lo:hi]
            hit = elf.find(candidate)
            if hit >= 0 and elf.find(candidate, hit + 1) == -1:
                anchor = candidate
                break
        need(anchor is not None, "unique entire relocation-free anchor: " + name)
        offset = hit - lo
        need(offset >= 0 and offset + len(obj["text"]) <= len(elf), "mapped text bounds")
        obj.update(name=name, file_offset=offset, address=load_bias + offset,
                   anchor={"object_offset": lo, "elf_offset": hit, **identity(anchor)})
        objects.append(obj)
        for sym in obj["symbols"]:
            if sym["section"] == 0 or sym["info"] & 15 == 3:
                continue
            need(sym["section"] == obj["text_section"] and sym["info"] == 18,
                 "all named definitions are global text functions")
            need(sym["value"] + sym["size"] <= len(obj["text"]), "function text bounds")
            need(sym["name"] not in symbols, "unique global function: " + sym["name"])
            symbols[sym["name"]] = {"object": name, "address": obj["address"] + sym["value"], **sym}
    need(len(symbols) == build["global_exports"] == 2842, "all 2842 exported functions")
    regions = sorted((o["file_offset"], o["file_offset"] + len(o["text"]), o["name"]) for o in objects)
    for a, b in zip(regions, regions[1:]):
        need(a[1] <= b[0], "distinct non-overlapping linked objects")
    object_reports = []
    entry_calls = []
    relocation_count = 0
    for obj in objects:
        linked = bytearray(obj["text"])
        for r in obj["relocations"]:
            need(r["symbol"] in symbols, "resolved declared symbol")
            target = symbols[r["symbol"]]["address"]
            place = obj["address"] + r["offset"]
            displacement = target + r["addend"] - place
            need(-(1 << 31) <= displacement < 1 << 31, "signed rel32 range")
            linked[r["offset"]:r["offset"] + 4] = struct.pack("<i", displacement)
            if r["symbol"] == "entry":
                entry_calls.append({"object": obj["name"], "relocation_offset": r["offset"],
                                    "call_address": place - 1, "return_address": place + 4,
                                    "entry_address": target, "displacement": displacement})
        actual = elf[obj["file_offset"]:obj["file_offset"] + len(linked)]
        need(linked == actual, "ALL text bytes after ALL declared relocations: " + obj["name"])
        relocation_count += len(obj["relocations"])
        object_reports.append({"name": obj["name"], "object": before[str(native / (obj["name"] + ".o"))],
                               "source": before[str(native / (obj["name"] + ".hepta"))],
                               "text_file_offset": obj["file_offset"], "text_address": obj["address"],
                               "text_bytes": len(linked), "linked_text_sha256": identity(actual)["sha256"],
                               "anchor": obj["anchor"], "all_relocations": obj["relocations"],
                               "complete_relocated_text_equal": True})
    need(len(entry_calls) == 1 and entry_calls[0]["object"] == "owners", "unique actual entry caller")
    entry = symbols["entry"]
    need(entry["object"] == "hiatypedseed2831_45" and entry["value"] == 0x68801
         and entry["size"] == 3509 and entry["address"] == 0xd5b381, "fixed entry symbol")
    obj = next(o for o in objects if o["name"] == entry["object"])
    prefix = bytes.fromhex("55 4889e5 4881eca0060000 488b0424 4889b5f8ffffff")
    local_offsets = (-32, -24, -48, -40, -64, -56, -80, -72)
    for i, local in enumerate(local_offsets):
        prefix += b"\x48\x8b\x87" + struct.pack("<i", i * 8)
        prefix += b"\x48\x89\x85" + struct.pack("<i", local)
    need(obj["text"][entry["value"]:entry["value"] + len(prefix)] == prefix,
         "complete eight QWORD loads from RDI and saved RSI result pointer")
    owners = next(o for o in objects if o["name"] == "owners")
    call = entry_calls[0]
    need(call["relocation_offset"] == 0x1753 and call["return_address"] == 0xe28937,
         "exact original owners call and return")
    packet = b""
    caller_locals = (-0x420, -0x418, -0x430, -0x428, -0x490, -0x488, -0x480, -0x478)
    for i, local in enumerate(caller_locals):
        packet += b"\x48\x8b\x85" + struct.pack("<i", local)
        packet += b"\x48\x89\x85" + struct.pack("<i", -0xbf0 + i * 8)
    packet += b"\x48\x8d\xbd" + struct.pack("<i", -0xbf0)
    packet += b"\x48\x8d\xb5" + struct.pack("<i", -0x9f0)
    need(owners["text"][0x16d4:0x1752] == packet, "all caller packet stores and RDI/RSI setup")
    result_load = b"\x48\x8b\x85" + struct.pack("<i", -0x9f0)
    need(owners["text"][0x1757:0x175e] == result_load, "caller reads result area after return")
    entry_source = source_function(aggregate, "entry")
    need(entry_source.startswith(b"fn entry(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:mutbuf) -> (u32)"),
         "source declares exact four buffers")
    owners_source = (native / "owners.hepta").read_bytes()
    need(b'  m8:mutbuf = borrow.mut(trial8)\n' in owners_source
         and b'  returned8:u32 = call(s8,o8,m8,rw_execute) {"function":"entry"}\n' in owners_source,
         "third buffer is current trial, not previous committed owner")
    after = {str(p): identity(p.read_bytes()) for p in files}
    need(before == after, "whole source/object/ELF/producer inputs unchanged")
    return {"schema": "heptatorch.actual2831.entry_abi_diagnosis.v1",
            "status": "PASS_COMPLETE_OBJECT_TEXT_RELOCATION_AND_PACKED_ENTRY_ABI_ONLY",
            "native": identity(elf), "source": identity(aggregate),
            "elf": {"type": "ET_EXEC", "machine": "EM_X86_64", "position_independent": False,
                    "entry_point": h[4], "load_address": segment[3], "program_headers": programs},
            "objects": object_reports, "objects_count": len(objects),
            "relocations_recomputed": relocation_count, "exports_resolved": len(symbols),
            "entry": entry, "entry_calls": entry_calls,
            "packed_abi": {"argument_packet_register": "rdi", "result_packet_register": "rsi",
                           "buffer_fields": ["request_pointer", "request_length", "reply_pointer", "reply_length",
                                             "trial_state_pointer", "trial_state_length", "work_pointer", "work_length"],
                           "field_width_bytes": 8, "state_pointer_packet_offset": 32,
                           "state_length_packet_offset": 40, "entry_return_address": "QWORD[RSP] before first push",
                           "family_state_offset": 4088, "family_watch_bytes": 8,
                           "entry_prologue": {**identity(prefix), "hex": prefix.hex()},
                           "caller_packet": {**identity(packet), "hex": packet.hex()},
                           "source_entry": identity(entry_source)},
            "inputs_before": before, "inputs_after": after, "all_inputs_unchanged": True,
            "runtime_executed": False, "ptrace_executed": False,
            "not_claimed": ["complete cold build requalification", "any numerical suite qualification",
                            "family preservation at boundaries or internal writes", "universal legacy noninterference"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cold", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    need(not a.output.exists(), "new output file")
    report = audit(a.cold.resolve())
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "entry": hex(report["entry"]["address"]),
                      "return": hex(report["entry_calls"][0]["return_address"]),
                      "objects": report["objects_count"], "relocations": report["relocations_recomputed"],
                      "report": {"path": str(a.output), **identity(a.output.read_bytes())}}, sort_keys=True))


if __name__ == "__main__":
    main()
