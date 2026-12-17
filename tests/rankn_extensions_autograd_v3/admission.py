"""Bind the exact nine-stage 2506 image using every original build predicate."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_extensions_autograd_v2/admission.py"
ORIGINAL_SHA = "40415f0549655415e63644cc5b1cc4b9ac03c07c2a646b80f9e2885c5cda0e12"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
NATIVE = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"

_spec = importlib.util.spec_from_file_location("extensions2506_original_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive():
    utility.read(ORIGINAL, ORIGINAL_SHA)
    spec = importlib.util.spec_from_file_location("extensions2506_complete_previous_admission", ORIGINAL)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    raw, preceding_proof = previous.derive()
    edits = [
        (previous.SOURCE.encode(), SOURCE.encode(), 1, "whole selected final2506 HIA source"),
        (previous.NATIVE.encode(), NATIVE.encode(), 1, "whole selected final2506 linked ELF"),
        (b'          ("to_copy", "rankn_to_copy_v1", 2455))',
         b'          ("to_copy", "rankn_to_copy_v1", 2455),\n'
         b'          ("logical_reduce", "rankn_logical_reduce_v1", 2462),\n'
         b'          ("chained_layout", "rankn_layout_protocol_v2", 2484),\n'
         b'          ("clone_autograd", "rankn_clone_composed_v1", 2506))', 1,
         "all nine complete source compositions with actual intermediate function counts"),
        (b'CURRENT / "rankn_extensions_v2/build.py"', b'CURRENT / "rankn_extensions_v4/build.py"', 1,
         "actual nine-stage cumulative builder"),
        (b'    paths.update(DERIVATION_INPUTS)\n',
         b'    for package in ("rankn_strided_chained_layout_v1", "rankn_clone_autograd_v1"):\n'
         b'        paths.update(path for path in (CURRENT / package).rglob("*")\n'
         b'                     if path.is_file() and path.suffix in (".py", ".hepta", ".json"))\n'
         b'    paths.update((ROOT / "tests/rankn_extensions_current35_v1/closure.py",\n'
         b'                  ROOT / "tests/triangle_write_views_current35_v1/contract.py"))\n'
         b'    paths.update(DERIVATION_INPUTS)\n', 1,
         "complete transitive historical layout and clone producers before and after admission"),
        (b'heptatorch.rankn-extensions.build.v2', b'heptatorch.rankn-extensions.build.v4', 1,
         "actual whole build receipt schema"),
        (b'top["functions"] == 2455', b'top["functions"] == 2506', 1,
         "actual final function count"),
        (b'        expected_source, regenerated = composer.compose(source, expected_parent_sha256=previous_sha)',
         b'        if label == "chained_layout":\n'
         b'            expected_source, regenerated = composer.compose(\n'
         b'                source, parent, expected_parent_sha256=previous_sha)\n'
         b'        elif label == "clone_autograd":\n'
         b'            expected_source, regenerated = composer.compose(\n'
         b'                source, directory / "to_copy/aggregate.hepta",\n'
         b'                directory / "logical_reduce/aggregate.hepta", parent,\n'
         b'                expected_parent_sha256=previous_sha)\n'
         b'        else:\n'
         b'            expected_source, regenerated = composer.compose(source, expected_parent_sha256=previous_sha)', 1,
         "reexecute the unchanged complete layout and clone composers with their actual historical inputs"),
        (b'len(final) == 2455 and len(added) == 41', b'len(final) == 2506 and len(added) == 92', 1,
         "every final body and exactly92 disjoint added functions"),
        (b'native_reader.bind(directory / "native", 2455, "hiaextensions2")',
         b'native_reader.bind(directory / "native", 2506, "hiaextensions4")', 1,
         "the exact45 fresh objects and original process predicates"),
        (b'artifacts["units"] == top["units"] == 44', b'artifacts["units"] == top["units"] == 45', 1,
         "all native and outer unit counts must agree"),
        (b'"arg_reduce", "to_copy", "partition", "native"',
         b'"arg_reduce", "to_copy", "logical_reduce", "chained_layout", "clone_autograd",\n'
         b'        "partition", "native"', 1,
         "every completed process in the declared eleven-step build order"),
        (b'return dict(functions=2455,', b'return dict(functions=2506,', 1,
         "actual candidate identity in the resulting full proof"),
        (b'all three fresh inverse compositions', b'all nine fresh inverse compositions', 1,
         "exact composition diagnostic"),
        (b'the exact three extension sites', b'the exact nine composition stages', 1,
         "exact original-body delta diagnostic"),
        (b'complete actual44-unit native build identity', b'complete actual45-unit native build identity', 1,
         "actual native unit diagnostic"),
    ]
    # Change only the derived side of the complete original cold-reader inverse.
    for before, after, count in (
        (b'b\'report["units_planned"] == 44\'', b'b\'report["units_planned"] == 45\'', 1),
        (b"b'44-unit native build receipt'", b"b'45-unit native build receipt'", 1),
        (b"b'range(42)'", b"b'range(43)'", 1),
        (b'b\'len(report["processes"]) == 45\'', b'b\'len(report["processes"]) == 46\'', 1),
        (b'b\'struct.pack("<3Q", 44, 4, 0)\'', b'b\'struct.pack("<3Q", 45, 4, 0)\'', 1),
        (b"b'units=44'", b"b'units=45'", 1),
        (b'only 44-unit counts and the pinned image16 linker',
         b'only 45-unit counts and the pinned image16 linker', 1),
    ):
        edits.append((before, after, count, "complete original artifact reader with the actual45-unit dimension"))
    for before, after in ((b'exact2455', b'exact2506'), (b'extensions2455', b'extensions2506'),
                          (b'integrated2455', b'integrated2506'), (b'linked2455', b'linked2506')):
        edits.append((before, after, raw.count(before), "explicit2506 profile labels only"))
    body, proof = utility.edited(raw, edits, allowed_functions={"cold_reader", "source_paths", "bind"})
    proof.update(schema="heptatorch.extensions2506.whole-admission-inverse.v1",
                 preceding_complete_admission_inverse=preceding_proof,
                 original_admission_wrapper=utility.identity(utility.read(ORIGINAL, ORIGINAL_SHA)),
                 source_sha256=SOURCE, native_sha256=NATIVE,
                 original_paired2414_reader_unchanged=True,
                 original_native_artifact_and_process_predicates_unchanged=True,
                 nine_complete_source_compositions_reexecuted=True,
                 expected_added_functions=92, expected_changed_original_functions=16,
                 original_runtime_results_transferred=False)
    return body, proof


def module():
    body, proof = derive()
    value = utility.module(body, Path(__file__).resolve(), "extensions2506_complete_original_admission",
                           dict(DERIVATION_INPUTS=(Path(__file__).resolve(), ORIGINAL, UTILITY,
                                ROOT / "tests/rankn_extensions_autograd_v1/admission.py")))
    return value, proof


def source_paths():
    value, unused = module()
    return value.source_paths()


def bind(binary, outer_build_report, source_sha256, native_sha256):
    value, proof = module()
    result = value.bind(binary, outer_build_report, source_sha256, native_sha256)
    utility.need(len(result["changed_original_functions"]) == 16
                 and len(result["added_functions"]) == 92
                 and len(result["source_inverse_stages"]) == 9,
                 "exact complete final delta to original2414 and all nine stages")
    result["whole_admission_adapter_inverse"] = proof
    return result
