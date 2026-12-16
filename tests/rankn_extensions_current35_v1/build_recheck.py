#!/usr/bin/env python3
"""Recheck actual 2434 source inversion and all 44 cold native units; run no target."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from rankn_extensions_current35_v1 import image

PARENT_SOURCE = "dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d"
PARENT_NATIVE = "2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2"
PARENT_READER_SHA = "82b3b5b5a7e65ac67710d7db71865c1fea1e8b9758711f0e30514ba9e99a0261"
COMPOSER_SHA = "9a14f24faa5c6f5a94302cfa7d997d071a5baf8e3c79e4165751c8608868d073"


def recheck(build_directory, repository, source_admission, parent_build_report):
    u = image.base
    need = u.need
    directory, repository, source_admission, parent_build_report = (
        Path(p).resolve(strict=True) for p in
        (build_directory, repository, source_admission, parent_build_report))
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        value = u.identity(u.read(path))
        need(expected is None or value == {k: expected[k] for k in ("bytes", "sha256")},
             "entire selected build input: " + str(path))
        need(inputs.setdefault(str(path), value) == value, "complete input remains unchanged")
        return value

    def load(path, name, expected):
        capture(path, dict(bytes=Path(path).stat().st_size, sha256=expected))
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        capture(path)
        return module

    parent_reader = load(repository / "tests/rankn_extensions_autograd_v1/admission.py",
                         "current35_exact2431_ancestry", PARENT_READER_SHA)
    parent_proof = parent_reader.bind(parent_build_report.parent / "native/heptatorch",
                                     parent_build_report, PARENT_SOURCE, PARENT_NATIVE)
    for population in (parent_proof["complete_admission_inputs"], parent_proof["source_files"],
                       parent_proof["original2414_build"]["complete_build_proof"]["inputs"]):
        for path, pin in population.items():
            capture(path, pin)
    for name, pin in parent_proof["complete_native_artifacts"]["artifacts"].items():
        capture(parent_build_report.parent / "native" / name, pin)
    for name in ("manifest.json", "build.json"):
        capture(parent_build_report.parent / "native" / name)

    capture(source_admission)
    declared = json.loads(u.read(source_admission))
    need(declared["status"] == "PASS_COMPLETE_SOURCE_INVERSE_AND_READONLY_CLOSURES"
         and declared["parent_source_sha256"] == PARENT_SOURCE
         and declared["source_sha256"] == image.SOURCE
         and declared["parent_functions"] == 2431 and declared["functions"] == image.FUNCTIONS
         and declared["complete_parent_inverse"] is True
         and declared["original_readonly_allowlists_unchanged"] is True,
         "entire explicit2431-to2434 source inverse and original read-only allowlists")
    for path, pin in declared["inputs"].items():
        capture(path, pin)
    parent_source = parent_build_report.parent / "aggregate.hepta"
    composer = load(repository / "tools/current_runtime/rankn_readonly_validation_v1/compose.py",
                    "current35_exact2434_recompose", COMPOSER_SHA)
    regenerated, inverse = composer.compose(parent_source, expected_parent_sha256=PARENT_SOURCE)
    need(inverse == declared and u.sha(regenerated) == image.SOURCE,
         "fresh complete source composition equals every original inverse field")
    capture(source_admission.parent / "aggregate.hepta")
    need(u.read(source_admission.parent / "aggregate.hepta") == regenerated,
         "whole actual composed source equals the fresh source inverse")

    artifact_reader, derivation = parent_reader.cold_reader()
    native = artifact_reader.bind(directory, image.FUNCTIONS, "readonly")
    need(native["source_sha256"] == image.SOURCE and native["native_sha256"] == image.IMAGE
         and native["units"] == image.UNITS, "actual new source and linked native2434 identities")
    for name, pin in native["artifacts"].items():
        capture(directory / name, pin)
    for name in ("build.json", "manifest.json"):
        capture(directory / name)
    built = json.loads(u.read(directory / "build.json"))
    for path, pin in built["inputs"].items():
        capture(path, pin)
    need(u.read(directory / "runtime.hepta") == regenerated,
         "every complete native source byte is the composed readonly2434 successor")
    for path in (Path(__file__).resolve(), HERE / "image.py", image.BASE):
        capture(path)
    for path, pin in tuple(inputs.items()):
        capture(path, pin)
    return dict(schema="heptatorch.readonly2434.complete-build-recheck.v1",
                status="PASS_COMPLETE_READONLY2434_BUILD_RECHECK",
                source_sha256=image.SOURCE, native_sha256=image.IMAGE,
                functions=image.FUNCTIONS, units=image.UNITS,
                build_directory=str(directory), single_candidate_build=True,
                candidate_paired_build_qualified=False, source_inverse_regenerated=True,
                complete_files_rechecked=len(inputs), inputs=inputs,
                native_artifacts=native, native_reader_derivation=derivation,
                source_inverse=inverse, original2431_ancestry=parent_proof,
                all_inputs_unchanged=True, native_executed=False, Torch_executed=False,
                full_pytorch_rewrite_complete=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("build-directory", "build-repository", "source-admission", "parent-build-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    image.base.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                    and sys.flags.dont_write_bytecode, "isolated original assertions enabled")
    result = recheck(a.build_directory, a.build_repository, a.source_admission, a.parent_build_report)
    with a.output.open("xb") as stream:
        stream.write(image.json_bytes(result))
    print(json.dumps({k: result[k] for k in ("status", "functions", "units", "complete_files_rechecked")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
