#!/usr/bin/env python3
"""Whole source-only object admission, original gates and complete forward/inverse checks."""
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
WORKFLOW = ".github/workflows/hia-public-dtype-object.yml"
ORIGINAL_WORKFLOW = ".github/workflows/hia-dtype-properties-runtime.yml"
CURRENT_FILES = [
  "tests/public_dtype_object_v1/README.md",
  "tests/public_dtype_object_v1/caller.c",
  "tests/public_dtype_object_v1/capture.py",
  "tests/public_dtype_object_v1/cases.py",
  "tests/public_dtype_object_v1/check.py",
  "tests/public_dtype_object_v1/collect.py",
  "tests/public_dtype_object_v1/compare.py",
  "tests/public_dtype_object_v1/controls.py",
  "tests/public_dtype_object_v1/host_adapter.py",
  "tests/public_dtype_object_v1/loader.py",
  "tests/public_dtype_object_v1/object_capture.py",
  "tests/public_dtype_object_v1/object_readback.py",
  "tests/public_dtype_object_v1/object_reference.py",
  "tests/public_dtype_object_v1/observations.py",
  "tests/public_dtype_object_v1/ownership.py",
  "tests/public_dtype_object_v1/parent.py",
  "tests/public_dtype_object_v1/readback.py",
  "tests/public_dtype_object_v1/reference.py",
  "tests/public_dtype_object_v1/surface.py",
  "tests/public_dtype_object_v1/traces.py",
  "tests/public_dtype_object_v1/upstream-source-agreement.json",
  "tests/public_dtype_object_v1/upstream.py",
  "tools/current_runtime/public_dtype_object_runtime_v1/build.py",
  "tools/current_runtime/public_dtype_object_v1/compose.py",
  "tools/current_runtime/public_dtype_object_v1/exports.hepta",
  "tools/current_runtime/public_dtype_object_v1/heptatorch_dtype_object.h",
  "tools/current_runtime/public_dtype_object_v1/metadata.hepta",
  "tools/current_runtime/public_dtype_object_v1/proof.py",
  "tools/current_runtime/public_dtype_object_v1/source-contract.json",
  "tools/public_dtype_object_v1/argument-engine-edits.json",
  "tools/public_dtype_object_v1/argument_engine.py",
  "tools/public_dtype_object_v1/bridge.py",
  "tools/public_dtype_object_v1/object_adapter.c"
]
PROPERTY_CHECK = dict(bytes=29118, sha256="1fe09908bcbee5ad2dcf1670496743727e30f4916a286eec610b8e670c6cb168")
ARGUMENT_CHECK = dict(bytes=35482, sha256="245703af46cf7c7a6137fd24f9547bc88f7c7c3c7a988f7a40abd8e4e73ac84a")


