"""Bind the exact eleven-stage2537 image with every original build predicate."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_extensions_autograd_v3/admission.py"
ORIGINAL_SHA = "bf87548c47fb73661a9a51d11a4c5f340ed7ec9b49d5de10ec0544745b48e03e"
ORIGINAL_BODY_SHA = "845184fe24ca603738617595cfed285027d61ef4efa13cd95b2a2e8c48914841"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
NATIVE = "1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42"

_spec = importlib.util.spec_from_file_location("extensions2537_original_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive():
    wrapper = utility.read(ORIGINAL, ORIGINAL_SHA)
    spec = importlib.util.spec_from_file_location("extensions2537_complete_previous_admission", ORIGINAL)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    raw, preceding_proof = previous.derive()
    utility.need(utility.identity(raw)["sha256"] == ORIGINAL_BODY_SHA,
                 "entire frozen nine-stage admission body")
    edits = [
        (previous.SOURCE.encode(), SOURCE.encode(), 1, "whole selected final2537 HIA source"),
        (previous.NATIVE.encode(), NATIVE.encode(), 1, "whole selected final2537 linked ELF"),
        (b'          ("clone_autograd", "rankn_clone_composed_v1", 2506))',
         b'          ("clone_autograd", "rankn_clone_composed_v1", 2506),\n'
         b'          ("minmax", "rankn_minmax_v1", 2527),\n'
         b'          ("mixed_compare", "rankn_mixed_compare_v1", 2537))', 1,
         "all eleven complete source compositions and their original intermediate counts"),
        (b'CURRENT / "rankn_extensions_v4/build.py"))',
         b'CURRENT / "rankn_extensions_v4/build.py",\n'
         b'                  CURRENT / "rankn_extensions_v5/build.py", CURRENT / "rankn_extensions_v5/derive.py",\n'
         b'                  CURRENT / "rankn_extensions_v6/build.py", CURRENT / "rankn_extensions_v6/derive.py"))', 1,
         "whole successor and both complete predecessor builders in the producer census"),
        (b'heptatorch.rankn-extensions.build.v4', b'heptatorch.rankn-extensions.build.v6', 1,
         "actual eleven-stage cumulative build schema"),
        (b'top["functions"] == 2506', b'top["functions"] == 2537', 1,
         "actual selected final function count"),
        (b'len(final) == 2506 and len(added) == 92', b'len(final) == 2537 and len(added) == 123', 1,
         "complete original2414 population and all123 disjoint additions"),
        (b'native_reader.bind(directory / "native", 2506, "hiaextensions4")',
         b'native_reader.bind(directory / "native", 2537, "hiaextensions6")', 1,
         "all45 freshly built native objects for the actual cumulative image"),
        (b'"arg_reduce", "to_copy", "logical_reduce", "chained_layout", "clone_autograd",\n'
         b'        "partition", "native"',
         b'"arg_reduce", "to_copy", "logical_reduce", "chained_layout", "clone_autograd",\n'
         b'        "minmax", "mixed_compare", "partition", "native"', 1,
         "every process in the thirteen-step cumulative build order"),
        (b'return dict(functions=2506,', b'return dict(functions=2537,', 1,
         "actual candidate identity in the complete proof"),
        (b'all nine fresh inverse compositions', b'all eleven fresh inverse compositions', 1,
         "exact composition diagnostic"),
        (b'the exact nine composition stages', b'the exact eleven composition stages', 1,
         "exact original-body diagnostic"),
    ]
    for before, after in ((b'exact2506', b'exact2537'), (b'extensions2506', b'extensions2537'),
                          (b'integrated2506', b'integrated2537'), (b'linked2506', b'linked2537')):
        edits.append((before, after, raw.count(before), "explicit selected final2537 labels only"))
    body, proof = utility.edited(raw, edits, allowed_functions={"cold_reader", "source_paths", "bind"})
    proof.update(schema="heptatorch.extensions2537.whole-admission-inverse.v1",
                 preceding_complete_admission_inverse=preceding_proof,
                 original_admission_wrapper=utility.identity(wrapper),
                 original_admission_body_sha256=ORIGINAL_BODY_SHA,
                 source_sha256=SOURCE, native_sha256=NATIVE,
                 original_paired2414_reader_unchanged=True,
                 original_native_artifact_and_process_predicates_unchanged=True,
                 eleven_complete_source_compositions_reexecuted=True,
                 expected_added_functions=123, expected_changed_original_functions=16,
                 original_runtime_results_transferred=False)
    return body, proof


def module():
    body, proof = derive()
    inputs = (Path(__file__).resolve(), ORIGINAL, UTILITY,
              ROOT / "tests/rankn_extensions_autograd_v2/admission.py",
              ROOT / "tests/rankn_extensions_autograd_v1/admission.py")
    value = utility.module(body, Path(__file__).resolve(), "extensions2537_complete_original_admission",
                           dict(DERIVATION_INPUTS=inputs))
    return value, proof


def source_paths():
    value, unused = module()
    return value.source_paths()


def bind(binary, outer_build_report, source_sha256, native_sha256):
    value, proof = module()
    result = value.bind(binary, outer_build_report, source_sha256, native_sha256)
    utility.need(len(result["changed_original_functions"]) == 16
                 and len(result["added_functions"]) == 123
                 and len(result["source_inverse_stages"]) == 11,
                 "complete final delta to original2414 and all eleven stages")
    result["whole_admission_adapter_inverse"] = proof
    return result
