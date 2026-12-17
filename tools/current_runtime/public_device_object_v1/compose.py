#!/usr/bin/env python3
"""Admit one additive HIA export while rerunning the entire original47 guard."""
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
CONTRACT_SHA = "d71a19a7c68476048d9e751ba275c0b1f231aba92248674b9ce8ecb550e19615"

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


def compose():
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), "ordinary complete source input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        fact = identity(raw)
        need(len(raw) == before.st_size and
             all(getattr(before, key) == getattr(after, key) for key in fields),
             "whole source stable during read")
        need(expected is None or fact == {key:expected[key] for key in ("bytes", "sha256")},
             "complete fixed input identity: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == fact, "same full repeated source")
        inputs[str(path)] = fact
        return raw

    read(Path(__file__))
    contract_raw = read(HERE / "source-contract.json")
    need(identity(contract_raw)["sha256"] == CONTRACT_SHA, "entire source contract")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.public-device-object.source-contract.v1",
         "source contract schema")
    need({path.name for path in HERE.iterdir() if path.is_file()} ==
         {"README.md", "compose.py", "metadata.hepta", "exports.hepta",
          "heptatorch_public_device_object.h", "proof.py", "source-contract.json"},
         "complete seven-file frontend source closure")
    for path, expected in contract["new_sources"].items():
        read(ROOT / path, expected)
    parent_path = ROOT / contract["parent_constructor"]["path"]
    parent = load(parent_path, read(parent_path, contract["parent_constructor"]),
                  "unchanged_complete47_device_source_constructor")
    old, parent_proof = parent.compose()
    need(old == read(ROOT / contract["parent"]["path"], contract["parent"])
         and parent_proof["status"] == "PASS_COMPLETE_DEVICE_VALUE_SOURCE_ONLY"
         and parent_proof["current_functions"] == 47 and len(parent_proof["exports"]) == 15
         and parent_proof["HIA_compiled"] is parent_proof["HIA_executed"] is False,
         "entire original47 constructor, all ancestors and original controls")
    for path, expected in parent_proof["inputs"].items():
        read(path, expected)
    parent_contract = json.loads(read(ROOT / contract["parent_contract"]["path"],
                                      contract["parent_contract"]))
    upstream = parent_contract["upstream"]["complete_sources"]
    enumeration = re.search(r"enum class DeviceType : int8_t \{([\s\S]*?)\n\};",
                            upstream["torch/headeronly/core/DeviceType.h"]["complete_source"])
    need(enumeration is not None, "complete upstream enum")
    enum = {name:int(value) for name, value in
            re.findall(r"^\s*(\w+)\s*=\s*([0-9]+),", enumeration[1], re.M)}
    pairs = re.findall(r'\{"([^"]+)", DeviceType::(\w+)\}',
                       upstream["c10/core/Device.cpp"]["complete_source"])
    registration = [dict(name=name, enum=kind, type=enum[kind]) for name, kind in pairs]
    need(len(registration) == 20 and len({row["type"] for row in registration}) == 20
         and registration == contract["registration"]
         and all(row["name"] != "metal" for row in registration),
         "all20 actual declaration-order parser entries and distinct Metal enum")
    current, extra = read(HERE / "exports.hepta"), read(HERE / "metadata.hepta")
    old_prefix = contract["original_complete_export_prefix"].encode("ascii")
    prefix = contract["new_complete_export_prefix"].encode("ascii")
    need(old.startswith(old_prefix) and current == prefix + old[len(old_prefix):] + extra,
         "whole additive source with no shadowed original byte")
    whole = contract["whole_original_source_inverse"]
    need(whole["complete_original_text"].encode("ascii") == old
         and whole["original"] == identity(old) and whole["derived"] == identity(current)
         and inverse(old, whole["edits"]) == current,
         "entire original47 forward and both complete inverses")
    model_path = ROOT / contract["parent_model"]["path"]
    model = load(model_path, read(model_path, contract["parent_model"]),
                 "unchanged_closed_device_scalar_source_model")
    _, old_functions, _ = model.parse(old)
    current_prefix, functions, facts = model.parse(current)
    need(current_prefix.encode("ascii") == prefix
         and list(old_functions) == contract["unchanged_original_functions"]
         and list(functions) == [*old_functions, "heptatorch_device_registration"]
         and len(old_functions) == 47 and len(functions) == 48
         and all(functions[name]["body"] == row["body"] for name, row in old_functions.items()),
         "all47 complete bodies and exactly one appended scalar function")
    need({name:identity(row["body"].encode("ascii")) for name, row in functions.items()} ==
         contract["functions"], "all48 whole body identities")
    exports = re.fullmatch(
        r"hia-asm.v1 hepta.hia.program.v8 heptatorch_public_device_objects\nexports\(([^)]*)\)\n",
        current_prefix)
    need(exports is not None and exports[1].split(",") == list(contract["exports"])
         and len(contract["exports"]) == 16
         and all(len(functions[name]["parameters"]) == arity
                 and all(kind == "u64" for _, kind in functions[name]["parameters"])
                 for name, arity in contract["exports"].items()),
         "all original15 signatures plus exact new two-u64 ABI")
    header = read(HERE / "heptatorch_public_device_object.h")
    amalgamation = contract["complete_header_amalgamation"]
    header_paths = (
        "tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h",
        "tools/current_runtime/public_dtype_arguments_v1/heptatorch_dtype_arguments.h",
        "tools/current_runtime/dtype_native_domain_v1/heptatorch_dtype_native.h",
        "tools/current_runtime/dtype_properties_v1/heptatorch_dtype_properties.h",
        "tools/current_runtime/device_value_v1/heptatorch_device_value.h")
    internal_includes = (
        None,
        '#include "heptatorch_dtype.h"\n',
        '#include "heptatorch_dtype_arguments.h"\n',
        '#include "../dtype_native_domain_v1/heptatorch_dtype_native.h"\n',
        '#include "../dtype_properties_v1/heptatorch_dtype_properties.h"\n')
    need(amalgamation["schema"] == "heptatorch.public-device-object.complete-header-amalgamation.v1"
         and len(amalgamation["ordered_original_headers"]) == 5
         and amalgamation["original_headers_modified"] is False
         and amalgamation["complete_original_declarations_and_constants_preserved"] is True
         and amalgamation["all_quoted_includes_eliminated"] is True
         and amalgamation["original_exports"] == 15 and amalgamation["current_exports"] == 16
         and amalgamation["actual_C11_and_CPP17_type_checks_required"] is True
         and all(amalgamation[key] is True for key in
                 ("whole_forward", "whole_position_inverse", "whole_global_inverse")),
         "five whole original headers and exactly the additive sixteen-export public ABI")
    fragments, header_inputs = [], []
    for number, (path, include, row) in enumerate(zip(
            header_paths, internal_includes, amalgamation["ordered_original_headers"])):
        original_header = read(ROOT / path, row["original"])
        need(row["path"] == path
             and row["complete_original_text"].encode("ascii") == original_header
             and all(row[key] is True for key in
                     ("complete_forward", "whole_position_inverse", "whole_global_inverse")),
             "entire fixed physical original header with both inverse obligations")
        expected_edits = [] if include is None else [dict(before=include,
            after="/* Amalgamated dependency: " + header_paths[number-1] + ". */\n", count=1)]
        need(row["edits"] == expected_edits,
             "only the one declared internal include is replaced in each dependent header")
        fragment = inverse(original_header, row["edits"])
        need(row["current"] == identity(fragment), "complete emitted original-header identity")
        fragments.append(("/* Complete frozen header: " + path + ". */\n").encode("ascii")
                         + fragment + b"\n")
        header_inputs.append(dict(path=path, original=identity(original_header),
            current=identity(fragment), edits=len(expected_edits),
            whole_forward=True, whole_position_inverse=True, whole_global_inverse=True))
    old_header_record = amalgamation["original_public_header"]
    old_header = old_header_record["complete_original_text"].encode("ascii")
    need(old_header_record["path"] == "tools/current_runtime/public_device_object_v1/heptatorch_public_device_object.h"
         and old_header_record["blob"] == "6bdccda523ba438b95e392bec9df84780fc4e4ae"
         and identity(old_header) == dict(bytes=992,
             sha256="c6b34911c740aa1524e31fce26038b220116ef9f14fea3f3f4fbcc5ca5bb7a4a")
         and {key:old_header_record[key] for key in ("bytes", "sha256")} == identity(old_header),
         "whole original additive public header before the self-contained repair")
    header_edits = [dict(before='#include "../device_value_v1/heptatorch_device_value.h"\n',
        after=b"".join(fragments).decode("ascii"), count=1)]
    need(amalgamation["edits"] == header_edits
         and inverse(old_header, header_edits) == header
         and amalgamation["current"] == identity(header)
         and not re.search(rb'^\s*#\s*include\s*"', header, re.M)
         and re.findall(rb"^\s*#\s*include\s*<([^>]+)>", header, re.M) == [b"stdint.h", b"stdint.h"],
         "one complete public header with only standard integer includes and exact whole inverses")
    declarations = re.findall(r"uint64_t (heptatorch_\w+)\(([^)]*)\);", header.decode("ascii"))
    need([name for name, _ in declarations] == list(contract["exports"])
         and all(len(parameters.split(",")) == contract["exports"][name]
                 and all(re.fullmatch(r"\s*uint64_t\s+[A-Za-z_]\w*\s*", parameter)
                         for parameter in parameters.split(","))
                 for name, parameters in declarations),
         "all fifteen original declarations and the additive declaration have exact u64 arities")
    header_admission = dict(schema="heptatorch.public-device-object.complete-header-source.v1",
        status="PASS_COMPLETE_SELF_CONTAINED_HEADER_SOURCE_INVERSES",
        current=identity(header), original_public_header=identity(old_header),
        original_headers=header_inputs, exports=contract["exports"],
        complete_original_constants_and_declarations_preserved=True,
        whole_forward=True, whole_position_inverse=True, whole_global_inverse=True,
        repository_local_includes=0, standard_includes=["stdint.h", "stdint.h"],
        actual_C11_and_CPP17_type_checks_required=True, C_CPP_compiled_here=False)
    proof_module = load(HERE / "proof.py", read(HERE / "proof.py"),
                        "registration_order_source_proof")
    model_proof = proof_module.prove(current, model, registration)
    controls = proof_module.controls(current, model, registration)
    need(len(controls) == 4 and all(row["rejected"] for row in controls),
         "four actual changed-source controls")
    for path in (Path(__file__), HERE / "proof.py"):
        raw = read(path)
        ast.parse(raw, filename=str(path))
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    read(HERE / "README.md")
    for path, expected in list(inputs.items()):
        read(path, expected)
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "source constructor imports no Torch")
    return current, dict(schema="heptatorch.public-device-object.source-proof.v1",
        status="PASS_COMPLETE_PUBLIC_DEVICE_OBJECT_SOURCE_ONLY",
        source=identity(current), current_functions=48, unchanged_original_functions=47,
        added_functions=1, exports=contract["exports"], original_source_proof=parent_proof,
        whole_original_source_inverse=whole, registration=registration,
        header_source_admission=header_admission,
        static_hia=facts, pure_source_model=model_proof, changed_source_controls=controls,
        inputs=inputs, HIA_compiled=False, HIA_executed=False,
        actual_Torch_reference_executed=False, whole_device_frontend_qualified=False,
        inherited_native_qualification_transferred=False, public_qualification="HOLD")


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
        need(output == output.resolve() and not output.exists(), "fresh canonical output")
        output.mkdir(parents=True)
        raw = (canonical(proof) + "\n").encode("ascii")
        (output / "aggregate.hepta").write_bytes(source)
        (output / "source-admission.json").write_bytes(raw)
        need((output / "aggregate.hepta").read_bytes() == source
             and (output / "source-admission.json").read_bytes() == raw,
             "both complete output artifacts read back")
    print(canonical(proof), flush=True)


if __name__ == "__main__":
    main()
