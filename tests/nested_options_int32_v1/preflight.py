#!/usr/bin/env python3
"""Parse the complete2360 entry set, replay source inverses, and check unchanged native imports."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OWN = [
    "tools/current_runtime/nested_options_int32_v1/compose.py",
    "tools/current_runtime/nested_options_int32_v1/derive.py",
    "tools/current_runtime/nested_options_int32_v1/build.py",
    "tests/nested_options_int32_v1/binding.py",
    "tests/nested_options_int32_v1/preflight.py"
]
SOURCES = [
    "tests/nested_options_int32_v1/binding.py",
    "tests/nested_options_int32_v1/preflight.py",
    "tests/nested_options_logical_v1/archive_controls.py",
    "tests/nested_options_logical_v1/binding.py",
    "tests/nested_options_logical_v1/preflight.py",
    "tools/current_runtime/dual_autograd_v1/compose.py",
    "tools/current_runtime/nested_options_int32_v1/build.py",
    "tools/current_runtime/nested_options_int32_v1/compose.py",
    "tools/current_runtime/nested_options_int32_v1/derive.py",
    "tools/current_runtime/nested_options_logical_v1/archive_check.py",
    "tools/current_runtime/nested_options_logical_v1/build.py",
    "tools/current_runtime/nested_options_logical_v1/compose.py",
    "tools/current_runtime/nested_options_logical_v1/derive.py",
    "tools/current_runtime/rankn_adview_common_v1/compose.py",
    "tools/current_runtime/rankn_roll_actual_v1/compose.py",
    "tools/current_runtime/rankn_int32_dataflow_v1/patch.py",
    "tools/current_runtime/rankn_int32_fill_v1/patch.py",
    "tools/current_runtime/rankn_triangle_autograd_v1/compose.py",
    "tools/current_runtime/rankn_triangle_indices_v1/compose.py",
    "tools/current_runtime/rankn_triidx32_v1/compose.py",
    "tools/current_runtime/triangle_captured_training_v1/compose.py",
    "tools/current_runtime/triangle_integrated_v1/compose.py",
    "tools/current_runtime/typed_autograd217_v1/generate217.py",
    "tools/current_runtime/typed_owned_sgd_v1/compose.py"
]
FIXED = {
    "tools/current_runtime/dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "tools/current_runtime/rankn_triangle_indices_v1/compose.py": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7",
    "tools/current_runtime/triangle_integrated_v1/compose.py": "4e4ab498b5854ea51460e286e755be688d085c29e0658e96874dd741382cab64",
    "tools/current_runtime/rankn_triangle_autograd_v1/compose.py": "8bd814701321017246e6c0d220c694d74b88ad4534bc3069ebf5ff91af466dde",
    "tools/current_runtime/rankn_adview_common_v1/compose.py": "058fc3ad248776f3e1ff44a72898d6e37022949ac6c8fd2ea57568af7542390f",
    "tools/current_runtime/typed_autograd217_v1/generate217.py": "1a6b9865135ff41c526df07b914cc25c14c67dfe004ac50e458213bd4d0a4c07",
    "tools/current_runtime/rankn_adview_common_v1/original1542/scalar_previous_dtype_audit.after.hepta": "cedf486c3dca7391691de75250b321af22469fe33ef473967a19f1b99196f77d",
    "tools/current_runtime/rankn_triidx32_v1/compose.py": "acb92e80f6bee6bb12fc43eece9b100d2c6e3bb5e6eeab16c2063edaacb0a8aa",
    "tools/current_runtime/rankn_triidx32_v1/kernels.hepta": "d4fc2d931ba14ec1c6e9ed33a6479ff06ce48822c24468a6878e1543260681bc",
    "tools/current_runtime/rankn_triidx32_v1/scoped.hepta": "d740a907524b6e501834d21850ff335bb20b73fb1a8c91b56d2ec3103efa65c2",
    "tools/current_runtime/rankn_triidx32_v1/command.hepta": "2da8299cc6a33b31791b8ed39ac56035e05695b398619bbf28902f6214cb09e9",
    "tools/current_runtime/rankn_triidx32_v1/source-edits.json": "3dc5fd1bba55ce991e30e72f444168914738a0af2fddd18e9d8515aeb0112048",
    "tools/current_runtime/nested_options_logical_v1/compose.py": "3a3205a4b6c2d7d4ee372878aaaa0c39e88eb5ad2842eb37c7668310c77116d9",
    "tools/current_runtime/rankn_triangle_indices_v1/kernels.hepta": "1cc5aa9c0b2cd106327d39f48ce406707a35e75b4e7d414525625d15eb5ce172",
    "tools/current_runtime/triangle_captured_training_v1/compose.py": "b448bd47c74490be4867fb9e25eebbabe0a60fa8b8f21136dbb08e41823ed89e",
    "tools/current_runtime/typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "tools/current_runtime/rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "tools/current_runtime/nested_options_logical_v1/derive.py": "09dce19cca5abd11de96470db576b9f7af130704c7b3171d1e20d0a4459538b8",
    "tools/current_runtime/nested_options_logical_v1/build.py": "9bf1d93088077d8b9fa7c0a7abe4a189d352b95179b921bb718a5da71160952f",
    "tests/nested_options_logical_v1/binding.py": "05d74b99875a852e2a78486fbd3e7ffbc46529a870ebaad52826ef570c8ef80d",
    "tests/nested_options_logical_v1/preflight.py": "9a61e732e19fe29eab6f3308f4648a0135141f599ec20d65b1dde5d7023d3370",
    "tools/current_runtime/nested_options_logical_v1/archive_check.py": "7d40f61924b2963d7e0fe9a0f0ecbf2f94c72ec1b1be44ff1b4a4f25f2c6a8e8",
    "tests/nested_options_logical_v1/archive_controls.py": "002404bc50af2ff18b746231b5918bb97f200d4869af6d138f864a5971523154",
    "tools/current_runtime/nested_options_int32_v1/compose.py": "03fa81c17018a678b9f4b744b2a52c9fbeeb91911ab9c3bf106356e815985a50",
    "tools/current_runtime/nested_options_int32_v1/derive.py": "5c486e72cfe7243ea5fa60ce49121dd38b707fc83cbd3d69132383dc68b09a2a",
    "tools/current_runtime/nested_options_int32_v1/build.py": "3af7a21363326302c05b668109a8f512f8e5669d48de80463c9c522332fb8e3a",
    "tests/nested_options_int32_v1/binding.py": "a6abaddeb4b238ffcbf0982007cbd05b3e93c4e74c4f706e601d9039c0953214",
    "tools/current_runtime/rankn_int32_dataflow_v1/patch.py": "f1fcf96e750e1915ff3b8798993b3b0d200fd4fb850bdbf6ae1d41ddf67e0f41",
    "tools/current_runtime/rankn_int32_dataflow_v1/kernels.hepta": "5c56680f4b297cbcdd004bf5cc000efc5ec93b9cf0751cecdf027b31635ee7de",
    "tools/current_runtime/rankn_int32_dataflow_v1/source-edits.json": "d3ccc8bbc06a0d9ac4bb3c78d9c4566f9894080be9717d69634a0302f917198d",
    "tools/current_runtime/rankn_int32_fill_v1/patch.py": "3b86779f15add46a00bce29b17c266de6e630c3c01aabbdf070d6e62dbe22860",
    "tools/current_runtime/rankn_int32_fill_v1/source-edits.json": "59ab198617f407a6dddd16c0c5514de62ccf76f7eb794951683b9a79b06dcf5b",
    "tools/current_runtime/rankn_int32_fill_v1/index-admit.hepta": "95e5145b7579309cfe8d0d3c1a0004f5c49ca061a4d35c2e705aba55d1eccd5e",
    "tools/current_runtime/rankn_int32_fill_v1/legacy-views-admit.hepta": "dd450b5b3d3d033d9b2c9d79d2ec2dc2d65a92b446cf2957593209a60064e175"
}


def need(ok, reason):
    if not ok:
        raise ValueError("Int32 preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated source preflight with assertions")
    records = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "entire exact static input: " + str(path))
        need(str(path) not in records or records[str(path)] == fact, "unchanged repeated static input")
        records[str(path)] = fact
        return raw
    parent = json.loads(capture(args.parent_report))
    need(parent["status"] == "PASS_COMPLETE_SOURCE_AST_AND_INVERSES"
         and parent["python_source_count"] == 68
         and not parent["compiler_executed"] and not parent["native_executed"]
         and not parent["actual_Torch_executed"] and not parent["runtime_qualified"],
         "entire original68-source receiving preflight, all inverses and archive controls")
    for path, fact in parent["python_sources"].items():
        capture(path, fact)
    actual = {str(p.relative_to(ROOT)) for folder in
              (ROOT / "tools/current_runtime/nested_options_int32_v1", HERE)
              for p in folder.glob("*.py")}
    need(actual == set(OWN) and len(actual) == 5, "entire five-file new Python entry inventory")
    need(len(SOURCES) == 24 and len(set(SOURCES)) == len(SOURCES),
         "fixed full producer and checker Python census")
    for path, pin in FIXED.items():
        capture(ROOT / path, dict(sha256=pin))
    for relative in SOURCES:
        ast.parse(capture(ROOT / relative), filename=relative)
    composer = load(ROOT / "tools/current_runtime/nested_options_int32_v1/compose.py",
                    "int32_exact_source_preflight")
    primitives = load(ROOT / "tools/current_runtime/dual_autograd_v1/compose.py",
                      "int32_fixed_hia_source_preflight")
    ledger, original, audit, added, kernels, scoped, router = composer.static_sources(capture, primitives)
    need(len(ledger["hooks"]) == 8 and len(original["files"]) == 9 and len(added) == 11,
         "all exact receiving hooks and native import populations")
    checker = load(ROOT / "tools/current_runtime/typed_owned_sgd_v1/compose.py",
                   "int32_fixed_native_ssa_preflight")
    for name, body in {**added, "command": router}.items():
        checker.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "whole native callable argument bound")
    count_closures = {}
    for name in composer.COUNTS:
        closure = primitives.closure(added, name)
        need(set(closure["functions"]) <= set(composer.COUNTS) and closure["external"] == ["terror"],
             "exact original internal count closure; receiving terror is bound during full composition")
        count_closures[name] = closure
    typed_original = primitives.rename(added[composer.SCOPED[0]], composer.SCOPED[0], "typed_descriptor")
    need(identity(typed_original) == ledger["hooks"]["typed_descriptor"]["original"],
         "whole original typed constructor retained under the private declaration")
    dataflow = load(ROOT / "tools/current_runtime/rankn_int32_dataflow_v1/patch.py",
                    "int32_complete_four_function_dataflow_preflight")
    dataflow_proof = dataflow.check_sources()
    need(dataflow_proof["status"] == "PASS_FOUR_INT32_DATAFLOW_SOURCE_BODIES_AND_EXACT_INVERSES"
         and len(dataflow_proof["cases"]) == 4
         and sum(row["edits"] for row in dataflow_proof["cases"]) == 5
         and dataflow_proof["complete_receiving_parent_not_yet_composed"]
         and not dataflow_proof["native_execution"]
         and not dataflow_proof["actual_reference_execution"]
         and not dataflow_proof["runtime_qualified"],
         "four entire dataflow bodies and exact original inverses remain source-only")
    for path, fact in dataflow_proof["inputs"].items():
        capture(path, fact)
    fill = load(ROOT / "tools/current_runtime/rankn_int32_fill_v1/patch.py",
                "int32_complete_scoped_fill_source_preflight")
    fill_proof = fill.check_sources()
    need(fill_proof["status"] == "PASS_COMPLETE_INT32_FILL_STATIC_POLICY_INVERSES"
         and fill_proof["full_private_fixed_policy_inverses"] == 2
         and fill_proof["whole_existing_fill_function_inverse"]
         and fill_proof["existing_Int32_scalar_word_policy_unchanged"]
         and fill_proof["current_receiving_policy_must_be_copied_from_full_parent"]
         and fill_proof["parent_reconstructed_by_this_patch"] is False
         and fill_proof["native_executed"] is fill_proof["runtime_qualified"] is False,
         "all fixed private fill policy inverses and unchanged scalar admission remain source-only")
    for path, fact in fill_proof["inputs"].items():
        capture(path, fact)
    need(composer.FUNCTIONS == 2360 and composer.INTERMEDIATE_FUNCTIONS == 2357,
         "explicit complete2357 intermediate and final2360 source populations")
    audit_edit = ledger["hooks"]["scalar_previous_dtype_audit"]["edits"]
    failures = 0
    before, after = audit_edit[0]["before"].encode(), audit_edit[0]["after"].encode()
    for malformed in (audit["receiving"].replace(before, b"", 1),
                      audit["receiving"] + before, audit["receiving"] + after):
        try:
            composer.apply(malformed, audit_edit)
        except ValueError:
            failures += 1
        else:
            raise AssertionError("ambiguous, absent or already-present source context accepted")
    need(failures == 3, "all missing/duplicate/already-present exact-hook controls reject")
    builder = load(ROOT / "tools/current_runtime/nested_options_int32_v1/derive.py",
                   "int32_complete_builder_source_preflight")
    body, builder_proof = builder.derive()
    need(builder_proof["complete_original_source_inverse"], "entire inherited cold-builder inverse")
    ast.parse(body, filename="whole-derived2360-cold-driver")
    binding = load(HERE / "binding.py", "int32_complete_binding_source_preflight")
    need(binding.BINDING_DERIVATION["complete_original_source_inverse"],
         "entire inherited artifact and source reader inverse")
    ast.parse(binding._derived, filename="whole-derived2360-cold-binding")
    need(binding.PROFILES == {"nestedint32_2360": {"functions": 2360, "prefix": "hianestedint32"}},
         "one explicit complete successor cold profile")
    for path, fact in records.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete static producers unchanged")
    report = dict(schema="heptatorch.nested-options-int32.preflight.v1",
        status="PASS_COMPLETE_SOURCE_AST_AND_INVERSES",
        own_python_source_count=5, explicit_python_source_count=len(SOURCES),
        original_receiving_python_source_count=68,
        original_receiving_preflight=identity(Path(args.parent_report).read_bytes()),
        complete_inputs=records, whole_builder_derivation=builder_proof,
        whole_binding_derivation=binding.BINDING_DERIVATION,
        exact_receiving_hook_count=8, original_standalone_hook_count=9,
        unchanged_native_kernel_count=4, unchanged_scoped_constructor_count=2,
        unchanged_scoped_publication_count=3, complete_dataflow_source_preflight=dataflow_proof,
        complete_fill_source_preflight=fill_proof, native_fill_changed_functions=1,
        native_fill_private_functions=3, complete_prior2357_dataflow_layer_required=True,
        unchanged_internal_count_function_count=2,
        complete_internal_count_closures=count_closures,
        complete_audit_provenance_and_declaration_only_equivalence=True,
        literal_hook_negative_controls=failures,
        source_only=True, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "own_python_source_count", "explicit_python_source_count",
         "literal_hook_negative_controls")}, sort_keys=True))


if __name__ == "__main__":
    main()
