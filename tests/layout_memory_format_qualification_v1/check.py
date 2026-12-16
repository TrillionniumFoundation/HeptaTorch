#!/usr/bin/env python3
"""Complete source-only admission for the eleven-export runtime and all inherited dtype gates."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORKFLOW = ".github/workflows/hia-layout-memory-format-value.yml"
ORIGINAL_WORKFLOW = ".github/workflows/hia-public-dtype-object.yml"
CURRENT_FILES = [
  "tests/layout_memory_format_qualification_v1/README.md",
  "tests/layout_memory_format_qualification_v1/actual.py",
  "tests/layout_memory_format_qualification_v1/caller.c",
  "tests/layout_memory_format_qualification_v1/cases.py",
  "tests/layout_memory_format_qualification_v1/check.py",
  "tests/layout_memory_format_qualification_v1/controls.py",
  "tests/layout_memory_format_qualification_v1/loader.py",
  "tests/layout_memory_format_qualification_v1/parent.py",
  "tests/layout_memory_format_qualification_v1/readback.py",
  "tools/current_runtime/layout_memory_format_runtime_v1/build.py",
  "tools/current_runtime/layout_memory_format_value_v1/README.md",
  "tools/current_runtime/layout_memory_format_value_v1/compose.py",
  "tools/current_runtime/layout_memory_format_value_v1/exports.hepta",
  "tools/current_runtime/layout_memory_format_value_v1/heptatorch_layout_memory_format_value.h",
  "tools/current_runtime/layout_memory_format_value_v1/metadata.hepta",
  "tools/current_runtime/layout_memory_format_value_v1/proof.py",
  "tools/current_runtime/layout_memory_format_value_v1/source-contract.json",
  "tools/current_runtime/layout_memory_format_value_v1/source-model-audit.js",
  "tools/current_runtime/layout_memory_format_value_v1/spec.py",
  "tools/current_runtime/layout_memory_format_value_v1/upstream-source.json"
]
ORIGINAL_CHECK = dict(bytes=20457, sha256="8db587e5fd69403c648743fcb0aeed7fd6a4360945f64652f466bd1e6fbd37b6")
SUPPORT_CHECK = dict(bytes=29118, sha256="1fe09908bcbee5ad2dcf1670496743727e30f4916a286eec610b8e670c6cb168")


def need(ok, reason):
    if not ok:
        raise ValueError("complete layout/memory-format source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def module(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(Path(path).read_bytes() == raw, "every whole loaded source remains unchanged")
    return result


def workflow(read, ledger, support):
    raw = read(ROOT / WORKFLOW)
    original = read(ROOT / ORIGINAL_WORKFLOW)
    record = json.loads(read(HERE / "workflow-edits.json"))
    need(record["schema"] == "heptatorch.layout-memory-format.runtime-workflow-inverse.v1"
         and record["original_path"] == ORIGINAL_WORKFLOW and record["current_path"] == WORKFLOW
         and record["original"] == identity(original) and record["current"] == identity(raw)
         and record["complete_original_text"].encode("ascii") == original,
         "complete original and current workflows remain independently source-bound")
    journal = support.inverse(original, record["edits"], raw)
    need(journal == record["whole_journal"], "every workflow edit and its full positioned/global inverse")
    text, before = raw.decode("ascii"), original.decode("ascii")
    def steps(source):
        starts = list(re.finditer(r"^      - name: ([^\n]+)\n", source, re.M))
        result = {}
        for index, start in enumerate(starts):
            label = start.group(1)
            need(label not in result, "each complete workflow step has one unique name")
            end = starts[index+1].start() if index+1 < len(starts) else len(source)
            result[label] = source[start.start():end]
        return result
    old, new = steps(before), steps(text)
    preserved = list(old)[:23]
    need(preserved == record["complete_original_execution_steps"] and len(preserved) == 23
         and len(old) == 27 and len(new) == 32
         and all(old[label] == new[label] for label in preserved),
         "all23 complete original compiler/reference/native/dtype/object execution steps remain byte-identical")
    for variable in ("pins", "shared_pins", "properties_runtime_pins", "object_runtime_pins"):
        pattern = r"^          "+variable+r" = (\{[^\n]+\})$"
        previous, current = re.findall(pattern, before, re.M), re.findall(pattern, text, re.M)
        need(len(previous) == len(current) == 1 and previous == current,
             "every original source identity remains unchanged: " + variable)
    expected = {path:fact["sha256"] for group in ("files", "frozen_support")
                for path, fact in ledger[group].items()}
    expected[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = \
        identity(read(HERE / "source-edits.json"))["sha256"]
    groups = re.findall(r"^          layout_runtime_pins = (\{[^\n]+\})$", text, re.M)
    need(len(groups) == 1 and json.loads(groups[0]) == expected == record["complete_runtime_pins"],
         "all current, inherited and actual-reference files have exact complete pins")
    for path, digest in expected.items():
        read(ROOT / path, dict(sha256=digest))
    checkout = []
    initial = text.split("          sparse-checkout: |\n", 1)[1].split("\n\n", 1)[0]
    checkout.extend(line.strip().strip("/") for line in initial.splitlines())
    for marker in ("PROPERTY_PATHS", "OBJECT_PATHS", "LAYOUT_PATHS"):
        selected = re.findall(r"^          git sparse-checkout add --stdin <<'"+marker+
            r"'\n([\s\S]*?)^          "+marker+r"$", text, re.M)
        need(len(selected) == 1, "one complete additive sparse dependency closure: " + marker)
        checkout.extend(line.strip().strip("/") for line in selected[0].splitlines() if line.strip())
    includes = []
    for literal in re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",
                              text, re.M):
        includes.extend(json.loads(literal))
    required = set(expected) | {WORKFLOW, (HERE / "workflow-edits.json").relative_to(ROOT).as_posix()}
    covers = lambda path, values: any(path == entry or path.startswith(entry.rstrip("/")+"/")
                                     for entry in values)
    need(all(covers(path, checkout) and covers(path, includes) for path in required)
         and record["all_sources_checked_out_and_archived"] is True,
         "every full current and original input is checked out and retained with the actual evidence")
    for path in ("tests/layout_memory_format_qualification_v1/check.py",
                 "tools/current_runtime/layout_memory_format_runtime_v1/build.py",
                 "tests/layout_memory_format_qualification_v1/readback.py"):
        need(text.count(path+" \\") == 1, "one whole ordinary current executable entry: " + path)
    need(text.count('            --layout-reference "$RUNNER_TEMP/hia-layout-memory-format/evidence/reference"') == 2
         and '          includes += ["runner-temp/hia-layout-memory-format"]' in text
         and text.count("timeout-minutes: 360") == 1
         and record["original_budgets_unchanged"] is True
         and record["original_failure_reclassified"] is False
         and record["public_acceptance_promoted"] is False,
         "new native/pure references, complete archive roots and all original resource bounds are retained")
    return dict(workflow=identity(raw), whole_inverse=identity(read(HERE / "workflow-edits.json")),
        whole_journal=journal, current_steps=32, complete_original_execution_steps=23,
        complete_runtime_pins=len(expected), complete_required_paths=len(required),
        original_dtype_object_runtime_still_executed=True, all_sources_checked_out_and_archived=True)


def check(upstream=None):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and not sys.flags.optimize, "unoptimized source-only CPython3.12")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "source admission imports no Torch or candidate extension")
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        fact = identity(raw)
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        need(path.is_file() and len(raw) == before.st_size
             and all(getattr(before, key) == getattr(after, key) for key in fields),
             "every complete ordinary source remains stable: " + str(path))
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "exact whole source identity: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,
             "every repeated complete input has the same identity")
        inputs[str(path)] = fact
        return raw
    ledger = json.loads(read(HERE / "source-edits.json"))
    need(ledger["schema"] == "heptatorch.layout-memory-format.runtime-source-inverse.v1"
         and sorted(ledger["files"]) == CURRENT_FILES
         and ledger["refs_changed"] is False and ledger["acceptance_ledgers_modified"] is False,
         "the separate complete receiving namespace and source-only inverse ledger")
    for group in ("files", "frozen_support"):
        for path, fact in ledger[group].items():
            read(ROOT / path, fact)
    original_path = ROOT / "tests/public_dtype_object_v1/check.py"
    original = module(original_path, read(original_path, ORIGINAL_CHECK), "layout_format_entire_dtype_object_source_gate")
    original_gate = original.check(upstream)
    need(original_gate["status"] == "PASS_COMPLETE_DTYPE_OBJECT_SOURCE_ONLY"
         and original_gate["raw_metadata_controls"] == 9710
         and original_gate["complete_original41_control_inverse"]["actual_export_count"] == 9,
         "the complete original dtype-object/native/property/argument/shared source gates remain mandatory")
    for path, fact in original_gate["inputs"].items():
        read(path, fact)
    reference_path = ROOT / "tests/layout_memory_format_reference_v1/check.py"
    reference_module = module(reference_path, read(reference_path,
        ledger["frozen_support"]["tests/layout_memory_format_reference_v1/check.py"]),
        "layout_format_complete_independent_reference_source_gate")
    reference_gate = reference_module.check()
    need(reference_gate["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_SOURCE_AND_WORKFLOW_ONLY"
         and len(reference_gate["complete_source_proof"]["whole_source_inverses"]) == 11
         and len(reference_gate["complete_source_proof"]["complete_original_blocks"]) == 38
         and len(reference_gate["complete_receiving_source_inverses"]["files"]) == 4
         and reference_gate["complete_workflow_inverse"]["current_steps"] == 13
         and reference_gate["reference_processes_executed"] == 0
         and reference_gate["actual_reference_qualified"] is False,
         "all complete independent reference core, receiver and workflow source inverses remain mandatory")
    for path, fact in reference_gate["complete_inputs"].items():
        read(path, fact)
    support_path = ROOT / "tests/dtype_properties_qualification_v1/check.py"
    support = module(support_path, read(support_path, SUPPORT_CHECK), "layout_format_entire_original_source_helpers")
    core_path = ROOT / "tools/current_runtime/layout_memory_format_value_v1/compose.py"
    core = module(core_path, read(core_path), "layout_format_complete_core_constructor")
    aggregate, core_proof = core.compose()
    need(aggregate == read(ROOT / "tools/current_runtime/layout_memory_format_value_v1/exports.hepta")
         and core_proof["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_VALUE_SOURCE_ONLY"
         and core_proof["parent_functions"] == core_proof["unchanged_original_functions"] == 30
         and core_proof["current_functions"] == 37 and core_proof["added_functions"] == 7
         and core_proof["all30_parent_bodies_and9_export_ABIs_byte_identical"] is True
         and core_proof["HIA_compiled"] is core_proof["HIA_executed"] is False,
         "the complete37-function core retains all30 original bodies and all nine old ABIs")
    for path, fact in core_proof["inputs"].items():
        read(path, fact)
    inverses, protected = [], []
    for record in ledger["whole_source_inverses"]:
        before = read(ROOT / record["original_path"], record["original"])
        current = read(ROOT / record["current_path"], record["current"])
        need(before == record["complete_original_text"].encode("ascii"),
             "every whole independent original remains retained in the inverse")
        journal = support.inverse(before, record["edits"], current)
        for edit, row in zip(record["edits"], journal):
            need(edit["positions_before"] == row["positions_before"]
                 and edit["positions_after"] == row["positions_after"]
                 and edit["input"] == row["input"] and edit["output"] == row["output"],
                 "all complete intermediate identities and both position journals match independent replay")
        for item in record["preserved_complete_definitions"]:
            a = support.definition(before, item["name"], item.get("c_source", False))
            b = support.definition(current, item["name"], item.get("c_source", False))
            need(a == b and identity(a) == {key:item[key] for key in ("bytes", "sha256")},
                 "every whole inherited helper remains byte-identical")
            protected.append(dict(path=record["current_path"], **item))
        inverses.append(dict(path=record["current_path"], original=identity(before),
            current=identity(current), whole_journal=journal))
    parsed = {}
    for path in CURRENT_FILES:
        if not path.endswith(".py"):
            continue
        raw = read(ROOT / path)
        parsed[path] = support.census(raw, str(ROOT / path))
        need(parsed[path]["direct_Torch_import_owners"] == [],
             "all receiving and source-model modules are independent of Torch and native execution")
        for node in ast.walk(ast.parse(raw, filename=path)):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords, "every complete predicate retains its reason")
    loaded = {name:module(HERE / (name+".py"), read(HERE / (name+".py")), "layout_format_source_"+name)
              for name in ("cases", "controls", "actual", "loader", "parent", "readback")}
    rows = core_proof["complete_upstream_specification"]["rows"]
    lengths = [[[len(row[key]) for key in ("primary", "alias", "enum_name", "repr")]
                for row in rows[family]] for family in ("layout", "memory_format")]
    raw_controls = loaded["cases"].metadata_controls(lengths)
    need(len(raw_controls) == 9916
         and len({(row["symbol"], *row["args"]) for row in raw_controls}) == 9916
         and loaded["cases"].ARITIES == (2, 2, 7, 2, 3, 2, 2, 3, 3, 3, 3),
         "all distinct raw uint64 controls and all eleven exact function arities remain complete")
    synthetic = b"".join(struct.pack("<3Q", phase, index, row["expected"])
                         for phase in range(2) for index, row in enumerate(raw_controls))
    need(loaded["cases"].decode(synthetic, raw_controls) == [[row["expected"] for row in raw_controls]]*2,
         "the whole original decoder reads both complete source-only invalid-control phases")
    changed = bytearray(synthetic)
    changed[-1] ^= 1
    rejected = []
    for label, raw in (("missing-load", synthetic[:len(synthetic)//2]), ("partial-word", synthetic[:-1]),
                       ("changed-full-word", bytes(changed))):
        try:
            loaded["cases"].decode(raw, raw_controls)
        except ValueError:
            rejected.append(label)
        else:
            raise ValueError("complete source-only raw reader accepted " + label)
    need(len(rejected) == 3, "all original complete raw decoder corruption checks remain required")
    specialized, control_proof = loaded["controls"].derive()
    need(specialized == ledger["complete_current_41_control_body"].encode("ascii")
         and control_proof["original_controls"] == 41 and control_proof["actual_export_count"] == 11,
         "all original41 malformed-object controls retain the actual eleven-export metadata")
    caller = read(HERE / "caller.c")
    need(b"typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t);" in caller
         and b"case 9: actual=layout_metadata(row[1],row[2],row[3]); break;" in caller
         and b"case 10: actual=memory_metadata(row[1],row[2],row[3]); break;" in caller
         and b"memcpy(&layout_metadata,&symbols[9],sizeof(layout_metadata));" in caller
         and b"memcpy(&memory_metadata,&symbols[10],sizeof(memory_metadata));" in caller
         and b"for (unsigned phase=0;phase<2;++phase)" in caller
         and all(name.encode("ascii") in caller for name in loaded["cases"].SYMBOLS),
         "every actual typed wrapper call, both unload/reload phases and the seven-argument ABI are preserved")
    need(b"selected = exports[:5] + exports[7:9]" in read(HERE / "loader.py")
         and len(loaded["actual"].JOIN_INPUTS["layout"]) == 8
         and len(loaded["actual"].JOIN_INPUTS["memory_format"]) == 4,
         "the original seven-symbol dtype frontend and all twelve independent input joins remain distinct")
    workflow_proof = workflow(read, ledger, support)
    for path, fact in list(inputs.items()):
        read(path, fact)
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "complete source admission executes no Torch or native candidate")
    return dict(schema="heptatorch.layout-memory-format.runtime-source.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_RUNTIME_SOURCE_ONLY",
        complete_original_dtype_object_source_gate=original_gate, complete_value_source_gate=core_proof,
        complete_independent_reference_source_gate=reference_gate,
        complete_source_inverses=inverses, complete_preserved_definitions=protected,
        complete_Python_census=parsed, current_Python_files=len(parsed),
        complete_current_files=len(CURRENT_FILES), actual_export_arities=list(loaded["cases"].ARITIES),
        raw_layout_memory_format_controls=9916, complete_original41_control_inverse=control_proof,
        source_raw_decoder_controls=rejected, workflow=workflow_proof, inputs=inputs,
        original_nine_export_calls_per_load=96669, original_nine_export_foreign_calls=773352,
        HIA_executed=False, Torch_executed=False, host_C_API_adapter_executed=False,
        actual_reference_values_generated_here=0, metadata_ABI_qualified=False,
        layout_memory_format_CPython_frontend_qualified=False, Tensor_layout_backend_qualified=False,
        acceptance_ledgers_modified=False, public_acceptance_promoted=False, public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args.upstream)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical({key:result[key] for key in ("status", "current_Python_files",
        "complete_current_files", "raw_layout_memory_format_controls", "public_acceptance_promoted")}), flush=True)


if __name__ == "__main__":
    main()
