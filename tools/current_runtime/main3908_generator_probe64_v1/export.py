#!/usr/bin/env python3
"""Export complete source reports using the original seven-field bounded codec."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import types
import zlib

NS = "tools/current_runtime/main3908_generator_probe64_v1"
COMMON_PIN = {"bytes": 5801, "sha256": "263d47b52767c77bf7949ae606b87f11062d00ec42ca020ee6c4e6fe5c482d95"}
REPORT_NAMES = (
    "syntax.json", "syntax-failure.json", "input-custody-before.json",
    "restoration.json", "original-source.json", "composition.json",
    "qualification-plan.json", "controls.json", "source-check.json",
    "input-custody-after.json", "result.json", "failure.json", "workflow-context.json")


def export(output, manifest):
    output.mkdir(parents=True, exist_ok=True)
    write(output / "workflow-context.json",
          dict(schema="heptatorch.main3908.generator-probe64.source-preflight.workflow-context.v1",
               official_context=context(), result_exists=(output / "result.json").is_file(),
               fixed_parent_commit=manifest["fixed_parent_commit"], source_publication=context()["GITHUB_SHA"],
               native_executed=False, qualification="HOLD"))
    limits = manifest["limits"]
    files, planned = [], []
    total_raw = total_encoded = 0
    for name in REPORT_NAMES:
        path = output / name
        if not path.exists():
            continue
        raw, state = read(path)
        decode(raw)
        need(len(raw) <= limits["single_report_bytes"], "original complete report bound " + name)
        total_raw += len(raw)
        parts = []
        for start in range(0, len(raw), limits["part_bytes"]):
            part = raw[start:start + limits["part_bytes"]]
            compressed = zlib.compress(part, 9)
            encoded = base64.b64encode(compressed).decode("ascii")
            chunks = [encoded[i:i + limits["chunk_characters"]] for i in range(0, len(encoded), limits["chunk_characters"])]
            meta = dict(index=len(parts), start=start, end=start + len(part), identity=identity(part),
                        compressed_identity=identity(compressed), encoded_characters=len(encoded), chunk_count=len(chunks))
            parts.append(meta)
            planned.append((name, meta, chunks))
            total_encoded += len(encoded)
        files.append(dict(path=name, identity=identity(raw), physical=state, parts=parts))
    need(total_raw <= limits["total_report_bytes"] and total_encoded <= limits["total_encoded_characters"],
         "complete export totals stay bounded")
    record = dict(schema="heptatorch.main3908.generator-probe64.source-preflight.complete-export.v1",
                  status="COMPLETE_MAIN3908_GENERATOR_PROBE64_SOURCE_PREFLIGHT_REPORT_EXPORT",
                  files=files, missing=[name for name in REPORT_NAMES if not (output / name).exists()],
                  total_report_bytes=total_raw, total_encoded_characters=total_encoded,
                  limits=limits, result_exists=(output / "result.json").is_file(), native_executed=False)
    need(total_encoded + len(encode(record)) <= limits["total_encoded_characters"],
         "complete stream data plus whole metadata remains within the same4MiB cap")
    write(output / "complete-export.json", record)
    print(json.dumps(record, sort_keys=True), flush=True)
    for name, meta, chunks in planned:
        for index, data in enumerate(chunks):
            print(json.dumps(dict(schema="heptatorch.main3908.generator-probe64.source-preflight.complete-chunk.v1",
                                  path=name, part=meta["index"], index=index, count=len(chunks),
                                  encoding="base64-zlib", data=data), sort_keys=True), flush=True)
    for row in files:
        raw, state = read(output / row["path"])
        need(identity(raw) == row["identity"] and state == row["physical"], "export unchanged " + row["path"])
    print(json.dumps(dict(status="COMPLETE_MAIN3908_GENERATOR_PROBE64_SOURCE_PREFLIGHT_EXPORT_EOF",
                          manifest=identity(read(output / "complete-export.json")[0]), files=len(files),
                          all_exported_bytes_unchanged=True), sort_keys=True), flush=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package = args.package.resolve(strict=True)
    path = package / NS / "common.py"
    raw = path.read_bytes()
    if {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} != COMMON_PIN:
        raise ValueError("complete source export common pin")
    C = types.ModuleType("generator_probe64_export_common")
    C.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    sys.addaudithook(C.audit)
    C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and __debug__ and sys.flags.isolated and sys.flags.no_site
           and sys.flags.dont_write_bytecode and not sys.flags.optimize,
           "isolated fixed CPython source exporter")
    output = args.output.absolute()
    C.need(package == Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
           and output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / "main3908-generator-probe64-source",
           "fixed source export directories")
    contract_raw, _ = C.read(package / NS / "contract.json")
    C.need(re.fullmatch(r"[0-9a-f]{64}", args.contract_sha256)
           and C.identity(contract_raw)["sha256"] == args.contract_sha256,
           "workflow-pinned complete export contract")
    manifest = C.decode(contract_raw)
    C.need(manifest["namespace"] == NS and manifest["fixed_parent_commit"] == C.PARENT
           and manifest["native_execution_enabled"] is False
           and os.environ["GITHUB_REPOSITORY"] == manifest["repository"]
           and os.environ["GITHUB_REF"] in manifest["allowed_refs"]
           and re.fullmatch(r"[0-9a-f]{40}", os.environ["GITHUB_SHA"])
           and manifest["report_names"] == list(REPORT_NAMES),
           "fixed original source report population")
    for name in ("common.py", "export.py"):
        relative = NS + "/" + name
        C.read(package / relative, manifest["package_inputs"][relative])
    globals().update(need=C.need, identity=C.identity, read=C.read, write=C.write,
                     decode=C.decode, encode=C.encode, context=C.environment)
    export(output, manifest)
    C.need(all(value == 0 for value in C.COUNTERS.values()), "export started no runtime")


if __name__ == "__main__":
    main()
