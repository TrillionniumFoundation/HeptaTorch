#!/usr/bin/env python3
"""Join one fresh default2350 build, actual original131, both pure readers and private custody."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
IMAGE = "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
PACKAGE = "triangle_write_views_generator131_default_ci_v1"
COUNTS = dict(cases=131, original_cases=94, new_dispatch_cases=37, persistent_children=37,
    persistent_frames=4035, entry_tool_and_probe_processes=71, dispatcher_probe_processes=31,
    actual_source03_or_later_raw_reports_audited=True)


def need(ok, rule):
    if not ok:
        raise ValueError(rule)


def json_bytes(value):
    """The complete JSON contract preserves every key, sequence and primitive type."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


class Reader:
    def __init__(self):
        self.inputs = {}
        self.physical = {}

    def bind(self, value, expected=None):
        path = Path(value)
        before = path.lstat()
        need(path.absolute() == path.resolve(strict=True) and stat.S_ISREG(before.st_mode)
             and before.st_nlink == 1, "canonical entire ordinary input: " + str(path))
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as stream:
            while block := stream.read(1 << 20):
                digest.update(block)
                size += len(block)
        after = path.lstat()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(fields(before) == fields(after) and size == before.st_size, "complete stable input through EOF")
        pin = dict(bytes=size, sha256=digest.hexdigest(), mode=stat.S_IMODE(before.st_mode))
        physical = {key: getattr(after, key) for key in
            ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")}
        if expected is not None:
            available = dict(pin, physical=physical)
            need(set(expected) <= set(available)
                 and all(available[key] == value for key, value in expected.items()),
                 "whole expected input including original ABI physical identity: " + str(path))
        need(str(path) not in self.inputs or self.inputs[str(path)] == pin, "same full file identity throughout")
        need(str(path) not in self.physical or self.physical[str(path)] == physical,
             "same original physical input identity throughout")
        self.inputs[str(path)] = pin
        self.physical[str(path)] = physical
        return pin

    def value(self, path):
        self.bind(path)
        raw = Path(path).read_bytes()
        need(hashlib.sha256(raw).hexdigest() == self.inputs[str(path)]["sha256"], "same JSON bytes")
        return json.loads(raw)

    def census(self, root):
        root = Path(root).resolve(strict=True)
        rows = {}
        for path in sorted(root.rglob("*")):
            mode = path.lstat().st_mode
            need(not path.is_symlink(), "no unrecorded evidence aliases")
            if stat.S_ISDIR(mode):
                continue
            rows[str(path.relative_to(root))] = self.bind(path)
        need(rows, "nonempty complete evidence tree")
        return rows

    def full_map(self, rows):
        need(isinstance(rows, dict) and rows, "nonempty whole original bound input map")
        for path, expected in rows.items():
            self.bind(path, expected)


def load(path, name):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "whole joint producer stable during load")
    return module