def need(ok, reason):
    if not ok:
        raise ValueError("complete dtype-object source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def module(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(Path(path).read_bytes() == raw, "whole loaded source remains unchanged")
    return result


def workflow(read, ledger, parent):
    raw = read(ROOT / WORKFLOW)
    original = read(ROOT / ORIGINAL_WORKFLOW)
    record = json.loads(read(HERE / "workflow-edits.json"))
    need(record["schema"] == "heptatorch.public-dtype-object.runtime-workflow-inverse.v1"
         and record["original_path"] == ORIGINAL_WORKFLOW and record["current_path"] == WORKFLOW
         and record["original"] == identity(original) and record["current"] == identity(raw)
         and record["complete_original_text"].encode("ascii") == original,
         "whole original and current workflow identities")
    journal = parent.inverse(original, record["edits"], raw)
    text, before = raw.decode("ascii"), original.decode("ascii")
    def steps(source):
        starts = list(re.finditer(r"^      - name: ([^\n]+)\n", source, re.M))
        result = {}
        for index, start in enumerate(starts):
            label = start.group(1)
            need(label not in result, "every workflow step has one unique complete name")
            end = starts[index+1].start() if index+1 < len(starts) else len(source)
            result[label] = source[start.start():end]
        return result
    old, new = steps(before), steps(text)
    preserved = list(old)[:17]
    need(preserved == record["complete_original_execution_steps"]
         and len(preserved) == 17 and all(old[label] == new[label] for label in preserved)
         and len(old) == 21 and len(new) == 27,
         "all17 original checkout/source/reference/cold/property execution steps remain whole and byte-identical")
    header_label = "Prepare documented CPython host call adapter headers"
    header_step = ledger["complete_original_host_header_step"]
    need(new[header_label] == header_step
         == steps(read(ROOT / ".github/workflows/hia-public-dtype-arguments.yml").decode("ascii"))[header_label],
         "the complete successful original CPython development-header preparation step is unchanged")
    for variable in ("pins", "shared_pins", "properties_runtime_pins"):
        pattern = r"^          "+variable+r" = (\{[^\n]+\})$"
        previous, current = re.findall(pattern,before,re.M), re.findall(pattern,text,re.M)
        need(len(previous) == len(current) == 1 and previous == current,
             "all complete original source pins remain byte-identical: " + variable)
    groups = re.findall(r"^          object_runtime_pins = (\{[^\n]+\})$",text,re.M)
    expected = {path:fact["sha256"] for group in ("files","frozen_support")
                for path,fact in ledger[group].items()}
    expected[(HERE / "source-edits.json").relative_to(ROOT).as_posix()] = \
        identity(read(HERE / "source-edits.json"))["sha256"]
    need(len(groups) == 1 and json.loads(groups[0]) == expected == record["complete_runtime_pins"],
         "every new and inherited source, original report and complete source ledger has an exact current pin")
    for path, digest in expected.items():
        read(ROOT / path, dict(sha256=digest))
    checkout = []
    initial = text.split("          sparse-checkout: |\n",1)[1].split("\n\n",1)[0]
    checkout.extend(line.strip().strip("/") for line in initial.splitlines())
    for marker in ("PROPERTY_PATHS","OBJECT_PATHS"):
        selected = re.findall(r"^          git sparse-checkout add --stdin <<'"+marker+
            r"'\n([\s\S]*?)^          "+marker+r"$",text,re.M)
        need(len(selected) == 1, "one complete additive sparse source closure: " + marker)
        checkout.extend(line.strip().strip("/") for line in selected[0].splitlines() if line.strip())
    includes = []
    for literal in re.findall(r"^          includes \+= \[\"workspace/\"\+name for name in (\[[^\n]+\])\]$",
                              text,re.M):
        includes.extend(json.loads(literal))
    required = set(expected) | {WORKFLOW, (HERE / "workflow-edits.json").relative_to(ROOT).as_posix()}
    covers = lambda path, values: any(path == entry or path.startswith(entry.rstrip("/")+"/")
                                     for entry in values)
    need(all(covers(path,checkout) and covers(path,includes) for path in required)
         and record["all_sources_checked_out_and_archived"] is True,
         "every complete new and old source/evidence input is checked out and retained in the original archive")
    for path in ("tests/public_dtype_object_v1/check.py","tests/public_dtype_object_v1/upstream.py",
                 "tests/public_dtype_object_v1/collect.py","tests/public_dtype_object_v1/readback.py",
                 "tools/current_runtime/public_dtype_object_runtime_v1/build.py"):
        need(text.count(path+" \\") == 1, "one complete ordinary executable entry: " + path)
    need(text.count('            --object-reference "$RUNNER_TEMP/hia-public-dtype-object/evidence/object-reference"') == 2
         and text.count('            --property-reference "$RUNNER_TEMP/hia-dtype-properties-runtime/evidence/property-reference"') == 4
         and text.count('            --native-reference "$RUNNER_TEMP/hia-dtype-properties-runtime/evidence/native-reference"') == 4
         and '          includes += ["runner-temp/hia-public-dtype-object"]' in text
         and text.count("timeout-minutes: 360") == 1
         and record["original_budgets_unchanged"] is True
         and record["original_failure_reclassified"] is False
         and record["public_acceptance_promoted"] is False,
         "all original and added process/receipt paths, full retained roots and unchanged job deadline")
    return dict(workflow=identity(raw), whole_inverse=identity(read(HERE / "workflow-edits.json")),
        whole_journal=journal, current_steps=27, complete_original_execution_steps=17,
        complete_runtime_pins=len(expected), complete_required_paths=len(required),
        original_property_runtime_still_executed=True, all_sources_checked_out_and_archived=True)


def check(upstream=None):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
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
        fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
        need(path.is_file() and len(raw) == before.st_size
             and all(getattr(before,key) == getattr(after,key) for key in fields),
             "whole ordinary source remains stable while read: " + str(path))
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "complete exact source pin: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,
             "all repeated complete source identities agree")
        inputs[str(path)] = fact
        return raw
    ledger = json.loads(read(HERE / "source-edits.json"))
    need(ledger["schema"] == "heptatorch.public-dtype-object.runtime-source-inverse.v1"
         and sorted(ledger["files"]) == CURRENT_FILES and ledger["refs_changed"] is False
         and ledger["acceptance_ledgers_modified"] is False,
         "the complete separate namespace and source-only ledger")
    for group in ("files","frozen_support"):
        for path, fact in ledger[group].items():
            read(ROOT / path, fact)
    parent_path = ROOT / "tests/dtype_properties_qualification_v1/check.py"
    parent = module(parent_path, read(parent_path,PROPERTY_CHECK), "dtype_object_whole_property_source_gate")
    property_gate = parent.check(upstream)
    need(property_gate["status"] == "PASS_COMPLETE_DTYPE_PROPERTIES_RUNTIME_SOURCE_ONLY"
         and property_gate["raw_property_controls"] == 11500,
         "the entire successful original property/native/shared source gate remains required")
    argument_path = ROOT / "tests/public_dtype_arguments_v1/check.py"
    argument = module(argument_path,read(argument_path,ARGUMENT_CHECK),"dtype_object_whole_argument_source_gate")
    argument_gate = argument.check(upstream)
    need(argument_gate["status"] == "PASS_COMPLETE_NATIVE_ARGUMENT_RUNTIME_SOURCE_ONLY"
         and argument_gate["original_public_recipes"] == 30186 and argument_gate["raw_ABI_controls"] == 522,
         "all original public recipes, raw controls, actual metaclass evidence and host adapter source gates")
    for gate in (property_gate,argument_gate):
        for path, fact in gate["inputs"].items():
            read(path,fact)
    core_path = ROOT / "tools/current_runtime/public_dtype_object_v1/compose.py"
    core = module(core_path,read(core_path),"dtype_object_whole_core_constructor")
    aggregate,core_proof = core.compose()
    need(aggregate == read(ROOT / "tools/current_runtime/public_dtype_object_v1/exports.hepta")
         and core_proof["current_functions"] == 30 and core_proof["unchanged_original_functions"] == 25
         and core_proof["original_eight_ABIs_and25_bodies_byte_identical"] is True
         and core_proof["HIA_compiled"] is core_proof["HIA_executed"] is False,
         "the whole independently modeled metadata core preserves all25 previous HIA functions")
    for path, fact in core_proof["inputs"].items():
        read(path,fact)
    inverses, protected = [], []
    for record in ledger["whole_source_inverses"]:
        original = read(ROOT / record["original_path"],record["original"])
        current = read(ROOT / record["current_path"],record["current"])
        need(original == record["complete_original_text"].encode("ascii"),
             "whole independent original source is retained in every inverse")
        journal = parent.inverse(original,record["edits"],current)
        for edit, row in zip(record["edits"],journal):
            need(edit["positions"] == row["positions_after"],
                 "recorded full after-edit positions equal independently replayed positions")
        for item in record["preserved_complete_definitions"]:
            a = parent.definition(original,item["name"],item.get("c_source",False))
            b = parent.definition(current,item["name"],item.get("c_source",False))
            need(a == b and identity(a) == {key:item[key] for key in ("bytes","sha256")},
                 "each entire inherited helper/class body remains byte-identical")
            protected.append(dict(path=record["current_path"],**item))
        inverses.append(dict(path=record["current_path"], original=identity(original),
            current=identity(current), whole_journal=journal))
    parsed = {}
    for path in CURRENT_FILES:
        if not path.endswith(".py"):
            continue
        raw = read(ROOT / path)
        parsed[path] = parent.census(raw,str(ROOT / path))
        imports = parsed[path]["direct_Torch_import_owners"]
        need(imports == ([["main"]] if path == "tests/public_dtype_object_v1/reference.py" else []),
             "only the independent private reference's actual main may import Torch")
        for node in ast.walk(ast.parse(raw,filename=path)):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id == "need":
                need(len(node.args) == 2 and not node.keywords, "all ordinary source predicates retain their reason")
    loaded = {name:module(HERE / (name+".py"),read(HERE / (name+".py")),"dtype_object_source_"+name)
              for name in ("cases","controls","observations","surface","traces","readback","object_reference")}
    bridge_path = ROOT / "tools/public_dtype_object_v1/bridge.py"
    bridge = module(bridge_path,read(bridge_path),"dtype_object_complete_receiving_engine")
    engine, engine_proof = bridge.engine()
    need(engine._ROWS == [] and engine._VALUES == () and engine._IDS == {}
         and len(engine_proof["compared_CodeType_fields"]) == 19
         and engine_proof["all_original_argument_override_and_error_functions_unchanged"] is True,
         "all19 original CodeType fields survive removal of the unused Python placeholder population")
    rows = core_proof["complete_upstream_source_rows"]
    lengths = [[len(row["primary"]),len(row["alias"]),len(row["enum_name"])] for row in rows]
    raw_controls = loaded["cases"].metadata_controls(lengths)
    need(len(raw_controls) == 9710 and len({tuple(row["args"]) for row in raw_controls}) == 9710,
         "all raw metadata ABI controls retain their separate source-only population")
    synthetic = b"".join(struct.pack("<3Q",phase,index,row["expected"])
                         for phase in range(2) for index,row in enumerate(raw_controls))
    need(loaded["cases"].decode(synthetic,raw_controls) == [[row["expected"] for row in raw_controls]]*2,
         "whole original decoder parses both complete synthetic ABI-control phases")
    changed = bytearray(synthetic)
    changed[-1] ^= 1
    rejected = []
    for label, raw in (("missing-load",synthetic[:len(synthetic)//2]),("partial-word",synthetic[:-1]),
                       ("changed-full-word",bytes(changed))):
        try:
            loaded["cases"].decode(raw,raw_controls)
        except ValueError:
            rejected.append(label)
        else:
            raise ValueError("complete synthetic raw reader accepted " + label)
    need(len(rejected) == 3 and len(loaded["observations"].requests()) == 1252,
         "all original raw-decoder refusal checks and complete new ordinary object requests")
    specialized, control_proof = loaded["controls"].derive()
    need(specialized == ledger["complete_current_41_control_body"].encode("ascii")
         and control_proof["original_controls"] == 41 and control_proof["actual_export_count"] == 9,
         "all original41 HIA linker refusal controls are retained with exact nine-export metadata")
    caller = read(HERE / "caller.c")
    need(b"typedef uint64_t (*function7)(uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t);" in caller
         and b"case 8: actual=object_metadata(row[1],row[2],row[3]); break;" in caller
         and b"memcpy(&object_metadata,&symbols[8],sizeof(object_metadata));" in caller
         and b"for (unsigned phase=0;phase<2;++phase)" in caller
         and all(name.encode("ascii") in caller for name in loaded["cases"].SYMBOLS),
         "all nine actual typed C/C++ ABI calls and both complete unload/reload phases")
    c_api = read(ROOT / "tools/public_dtype_object_v1/object_adapter.c")
    need(b"#define Py_LIMITED_API 0x030C0000" in c_api
         and all(name in c_api for name in (b"PyType_FromModuleAndSpec",b"PyType_GetModuleState",
             b"PyModule_GetDef",b"Py_VISIT(Py_TYPE(self))",b"PyErr_GetRaisedException",
             b"PyErr_SetRaisedException",b"Py_TPFLAGS_DISALLOW_INSTANTIATION",b"Py_TPFLAGS_IMMUTABLETYPE")),
         "documented explicit CPython ownership, descriptor and exception transport remains source-bound")
    workflow_proof = workflow(read,ledger,parent)
    for path, fact in list(inputs.items()):
        read(path,fact)
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "complete source admission ran no Torch or native candidate")
    return dict(schema="heptatorch.public-dtype-object.runtime-source.v1",
        status="PASS_COMPLETE_DTYPE_OBJECT_SOURCE_ONLY", complete_property_source_gate=property_gate,
        complete_argument_source_gate=argument_gate, complete_metadata_source_gate=core_proof,
        complete_receiving_argument_engine=engine_proof, complete_source_inverses=inverses,
        complete_preserved_definitions=protected, complete_Python_census=parsed,
        current_Python_files=len(parsed), complete_current_files=len(CURRENT_FILES),
        actual_export_arities=list(loaded["cases"].ARITIES), raw_metadata_controls=9710,
        complete_original41_control_inverse=control_proof, source_raw_decoder_controls=rejected,
        planned_original_public_argument_cases_per_cold=30186, planned_actual_property_observations_per_cold=329,
        planned_actual_object_names=57, planned_actual_object_controls_per_cold=1252,
        planned_actual_surviving_owner_controls_per_cold=4, workflow=workflow_proof, inputs=inputs,
        HIA_executed=False, Torch_executed=False, host_C_API_adapter_executed=False,
        actual_reference_values_generated_here=0, native_or_object_runtime_qualified=False,
        complete_dtype_object_API_qualified=False, pure_HIA_CPython_frontend_qualified=False,
        global_torch_installation_or_pickle_qualified=False, acceptance_ledgers_modified=False,
        public_acceptance_promoted=False, public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = check(args.upstream)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical({key:result[key] for key in ("status","current_Python_files",
        "complete_current_files","raw_metadata_controls","public_acceptance_promoted")}),flush=True)


if __name__ == "__main__":
    main()
