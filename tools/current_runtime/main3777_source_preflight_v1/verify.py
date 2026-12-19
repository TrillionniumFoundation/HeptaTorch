"""Run and preserve complete source-only main3777 preflight custody and reports."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import zlib

MANIFEST_PIN = {"bytes":21528,"sha256":"43740bbbbb34274ff0f21b69cac201f21a36c2099a6f7b131257708b71284d59"}
MANIFEST_PATH = "tools/current_runtime/main3777_source_preflight_v1/input-pins.json"
SOURCE_NS = "tools/current_runtime/main3777_streamed_linker_source_v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPORT_NAMES = (
    "input-custody-before.json", "source/composition.json", "source/source-admission.json",
    "partition/manifest.json", "partition/partition.json", "independent/build.json",
    "independent/manifest.json", "input-custody-after.json", "result.json", "workflow-context.json")


def need(value, reason):
    if not value:
        raise ValueError("main3777 source preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def physical(value):
    return {key: str(getattr(value, key)) for key in FIELDS}


def read(path):
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical whole-file path " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link file " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    states = [physical(value) for value in (before, opened, closed, path.lstat())]
    need(all(value == states[0] for value in states) and len(raw) == before.st_size,
         "stable whole physical file " + str(path))
    return raw, states[0]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode("ascii")
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path)[0] == raw, "whole output readback " + str(path))
    return raw


def context():
    names = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")
    return {key: os.environ[key] for key in names}


def verify_inputs(workspace, manifest):
    rows = {}
    for name, pin in manifest["inputs"].items():
        path = workspace / name
        raw, state = read(path)
        need(identity(raw) == pin, "complete fixed input " + name)
        if name.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        rows[name] = dict(identity=identity(raw), physical=state)
    need(len(rows) == 99 and sum(row["identity"]["bytes"] for row in rows.values()) == 52262375,
         "exact complete input extent")
    return rows


def before(workspace, output, manifest):
    output.mkdir(parents=True, exist_ok=False)
    rows = verify_inputs(workspace, manifest)
    result = dict(schema="heptatorch.main3777.source-preflight.input-custody.v1", phase="before",
                  official_context=context(), manifest=MANIFEST_PIN, complete_inputs=rows,
                  Python_sources_compiled=7, actual_native_execution=False)
    write(output / "input-custody-before.json", result)
    print(json.dumps(dict(status="PASS_COMPLETE_MAIN3777_PREFLIGHT_INPUTS", inputs=len(rows),
                          input_bytes=52262375, native_executed=False), sort_keys=True), flush=True)


def after(workspace, output, manifest):
    before_report = decode(read(output / "input-custody-before.json")[0])
    rows = verify_inputs(workspace, manifest)
    need(rows == before_report["complete_inputs"], "all input bytes and physical identities unchanged")
    write(output / "input-custody-after.json",
          dict(schema="heptatorch.main3777.source-preflight.input-custody.v1", phase="after",
               official_context=context(), manifest=MANIFEST_PIN, complete_inputs=rows,
               all_inputs_unchanged=True))
    report_raws = {name: read(output / name)[0] for name in
                   ("source/composition.json", "source/source-admission.json", "partition/manifest.json",
                    "partition/partition.json", "independent/build.json", "independent/manifest.json")}
    reports = {name: decode(raw) for name, raw in report_raws.items()}
    admission = reports["source/source-admission.json"]
    composition = reports["source/composition.json"]
    partition = reports["partition/partition.json"]
    build = reports["independent/build.json"]
    need(admission["status"] == "PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY"
         and admission["source"] == manifest["source"] and admission["Owner_source"] == manifest["Owner_source"],
         "complete actual source admission")
    for key in ("actual_two_parent_composition_executed", "all348_main_added_bodies_unchanged",
                "all3727_main_ABIs_unchanged", "published_literal_parts_equal",
                "complete_original_body_facts_equal", "original_block_checker_executed",
                "original_ssa_slot_checker_executed", "original_call_DAG_and_arity_checked",
                "all_inputs_unchanged", "Python_executed"):
        need(admission[key] is True, "actual admission predicate " + key)
    for key in ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified"):
        need(admission[key] is False, "source-only admission predicate " + key)
    need(admission["qualification"] == "HOLD" and admission["original_ssa_slot_limit"] == 2047
         and admission["old_global_prediction_accepted"] is False,
         "unchanged source qualification and old global bound")
    need(admission["complete_composition_report"] == identity(report_raws["source/composition.json"])
         and composition["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and composition["source"] == manifest["source"] and composition["Owner_source"] == manifest["Owner_source"]
         and composition["original_functions"] == 3727 and composition["functions"] == 3777
         and len(composition["complete_body_checks"]) == 3727
         and len(composition["added"]) == 50 and len(composition["changed"]) == 8,
         "whole executed two-parent composition and all body rows")
    for report in (partition, build):
        need(report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
             and report["source_sha256"] == manifest["source"]["sha256"]
             and report["functions"] == 3777 and report["blocks"] == 40065
             and report["instructions"] == 171456 and report["units_planned"] == 63
             and report["complete_core_bodies_matched"] == 3777
             and report["global_exports"] == 3788, "complete original source checker counts")
    need(partition["compiler_executed"] is False and partition["runtime_executed"] is False
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == 42250
         and partition["predicted_external_source_call_sites"] == 38026
         and partition["original_global_prediction_accepted"] is False
         and partition["streamed_linker_native_qualification"] == "HOLD"
         and partition["actual_ELF_relocation_rows_received"] is False,
         "exact partition call graph and unpromoted native qualification")
    need(build["processes"] == [] and build["units"] == [] and build["all_inputs_unchanged"] is True,
         "check-only builder has no compiler or linker children")
    for key in ("objects_reused", "historical_runtime_executed", "result_executable_executed",
                "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete"):
        need(build[key] is False, "check-only builder predicate " + key)
    need(report_raws["partition/manifest.json"] == report_raws["independent/manifest.json"],
         "complete manifest shared with independent original checker")
    plan = decode(read(workspace / SOURCE_NS / "complete-plan.json")[0])
    actual_manifest = reports["partition/manifest.json"]
    need(actual_manifest == plan["manifest"] and len(actual_manifest["units"]) == 63,
         "complete frozen plan manifest")
    units = []
    for entry, wanted in zip(actual_manifest["units"], plan["unit_roster"]):
        need(entry["name"] == wanted["name"] and entry["path"] == wanted["path"], "ordered fixed unit")
        frozen = read(workspace / SOURCE_NS / entry["path"])[0]
        emitted = read(output / "partition" / entry["path"])[0]
        independent = read(output / "independent" / (entry["name"] + ".hepta"))[0]
        need(frozen == emitted == independent and identity(frozen) == wanted["source"],
             "all three complete unit bytes " + entry["name"])
        units.append(dict(name=entry["name"], source=identity(frozen), complete_three_way_equal=True))
    need(len(units) == 63, "all actual units")
    source_rows = []
    for name in ("source/aggregate.hepta", "partition/runtime.hepta", "independent/runtime.hepta"):
        raw, state = read(output / name)
        need(identity(raw) == manifest["source"], "complete source output " + name)
        source_rows.append(dict(path=name, identity=identity(raw), physical=state))
    need(identity(read(output / "source/owners.hepta")[0]) == manifest["Owner_source"], "complete actual Owner")
    result = dict(schema="heptatorch.main3777.python-source-preflight.result.v1",
                  status="PASS_COMPLETE_MAIN3777_PYTHON_SOURCE_PREFLIGHT_ONLY",
                  official_context=context(), source_publication=manifest["source_publication"],
                  source=manifest["source"], Owner_source=manifest["Owner_source"],
                  functions=3777, units=units, complete_source_outputs=source_rows,
                  complete_reports={name: identity(raw) for name, raw in report_raws.items()},
                  complete_fixed_inputs=99, all_inputs_unchanged=True,
                  actual_two_parent_composition_executed=True,
                  original_check_only_builder_executed=True, old_global_prediction_accepted=False,
                  HIA_VM_executed=False, native_executed=False, Torch_executed=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False, qualification="HOLD")
    write(output / "result.json", result)
    print(json.dumps({key: result[key] for key in
                      ("status", "source", "Owner_source", "functions", "native_executed", "qualification")},
                     sort_keys=True), flush=True)


def export(output, manifest):
    output.mkdir(parents=True, exist_ok=True)
    write(output / "workflow-context.json",
          dict(schema="heptatorch.main3777.source-preflight.workflow-context.v1",
               official_context=context(), result_exists=(output / "result.json").is_file(),
               source_publication=manifest["source_publication"], native_executed=False, qualification="HOLD"))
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
    record = dict(schema="heptatorch.main3777.source-preflight.complete-export.v1",
                  status="COMPLETE_MAIN3777_SOURCE_PREFLIGHT_REPORT_EXPORT",
                  files=files, missing=[name for name in REPORT_NAMES if not (output / name).exists()],
                  total_report_bytes=total_raw, total_encoded_characters=total_encoded,
                  limits=limits, result_exists=(output / "result.json").is_file(), native_executed=False)
    write(output / "complete-export.json", record)
    print(json.dumps(record, sort_keys=True), flush=True)
    for name, meta, chunks in planned:
        for index, data in enumerate(chunks):
            print(json.dumps(dict(schema="heptatorch.main3777.source-preflight.complete-chunk.v1",
                                  path=name, part=meta["index"], index=index, count=len(chunks),
                                  encoding="base64-zlib", data=data), sort_keys=True), flush=True)
    for row in files:
        raw, state = read(output / row["path"])
        need(identity(raw) == row["identity"] and state == row["physical"], "export unchanged " + row["path"])
    print(json.dumps(dict(status="COMPLETE_MAIN3777_SOURCE_PREFLIGHT_EXPORT_EOF",
                          manifest=identity(read(output / "complete-export.json")[0]), files=len(files),
                          all_exported_bytes_unchanged=True), sort_keys=True), flush=True)


def main():
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "CPython3.12 isolated no-site no-bytecode nonoptimized")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("before", "after", "export"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    workspace = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    raw, _ = read(workspace / MANIFEST_PATH)
    need(identity(raw) == MANIFEST_PIN, "complete source preflight contract")
    manifest = decode(raw)
    need(os.environ["GITHUB_REPOSITORY"] == manifest["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/" + manifest["branch"]
         and re.fullmatch(r"[0-9a-f]{40}", os.environ["GITHUB_SHA"]) is not None,
         "exact repository branch and current commit context")
    output = args.output.absolute()
    need(output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / "hia-main3777-source-preflight",
         "fixed fresh output root")
    if args.phase == "before":
        before(workspace, output, manifest)
    elif args.phase == "after":
        after(workspace, output, manifest)
    else:
        export(output, manifest)


if __name__ == "__main__":
    main()
