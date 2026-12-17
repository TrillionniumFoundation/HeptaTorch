#!/usr/bin/env python3
"""Restore and freeze a complete original131 source stage for one default2350 CI run."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
GENERATED = "triangle_write_views_generator131_default_ci_v1"
SCHEMA = "heptatorch.generator2350.default-ci.source-stage.v1"


def need(ok, rule):
    if not ok:
        raise ValueError(rule)


def raw(path):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path.absolute() and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical ordinary single-link whole input")
    value = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and len(value) == before.st_size, "whole input stable during read")
    return value


def pin(value):
    return dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())


def identity(path):
    path = Path(path)
    return dict(**pin(raw(path)), mode=stat.S_IMODE(path.stat().st_mode))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    path.chmod(0o644)


def load(path, name):
    path = Path(path).resolve(strict=True)
    body = raw(path)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(raw(path) == body, "entire module unchanged during load")
    return module


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        value = raw(path)
        row = pin(value)
        need(expected is None or row["sha256"] == expected, "whole fixed input digest: " + str(path))
        need(str(path) not in self.rows or self.rows[str(path)] == row, "same input remains unchanged")
        self.rows[str(path)] = row
        return value

    def unchanged(self):
        values = {path: pin(raw(path)) == expected for path, expected in self.rows.items()}
        need(values and all(values.values()), "every complete staged input remains unchanged")
        return values


def copy_sources(repository, destination, inputs):
    rows = {}
    for name in ("tests", "tools", "compatibility", "validation"):
        source = repository / name
        need(source.is_dir() and not source.is_symlink(), "complete required checkout directory: " + name)
        for path in sorted(source.rglob("*")):
            st = path.lstat()
            need(not path.is_symlink(), "no substituted source symlink")
            if stat.S_ISDIR(st.st_mode):
                continue
            need(stat.S_ISREG(st.st_mode), "ordinary complete checkout source")
            relative = path.relative_to(repository)
            target = destination / relative
            value = inputs.bind(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(value)
            target.chmod(stat.S_IMODE(st.st_mode))
            need(raw(target) == value and target.stat().st_ino != st.st_ino,
                 "whole independent copied source bytes and original mode")
            rows[str(relative)] = identity(target)
    return rows


def physical_identity(path):
    value = Path(path).lstat()
    return {key: getattr(value, key) for key in
            ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")}


def verify_install_report(record):
    values = []
    for key in ("source", "staged"):
        expected = record[key]
        path = Path(expected["path"])
        need(physical_identity(path) == expected["physical"]
             and identity(path) == {field: expected[field] for field in ("bytes", "sha256", "mode")}
             and physical_identity(path) == expected["physical"],
             "the whole installation report and all seven physical fields remain unchanged")
        values.append(raw(path))
    need(values[0] == values[1], "the same complete installation report remains independently copied")


def copy_install_report(path, repository, inputs):
    source = Path(path).resolve(strict=True)
    source_physical = physical_identity(source)
    value = inputs.bind(source)
    document = json.loads(value)
    need(isinstance(document, dict) and isinstance(document.get("install"), list)
         and document["install"], "complete actual pip installation report")
    source_pin = identity(source)
    need(physical_identity(source) == source_physical, "stable original installation report")
    target = repository / "build/pytorch-install.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream:
        stream.write(value)
    target.chmod(source_pin["mode"])
    target_pin = identity(target)
    need(raw(source) == raw(target) == value and source_pin == target_pin
         and (source.stat().st_dev, source.stat().st_ino) !=
             (target.stat().st_dev, target.stat().st_ino),
         "complete independently copied original installation report")
    result = dict(source=dict(path=str(source), physical=source_physical, **source_pin),
                  staged=dict(path=str(target), physical=physical_identity(target), **target_pin),
                  whole_original_bytes_and_mode_preserved=True)
    verify_install_report(result)
    return result


def freeze(root):
    files = {}
    for path in sorted(root.rglob("*")):
        st = path.lstat()
        need(not path.is_symlink(), "no staged source aliases")
        if stat.S_ISDIR(st.st_mode):
            continue
        files[str(path.relative_to(root))] = identity(path)
    need(files and "source-lock.json" not in files, "one fresh entire stage lock")
    lock = dict(schema="heptatorch.write-views2350.generator131.executed-source-stage.v1", files=files)
    save(root / "source-lock.json", lock)
    return dict(manifest=identity(root / "source-lock.json"), files=files)


def execute(args, report):
    repository = args.repository.resolve(strict=True)
    root = args.output.absolute()
    need(not root.exists() and not root.is_relative_to(repository) and not repository.is_relative_to(root),
         "fresh source stage separate from the original checkout")
    need(not args.report.absolute().is_relative_to(root), "stage report remains outside the immutable source stage")
    root.mkdir(parents=True, exist_ok=False)
    copied = root / "repository"
    inputs = Inputs()
    report["copied_source_files"] = copy_sources(repository, copied, inputs)
    need(args.sources_only or args.install_report is not None, "actual same-run pip installation report required")
    if args.install_report is not None:
        report["actual_pip_install_report"] = copy_install_report(args.install_report, copied, inputs)
        report["copied_source_files"]["build/pytorch-install.json"] = identity(copied / "build/pytorch-install.json")
    sys.path.insert(0, str(copied / "tests"))
    helper = load(copied / "tests/triangle_write_views_generator131_ci_v1/derive.py", "generator131_ci_source_deriver")
    generated = copied / "tests" / GENERATED
    report["complete_source_inverses"] = helper.write(copied, generated)
    fixtures = load(copied / "tests/current_runtime_generator_fixtures.py", "generator131_ci_frozen_fixtures")
    fixtures.restore_original26(copied, root / "original26", inputs)
    fixtures.restore_candidate(copied, root / "candidate712", inputs)
    fixtures.restore_qualifier(copied, root / "qualifier800-v1", inputs)
    previous = load(copied / "tests/common2019_generator131_v1/derive.py", "generator131_ci_original2019_deriver")
    previous.restore(root / "qualifier800-v1", root / "qualifier2019-v1", inputs)
    current = load(generated / "source.py", "generator131_ci_current2350_deriver")
    current.restore(root / "qualifier2019-v1", root / "qualifier2350-v1", inputs)
    report["complete_qualifier_source_inverse"] = current.verify_qualifier(root / "qualifier2350-v1", inputs)
    coordinator = load(generated / "coordinator.py", "generator131_ci_generated_outer")
    unused, report["complete_outer_source_inverse"], unused_pure = coordinator.derive_run(copied)
    if args.sources_only:
        report["status"] = "PASS_COMPLETE_ORIGINAL131_CI_SOURCE_RESTORATION_ONLY"
    else:
        admit(args, root, copied, generated, inputs, report)
        report["status"] = "PASS_COMPLETE_DEFAULT2350_GENERATOR131_STAGE_ADMISSION_ONLY"
    report["source_census"] = freeze(root)
    report["inputs"] = inputs.rows
    report["all_inputs_unchanged"] = inputs.unchanged()
    if "actual_pip_install_report" in report:
        verify_install_report(report["actual_pip_install_report"])
    report["immutable_source_root"] = str(root)
    report["native_or_Torch_qualification_transferred"] = False
    report["actual_original131_executed"] = False
    report["independent_CI_qualified"] = False
    return report


def admit(args, root, repository, generated, inputs, report):
    required = ("application", "build_recheck", "abi_first", "abi_second", "abi_pair_report",
                "upstream", "stack", "support", "private_prefix", "copied_manifest", "private_before", "install_report")
    need(all(getattr(args, key) is not None for key in required), "all same-run full admission paths are explicit")
    paths = {key: Path(getattr(args, key)).resolve(strict=True) for key in required}
    build = paths["application"] / "native-first"
    pair = root / "abi16-pair"
    pair.mkdir(exist_ok=False)
    pair_raw = inputs.bind(paths["abi_pair_report"])
    (pair / "build.json").write_bytes(pair_raw)
    (pair / "build.json").chmod(0o644)
    private = load(repository / "tests/triangle_write_views_generator131_ci_v1/private.py", "generator131_ci_private_profile")
    report["private_profile"] = private.write(generated / "private-context.json", paths["private_prefix"],
        paths["copied_manifest"], paths["private_before"],
        repository / "tests/rankn_float_copysign_v1/reference_environment.py")
    profile_path = root / "image-profile.json"
    context = dict(schema="heptatorch.write-views2350.generator131.paths.v1",
        current_reader=str(generated / "image.py"), current_profile=str(profile_path),
        qualifier_package=str(root / "qualifier2350-v1"),
        pair_reader=str(paths["support"] / "tools/current_runtime/generator_abi_image16_v1/pair.py"),
        pair_producer=str(paths["support"] / "tools/current_runtime/generator_abi_image16_v1/build.py"),
        pair_first=str(paths["abi_first"]), pair_second=str(paths["abi_second"]),
        pair_upstream=str(paths["upstream"]), pair_stack=str(paths["stack"]), pair_support=str(paths["support"]))
    save(generated / "context.json", context)
    image = load(generated / "image.py", "generator131_ci_default_image")
    profile_body, profile_inverse = image.derive()
    derivations = root / "profile-derivations"
    derivations.mkdir(exist_ok=False)
    (derivations / "exact2350-derived-profile.py").write_bytes(profile_body)
    (derivations / "exact2350-derived-profile.py").chmod(0o644)
    save(derivations / "exact2350-profile-inverse.json", profile_inverse)
    producer_paths = list(generated.iterdir()) + list((repository / "tests/triangle_write_views_generator131_ci_v1").iterdir())
    producer_paths += list(derivations.iterdir())
    producer_paths += [repository / relative for relative in (
        "tests/common2019_generator131_v1/binding.py", "tests/common2019_generator131_v1/derive.py",
        "tests/common2019_generator131_v1/owners.py", "tests/triangle_integrated_original35_v1/admission.py")]
    producers = {str(path): pin(inputs.bind(path)) for path in sorted(set(producer_paths)) if path.is_file()}
    config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
        original_repository=str(repository), build_directory=str(build),
        derivations_directory=str(derivations), producers=producers,
        complete_build_recheck=dict(path=str(paths["build_recheck"]), **pin(inputs.bind(paths["build_recheck"]))),
        paired_build_report=dict(path=str(paths["application"] / "report.json"),
            **pin(inputs.bind(paths["application"] / "report.json"))))
    save(profile_path, config)
    binding = load(generated / "binding.py", "generator131_ci_default_binding")
    unused_runtime, unused_units, summary, unused_manifest, unused_built, proof = binding.bind_current(
        repository, root / "candidate712", build, pin(inputs.bind(build / "build.json"))["sha256"], inputs)
    report["actual_default2350_complete_build_admission"] = proof
    report["actual_complete_source_summary"] = summary
    arguments = types.SimpleNamespace(repository=repository, stack_build=paths["abi_first"],
        tool_build=pair, expected_tool_build_sha256=pin(pair_raw)["sha256"])
    whole_pair, retained_pair = binding.bind_tools(arguments, inputs)
    need(retained_pair == pair_raw and json.loads(pair_raw) == whole_pair,
         "same entire fresh ABI pair report with every original producer path preserved")
    report["actual_complete_abi_pair"] = whole_pair
    final_files = {str(path.relative_to(derivations)) for path in derivations.iterdir()}
    need(final_files == {"exact2350-derived-profile.py", "exact2350-profile-inverse.json",
                         "exact2350-paired-build-contract.json"}, "all profile retained files exist before freezing")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "output", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--sources-only", action="store_true")
    for name in ("application", "build-recheck", "abi-first", "abi-second", "abi-pair-report",
                 "upstream", "stack", "support", "private-prefix", "copied-manifest", "private-before", "install-report"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated source/admission-only stage builder")
    need(not args.report.exists(), "fresh source-stage receipt")
    report = dict(schema=SCHEMA, status="RUNNING", native_executed=False, Torch_executed=False,
                  independent_CI_qualified=False)
    try:
        execute(args, report)
    except BaseException:
        report.update(status="FAIL", error=traceback.format_exc())
        save(args.report, report)
        raise
    save(args.report, report)
    print(json.dumps({key: report[key] for key in ("status", "immutable_source_root", "independent_CI_qualified")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
