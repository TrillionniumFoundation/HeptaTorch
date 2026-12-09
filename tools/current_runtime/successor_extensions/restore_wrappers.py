#!/usr/bin/env python3
"""Rebuild the declared full33 wrapper successor from immutable972 source.

This is a source reconstruction, never a reconstruction of execution evidence.
The output is create-only or must already be byte-identical.
"""
import ast
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "canonical972_extensions"
ORIGINAL_CONTRACT = "efe846650bdab9e1c92b3f5608d028ef8568f565f83715768fd2d0c0c51fb18c"
EXCLUDED = {"project.py", "build_admission.py", "source_controls.py"}
THRESHOLD_BEFORE = '  successor=load(SUCCESSOR,"canonical1009_explicit_threshold_tail",SUCCESSOR_SHA256)\n'
THRESHOLD_AFTER = ('  bridge=load(HERE/"threshold_source_admission.py","successor_extensions_threshold_source")\n'
                   '  successor=bridge.module(args.output)\n')
CI_BEFORE = '    report["suites"].append(dict(suite="parameterized-threshold-f32", status="SCOPED_PASS",\n'
CI_AFTER = '''    tail_readback = args.output / "threshold-physical-tail-readback"
    stage("read-threshold-physical-tail", [*core, HERE / "threshold_readback.py",
        "--directory", output, "--build-directory", first,
        "--stage-receipt", args.output / "logs/observe-parameterized-threshold-f32.process.json",
        "--expected-stage-receipt-sha256", sha(args.output / "logs/observe-parameterized-threshold-f32.process.json"),
        "--expected-report-sha256", sha(successor_path), "--output", tail_readback])
    physical_tail = json.loads((tail_readback / "report.json").read_bytes())
    need(physical_tail["status"] == "PASS_ALL_SAVED_EMPTY_TAIL_FRAMES_AND_PHYSICAL_OWNERS"
         and physical_tail["source_sha256"] == report["source_sha256"]
         and physical_tail["native_sha256"] == report["native_sha256"]
         and physical_tail["all_eight_live_tables_and_old_descriptor_prefix_replayed"] is True
         and len(physical_tail["descriptor_page_cleanup"]) == 4,
         "all original saved tail frames, complete physical Owners and four cleanup observations replayed")
    report["threshold_physical_tail_readback_sha256"] = sha(tail_readback / "report.json")
''' + CI_BEFORE


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node).encode() for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def publish(path, raw):
    if path.exists():
        need(path.is_file() and not path.is_symlink() and path.read_bytes() == raw,
             "existing reconstructed file must be byte-identical: " + str(path))
    else:
        with path.open("xb") as stream:
            stream.write(raw)


def derive(raw, name):
    value, edits = raw, []
    for before, after in ((b"canonical972_extensions", b"successor_extensions"),
                          (b"972", b"1009"),
                          (b"unchanged_predecessor_functions=971", b"unchanged_predecessor_functions=1008")):
        count = value.count(before)
        if not count:
            continue
        if before == b"972":
            need(not any(before in item for item in re.findall(rb"(?i)\b[0-9a-f]{64}\b", value)),
                 "no original SHA256 is a census adaptation site")
        need(after not in value, "unambiguous metadata inverse")
        edits.append(dict(before=before.decode(), after=after.decode(), count=count))
        value = value.replace(before, after)
    for role, before, after in (("threshold_replay.py", THRESHOLD_BEFORE, THRESHOLD_AFTER),
                                ("ci.py", CI_BEFORE, CI_AFTER)):
        if name == role:
            need(value.count(before.encode()) == 1 and after.encode() not in value,
                 "one explicit source/readback successor site")
            value = value.replace(before.encode(), after.encode(), 1)
            edits.append(dict(before=before, after=after, count=1))
    inverse = value
    for item in reversed(edits):
        before, after = item["before"].encode(), item["after"].encode()
        need(inverse.count(after) == item["count"], "exact complete inverse site")
        inverse = inverse.replace(after, before)
    need(inverse == raw, "whole frozen wrapper inverse")
    compile(value, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    return value, edits


def main():
    contract_raw = (ORIGINAL / "source-contract.json").read_bytes()
    need(sha(contract_raw) == ORIGINAL_CONTRACT, "immutable972 full33 source contract")
    contract = json.loads(contract_raw)
    original_names = set(contract["own_inputs"]) | {"source-contract.json"}
    need({p.name for p in ORIGINAL.iterdir() if p.is_file()} == original_names,
         "exact original wrapper-directory file inventory")
    legacy = {}
    for name in sorted(original_names):
        raw = (ORIGINAL / name).read_bytes()
        expected = ORIGINAL_CONTRACT if name == "source-contract.json" else contract["own_inputs"][name]
        need(sha(raw) == expected, "every original whole wrapper file pinned")
        legacy[name] = sha(raw)
    records = {}
    for name in sorted(n for n in original_names if n.endswith(".py") and n not in EXCLUDED):
        path = ORIGINAL / name
        original = path.read_bytes()
        actual, edits = derive(original, name)
        old, new = definitions(original), definitions(actual)
        need(old.keys() == new.keys(), "complete original definition inventory")
        records[name] = dict(original_path=path.relative_to(ROOT).as_posix(),
            original_sha256=sha(original), adapted_sha256=sha(actual), replacements=edits,
            whole_file_inverse_verified=True,
            changed_definitions=[n for n in old if old[n] != new[n]],
            unchanged_definition_sha256={n:sha(v) for n,v in old.items() if new[n] == v},
            native_execution_performed=False, original33_numeric_matrices_executed=False)
        publish(HERE / name, actual)
    need(len(records) == 21, "all21 original wrapper roles")
    publish(HERE / "legacy-inputs.json", encoded(dict(
        schema="heptatorch.successor-extensions.frozen972-inputs.v1", files=legacy)))
    publish(HERE / "successor-derivations.json", encoded(dict(
        schema="heptatorch.successor-extensions.metadata-derivations.v1",
        functions=1009, objects=21, files=records, native_execution_performed=False)))
    lineage = json.loads((ORIGINAL / "derivations.json").read_bytes())
    for name, entry in lineage["files"].items():
        entry["replacements"] += records[name]["replacements"]
        entry["adapted_sha256"] = records[name]["adapted_sha256"]
        original = (ROOT / entry["original_path"]).read_bytes()
        actual = (HERE / name).read_bytes()
        old, new = definitions(original), definitions(actual)
        entry["changed_definitions"] = [n for n in old if old[n] != new[n]]
        entry["unchanged_definition_sha256"] = {n:sha(v) for n,v in old.items() if new[n] == v}
    lineage["successor_scope"] = "same33 finite matrices and216/582/140; source metadata only, not execution"
    lineage["actual_functions"] = 1009
    publish(HERE / "derivations.json", encoded(lineage))
    owner = json.loads((ORIGINAL / "runner-derivation.json").read_bytes())
    owner["replacements"] += records["owner_observer.py"]["replacements"]
    owner["adapted_sha256"] = records["owner_observer.py"]["adapted_sha256"]
    owner["actual_function_count"] = 1009
    publish(HERE / "runner-derivation.json", encoded(owner))
    print(json.dumps(dict(status="RECONSTRUCTED_SOURCE_ONLY", wrappers=len(records),
        original_execution_evidence_reconstructed=False,
        legacy_inputs_sha256=sha((HERE / "legacy-inputs.json").read_bytes())), sort_keys=True))


if __name__ == "__main__":
    main()
