#!/usr/bin/env python3
"""Read declared ELF section metadata from the retained successful compiler outputs.
No instruction bytes are decoded; no compiler, linker, or candidate is executed.
"""
import argparse, hashlib, json, os, re, stat, struct, sys
from pathlib import Path

REPORT_BYTES = 42716
REPORT_SHA = "709f747582f285bc0ff0ef49edf07515edf119cc132e42a5a6dd308445062580"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path, expected=None):
    path = path.absolute()
    need(path.resolve(strict=True) == path, "canonical regular input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, f) == getattr(after, f) for f in fields), "stable input")
    row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
    need(expected is None or (row["bytes"], row["sha256"]) == expected, "whole exact input")
    return raw, row

def parse_object(raw, unit):
    need(len(raw) >= 64 and raw[:7] == b"\x7fELF\x02\x01\x01", "ELF64 little-endian object")
    need(struct.unpack_from("<HH", raw, 16) == (1, 62), "relocatable x86-64 object")
    shoff = struct.unpack_from("<Q", raw, 40)[0]
    ehsize, phentsize, phnum, shentsize, shnum, shstr = struct.unpack_from("<6H", raw, 52)
    need(ehsize == 64 and phnum == 0 and shentsize == 64 and 0 < shnum <= 4096, "ordinary section table")
    need(shstr < shnum and shoff >= 64 and shoff + 64 * shnum <= len(raw), "complete section bounds")
    heads = [struct.unpack_from("<IIQQQQIIQQ", raw, shoff + 64 * i) for i in range(shnum)]
    st = heads[shstr]
    need(st[1] == 3 and st[4] + st[5] <= len(raw), "section names table")
    names = raw[st[4]:st[4]+st[5]]
    rows = []
    for i, h in enumerate(heads):
        name_at, kind, flags, address, offset, size, link, info, align, entry = h
        need(name_at < len(names) and b"\0" in names[name_at:], "complete section name")
        name = names[name_at:names.index(b"\0", name_at)].decode("ascii")
        need(kind == 8 or offset + size <= len(raw), "declared section byte bounds")
        need(align == 0 or align <= 4096 and not align & (align - 1), "ordinary section alignment")
        row = dict(index=i, name=name, kind=kind, flags=flags, address=address,
                   offset=offset, bytes=size, link=link, info=info, alignment=align, entry_bytes=entry)
        if kind in (2, 4, 9):
            need(entry in (24, 16) and size % entry == 0, "whole declared table entries")
            row["entries"] = size // entry
        rows.append(row)
    return dict(unit=unit, section_count=shnum, sections=rows,
                symbol_rows=sum(x.get("entries", 0) for x in rows if x["kind"] == 2),
                relocation_rows=sum(x.get("entries", 0) for x in rows if x["kind"] in (4, 9)),
                allocated_relocation_rows=sum(x.get("entries", 0) for x in rows
                    if x["kind"] in (4, 9) and x["info"] < len(rows) and rows[x["info"]]["flags"] & 2))

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--native", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated interpreter")
    a.output.mkdir(parents=True, exist_ok=False)
    raw, fact = read(a.native / "build.json", (REPORT_BYTES, REPORT_SHA))
    original = json.loads(raw)
    need(original["status"] == "FAIL" and original["error"] == "native tool refused: link", "preserve actual failure")
    need(original["units_planned"] == len(original["units"]) == 32, "all original 32 objects")
    need(len(original["processes"]) == 33 and original["processes"][-1]["exit_code"] == 2, "original compiler/link census")
    inputs = {str(a.native / "build.json"): fact}
    objects = []
    for unit, process in zip(original["units"], original["processes"][:-1]):
        name = unit["name"]
        need(re.fullmatch(r"[A-Za-z0-9_]+", name) is not None, "literal unit filename")
        need(unit["compiler_exit"] == process["exit_code"] == 0 and process["name"] == name, "original compiled unit")
        obj, f = read(a.native / (name + ".o"), (unit["object_bytes"], unit["object_sha256"]))
        need(f["bytes"] == process["stdout_bytes"] and f["sha256"] == process["stdout_sha256"], "whole stdout object identity")
        inputs[str(a.native / (name + ".o"))] = f
        objects.append(parse_object(obj, name))
    request, request_fact = read(a.native / "link.request.bin",
        (original["processes"][-1]["input_bytes"], original["processes"][-1]["input_sha256"]))
    need(request[:8] == b"HIACGS01" and struct.unpack_from("<3Q", request, 8) == (32, 4, 0) and request[32:36] == b"step", "ordinary exact request")
    at = 36
    for unit in original["units"]:
        size = struct.unpack_from("<Q", request, at)[0]; at += 8
        need(size == unit["object_bytes"] and at + size <= len(request), "whole object request extent")
        need(sha(request[at:at+size]) == unit["object_sha256"], "whole original request object identity")
        at += size
    need(at == len(request), "no trailing request data")
    inputs[str(a.native / "link.request.bin")] = request_fact
    totals = dict(objects=len(objects), section_rows=sum(x["section_count"] for x in objects),
                  symbol_rows=sum(x["symbol_rows"] for x in objects),
                  relocation_rows=sum(x["relocation_rows"] for x in objects),
                  allocated_relocation_rows=sum(x["allocated_relocation_rows"] for x in objects),
                  object_bytes=sum(x["object_bytes"] for x in original["units"]),
                  request_bytes=len(request))
    text, data = 4096, 0
    for obj in objects:
        for section in obj["sections"]:
            if section["flags"] & 2:
                need(section["kind"] in (1, 8), "understood allocated section")
                align = section["alignment"] or 1
                if section["flags"] & 1:
                    data = (data + align - 1) // align * align + section["bytes"]
                else:
                    text = (text + align - 1) // align * align + section["bytes"]
    image_bytes = (text + 4095) // 4096 * 4096 + data
    totals.update(allocated_text_end=text, allocated_data_bytes=data, declared_image_bytes=image_bytes)
    limits = dict(objects=64, section_rows=4096, symbol_rows=32768,
                  allocated_relocation_rows=32768, request_bytes=33554432, declared_image_bytes=16777216)
    capacity = {k:dict(actual=totals[k], maximum=v, within=totals[k] <= v) for k,v in limits.items()}
    for path, expected in inputs.items():
        _, observed = read(Path(path), (expected["bytes"], expected["sha256"]))
        need(observed == expected, "all physical inputs unchanged")
    result = dict(schema="heptatorch.core3670.link-capacity-readonly.v1", status="PASS_COMPLETE_METADATA_READ",
                  original_failure_preserved=True, object_tables=objects, totals=totals,
                  source_declared_limits=capacity, all_inputs_unchanged=True, inputs=inputs,
                  machine_instructions_decoded=False, compiler_executed=False, linker_executed=False,
                  candidate_executed=False, numerical_qualification=False)
    (a.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], totals=totals, capacity=capacity), sort_keys=True))

if __name__ == "__main__":
    main()
