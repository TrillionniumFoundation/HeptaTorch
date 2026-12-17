"""Bind the exact twelve-stage 2544 image with every original build predicate."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_extensions_autograd_v4/admission.py"
ORIGINAL_SHA = "3aeacb5ad2cefa71e5d84e04d4acec466949dcaf4656186dfd62ab5f863b4080"
ORIGINAL_BODY_SHA = "a90c8a6436ad5df7bf930c2f766c6774fcf4004085a67d7a10eac1ba16bebdb8"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
SOURCE = "7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e"
NATIVE = "7ac28346edef60e064a6ededc3ecc3c9b4088d5590473dedb879b06eddce62b5"

_spec = importlib.util.spec_from_file_location("extensions2544_original_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive():
    wrapper = utility.read(ORIGINAL, ORIGINAL_SHA)
    spec = importlib.util.spec_from_file_location("extensions2544_complete_previous_admission", ORIGINAL)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    raw, preceding_proof = previous.derive()
    utility.need(utility.identity(raw)["sha256"] == ORIGINAL_BODY_SHA
                 and preceding_proof["complete_original_inverse"] is True,
                 "entire frozen eleven-stage admission body and its complete predecessor inverses")
    edits = [
        (previous.SOURCE.encode(), SOURCE.encode(), 1, "whole selected final2544 HIA source"),
        (previous.NATIVE.encode(), NATIVE.encode(), 1, "whole selected final2544 linked ELF"),
        (b'          ("mixed_compare", "rankn_mixed_compare_v1", 2537))',
         b'          ("mixed_compare", "rankn_mixed_compare_v1", 2537),\n'
         b'          ("logical_binary", "rankn_logical_binary_v1", 2544))', 1,
         "the twelfth complete source composition after every original intermediate count"),
        (b'CURRENT / "rankn_extensions_v6/build.py", CURRENT / "rankn_extensions_v6/derive.py"))',
         b'CURRENT / "rankn_extensions_v6/build.py", CURRENT / "rankn_extensions_v6/derive.py",\n'
         b'                  CURRENT / "rankn_extensions_v7/build.py", CURRENT / "rankn_extensions_v7/derive.py"))', 1,
         "whole successor builder and all complete predecessor builders in the producer census"),
        (b'heptatorch.rankn-extensions.build.v6', b'heptatorch.rankn-extensions.build.v7', 1,
         "actual twelve-stage cumulative build schema"),
        (b'top["functions"] == 2537', b'top["functions"] == 2544', 1,
         "actual selected final function count"),
        (b'len(final) == 2537 and len(added) == 123', b'len(final) == 2544 and len(added) == 130', 1,
         "complete original2414 population and all130 disjoint additions"),
        (b'native_reader.bind(directory / "native", 2537, "hiaextensions6")',
         b'native_reader.bind(directory / "native", 2544, "hiaextensions7")', 1,
         "all46 freshly built native objects for the actual cumulative image"),
        (b'and artifacts["units"] == top["units"] == 45',
         b'and artifacts["units"] == top["units"] == 46', 1,
         "actual46-unit native and outer receipt agreement"),
        (b'complete actual45-unit native build identity', b'complete actual46-unit native build identity', 1,
         "actual unit-count diagnostic"),
        (b'"minmax", "mixed_compare", "partition", "native"',
         b'"minmax", "mixed_compare", "logical_binary", "partition", "native"', 1,
         "every process in the fourteen-step cumulative build order"),
        (b'return dict(functions=2537,', b'return dict(functions=2544,', 1,
         "actual candidate identity in the complete proof"),
        (b'all eleven fresh inverse compositions', b'all twelve fresh inverse compositions', 1,
         "exact composition diagnostic"),
        (b'the exact eleven composition stages', b'the exact twelve composition stages', 1,
         "exact original-body diagnostic"),
        (b'b\'report["units_planned"] == 45\'', b'b\'report["units_planned"] == 46\'', 1,
         "only the derived native-reader receipt dimension changes"),
        (b"b'45-unit native build receipt'", b"b'46-unit native build receipt'", 1,
         "derived native-reader diagnostic"),
        (b"b'range(43)'", b"b'range(44)'", 1,
         "the44 current core units plus original rng03 and owners units"),
        (b'b\'len(report["processes"]) == 46\'', b'b\'len(report["processes"]) == 47\'', 1,
         "every one of46 actual compiler processes and the linker process"),
        (b'b\'struct.pack("<3Q", 45, 4, 0)\'', b'b\'struct.pack("<3Q", 46, 4, 0)\'', 1,
         "complete actual link request contains all46 original ordered objects"),
        (b"b'units=45'", b"b'units=46'", 1,
         "derived artifact-reader result dimension"),
        (b'only 45-unit counts and the pinned image16 linker',
         b'only 46-unit counts and the pinned image16 linker', 1,
         "explicit bounded native-reader inverse diagnostic"),
    ]
    for before, after in ((b'exact2537', b'exact2544'), (b'extensions2537', b'extensions2544'),
                          (b'integrated2537', b'integrated2544'), (b'linked2537', b'linked2544')):
        edits.append((before, after, raw.count(before), "explicit selected final2544 labels only"))
    body, proof = utility.edited(raw, edits, allowed_functions={"cold_reader", "source_paths", "bind"})
    utility.need(utility.read(ORIGINAL, ORIGINAL_SHA) == wrapper,
                 "complete previous admission wrapper unchanged during derivation")
    proof.update(schema="heptatorch.extensions2544.whole-admission-inverse.v1",
                 preceding_complete_admission_inverse=preceding_proof,
                 original_admission_wrapper=utility.identity(wrapper),
                 original_admission_body_sha256=ORIGINAL_BODY_SHA,
                 source_sha256=SOURCE, native_sha256=NATIVE,
                 original_paired2414_reader_unchanged=True,
                 original_native_artifact_and_process_predicates_unchanged=True,
                 complete_source_composition_stages=12,
                 expected_added_functions=130, expected_changed_original_functions=16,
                 expected_native_units=46, expected_native_processes=47,
                 expected_outer_stages_with_provided_parent=14,
                 original_runtime_results_transferred=False)
    return body, proof


def module():
    body, proof = derive()
    inputs = (Path(__file__).resolve(), ORIGINAL, UTILITY,
              ROOT / "tests/rankn_extensions_autograd_v3/admission.py",
              ROOT / "tests/rankn_extensions_autograd_v2/admission.py",
              ROOT / "tests/rankn_extensions_autograd_v1/admission.py")
    value = utility.module(body, Path(__file__).resolve(), "extensions2544_complete_original_admission",
                           dict(DERIVATION_INPUTS=inputs))
    return value, proof


def source_paths():
    value, unused = module()
    return value.source_paths()


def bind(binary, outer_build_report, source_sha256, native_sha256):
    value, proof = module()
    result = value.bind(binary, outer_build_report, source_sha256, native_sha256)
    utility.need(len(result["changed_original_functions"]) == 16
                 and len(result["added_functions"]) == 130
                 and len(result["source_inverse_stages"]) == 12
                 and result["complete_native_artifacts"]["units"] == 46,
                 "complete final delta to original2414, all twelve stages and all46 native units")
    result["whole_admission_adapter_inverse"] = proof
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--derive-only", action="store_true",
                        help="prove the complete old admission inverse without binding or executing a native image")
    parser.add_argument("--binary", type=Path, help="exact2544 native/heptatorch")
    parser.add_argument("--build-report", type=Path, help="exact2544 outer build.json")
    parser.add_argument("--output", type=Path, help="fresh JSON result path; otherwise write JSON to stdout")
    args = parser.parse_args()
    if args.derive_only:
        if args.binary is not None or args.build_report is not None:
            parser.error("--derive-only cannot be combined with --binary or --build-report")
        body, inverse = derive()
        value, second_inverse = module()
        utility.need(second_inverse == inverse, "deterministic entire admission derivation")
        unused_reader, native_inverse = value.cold_reader()
        result = dict(schema="heptatorch.extensions2544.admission-source-check.v1",
                      status="PASS_COMPLETE_ADMISSION_SOURCE_INVERSES_ONLY",
                      source_sha256=SOURCE, native_sha256=NATIVE,
                      derived_admission=utility.identity(body),
                      whole_admission_adapter_inverse=inverse,
                      native_reader_derivation=native_inverse,
                      source_composition_stages=[dict(name=label, package=package, functions=count)
                                                 for label, package, count in value.STAGES],
                      actual_build_inputs_rechecked=False, source_compositions_reexecuted=False,
                      native_executed=False, runtime_qualified=False,
                      full_pytorch_rewrite_complete=False)
    else:
        if args.binary is None or args.build_report is None:
            parser.error("provide --derive-only, or both --binary and --build-report")
        result = bind(args.binary, args.build_report, SOURCE, NATIVE)
    raw = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode()
    if args.output is None:
        print(raw.decode(), end="")
    else:
        with args.output.open("xb") as stream:
            stream.write(raw)


if __name__ == "__main__":
    main()
