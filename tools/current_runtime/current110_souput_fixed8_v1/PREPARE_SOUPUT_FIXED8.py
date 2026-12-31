"""Prepare one complete HIA byte-store expansion with the original 14 limits.

The public runtime and all unrelated source bodies are left unchanged.  This
creates an explicit candidate overlay and complete inverses for review.
"""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import re
import time

RUNTIME = (15697409, "38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6")
ORIGINAL = (824, "6fbcc8ab3f078d939a4c3fdaecd54b585e9e2c240f7ebd8fc60b0699bbd30faa")


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def put(root, name, raw):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(raw)
    need(path.read_bytes() == raw, "complete created file " + name)
    return {"name": name, **pin(raw)}


def expanded():
    # Incrementing the wrapped address and shifting the remaining word avoid
    # both a per-byte multiplication and repeated full-width shift constants.
    lines = [
        "fn so_uput(v0:mutbuf,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)",
        "block b0(v0:mutbuf,v1:u64,v2:u64)",
        '  storage_base:u64 = const() {"value":139264}',
        "  address_0:u64 = int.add.wrap(storage_base,v1)",
        '  one:u64 = const() {"value":1}',
        '  eight:u64 = const() {"value":8}',
    ]
    for i in range(8):
        word = "v2" if i == 0 else "remaining_%d" % i
        lines.extend([
            '  index_%d:usize = int.cast(address_%d) {"mode":"wrap"}' % (i, i),
            '  byte_%d:u8 = int.cast(%s) {"mode":"wrap"}' % (i, word),
            "  _ = buffer.store(v0,index_%d,byte_%d)" % (i, i),
        ])
        if i < 7:
            lines.extend([
                "  address_%d:u64 = int.add.wrap(address_%d,one)" % (i + 1, i),
                "  remaining_%d:u64 = int.shr.checked(%s,eight)" % (i + 1, word),
            ])
    lines.extend(['  result:u64 = const() {"value":0}', "  ret(result)", "end", ""])
    return "\n".join(lines).encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--canonical", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh overlay output")
    args.output.mkdir(parents=True)
    started = time.monotonic()
    source = args.canonical / "source82/tools/current_runtime/source"
    raw = (source / "runtime.hepta").read_bytes()
    need((len(raw), pin(raw)["sha256"]) == RUNTIME, "complete canonical runtime")
    match = re.search(rb"^fn so_uput\([^\n]*\n.*?^end\n", raw, re.M | re.S)
    need(match is not None, "complete original so_uput definition")
    old, new = match[0], expanded()
    need((len(old), pin(old)["sha256"]) == ORIGINAL, "exact complete original writer")
    providers = [p for p in sorted((source / "units").glob("*.hepta")) if old in p.read_bytes()]
    need(providers == [source / "units/scan3920v1_01.hepta"], "one complete provider, excluding imports")
    provider = providers[0]
    unit = provider.read_bytes()
    need(raw.count(old) == unit.count(old) == 1, "unique full-body replacements")
    updated, new_unit = raw.replace(old, new), unit.replace(old, new)
    manifest_raw = (source / "manifest.json").read_bytes()
    builder_raw = (source.parent / "build.py").read_bytes()
    B = {"__name__": "frozen_source_builder", "__file__": str(source.parent / "build.py")}
    exec(compile(builder_raw, B["__file__"], "exec"), B)
    before, after = B["parse_source"](raw), B["parse_source"](updated)
    need(after["signatures"] == before["signatures"], "all original ABI and effects")
    need(after["calls"] == before["calls"], "all original call targets")
    need(set(after["definitions"]) == set(before["definitions"]), "all original function names")
    changed = [name for name in before["definitions"] if before["definitions"][name] != after["definitions"][name]]
    need(changed == ["so_uput"], "one complete body changed")
    manifest = json.loads(manifest_raw)
    manifest["name"] = "heptatorch-current110-souput-fixed8-independent-v1"
    manifest["runtime"].update({key: after[key] for key in ("functions", "blocks", "instructions")})
    manifest["runtime"]["sha256"] = pin(updated)["sha256"]
    rows = [row for row in manifest["units"] if row["name"] == "scan3920v1_01"]
    need(len(rows) == 1, "exact provider manifest row")
    rows[0]["sha256"] = pin(new_unit)["sha256"]
    new_manifest = enc(manifest)
    overlay = {"runtime.hepta": updated, "units/scan3920v1_01.hepta": new_unit, "manifest.json": new_manifest}
    reads = []

    def bind(path, expected):
        name = path.relative_to(source).as_posix()
        value = overlay[name] if name in overlay else path.read_bytes()
        need(pin(value)["sha256"] == expected, "entire source binding " + name)
        reads.append({"logical": name, **pin(value)})
        return value

    _, units, source_summary = B["check_sources"](manifest, source, bind)
    need(len(units) == 64 and source_summary["complete_core_bodies_matched"] == 4470, "complete core and object population")
    files, inverses = [], []
    for name, original, candidate in [("runtime.hepta", raw, updated), ("units/scan3920v1_01.hepta", unit, new_unit), ("manifest.json", manifest_raw, new_manifest)]:
        files.append(put(args.output, "candidate/" + name, candidate))
        inverses.append({"name": name, "before": {**pin(original), "whole_utf8": original.decode()}, "after": {**pin(candidate), "whole_utf8": candidate.decode()}})
    whole = enc({"schema": "heptatorch.souput-fixed8.three-whole-file-inverses.v1", "files": inverses})
    packed = gzip.compress(whole, compresslevel=6, mtime=0)
    need(gzip.decompress(packed) == whole, "complete inverse exact round trip")
    files.append(put(args.output, "COMPLETE_THREE_FILE_INVERSES.json.gz", packed))
    relation = {
        "schema": "heptatorch.souput-fixed8.complete-function-inverse.v1",
        "before": {**pin(old), "whole_utf8": old.decode()},
        "after": {**pin(new), "whole_utf8": new.decode()},
        "ordered_byte_offsets": list(range(8)), "storage_base": 139264,
        "return_value": 0, "partial_writes_before_first_trap_retained": True,
        "address_increment_wrap_bits": 64, "word_shift_bits": 8,
        "all_other_bodies_unchanged": True, "body_replacement_count": 2,
    }
    files.append(put(args.output, "COMPLETE_FUNCTION_INVERSE.json", enc(relation)))
    all_files = []
    for family in ("source82", "client14", "canonical-client14"):
        for path in sorted((args.canonical / family).rglob("*")):
            if not path.is_file():
                continue
            name = path.relative_to(args.canonical).as_posix()
            original = path.read_bytes()
            prefix = "source82/tools/current_runtime/source/"
            candidate = overlay.get(name[len(prefix):], original) if name.startswith(prefix) else original
            all_files.append({"logical": name, "before": pin(original), "after": pin(candidate), "unchanged": original == candidate})
    need(len(all_files) == 110 and sum(not row["unchanged"] for row in all_files) == 3, "complete 110, exactly three modified files")
    files.append(put(args.output, "COMPLETE110_SOURCE_RELATION.json", enc({"files": all_files, "changed_files": 3, "unchanged_files": 107, "native_qualification": None})))
    report = {
        "schema": "heptatorch.souput-fixed8.preparation.v1", "status": "PASS_COMPLETE_SOURCE_STRUCTURE_ONLY",
        "runtime_before": pin(raw), "runtime_after": pin(updated), "writer_before": pin(old), "writer_after": pin(new),
        "changed_functions": changed, "all4470_abi_and_calls_preserved": True, "summary": source_summary,
        "all14_limits": B["LIMITS"], "complete_reads": reads,
        "whole_inverse": {"compressed": pin(packed), "decoded": pin(whole)}, "files": files,
        "elapsed_seconds": time.monotonic() - started, "native_executed": False,
        "fresh65_qualification": None, "original3043_qualification": None,
    }
    put(args.output, "REPORT.json", enc(report))
    print(json.dumps({"status": report["status"], "writer": pin(new), "summary": source_summary, "inverse": report["whole_inverse"]}, sort_keys=True))


if __name__ == "__main__":
    main()
