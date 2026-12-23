#!/usr/bin/env python3
"""Restore and qualify cumulative F64 and complex rank-N on one fresh HIA image.

The complete published F64 entry remains byte-for-byte intact. This entry extends
its owned-process pipeline with the six-function complex delta, the exact paired
client delta and all four original complex populations.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys
import traceback
import types


PACKAGE = "tools/current_runtime/rankn_f64_complex_joint_r41_v1"
ENGINE = "tools/current_runtime/rankn_f64_entry_r41_v1/run.py"
ENGINE_PIN = {"bytes": 35999, "sha256": "26fd8de9b26751a2606e78c0ede9e2b122116234850a60ce136ed67bcb8b618b"}
NATIVE_INPUTS = {"bytes": 921, "sha256": "d40dae1be8e46854eedf206cf0eea121e528dd785683325254465c88a9bc4230"}
FRONTEND_INPUTS = {"bytes": 1116, "sha256": "57543d16b9605ba35fec6fa00c6d2e6c37f187b20bfdf0a95d5d356bbec5856d"}
CLIENT_INDEX = {"bytes": 1649, "sha256": "749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"}
QUALIFIER_PIN = {"bytes": 48584, "sha256": "6c837cceb4197b86c82bdf8d392dcc439e0846673dc6cdece0d7679430bd7fc3"}
ORIGINAL_LAUNCHER_PIN = {"bytes": 14382, "sha256": "a7f2babfade0f8c1cadab3dab2f1c2dc4fa4e49b4bbf2f15c0afa94af38aa534"}
LAUNCHER_PIN = {"bytes": 14673, "sha256": "16634369902cba666ad45e823825129f59e5e358399476887a371b7555a6e578"}
LAUNCHER_BINDING_PIN = {"bytes": 2916, "sha256": "2b12d136027c6613793737cc278c00a5b5d4e00d74040c98f1ddeb7fc7f01313"}
PRODUCTS = {
    "image": {"bytes": 15028224, "sha256": "6175edbbc16bd9dd038eb7016885ecc0057f894e2bd09616ab198692057f95df"},
    "runtime": {"bytes": 13104209, "sha256": "d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee"},
    "manifest": {"bytes": 7992, "sha256": "5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0"},
}
POPULATIONS = {
    "complex_construction_and_refusal32": 32,
    "complex_alias64": 64,
    "complex_fill16": 16,
    "complex_fill_capacity72": 72,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def engine_module():
    path = Path(__file__).absolute().parent.parent / "rankn_f64_entry_r41_v1/run.py"
    require(not any(p.is_symlink() for p in (path, *path.parents)), "direct published engine path")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular engine file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
              "st_size", "st_mtime_ns", "st_ctime_ns")
    require(all(getattr(before, field) == getattr(after, field) == getattr(path.lstat(), field)
                for field in fields), "stable complete published engine read")
    require({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()} == ENGINE_PIN,
            "exact published v18 entry engine required")
    module = types.ModuleType("heptatorch_cumulative_f64_entry_engine")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


e = engine_module()


class JointEntryRun(e.EntryRun):
    def __init__(self, args):
        super().__init__(args)
        self.report.update(
            schema="heptatorch.rankn-f64-complex-joint.end-to-end.r41.v1",
            source_recovery="recovery-r2",
            previous_unarchived_v19_execution_reused=False,
            previous_v19_layout_and_image_reproduced=False,
            exact_cumulative_runtime_bytes_recovered=True,
            expected_complex_populations=POPULATIONS,
            expected_products=PRODUCTS,
            published_f64_engine=ENGINE_PIN)

    def preflight(self):
        super().preflight()
        repo = self.args.repository
        require(repo / PACKAGE / "run.py" == Path(__file__).absolute(),
                "execute the cumulative entry belonging to the selected repository")
        self.checked(repo / ENGINE, ENGINE_PIN)
        self.checked(repo / "Makefile")
        self.checked(repo / PACKAGE / "run.py")
        native, native_pin = self.json_report(repo / PACKAGE / "INPUTS.json", NATIVE_INPUTS)
        require(set(native["files"]) == {
            "apply.py", "CONTRACT.json", "functions.json", "manifest-before.json",
            "manifest-after.json", "unit-layout.json.gz.b64"}, "complete six-file native delta")
        for name, identity in native["files"].items():
            self.checked(repo / PACKAGE / name, identity)
        self.checked(repo / PACKAGE / "manifest-after.json", PRODUCTS["manifest"])
        frontend, frontend_pin = self.json_report(repo / PACKAGE / "frontend-inputs.json", FRONTEND_INPUTS)
        require(set(frontend["files"]) == {
            "frontend_apply.py", "frontend-before-index.json", "frontend-after-index.json",
            "frontend-inverse-proof.json", "frontend-provenance.json",
            "original-r40-before-rankn.py", "original-r40-after-rankn.py"},
            "complete seven-file paired frontend delta")
        for name, identity in frontend["files"].items():
            self.checked(repo / PACKAGE / name, identity)
        self.checked(repo / PACKAGE / "frontend-after-index.json", CLIENT_INDEX)
        self.checked(repo / PACKAGE / "qualify_complex.py", QUALIFIER_PIN)
        self.checked(repo / e.ENTRY / "test_launcher.py", ORIGINAL_LAUNCHER_PIN)
        self.checked(repo / PACKAGE / "test_launcher.py", LAUNCHER_PIN)
        self.checked(repo / PACKAGE / "LAUNCHER_BINDING.json", LAUNCHER_BINDING_PIN)
        self.report["fixed_inputs"].update(complex_native_package_index=native_pin,
                                           complex_frontend_package_index=frontend_pin)
        self.save()

    def phase(self, name, argv):
        if name == "launcher-controls":
            position = len(self.python)
            original = self.args.repository / e.ENTRY / "test_launcher.py"
            bound = self.args.repository / PACKAGE / "test_launcher.py"
            require(argv[:position] == self.python and argv[position] == original,
                    "exact original launcher phase before explicit cumulative factory binding")
            self.report["launcher_controller_binding"] = {
                "original": self.checked(original, ORIGINAL_LAUNCHER_PIN)[1],
                "bound": self.checked(bound, LAUNCHER_PIN)[1],
                "proof": self.checked(self.args.repository / PACKAGE / "LAUNCHER_BINDING.json",
                                      LAUNCHER_BINDING_PIN)[1],
                "original_argv": [str(item) for item in argv],
                "whole_original_controller_byte_inverse": True,
                "all_six_case_bodies_and_acceptance_assertions_unchanged": True,
            }
            argv = list(argv)
            argv[position] = bound
        return super().phase(name, argv)

    def client(self):
        modules, _ = self.json_report(self.args.repository / PACKAGE / "frontend-after-index.json", CLIENT_INDEX)
        folder = self.args.output / "client/heptatorch"
        require(len(modules) == 13 and {path.name for path in folder.iterdir()} == set(modules),
                "exact complete thirteen-module cumulative client")
        for name, expected in modules.items():
            require(Path(name).name == name and name.endswith(".py"), "client module basename")
            self.checked(folder / name, expected)
        return modules

    def source_application(self, folder):
        report, identity = self.json_report(folder / "apply-report.json")
        require(report["status"] == "PASS" and report["complete_aggregate_inverse"] is True
                and report["unchanged_unrelated_bodies"] is True and len(report["outputs"]) == 46,
                "complete forty-six-file native application and aggregate inverse")
        for path, expected in report["outputs"].items():
            self.checked(Path(path), expected)
        return report, identity

    def cold_result(self):
        products = super().cold_result()
        for key, expected in PRODUCTS.items():
            require({field: products[key][field] for field in ("bytes", "sha256")} == expected,
                    "exact recovery-r2 cold product required: " + key)
        require(self.report["functions"] == 3964, "complete cumulative function population")
        return products

    def complex_qualification(self, products):
        args, repo, output = self.args, self.args.repository, self.args.output
        folder = output / "complex184"
        self.phase("complex184", self.python + [repo / PACKAGE / "qualify_complex.py",
                   "--repository", repo, "--client", output / "client/heptatorch",
                   "--native", output / "native", "--output", folder,
                   "--supervisor-children", args.supervisor_children,
                   "--timeout", str(math.ceil(args.timeout))])
        report, identity = self.json_report(folder / "report.json")
        require(report["status"] == "PASS"
                and report["cases"] == report["passed"] == report["lifetime_passed"]
                == report["wire_replay_passed"] == 184 and report["failed"] == 0,
                "all 184 original complex contracts, lifetimes and saved-wire replays")
        rows = report["populations"]
        require(len(rows) == len(POPULATIONS)
                and {row["name"]: row["cases"] for row in rows} == POPULATIONS,
                "exact complete original four complex populations")
        for row in rows:
            require(row["passed"] == row["lifetime_passed"] == row["wire_replay_passed"]
                    == row["cases"] and row["failed"] == 0, "complete original complex group")
        require(report["image"] == PRODUCTS["image"] and report["client"] == self.client()
                and report["all_input_bytes_and_nine_fields_unchanged"] is True
                and report["all_inputs_unchanged"] is True
                and report["immutable_original_torch_reference_used"] is True
                and report["torch_executed"] is False,
                "same image/client and unchanged exact original complex reference")
        for key, expected in PRODUCTS.items():
            require({field: report["products"][key][field] for field in ("bytes", "sha256")}
                    == expected, "same complete product identity for complex and F64")
        inputs_pin = report["inputs"]
        inputs, _ = self.json_report(folder / "inputs-after.json", inputs_pin)
        require(bool(inputs), "complete complex input inventory")
        for path, expected in inputs.items():
            require(self.checked(Path(path), expected)[1] == expected,
                    "complex inputs remain physically unchanged before legacy qualification")
        self.report.update(complex184=identity, complex_cases_passed=184,
                           complex_lifetime_cases_passed=184, complex_wire_replay_cases_passed=184,
                           complex_populations={row["name"]: row["cases"] for row in rows})
        self.save()

    def execute(self):
        self.preflight()
        self.prepare_supervisor()
        compiler, linker = self.tools()
        repo, output = self.args.repository, self.args.output
        basis, previous, source = output / "capacity-source", output / "source-v18", output / "source"
        self.phase("restore-capacity-source", self.python + [repo / e.CAPACITY / "restore.py",
                   "--repository", repo, "--output", basis, "--inputs-sha256", e.CAPACITY_INPUTS])
        restored, restored_pin = self.json_report(basis / "restore-report.json")
        require(restored["status"] == "PASS_EXACT_60_FILE_CAPACITY_RECONSTRUCTION" and restored["files"] == 60,
                "complete fixed capacity source restoration")
        for relative, expected in self.capacity["source_outputs"].items():
            self.checked(basis / relative, expected)
        self.report["capacity_restore"] = restored_pin
        self.phase("apply-native-v18", self.python + [repo / e.NATIVE_PATCH / "apply.py",
                   "--basis", basis, "--output", previous])
        previous_report, previous_pin = self.source_application(previous)
        self.report["v18_native_apply"] = previous_pin
        self.phase("apply-complex-native", self.python + [repo / PACKAGE / "apply.py",
                   "--basis", previous, "--output", source])
        _, self.report["native_apply"] = self.source_application(source)
        reversed_source = output / "source-v18-roundtrip"
        self.phase("reverse-complex-native", self.python + [repo / PACKAGE / "apply.py",
                   "--basis", source, "--output", reversed_source, "--reverse"])
        reverse_report, reverse_pin = self.source_application(reversed_source)
        original_paths = {str(Path(path).relative_to(previous)): expected
                          for path, expected in previous_report["outputs"].items()}
        reverse_paths = {str(Path(path).relative_to(reversed_source)): expected
                         for path, expected in reverse_report["outputs"].items()}
        require(set(original_paths) == set(reverse_paths) and len(original_paths) == 46,
                "complete forty-six-file source inverse membership")
        for relative, expected in original_paths.items():
            original, _ = self.checked(previous / relative, expected)
            reverse, _ = self.checked(reversed_source / relative, reverse_paths[relative])
            require(original == reverse, "complete source/tool byte inverse: " + relative)
        self.report["source_reverse46"] = reverse_pin
        self.phase("apply-core-frontend", self.python + [repo / e.FRONTEND / "apply.py",
                   "--basis", basis / "client/heptatorch", "--output", output / "rankn-client"])
        frontend, frontend_pin = self.json_report(output / "rankn-client/frontend-report.json")
        require(frontend["status"] == "PASS" and frontend["direction"] == "forward"
                and frontend["proof"]["complete_tensor_byte_inverse"] is True,
                "whole paired core frontend inverse")
        self.report["core_frontend_apply"] = frontend_pin
        self.phase("apply-self-mul-frontend", self.python + [repo / e.FRONTEND / "self_mul.py",
                   "--basis", output / "rankn-client/heptatorch", "--output", output / "self-mul-client"])
        frontend, frontend_pin = self.json_report(output / "self-mul-client/frontend-self-mul-report.json")
        require(frontend["status"] == "PASS" and frontend["direction"] == "forward"
                and frontend["proof"]["complete_tensor_byte_inverse"] is True,
                "whole explicit self-multiply frontend inverse")
        self.report["self_mul_frontend_apply"] = frontend_pin
        for phase, incoming, destination, reverse in (
            ("apply-complex-frontend", output / "self-mul-client/heptatorch", output / "client", False),
            ("reverse-complex-frontend", output / "client/heptatorch", output / "client-roundtrip", True),
        ):
            argv = self.python + [repo / PACKAGE / "frontend_apply.py", "--basis", incoming,
                                  "--output", destination]
            self.phase(phase, argv + (["--reverse"] if reverse else []))
            frontend, frontend_pin = self.json_report(destination / "frontend-report.json")
            require(frontend["status"] == "PASS" and frontend["modules"] == 13
                    and frontend["direction"] == ("reverse" if reverse else "forward")
                    and frontend["full_thirteen_module_byte_inverse"] is True
                    and frontend["all_input_bytes_and_nine_fields_unchanged"] is True,
                    "complete explicit cumulative frontend byte inverse")
            self.report[phase] = frontend_pin
            for record in frontend["outputs"].values():
                self.checked(Path(record["path"]), record)
        before, _ = self.json_report(repo / PACKAGE / "frontend-before-index.json")
        for name, expected in before.items():
            require(self.checked(output / "self-mul-client/heptatorch" / name, expected)[0]
                    == self.checked(output / "client-roundtrip/heptatorch" / name, expected)[0],
                    "complete client module byte inverse: " + name)
        self.client()
        for relative in ("tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py"):
            self.checked(source / relative, self.capacity["source_outputs"][relative])
        self.phase("cold-native-build", self.python + [source / "tools/current_runtime/build.py",
                   "--manifest", source / e.SOURCE / "manifest.json", "--source-root", source / e.SOURCE,
                   "--compiler", compiler, "--linker", linker, "--output", output / "native"])
        products = self.cold_result()
        self.phase("restore-capacity-evidence", self.python + [repo / e.CAPACITY / "restore_evidence.py",
                   "--output", output / "capacity-evidence", "--inputs-sha256", e.CAPACITY_EVIDENCE])
        self.phase("restore-reference-evidence", self.python + [repo / e.REFERENCE / "restore_evidence.py",
                   "--output", output / "reference-evidence"])
        self.checked(output / "reference-evidence/reference32-case-results.jsonl", {"sha256": e.REFERENCE_CASES})
        self.phase("original32-multiview8", self.python + [repo / e.ENTRY / "qualify.py",
                   "--repository", repo, "--client", output / "client/heptatorch", "--native", output / "native",
                   "--capacity-evidence", output / "capacity-evidence",
                   "--reference-evidence", output / "reference-evidence", "--output", output / "qualification32-8"])
        qualified, qualified_pin = self.json_report(output / "qualification32-8/qualification.json")
        require(qualified["status"] == "PASS" and qualified["passed32"] == qualified["lifetime32"] == 32
                and qualified["passed8"] == 8 and qualified["all_wire_equal32"] is True
                and qualified["all_wire_equal8"] is True and qualified["all_inputs_unchanged"] is True,
                "all original frozen 32 and multiview 8 cases must pass unchanged")
        self.report["original32_multiview8"] = qualified_pin
        self.regression("run.py", "regression16", 16, products)
        self.regression("reduce.py", "reduction6", 6, products)
        self.regression("seed_controls.py", "seed-controls6", 6, products)
        self.regression("self_mul_controls.py", "self-mul16", 16, products)
        self.complex_qualification(products)
        self.finish(products)


def main():
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "use unoptimized Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--timeout", type=float, default=1800, help="Maximum seconds per outer phase")
    parser.add_argument("--supervisor-children", choices=("native", "proc-stat"), default="native")
    args = parser.parse_args()
    args.repository, args.output = e.direct(args.repository), e.direct(args.output)
    require(args.repository.is_dir() and args.output.parent.is_dir() and not args.output.exists(),
            "existing repository and absent output with existing parent required")
    require((args.compiler is None) == (args.linker is None), "supply both native tools or neither")
    require(math.isfinite(args.timeout) and args.timeout > 0, "finite positive phase timeout required")
    if args.compiler is not None:
        args.compiler, args.linker = e.direct(args.compiler), e.direct(args.linker)
    os.umask(0o077)
    args.output.mkdir(mode=0o700)
    run = JointEntryRun(args)
    e.put(args.output / "request.json", e.encoded({
        "argv": sys.argv, "repository": str(args.repository), "output": str(args.output),
        "compiler": str(args.compiler) if args.compiler else None,
        "linker": str(args.linker) if args.linker else None,
        "timeout": args.timeout, "supervisor_children": args.supervisor_children,
        "python": sys.executable, "automatic_retry": False, "default_runtime_promoted": False}))
    run.checked(args.output / "request.json")
    run.save()
    try:
        run.execute()
    except BaseException as error:
        run.report.update(status="FAILURES_PRESERVED", error={"type": type(error).__name__,
            "message": str(error), "traceback": traceback.format_exc()}, input_files=run.inputs)
        if isinstance(error, e.PhaseFailure):
            run.report["failed_phase"] = error.phase
        run.save()
        print(json.dumps({"status": run.report["status"], "report": str(args.output / "report.json"),
                          "error": str(error)}, sort_keys=True), flush=True)
        return 2
    print(json.dumps({"status": run.report["status"], "report": str(args.output / "report.json"),
                      "launcher": str(args.output / "python.py"),
                      "image_sha256": run.report["products"]["image"]["sha256"]}, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
