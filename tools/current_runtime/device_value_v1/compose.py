#!/usr/bin/env python3
"""Admit the additive HIA device value source and its complete source checks."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTRACT_SHA = "cd2e67b49dde680f90e88642202cfb5d2043bbb23d33732b9c8b802d73adca02"

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

def inverse(original, edits):
    current, positions = original, []
    for edit in edits:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(count == 1 and before and after and before != after and current.count(before) == count,
             "one exact complete literal source edit")
        at = current.index(before)
        positions.append(at)
        current = current[:at] + after + current[at+len(before):]
    positioned = current
    for edit, at in reversed(list(zip(edits, positions))):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(positioned[at:at+len(after)] == after, "complete recorded-position source inverse")
        positioned = positioned[:at] + before + positioned[at+len(after):]
    global_inverse = current
    for edit in reversed(edits):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(global_inverse.count(after) == edit["count"], "whole global inverse multiplicity")
        global_inverse = global_inverse.replace(after, before)
    need(positioned == original == global_inverse, "whole original source recovered both ways")
    return current

def load(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(Path(path).read_bytes() == raw, "complete source remains stable while definitions load")
    return result


def upstream_agreement(contract, specification):
    upstream = contract["upstream"]
    need(upstream["repository"] == "pytorch/pytorch"
         and upstream["commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
         and upstream["release"] == "2.15.0", "entire frozen upstream identity")
    expected = {"c10/core/Device.h", "c10/core/Device.cpp", "c10/core/DeviceType.h",
                "c10/core/DeviceType.cpp", "torch/csrc/Device.cpp", "torch/csrc/Device.h",
                "torch/headeronly/core/DeviceType.h"}
    need(set(upstream["complete_sources"]) == expected, "all seven whole upstream files")
    sources = {}
    for path, row in upstream["complete_sources"].items():
        raw = row["complete_source"].encode("utf-8")
        need(identity(raw) == {key:row[key] for key in ("bytes", "sha256")},
             "complete retained upstream bytes: " + path)
        git_blob = b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
        need(hashlib.sha1(git_blob).hexdigest() == row["git_blob_sha1"],
             "whole upstream Git object identity")
        sources[path] = raw.decode("utf-8")
    declaration = re.search(r"enum class DeviceType : int8_t \{([\s\S]*?)\n\};",
                            sources["torch/headeronly/core/DeviceType.h"])
    need(declaration is not None, "complete original enum declaration")
    entries = re.findall(r"^\s*(\w+)\s*=\s*([0-9]+),", declaration[1], re.M)
    need(len(entries) == 22 and entries[-1] == ("COMPILE_TIME_MAX_DEVICE_TYPES", "21"),
         "all21 explicit enum values and unchanged upper bound")
    enum = {name:int(value) for name, value in entries[:-1]}
    need(sorted(enum.values()) == list(range(21)), "entire contiguous frozen enum domain")
    names = re.findall(r'case DeviceType::(\w+):\s*return lower_case \? "([^"]+)" : "([^"]+)";',
                       sources["c10/core/DeviceType.cpp"])
    need(len(names) == 20 and enum["PrivateUse1"] == 20,
         "twenty ordinary case names and one default private backend")
    table = [None] * 21
    for name, lower, upper in names:
        need(upper == lower.upper() and table[enum[name]] is None, "unique lower/upper whole names")
        table[enum[name]] = lower
    table[20] = "privateuseone"
    need(tuple(table) == specification.NAMES, "independent complete original type-name table")
    parsed = re.findall(r'\{"([^"]+)", DeviceType::(\w+)\}', sources["c10/core/Device.cpp"])
    need(len(parsed) == 20 and len(set(name for name, _ in parsed)) == 20
         and {name:enum[kind] for name, kind in parsed} == specification.PARSE_TYPES
         and "metal" not in specification.PARSE_TYPES and table[11] == "metal",
         "all20 literal parser names and separately valid Metal enum")
    need(contract["type_table"] == [dict(type=index, name=name, string_parse_allowed=index != 11)
                                   for index, name in enumerate(table)],
         "complete native table matches entire original upstream definitions")
    need("using DeviceIndex = int8_t;" in sources["c10/core/Device.h"]
         and "TORCH_INTERNAL_ASSERT_DEBUG_ONLY(" in sources["c10/core/Device.h"]
         and "static_cast<c10::DeviceIndex>(std::stoi(device_index_str))" in sources["c10/core/Device.cpp"]
         and "static_cast<uint16_t>(self->device.index())" in sources["torch/csrc/Device.cpp"],
         "original narrowing, release validation and repr conversion remain explicit")
    return dict(repository=upstream["repository"], commit=upstream["commit"],
        files={path:{key:row[key] for key in ("bytes", "sha256", "git_blob_sha1")}
               for path, row in upstream["complete_sources"].items()},
        complete_DeviceType_values=21, complete_string_parser_names=20,
        default_private_backend="privateuseone", actual_upstream_execution=False)

def compose():
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), "ordinary whole source input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        fact = identity(raw)
        need(len(raw) == before.st_size and
             all(getattr(before, key) == getattr(after, key) for key in fields),
             "complete input unchanged during read: " + str(path))
        need(expected is None or fact == expected, "whole fixed source identity: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact,
             "entire repeated input remains unchanged")
        inputs[str(path)] = fact
        return raw

    read(Path(__file__))
    raw = read(HERE / "source-contract.json")
    need(identity(raw)["sha256"] == CONTRACT_SHA, "whole device source contract")
    contract = json.loads(raw)
    need(contract["schema"] == "heptatorch.device-value.source-contract.v1",
         "complete source contract schema")
    need({path.name for path in HERE.iterdir() if path.is_file()} ==
         {"README.md", "compose.py", "device.hepta", "exports.hepta",
          "heptatorch_device_value.h", "proof.py", "scalar_model.py",
          "source-contract.json", "specification.py"}, "complete nine-file device source closure")
    for path, expected in contract["new_sources"].items():
        read(ROOT / path, expected)
    parent_path = ROOT / contract["parent_constructor"]["path"]
    parent_raw = read(parent_path, {key:contract["parent_constructor"][key] for key in ("bytes", "sha256")})
    parent = load(parent_path, parent_raw, "complete_inherited25_dtype_property_constructor")
    old, parent_proof = parent.compose()
    need(old == read(ROOT / contract["parent"]["path"],
                     {key:contract["parent"][key] for key in ("bytes", "sha256")})
         and parent_proof["status"] == "PASS_COMPLETE_DTYPE_PROPERTY_SOURCE_AND_INVERSES_ONLY"
         and parent_proof["current_functions"] == 25 and len(parent_proof["exports"]) == 8
         and parent_proof["HIA_compiled"] is parent_proof["HIA_executed"] is False,
         "complete unchanged original25-function eight-export source guard")
    for path, expected in parent_proof["inputs"].items():
        read(path, expected)
    original_prefix = contract["original_complete_export_prefix"].encode("ascii")
    prefix = contract["new_complete_export_prefix"].encode("ascii")
    extra, current = read(HERE / "device.hepta"), read(HERE / "exports.hepta")
    need(current == prefix + old[len(original_prefix):] + extra and old.startswith(original_prefix),
         "whole additive construction without an omitted or shadowed source byte")
    whole = contract["whole_original_source_inverse"]
    need(whole["complete_original_text"].encode("ascii") == old
         and identity(old) == whole["original"] and identity(current) == whole["current"]
         and inverse(old, whole["edits"]) == current, "whole source forward and both complete inverses")
    model_ledger = contract["whole_original_scalar_model_inverse"]
    model_old = read(ROOT / model_ledger["path"], model_ledger["original"])
    model_new = read(HERE / "scalar_model.py", model_ledger["current"])
    need(model_ledger["complete_original_text"].encode("ascii") == model_old
         and inverse(model_old, model_ledger["edits"]) == model_new,
         "whole original scalar model retained through explicit complete inverses")
    model = load(HERE / "scalar_model.py", model_new, "complete_device_scalar_census")
    _, old_functions, _ = model.parse(old)
    _, extra_functions, _ = model.parse(extra)
    current_prefix, functions, facts = model.parse(current)
    need(current_prefix.encode("ascii") == prefix
         and list(old_functions) == contract["unchanged_original_functions"]
         and list(extra_functions) == contract["added_functions"]
         and len(old_functions) == 25 and len(extra_functions) == 22
         and set(old_functions).isdisjoint(extra_functions)
         and list(functions) == [*old_functions, *extra_functions]
         and all(functions[name]["body"] == row["body"] for name, row in old_functions.items()),
         "every complete original25 body and exactly22 appended scalar bodies")
    need({name:identity(row["body"].encode("ascii")) for name, row in functions.items()} ==
         contract["functions"] and facts == contract["static_hia"]
         and facts["functions"] == 47 and facts["instructions"] < 8192
         and len(current) < 1 << 20, "every exact function and unchanged native source/compiler limits")
    exported = re.fullmatch(r"hia-asm.v1 hepta.hia.program.v8 heptatorch_device_values\nexports\(([^)]*)\)\n",
                            current_prefix)
    need(exported is not None and exported[1].split(",") == list(contract["exports"])
         and len(contract["exports"]) == 15
         and all(len(functions[name]["parameters"]) == arity
                 and all(kind == "u64" for _, kind in functions[name]["parameters"])
                 for name, arity in contract["exports"].items()), "all15 exact exported signatures")
    header = read(HERE / "heptatorch_device_value.h").decode("ascii")
    declared = {name:len(parameters.split(",")) for name, parameters in
                re.findall(r"uint64_t (heptatorch_device_\w+)\(([^)]*)\);", header)}
    need(declared == {name:arity for name, arity in contract["exports"].items()
                      if name.startswith("heptatorch_device_")}
         and '#include "../dtype_properties_v1/heptatorch_dtype_properties.h"' in header,
         "all seven current C declarations and entire inherited header chain")
    linker = json.loads(read(ROOT / "tools/current_runtime/public_dtype_shared_linker_v1/source-contract.json"))
    need(linker["runtime_contract"]["exports_min"] <= 15 <= linker["runtime_contract"]["exports_max"] == 32,
         "all15 exports fit the unchanged shared-linker contract")
    specification = load(HERE / "specification.py", read(HERE / "specification.py"),
                         "independent_frozen_device_value_specification")
    upstream = upstream_agreement(contract, specification)
    proof_module = load(HERE / "proof.py", read(HERE / "proof.py"), "complete_device_source_proof")
    model_proof = proof_module.prove(current, contract["added_functions"])
    need(all(model_proof[key] == value for key, value in contract["pure_source_model_expected"].items()),
         "all1784 parser inputs,52561 scalar results,62 blocks,40 edges and complete result digest")
    controls = proof_module.controls(current, contract["changed_source_controls"], contract["added_functions"])
    need(len(controls) == 6 and all(row["rejected"] for row in controls),
         "all six complete changed-source controls reject")
    for path in [Path(__file__), *(ROOT / path for path in contract["new_sources"] if path.endswith(".py"))]:
        raw = read(path)
        ast.parse(raw, filename=str(path))
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    for path, expected in list(inputs.items()):
        read(path, expected)
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "the complete source constructor imports no Torch")
    return current, dict(schema="heptatorch.device-value.source-proof.v1",
        status="PASS_COMPLETE_DEVICE_VALUE_SOURCE_ONLY", source=identity(current),
        current_functions=47, unchanged_original_functions=25, added_functions=22,
        exports=contract["exports"], original_source_proof=parent_proof,
        whole_original_source_inverse=whole, whole_original_scalar_model_inverse=model_ledger,
        complete_original_upstream=upstream, static_hia=facts, pure_source_model=model_proof,
        changed_source_controls=controls, inputs=inputs,
        HIA_compiled=False, HIA_executed=False, actual_Torch_reference_executed=False,
        whole_device_frontend_qualified=False, inherited_native_qualification_transferred=False,
        native_schema_promoted=False, production_registry_changed=False, public_qualification="HOLD")

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "isolated unoptimized source-only CPython3.12")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    source, proof = compose()
    if args.output is not None:
        output = args.output.absolute()
        need(output == output.resolve() and not output.exists(), "fresh canonical source output")
        output.mkdir(parents=True)
        raw = (canonical(proof) + "\n").encode("ascii")
        (output / "aggregate.hepta").write_bytes(source)
        (output / "source-admission.json").write_bytes(raw)
        need((output / "aggregate.hepta").read_bytes() == source
             and (output / "source-admission.json").read_bytes() == raw,
             "both entire produced source artifacts read back exactly")
    print(canonical(proof), flush=True)


if __name__ == "__main__":
    main()
