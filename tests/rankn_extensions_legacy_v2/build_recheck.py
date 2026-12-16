#!/usr/bin/env python3
"""Recheck the complete eleven-stage2537 source, native products and ancestry."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_extensions_current35_v2/build_recheck.py"
ORIGINAL_SHA = "8266dad729356c46932178706173a777c9346b389e06366f204ad4ff996166a6"
UTILITY = ROOT / "tests/triangle_integrated_original35_v1/admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
ADMISSION_SHA = "3aeacb5ad2cefa71e5d84e04d4acec466949dcaf4656186dfd62ab5f863b4080"

_spec = importlib.util.spec_from_file_location("legacy2537_recheck_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive():
    raw = utility.read(ORIGINAL, ORIGINAL_SHA)
    edits = [
        (b"rankn_extensions_current35_v2", b"rankn_extensions_legacy_v2", 1,
         "the separate exact2537 legacy identity profile"),
        (b"rankn_extensions_autograd_v2", b"rankn_extensions_autograd_v4", 1,
         "the complete eleven-stage source and native admission"),
        (b"40415f0549655415e63644cc5b1cc4b9ac03c07c2a646b80f9e2885c5cda0e12",
         ADMISSION_SHA.encode(), 1, "pin every byte of the frozen exact2537 reader"),
        (b"2455", b"2537", raw.count(b"2455"), "actual candidate labels and identity"),
        (b"all six 2537 source stages, original 2414 ancestry and 44 cold units",
         b"all eleven 2537 source stages, original 2414 ancestry and 45 cold units", 1,
         "the complete actual source and cold native unit dimensions"),
        (b'len(proof["added_functions"]) == 41', b'len(proof["added_functions"]) == 123', 1,
         "all123 disjoint native additions to the unchanged2414 ancestor"),
        (b'len(proof["changed_original_functions"]) == 9',
         b'len(proof["changed_original_functions"]) == 16', 1,
         "all16 explicitly inverted original function changes"),
        (b'len(proof["source_inverse_stages"]) == 6',
         b'len(proof["source_inverse_stages"]) == 11', 1,
         "all eleven independently regenerated complete source inverses"),
        (b"six-stage", b"eleven-stage", raw.count(b"six-stage"), "actual source diagnostic"),
        (b'    for path in (Path(__file__).resolve(), HERE / "image.py", HERE / "derive.py", image.BASE):',
         b'    for path in (Path(__file__).resolve(), HERE / "image.py", HERE / "derive.py",\n'
         b'                 image.BASE_PATH, RECHECK_ORIGINAL, RECHECK_UTILITY):', 1,
         "retain the current and entire original build-recheck producers"),
        (b'                all_inputs_unchanged=True, native_executed=False, Torch_executed=False,',
         b'                whole_build_rechecker_inverse=WHOLE_RECHECKER_INVERSE,\n'
         b'                all_inputs_unchanged=True, native_executed=False, Torch_executed=False,', 1,
         "retain the complete original build-reader inverse in every fresh result"),
    ]
    body, proof = utility.edited(raw, edits, allowed_functions={"recheck"})
    proof.update(schema="heptatorch.extensions2537.legacy-build-reader-inverse.v2",
                 original_file=str(ORIGINAL), original_native_and_ancestry_predicates_unchanged=True,
                 original_numeric_or_owner_predicates_modified=False,
                 candidate_build_paired=False, inherited_result_transferred=False)
    return body, proof


def recheck(build_directory, repository, source_admission, build_report):
    body, inverse = derive()
    reader = utility.module(body, Path(__file__).resolve(), "legacy2537_complete_build_reader",
                            dict(RECHECK_ORIGINAL=ORIGINAL, RECHECK_UTILITY=UTILITY,
                                 WHOLE_RECHECKER_INVERSE=inverse))
    return reader.recheck(build_directory, repository, source_admission, build_report)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(HERE))
    import image
    utility.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                 and sys.flags.dont_write_bytecode, "isolated original assertions enabled")
    utility.need((args.source_sha256, args.native_sha256) == (image.SOURCE, image.IMAGE),
                 "one explicit complete2537 source and ELF")
    outer = args.build_report.resolve(strict=True)
    proof = recheck(outer.parent / "native", ROOT,
                    outer.parent / "readonly_validation/source-admission.json", outer)
    with args.output.open("xb") as stream:
        stream.write(image.json_bytes(proof))
    print({key: proof[key] for key in ("status", "functions", "units", "complete_files_rechecked")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