def main_check(args, result, reader):
    application, evidence, source = [p.resolve(strict=True) for p in (args.application, args.evidence, args.source_root)]
    repository = source / "repository"
    generated = repository / "tests" / PACKAGE
    sys.path.insert(0, str(repository / "tests"))
    helper = load(repository / "tests/triangle_write_views_generator131_ci_v1/derive.py", "generator131_final_ci_derivation")
    files, source_inverse = helper.derive(repository)
    for name, expected in files.items():
        path = generated / name
        reader.bind(path, dict(bytes=len(expected), sha256=hashlib.sha256(expected).hexdigest()))
        need(path.read_bytes() == expected, "entire explicit CI source regenerates")
    need(json_bytes(reader.value(generated / "complete-source-inverses.json")) == json_bytes(source_inverse),
         "every original whole-source inverse is reproduced")
    coordinator = load(generated / "coordinator.py", "generator131_final_ci_original_outer")
    original, outer_inverse, unused = coordinator.module(repository)
    source_census = original.source_census(source)
    source_module = load(generated / "source.py", "generator131_final_ci_qualifier_source")
    source_proof = source_module.verify_qualifier(source / "qualifier2350-v1")
    before = reader.value(evidence / "build-before.json")
    after = reader.value(evidence / "build-after.json")
    need(before == after, "every actual default ancestor, input, stream and cold product unchanged")
    image = load(generated / "image.py", "generator131_final_ci_default_image")
    def bind_bytes(path, expected=None):
        row = reader.bind(path)
        need(expected is None or row["sha256"] == expected, "fixed whole source before image reader")
        return Path(path).read_bytes()
    build_contract = image.validate(after, application / "report.json", bind_bytes)
    pair_before = reader.value(evidence / "abi-pair-before.json")
    pair_after = reader.value(evidence / "abi-pair-after.json")
    need(pair_before == pair_after == reader.value(source / "abi16-pair/build.json")
         and pair_after["status"] == "PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR"
         and pair_after["total_input_files"] == 423 and pair_after["total_artifacts"] == 108
         and pair_after["native_processes"] == 20 and pair_after["identical_nonreport_artifact_pairs"] == 53
         and pair_after["ABI59_qualified"] is False and pair_after["application_executed"] is False,
         "both complete fresh ABI input32/image16 cold builds and same final original whole reader")
    reader.full_map(pair_after["inputs"])
    reader.full_map(pair_after["reader_sources"])
    for build in pair_after["builds"]:
        for relative, expected in build["artifacts"].items():
            reader.bind(Path(build["path"]) / relative, expected)
    native_root = evidence / "original131"
    native = reader.value(native_root / "report.json")
    raw_native = reader.value(native_root / "native-original131/report.json")
    pure = reader.value(native_root / "pure-readback.json")
    independent = reader.value(evidence / "independent-pure/report.json")
    saved = reader.value(evidence / "correct-saved/report.json")
    need(native["status"] == "PASS_WRITE_VIEWS2350_ORIGINAL_GENERATOR131"
         and native["native_qualified"] is True and native["independent_CI_qualified"] is False
         and native["source_sha256"] == SOURCE and native["native_sha256"] == IMAGE
         and native["original_case_groups"] == dict(oracle24=24, native11=11, entry59=59, dispatch=37)
         and native["source_before"] == native["source_after"] == source_census
         and native["source_derivation"] == source_proof, "all original actual131 and immutable source predicates")
    need(raw_native["status"] == "PASS_CURRENT2350_GENERATOR131" and raw_native["cases"] == 131
         and raw_native["selected_group"] == "all" and raw_native["native_executed"] is True
         and raw_native["Torch_executed"] is True and raw_native["all_inputs_unchanged"] is True
         and raw_native["error"] is None and raw_native["source_sha256"] == SOURCE
         and raw_native["native_sha256"] == IMAGE, "same actual131 native/Torch image without a subset")
    need(pure["status"] == "PASS_COMPLETE_ORIGINAL131_PURE_READBACK"
         and independent["status"] == "PASS_COMPLETE_ORIGINAL131_INDEPENDENT_PURE_READBACK"
         and saved["status"] == "PASS_ORIGINAL131_FULL_REPLAY_AND_CORRECT_SAVED_DOMAIN"
         and native["counts"] == pure["counts"] == independent["counts"] == saved["counts"] == COUNTS,
         "every original case, process, 4035 persistent frame and raw predicate counted identically")
    need(independent["source_derivation"] == outer_inverse
         and independent["whole_original_pure_report_equal"] is True
         and independent["all_original_numerical_owner_error_and_case_predicates_preserved"] is True
         and independent["all_original_inputs_unchanged"] is True
         and independent["original_source_before"] == independent["original_source_after"] == source_census,
         "independent execution of the complete unchanged pure block")
    for row in (pure, independent, saved):
        need(row["native_executed"] is False, "pure reader never substitutes a second native result")
    need(saved["Torch_executed"] is False and independent["Torch_executed"] is False
         and saved["all_original131_predicates_reexecuted"] is True
         and saved["complete_original_domains_preserved"] is True
         and saved["all_true_Saved_fields_checked"] is True and saved["Weak_used_as_Saved"] is False
         and saved["no_live_Saved_rows_observed"] is True
         and saved["corrected_domain"]["observations"] == len(saved["observations"]) == 13
         and saved["corrected_domain"]["live_Saved_rows_across_observations"] == 0,
         "correct original Tensor-kind1/Saved-kind5 field reader with explicit empty Saved coverage")
    expected_inventory = reader.census(native_root)
    need(expected_inventory == independent["original_inventory"]
         and len(expected_inventory) == independent["complete_original_files"]
         and sum(row["bytes"] for row in expected_inventory.values()) == independent["complete_original_bytes"],
         "all and only the entire independently read original native evidence population")
    reader.full_map(pure["inputs"])
    reader.full_map(saved["inputs"])
    need(pure["after"] and all(pure["after"].values())
         and saved["all_inputs_unchanged"] and all(saved["all_inputs_unchanged"].values()),
         "whole original pure and Saved inputs unchanged")
    identities = ((native_root / "report.json", independent["original_report"]),
        (native_root / "native-original131/report.json", native["native_report"]),
        (native_root / "pure-readback.json", native["pure_report"]),
        (native_root / "native-original131/report.json", saved["actual_native_report"]),
        (native_root / "report.json", saved["actual_coordinator_report"]),
        (native_root / "pure-readback.json", saved["original_pure_report"]),
        (evidence / "independent-pure/report.json", saved["independent_report"]))
    for path, expected in identities:
        reader.bind(path, expected)
    custody = private_check(evidence, native_root, generated, native, independent, reader)
    reader.census(evidence / "independent-pure")
    reader.census(evidence / "correct-saved")
    stage = reader.value(evidence / "source-stage.json")
    need(stage["status"] == "PASS_COMPLETE_DEFAULT2350_GENERATOR131_STAGE_ADMISSION_ONLY"
         and stage["source_census"] == source_census and stage["actual_original131_executed"] is False
         and stage["actual_complete_abi_pair"] == pair_before,
         "source-only stage and complete build admission did not substitute runtime qualification")
    install = stage["actual_pip_install_report"]
    install_original = evidence / "pytorch-install.json"
    install_staged = repository / "build/pytorch-install.json"
    original_pin = reader.bind(install_original, {key: install["source"][key]
                               for key in ("bytes", "sha256", "mode", "physical")})
    staged_pin = reader.bind(install_staged, {key: install["staged"][key]
                             for key in ("bytes", "sha256", "mode", "physical")})
    need(install["source"] == dict(path=str(install_original), **original_pin,
                                  physical=reader.physical[str(install_original)])
         and install["staged"] == dict(path=str(install_staged), **staged_pin,
                                      physical=reader.physical[str(install_staged)])
         and install["whole_original_bytes_and_mode_preserved"] is True
         and original_pin == staged_pin
         and install_original.read_bytes() == install_staged.read_bytes(),
         "same actual pip installation report and physical identities retained before source freezing")
    need(stage["copied_source_files"]["build/pytorch-install.json"] == staged_pin
         and source_census["files"]["repository/build/pytorch-install.json"] == staged_pin
         and str(install_staged) in raw_native["inputs"]
         and all(raw_native["inputs"][str(install_staged)][key] == value
                 for key, value in staged_pin.items()),
         "the unchanged original oracle actually bound the same frozen installation report")
    result["pytorch_install_report_binding"] = install
    reader.full_map(stage["inputs"])
    need(original.source_census(source) == source_census, "full immutable stage still unchanged at the final gate")
    result.update(status="PASS_INDEPENDENT_DEFAULT2350_FRESH_PRIVATE_ORIGINAL131_AND_COMPLETE_PURE_CI",
        source_sha256=SOURCE, native_sha256=IMAGE, counts=COUNTS, original_case_groups=native["original_case_groups"],
        full_default_build_contract=build_contract, whole_abi_pair=pair_after, private_custody=custody,
        source_derivation=source_inverse, outer_coordinator_derivation=outer_inverse,
        corrected_Saved_domain=saved["corrected_domain"], original_evidence_files=len(expected_inventory),
        original_evidence_bytes=sum(row["bytes"] for row in expected_inventory.values()),
        complete_original_predicates_preserved=True, complete_current_source_inputs_rebound=True,
        source_and_original_evidence_unchanged=True, default_historical_parent_chain_rebuilt=True,
        independent_CI_qualified=True, nonempty_Saved_coverage_qualified=False, full_pytorch_rewrite_complete=False)


