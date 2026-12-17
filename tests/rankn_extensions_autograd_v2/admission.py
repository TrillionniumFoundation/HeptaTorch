"""Derive the complete original admission for the exact six-stage 2455 image."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_extensions_autograd_v1/admission.py"
ORIGINAL_SHA = "82b3b5b5a7e65ac67710d7db71865c1fea1e8b9758711f0e30514ba9e99a0261"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"
NATIVE = "f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb"

_spec = importlib.util.spec_from_file_location("extensions2455_original_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive():
    raw = utility.read(ORIGINAL, ORIGINAL_SHA)
    old_stages = b'''STAGES = (("rounding", "rankn_rounding_v1", 2418),
          ("join_promotion", "rankn_join_promotion_v1", 2430),
          ("legacy_f64_rounding", "f64_rounding_nan_v1", 2431))'''
    new_stages = b'''STAGES = (("rounding", "rankn_rounding_v1", 2418),
          ("join_promotion", "rankn_join_promotion_v1", 2430),
          ("legacy_f64_rounding", "f64_rounding_nan_v1", 2431),
          ("readonly_validation", "rankn_readonly_validation_v1", 2434),
          ("arg_reduce", "rankn_arg_reduce_v1", 2444),
          ("to_copy", "rankn_to_copy_v1", 2455))'''
    edits = [
        (b"dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d", SOURCE.encode(), 1,
         "whole exact final2455 HIA source"),
        (b"2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2", NATIVE.encode(), 1,
         "whole exact final2455 linked ELF"),
        (old_stages, new_stages, 1, "all six complete source inverses and exact intermediate counts"),
        (b'CURRENT / "rankn_extensions_v1/build.py"', b'CURRENT / "rankn_extensions_v2/build.py"', 1,
         "actual six-stage build producer"),
        (b'(CURRENT / package).iterdir()', b'(CURRENT / package).rglob("*")', 1,
         "all authored nested sources in the additional packages"),
        (b'    return sorted(paths)\n',
         b'    paths.update(DERIVATION_INPUTS)\n'
         b'    paths.add(ROOT / "tests/common2019_original35_v1/source-contract.json")\n'
         b'    return sorted(paths)\n', 1, "whole original admission, utility and readonly contract"),
        (b'heptatorch.rankn-extensions.build.v1', b'heptatorch.rankn-extensions.build.v2', 1,
         "actual cumulative-build schema"),
        (b'top["functions"] == 2431', b'top["functions"] == 2455', 1, "actual final function census"),
        (b'and isinstance(top["legacy_f64_rounding"], dict)',
         b'and top["requested_features"] == [row[0] for row in STAGES]\n'
         b'         and isinstance(top["legacy_f64_rounding"], dict)', 1,
         "all six actual requested stages must be explicit"),
        (b'admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"',
         b'admission["status"] == ("PASS_COMPLETE_SOURCE_INVERSE_AND_READONLY_CLOSURES"\n'
         b'                 if label == "readonly_validation" else "PASS_COMPLETE_SOURCE_INVERSE")', 1,
         "readonly stage additionally requires the original closure predicate"),
        (b'len(final) == 2431 and len(added) == 17', b'len(final) == 2455 and len(added) == 41', 1,
         "complete final source and exactly41 distinct additions"),
        (b'native_reader.bind(directory / "native", 2431, "hiaextensions")',
         b'native_reader.bind(directory / "native", 2455, "hiaextensions2")', 1,
         "actual44 native units with every original artifact/process predicate"),
        (b'"rounding", "join_promotion", "legacy_f64_rounding", "partition", "native"',
         b'"rounding", "join_promotion", "legacy_f64_rounding", "readonly_validation",\n'
         b'        "arg_reduce", "to_copy", "partition", "native"', 1,
         "complete declared eight-process outer build sequence"),
        (b'return dict(functions=2431,', b'return dict(functions=2455,', 1,
         "actual selected candidate identity"),
    ]
    for before, after in ((b'exact2431', b'exact2455'), (b'extensions2431', b'extensions2455'),
                          (b'integrated2431', b'integrated2455'), (b'linked2431', b'linked2455')):
        edits.append((before, after, raw.count(before), "actual2455 diagnostic and module labels"))
    body, proof = utility.edited(raw, edits, allowed_functions={"cold_reader", "source_paths", "bind"})
    proof.update(schema="heptatorch.extensions2455.whole-admission-inverse.v1",
                 source_sha256=SOURCE, native_sha256=NATIVE,
                 original_paired2414_reader_unchanged=True,
                 original_native_artifact_and_process_predicates_unchanged=True,
                 six_complete_source_compositions_reexecuted=True,
                 expected_added_functions=41, expected_changed_original_functions=9,
                 original_runtime_results_transferred=False)
    return body, proof


def module():
    body, proof = derive()
    value = utility.module(body, Path(__file__).resolve(), "extensions2455_complete_original_admission",
                           dict(DERIVATION_INPUTS=(Path(__file__).resolve(), ORIGINAL, UTILITY)))
    return value, proof


def source_paths():
    value, unused = module()
    return value.source_paths()


def bind(binary, outer_build_report, source_sha256, native_sha256):
    value, proof = module()
    result = value.bind(binary, outer_build_report, source_sha256, native_sha256)
    utility.need(len(result["changed_original_functions"]) == 9
                 and len(result["added_functions"]) == 41, "exact complete final delta to original2414")
    result["whole_admission_adapter_inverse"] = proof
    return result
