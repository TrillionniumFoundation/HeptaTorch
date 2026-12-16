#!/usr/bin/env python3
"""Recheck all six 2455 source stages, original 2414 ancestry and 44 cold units."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from rankn_extensions_current35_v2 import image

READER_SHA = "40415f0549655415e63644cc5b1cc4b9ac03c07c2a646b80f9e2885c5cda0e12"
READONLY_SOURCE = "62c8903386813319231f6ac742eb2e07524c7203c253312d73d870b5eb1a9da9"


def recheck(build_directory, repository, source_admission, build_report):
    u = image.base
    directory, repository, source_admission, build_report = (
        Path(p).resolve(strict=True) for p in
        (build_directory, repository, source_admission, build_report))
    u.need(directory == build_report.parent / "native"
           and source_admission == build_report.parent / "readonly_validation/source-admission.json",
           "one explicit complete 2455 build and its actual read-only source stage")
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        value = u.identity(u.read(path))
        u.need(expected is None or value == {k: expected[k] for k in ("bytes", "sha256")},
               "entire selected build input: " + str(path))
        u.need(inputs.setdefault(str(path), value) == value,
               "complete input remains unchanged")
        return value

    path = repository / "tests/rankn_extensions_autograd_v2/admission.py"
    capture(path, dict(bytes=path.stat().st_size, sha256=READER_SHA))
    spec = importlib.util.spec_from_file_location("current35_exact2455_complete_admission", path)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    proof = reader.bind(directory / "heptatorch", build_report, image.SOURCE, image.IMAGE)
    u.need(proof["functions"] == image.FUNCTIONS
           and proof["source_sha256"] == image.SOURCE and proof["native_sha256"] == image.IMAGE
           and proof["complete_parent_inverse"] is True
           and len(proof["added_functions"]) == 41
           and len(proof["changed_original_functions"]) == 9
           and len(proof["source_inverse_stages"]) == 6,
           "actual final image and every original-to-final source delta")
    for population in (proof["complete_admission_inputs"], proof["source_files"],
                       proof["original2414_build"]["complete_build_proof"]["inputs"]):
        for path, pin in population.items():
            capture(path, pin)
    native = proof["complete_native_artifacts"]
    u.need(native["source_sha256"] == image.SOURCE and native["native_sha256"] == image.IMAGE
           and native["functions"] == image.FUNCTIONS and native["units"] == image.UNITS,
           "all freshly compiled native units belong to the exact selected candidate")
    for name, pin in native["artifacts"].items():
        capture(directory / name, pin)
    for name in ("build.json", "manifest.json"):
        capture(directory / name)
    built = json.loads(u.read(directory / "build.json"))
    for path, pin in built["inputs"].items():
        capture(path, pin)
    capture(build_report)
    capture(source_admission)
    readonly = json.loads(u.read(source_admission))
    u.need(readonly["status"] == "PASS_COMPLETE_SOURCE_INVERSE_AND_READONLY_CLOSURES"
           and readonly["source_sha256"] == READONLY_SOURCE and readonly["functions"] == 2434
           and readonly["complete_parent_inverse"] is True
           and readonly["original_readonly_allowlists_unchanged"] is True,
           "the complete read-only repair remains an explicit unchanged intermediate stage")
    u.need(u.read(directory / "runtime.hepta", image.SOURCE)
           == u.read(build_report.parent / "aggregate.hepta", image.SOURCE),
           "all actual native source bytes equal the complete six-stage source")
    for path in (Path(__file__).resolve(), HERE / "image.py", HERE / "derive.py", image.BASE):
        capture(path)
    for path, pin in tuple(inputs.items()):
        capture(path, pin)
    return dict(schema="heptatorch.extensions2455.complete-build-recheck.v1",
                status="PASS_COMPLETE_EXTENSIONS2455_BUILD_RECHECK",
                source_sha256=image.SOURCE, native_sha256=image.IMAGE,
                functions=image.FUNCTIONS, units=image.UNITS,
                build_directory=str(directory), single_candidate_build=True,
                candidate_paired_build_qualified=False, source_inverse_regenerated=True,
                complete_files_rechecked=len(inputs), inputs=inputs,
                native_artifacts=native, native_reader_derivation=proof["native_reader_derivation"],
                source_inverse=proof["source_inverse_stages"], original2455_build=proof,
                all_inputs_unchanged=True, native_executed=False, Torch_executed=False,
                full_pytorch_rewrite_complete=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("build-directory", "build-repository", "source-admission", "build-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    image.base.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                    and sys.flags.dont_write_bytecode, "isolated original assertions enabled")
    result = recheck(a.build_directory, a.build_repository, a.source_admission, a.build_report)
    with a.output.open("xb") as stream:
        stream.write(image.json_bytes(result))
    print(json.dumps({k: result[k] for k in ("status", "functions", "units", "complete_files_rechecked")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