def private_check(evidence, native_root, generated, native, independent, reader):
    private = load(generated.parent / "triangle_write_views_generator131_ci_v1/private.py", "generator131_final_private_context")
    profile = private.check(generated / "private-context.json")
    context = reader.value(generated / "private-context.json")
    prefix = Path(profile["prefix"])
    before = reader.value(evidence / "private-environment-before.json")
    after = reader.value(evidence / "private-environment-after.json")
    actual_before = reader.value(native_root / "installation-before.json")
    actual_after = reader.value(native_root / "installation-after.json")
    need(before == after == actual_before == actual_after == context["complete_before_report"],
         "every original whole private-custody field before, within and after actual131")
    reader.bind(Path(context["copied_manifest"]["path"]),
                {key: context["copied_manifest"][key] for key in ("bytes", "sha256")})
    need(native["private_custody"] == independent["original_private_custody"]
         and native["private_custody"]["installation_files"] == profile["installation_files"]
         and native["private_custody"]["prefix"] == str(prefix)
         and native["private_custody"]["wheel_members"] == 12567
         and native["private_custody"]["full_before_after_equal"] is True
         and native["private_custody"]["all_interpreter_paths_private"] is True,
         "same actual original private interpreter and full admitted population")
    dependency_before = reader.value(evidence / "private-dependencies-before.json")
    dependency_after = reader.value(evidence / "private-dependencies-after.json")
    plan = reader.value(evidence / "complete-reference-dependencies.json")
    resolution = reader.value(evidence / "complete-reference-resolution.json")
    need(dependency_before == dependency_after
         and dependency_before["status"] == "PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
         and dependency_before["prefix"] == str(prefix)
         and dependency_before["python"] == str(prefix / "bin/python3.12")
         and dependency_before["reference_import_executed"] is True
         and dependency_before["native_hia_executed"] is False
         and dependency_before["torch_numpy_interoperability"] is True
         and dependency_before["plan_sha256"] == reader.bind(evidence / "complete-reference-dependencies.json")["sha256"]
         and dependency_before["wheels"] == len(dependency_before["installed"]) == plan["wheel_count"]
         and set(dependency_before["installed"]) == set(plan["dependencies"]) and plan["wheel_count"] > 2,
         "whole fresh dependency graph and actual same private import before/after")
    need(plan["schema"] == "heptatorch.complete-reference-dependencies.v1"
         and plan["status"] == "RESOLUTION_LOCKED_NOT_YET_INSTALLED"
         and plan["resolution_sha256"] == reader.bind(evidence / "complete-reference-resolution.json")["sha256"]
         and plan["requirements_sha256"] == reader.bind(evidence / "complete-reference-dependencies.lock")["sha256"]
         and plan["requirements_bytes"] == reader.bind(evidence / "complete-reference-dependencies.lock")["bytes"]
         and len(resolution["install"]) == plan["wheel_count"], "complete original resolution and hash-locked install plan")
    for name, row in plan["dependencies"].items():
        actual = dependency_before["installed"][name]
        need(actual["version"] == row["version"] and actual["requires_dist"] == row["requires_dist"]
             and actual["requires_python"] == row["requires_python"]
             and Path(actual["location"]).is_relative_to(prefix)
             and actual["direct_url"]["archive_info"]["hashes"]["sha256"] == row["sha256"],
             "all complete actual private wheel metadata and provenance")
    preparation_process = reader.value(evidence / "private-preparation.process.json")
    need(preparation_process["started"] is True and preparation_process["exit_code"] == 0
         and preparation_process["stdout_EOF"] is True and preparation_process["stderr_EOF"] is True
         and preparation_process["timed_out"] is False
         and preparation_process["copied_manifest_sha256"] == context["copied_manifest"]["sha256"],
         "actual original complete independent-prefix preparation process")
    for field in ("stdout", "stderr"):
        expected = {"bytes": preparation_process[field + "_bytes"], "sha256": preparation_process[field + "_sha256"]}
        reader.bind(evidence / ("private-preparation." + field), expected)
    need(preparation_process["stderr_bytes"] == 0, "entire private preparation stderr empty")
    reader.bind(evidence / "private-preparation.json")
    preparation = json.loads((evidence / "private-preparation.stdout").read_bytes())
    need(preparation["preparation_only"] is True and preparation["torch_discoverable"] is True
         and preparation["actual_python"] == str(prefix / "bin/python3.12")
         and preparation["actual_prefix"] == str(prefix)
         and preparation["copied_manifest_sha256"] == context["copied_manifest"]["sha256"]
         and all(preparation[key] == value for key, value in before.items()),
         "actual copied complete interpreter, wheel and all private file predicates")
    need(before["wheel"]["path"] == str(prefix / "pytorch-reference-wheel.whl"), "same fixed private wheel path")
    reader.bind(prefix / "pytorch-reference-wheel.whl", {key: before["wheel"][key] for key in ("bytes", "sha256")})
    return dict(complete_environment=before, complete_dependencies=dependency_before,
        complete_private_profile=profile, original_full_population_predicates_preserved=True,
        historical_desktop_installation_count_not_reused=True, actual_original131_private_interpreter_verified=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("application", "evidence", "source-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("run-id", "run-attempt", "head-sha", "pipeline-status"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated complete final joint reader")
    need(not args.output.exists(), "fresh actual final CI receipt")
    reader = Reader()
    result = dict(schema="heptatorch.generator2350.default-ci.complete-qualification.v1", status="RUNNING",
        official_run=dict(id=args.run_id, attempt=args.run_attempt, head_sha=args.head_sha,
                          prior_pipeline_status=args.pipeline_status), independent_CI_qualified=False)
    exit_code = 0
    try:
        need(args.pipeline_status == "success" and args.run_id.isdigit() and args.run_attempt.isdigit()
             and len(args.head_sha) == 40 and all(c in "0123456789abcdef" for c in args.head_sha),
             "actual official CI identity and successful preceding pipeline")
        main_check(args, result, reader)
    except BaseException:
        result.update(status="FAIL", error=traceback.format_exc(), independent_CI_qualified=False)
        exit_code = 1
    result["inputs"] = reader.inputs
    result["physical_inputs"] = reader.physical
    result["complete_bound_files"] = len(reader.inputs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "independent_CI_qualified", "complete_bound_files")}, sort_keys=True))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
