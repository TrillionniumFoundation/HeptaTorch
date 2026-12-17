#!/usr/bin/env python3
"""Fresh original35, all exact Owner and copied controls on exact2350 under full custody."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from triangle_write_views_current35_v1 import adapter


def dump(path, value):
    path.write_bytes(adapter.image.json_bytes(value))


def pin(path):
    path = Path(path).resolve(strict=True)
    return dict(path=str(path), **adapter.image.base.identity(adapter.image.base.read(path)))


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("application", "build-repository", "reference-prefix", "reference-manifest", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    need = adapter.image.base.need
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated non-Torch coordinator with all original assertions enabled")
    app = a.application.resolve(strict=True)
    repository = a.build_repository.resolve(strict=True)
    prefix = a.reference_prefix.resolve(strict=True)
    manifest = a.reference_manifest.resolve(strict=True)
    out = a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    derivations = out / "derivations"
    derivations.mkdir()
    processes = {}
    result = dict(schema="heptatorch.exact2350.current35.actual-supervised.v1", status="RUNNING",
        source_sha256=adapter.image.SOURCE, native_sha256=adapter.image.IMAGE,
        accepted_parent_mode=adapter.image.MODE, executions=processes,
        full_original35_group_corpus_qualified=False, full_pytorch_rewrite_complete=False,
        inherited_PASS_transferred=False, failures=[])
    inputs = {}
    source_before = None
    reference_before = None
    env = dict(os.environ)
    env.update(ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")

    def phase(label, argv, timeout):
        directory = out / (label + "-execution")
        directory.mkdir()
        started = time.monotonic()
        timed_out = False
        with (directory / "stdout.bin").open("xb") as stdout, (directory / "stderr.bin").open("xb") as stderr:
            child = subprocess.Popen(argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr)
            try:
                code = child.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                child.kill()
                code = child.wait()
        receipt = dict(argv=argv, exit_code=code, timed_out=timed_out,
            elapsed_seconds=time.monotonic() - started,
            stdout=pin(directory / "stdout.bin"), stderr=pin(directory / "stderr.bin"))
        dump(directory / "process.json", receipt)
        processes[label] = receipt
        need(code == 0 and not timed_out and receipt["stderr"]["bytes"] == 0,
             "complete successful actual " + label + " process with empty stderr")

    checker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"
    need(pin(checker)["sha256"] == "cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905", "exact complete2350 build reader")
    check_base = [sys.executable, "-I", "-S", "-B", str(checker), "--build-report", str(app / "report.json"), "--source-sha256", adapter.image.SOURCE, "--native-sha256", adapter.image.IMAGE]
    before = None
    try:
        phase("build-before", check_base + ["--output", str(out / "build-before.json")], 1800)
        before = json.loads((out / "build-before.json").read_bytes())
        for name, body in adapter.planned().items():
            (derivations / name).write_bytes(body)
        producers = {}
        for path in sorted(ROOT.rglob("*")):
            if path.is_file():
                need(not path.is_symlink(), "independent ordinary entire source inputs")
                value = pin(path)
                producers[value["path"]] = {k: value[k] for k in ("bytes", "sha256")}
        for path in sorted(derivations.iterdir()):
            value = pin(path)
            producers[value["path"]] = {k: value[k] for k in ("bytes", "sha256")}
        config = dict(schema=adapter.image.CONFIG_SCHEMA, image_admission=adapter.image.KIND,
            original_repository=str(ROOT), build_directory=str(app / "native-first"),
            derivations_directory=str(derivations), producers=producers,
            complete_build_recheck=pin(out / "build-before.json"), paired_build_report=pin(app / "report.json"),
            executed_derivations={name: pin(derivations / name) for name in adapter.planned()})
        config_path = out / "admission-config.json"
        dump(config_path, config)
        adapter.install(config_path)
        source_before = adapter.verify()
        import binding
        own = binding.Inputs()
        adapter.image.validate(before, app / "report.json", own.bind)
        build_sha = pin(app / "native-first/build.json")["sha256"]
        binding.bind_build(app / "native-first", build_sha, own)
        need(own.recheck() == [], "strict actual2350 source and all build inputs before any native cases")
        dump(out / "admission-before.json", dict(status="PASS_COMPLETE_EXACT2350_ADMISSION_BEFORE_NATIVE", inputs=own.records, source_derivation=source_before))
        for path in [*map(Path, producers), checker, app / "report.json", app / "native-first/build.json", prefix / "bin/python3.12", manifest]:
            inputs[str(path)] = pin(path)
        phase("reference-before", [str(prefix / "bin/python3.12"), "-I", "-B",
            str(ROOT / "tests/common2019_base270_v1/reference.py"), "--prefix", str(prefix),
            "--manifest", str(manifest), "--output", str(out / "reference-before.json")], 1200)
        reference_before = json.loads((out / "reference-before.json").read_bytes())
        need(reference_before["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION" and reference_before["wheel_members"] == 12567,
             "entire fixed official private Torch environment before real original35 execution")
        phase("original-suite", [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
            "--admission-config", str(config_path), "--build-directory", str(app / "native-first"),
            "--expected-build-sha256", build_sha, "--torch-python", str(prefix / "bin/python3.12"), "--output", str(out / "original-suite")], 7200)
        observed = json.loads((out / "original-suite/report.json").read_bytes())
        need(observed["status"] == "PASS" and observed["cases"] == 35 and observed["frames"] == 6344 and
             observed["compared_values"] == 2590274 and observed["oracle_provenance_checks"] == 11 and
             observed["positive_controls"] == 4 and observed["negative_controls"] == 18 and
             observed["preserved_explicit_state_version_differences"] == 283 and observed["failures"] == [] and
             observed["all_inputs_unchanged"] is True and observed["source_sha256"] == adapter.image.SOURCE and
             observed["native_sha256"] == adapter.image.IMAGE,
             "all original35, real Torch, original full strict checker and all copied positive and negative controls")
        result.update(status="PASS_EXACT2350_COMPLETE_CURRENT35_ACTUAL_TORCH_OWNER_AND_CONTROLS",
            cases=35, frames=6344, compared_values=2590274, oracle_provenance_checks=11,
            positive_controls=4, negative_controls=18, preserved_explicit_state_version_differences=283,
            actual_Torch_reference=True, original_suite_report=pin(out / "original-suite/report.json"),
            source_derivation=source_before)
    except BaseException as error:
        result["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        if reference_before is not None:
            try:
                phase("reference-after", [str(prefix / "bin/python3.12"), "-I", "-B",
                    str(ROOT / "tests/common2019_base270_v1/reference.py"), "--prefix", str(prefix),
                    "--manifest", str(manifest), "--output", str(out / "reference-after.json")], 1200)
                need(json.loads((out / "reference-after.json").read_bytes()) == reference_before,
                     "every complete private installation byte and mode still equal after real original35")
                result.update(private_reference_before=pin(out / "reference-before.json"),
                    private_reference_after=pin(out / "reference-after.json"), complete_private_custody_equal=True)
            except BaseException as error:
                result["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if before is not None:
            try:
                phase("build-after", check_base + ["--output", str(out / "build-after.json")], 1800)
                after = json.loads((out / "build-after.json").read_bytes())
                need(after == before, "same complete original2350 proof before and after the actual original35 gate")
                need(adapter.verify() == source_before, "all entire executed original and derived sources unchanged")
                for path, expected in inputs.items():
                    need(pin(path) == expected, "every complete selected source input unchanged after native and Torch")
                result.update(complete_build_before=pin(out / "build-before.json"), complete_build_after=pin(out / "build-after.json"), complete_build_proofs_equal=True, all_inputs_unchanged=True)
            except BaseException as error:
                result["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if result["failures"]:
            result["status"] = "FAIL_EXACT2350_CURRENT35_OBSERVATION"
        result["inputs"] = inputs
        dump(out / "report.json", result)
    print(json.dumps({k: v for k, v in result.items() if k in {"status", "cases", "frames", "compared_values", "failures"}}, sort_keys=True))
    return 0 if not result["failures"] and result["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
