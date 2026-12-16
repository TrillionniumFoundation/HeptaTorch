#!/usr/bin/env python3
"""Select an explicit complete HIA runtime builder without changing the default."""

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
TOOL_SHA256 = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
    "linker_image16": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
}


@dataclass(frozen=True)
class Profile:
    name: str
    builder: str
    description: str
    functions: int
    source_sha256: str
    native_sha256: str | None
    build_status: str
    paired: bool
    default_stage_timeout: int
    parent_functions: int | None = None
    parent_sha256: str | None = None

    @property
    def source_path(self):
        return "composed/aggregate.hepta" if self.paired else "aggregate.hepta"

    @property
    def executable_paths(self):
        if self.paired:
            return ("native-first/heptatorch", "native-second/heptatorch")
        return ("native/heptatorch",)

    def describe(self):
        return {
            "name": self.name,
            "builder": self.builder,
            "description": self.description,
            "functions": self.functions,
            "source_sha256": self.source_sha256,
            "native_sha256": self.native_sha256,
            "native_identity_recorded": self.native_sha256 is not None,
            "application_cold_builds": 2 if self.paired else 1,
            "source_only_supported": not self.paired,
            "default_stage_timeout_seconds": self.default_stage_timeout,
            "provided_parent_functions": self.parent_functions,
            "provided_parent_sha256": self.parent_sha256,
            "report_path": "report.json",
            "source_path": self.source_path,
            "executable_paths": list(self.executable_paths),
            "successful_build_status": self.build_status,
            "scope": "Source construction and native compilation; runtime qualification is separate.",
        }


PROFILES = {
    p.name: p
    for p in (
        Profile(
            "common2019", "tools/current_runtime/source2019_v1/build.py",
            "Combined live typed-view VJP source; optional source-only reconstruction.",
            2019, "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
            "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
            "PASS_NATIVE_BUILD_ONLY", False, 900,
        ),
        Profile(
            "current2322", "tools/current_runtime/triangle_integrated_v1/build.py",
            "Common triangular forward, autograd, indices and captured/owned training.",
            2322, "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e",
            "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d",
            "PASS_TRIANGLE_INTEGRATED_PAIRED_COLD_BUILD_ONLY", True, 1800,
            2305, "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572",
        ),
        Profile(
            "strided2398", "tools/current_runtime/rankn_strided_autograd_fix_v1/build.py",
            "Direct-leaf F32 strided autograd with gradient-layout and Version fixes.",
            2398, "99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d",
            "28239c489fee5664dc6d66b98a3b5a4641585228ca3787ede28e8fa8bb8aab95",
            "PASS_STRIDED_AUTOGRAD_FIX_PAIRED_COLD_BUILD_ONLY", True, 1800,
            2394, "896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3",
        ),
        Profile(
            "chain2414", "tools/current_runtime/rankn_strided_chained_autograd_fix_v1/build.py",
            "Bounded chained F32 strided graph lifetime repair candidate.",
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80",
            "PASS_STRIDED_CHAINED_AUTOGRAD_FIX_PAIRED_COLD_BUILD_ONLY", True, 1800,
            2409, "ac218a0df6566a5c494a69177b67f2ba8577a3afc87cf0de744500f639d0396e",
        ),
    )
}


@dataclass(frozen=True)
class Plan:
    profile: Profile
    repository: Path
    argv: tuple[str, ...]
    output: Path
    source_only: bool
    inputs: tuple[tuple[str, Path], ...]
    stage_timeout: int

    def describe(self):
        parent = dict(self.inputs).get("parent")
        return {
            "status": "PLAN_ONLY",
            "profile": self.profile.describe(),
            "cwd": str(self.repository),
            "argv": list(self.argv),
            "output": str(self.output),
            "source_only": self.source_only,
            "parent_mode": (
                "provided_exact_" + str(self.profile.parent_functions)
                if parent else "reconstruct_with_original_builder"
            ),
            "stage_timeout_seconds": self.stage_timeout,
            "report": str(self.output / "report.json"),
            "source": str(self.output / self.profile.source_path),
            "executables": [] if self.source_only else [
                str(self.output / p) for p in self.profile.executable_paths
            ],
            "inputs_verified": False,
            "builder_executed": False,
            "native_application_built": False,
            "runtime_qualified": False,
            "canonical_default_changed": False,
        }


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--list", "--list-profiles", action="store_true", dest="list_profiles",
                        help="Print fixed profile metadata without importing or running a builder.")
    result.add_argument("--profile", choices=tuple(PROFILES),
                        help="Explicit runtime selection; this launcher has no default profile.")
    result.add_argument("--output", type=Path, help="Fresh output directory for the original builder.")
    result.add_argument("--compiler", type=Path, help="Pinned native module compiler.")
    result.add_argument("--linker", type=Path, help="Pinned input32 linker for common2019 or ancestry.")
    result.add_argument("--linker-image16", type=Path, help="Pinned image16 linker for paired profiles.")
    result.add_argument("--parent", type=Path, help="Exact immediate parent HIA source for a paired profile.")
    result.add_argument("--source-only", action="store_true",
                        help="Reconstruct common2019 source without invoking native tools.")
    result.add_argument("--dry-run", action="store_true",
                        help="Print argv and paths without creating output, checking inputs or executing code.")
    result.add_argument("--timeout", type=int,
                        help="Positive seconds per original build stage; omitted preserves its default.")
    result.add_argument("--python", type=Path,
                        help="Python interpreter for the original builder; defaults to this interpreter.")
    result.add_argument("--repo-root", type=Path,
                        help="Repository containing the original builders; defaults to this checkout.")
    return result


def absolute(path, caller, *, resolve_symlinks=True):
    path = Path(path).expanduser()
    path = path if path.is_absolute() else caller / path
    return path.resolve() if resolve_symlinks else Path(os.path.abspath(path))


def make_plan(args, caller=None):
    caller = Path.cwd() if caller is None else Path(caller)
    if args.profile is None or args.output is None:
        raise ValueError("--profile and --output are required unless --list is used")
    profile = PROFILES[args.profile]
    if args.timeout is not None and args.timeout <= 0:
        raise ValueError("--timeout must be positive")
    if args.source_only:
        if profile.paired:
            raise ValueError("--source-only is supported only by common2019")
        if any(getattr(args, name) is not None for name in
               ("compiler", "linker", "linker_image16", "parent")):
            raise ValueError("--source-only does not accept compiler, linker or parent arguments")
    elif args.compiler is None:
        raise ValueError("--compiler is required for a native build")
    if profile.paired:
        if args.linker_image16 is None:
            raise ValueError("--linker-image16 is required for " + profile.name)
        if args.parent is None and args.linker is None:
            raise ValueError("--linker is required to reconstruct the parent; or supply its exact --parent")
    else:
        if args.parent is not None or args.linker_image16 is not None:
            raise ValueError("common2019 does not accept --parent or --linker-image16")
        if not args.source_only and args.linker is None:
            raise ValueError("--linker is required for a common2019 native build")
    repository = absolute(args.repo_root or ROOT, caller)
    output = absolute(args.output, caller)
    # A virtual environment may select its environment through the executable's
    # symlink location. Preserve that path while still making it absolute.
    interpreter = absolute(args.python or sys.executable, caller, resolve_symlinks=False)
    command = [str(interpreter), "-I", "-S", "-B", str(repository / profile.builder)]
    inputs = []
    for name in ("compiler", "linker", "linker_image16", "parent"):
        value = getattr(args, name)
        if value is not None:
            path = absolute(value, caller)
            inputs.append((name, path))
            command.extend(["--" + name.replace("_", "-"), str(path)])
    command.extend(["--output", str(output)])
    if args.timeout is not None:
        command.extend(["--timeout", str(args.timeout)])
    return Plan(profile, repository, tuple(command), output, args.source_only,
                tuple(inputs), args.timeout if args.timeout is not None else profile.default_stage_timeout)


def identity(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError("file is missing: " + str(path))
    hasher = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
            size += len(block)
    return {"bytes": size, "sha256": hasher.hexdigest()}


def check_inputs(plan):
    if not plan.repository.is_dir():
        raise ValueError("repository does not exist: " + str(plan.repository))
    if not (plan.repository / plan.profile.builder).is_file():
        raise ValueError("selected builder is missing: " + str(plan.repository / plan.profile.builder))
    if os.path.lexists(plan.output):
        raise ValueError("output already exists; use a fresh directory: " + str(plan.output))
    interpreter = Path(plan.argv[0])
    if not interpreter.is_file() or not os.access(interpreter, os.X_OK):
        raise ValueError("Python interpreter is not executable: " + str(interpreter))
    for name, path in plan.inputs:
        expected = plan.profile.parent_sha256 if name == "parent" else TOOL_SHA256[name]
        if identity(path)["sha256"] != expected:
            raise ValueError("fixed " + name.replace("_", "-") + " identity differs: " + str(path))
        if name != "parent" and not os.access(path, os.X_OK):
            raise ValueError("native tool is not executable: " + str(path))


def completed_result(plan):
    """Read the original receipt and actual products; add no qualification claim."""
    report_path = plan.output / "report.json"
    with report_path.open(encoding="utf-8") as stream:
        report = json.load(stream)
    expected_status = "PASS_COMPLETE_SOURCE_BUILD_ONLY" if plan.source_only else plan.profile.build_status
    if report.get("status") != expected_status:
        raise ValueError("original build report did not succeed: " + str(report.get("status")))
    if report.get("functions") != plan.profile.functions or report.get("all_inputs_unchanged") is not True:
        raise ValueError("original function census or input recheck differs")
    source_path = plan.output / plan.profile.source_path
    source = identity(source_path)
    if source["sha256"] != plan.profile.source_sha256 or report.get("source") != source:
        raise ValueError("complete source does not match the selected profile and original report")
    if report.get("native_application_built") is not (not plan.source_only):
        raise ValueError("original native build status differs from the selected mode")
    for name in ("native_application_executed", "torch_executed", "runtime_qualified",
                 "full_pytorch_rewrite_complete"):
        if report.get(name) is not False:
            raise ValueError("original build-only scope changed: " + name)
    products = []
    if not plan.source_only:
        for relative in plan.profile.executable_paths:
            path = plan.output / relative
            product = identity(path)
            if not os.access(path, os.X_OK):
                raise ValueError("built image is not executable: " + str(path))
            if product["sha256"] != report.get("native_sha256"):
                raise ValueError("complete native image differs from the original build report")
            if plan.profile.native_sha256 is not None and product["sha256"] != plan.profile.native_sha256:
                raise ValueError("complete native image differs from the selected fixed profile")
            products.append({"path": str(path), **product})
        if plan.profile.paired and report.get("complete_products_identical") is not True:
            raise ValueError("original paired product comparison did not pass")
    return {
        "status": report["status"],
        "profile": plan.profile.name,
        "functions": plan.profile.functions,
        "original_report": {"path": str(report_path), **identity(report_path)},
        "source": {"path": str(source_path), **source},
        "native_products": products,
        "registered_native_sha256": plan.profile.native_sha256,
        "builder_executed": True,
        "native_application_built": not plan.source_only,
        "runtime_qualified": False,
        "full_pytorch_rewrite_complete": False,
        "canonical_default_changed": False,
    }


def main(argv=None):
    argparser = parser()
    args = argparser.parse_args(argv)
    if args.list_profiles:
        build_flags = (args.profile, args.output, args.compiler, args.linker, args.linker_image16,
                       args.parent, args.timeout, args.python, args.source_only, args.dry_run)
        if any(value is not None and value is not False for value in build_flags):
            argparser.error("--list cannot be combined with build arguments")
        print(json.dumps({"schema": "heptatorch.runtime-cli.profiles.v1", "default_profile": None,
                          "canonical_default_changed": False,
                          "tools": TOOL_SHA256,
                          "profiles": [p.describe() for p in PROFILES.values()]}, sort_keys=True, indent=2))
        return 0
    try:
        plan = make_plan(args)
    except ValueError as error:
        argparser.error(str(error))
    if args.dry_run:
        print(json.dumps(plan.describe(), sort_keys=True, indent=2))
        return 0
    try:
        check_inputs(plan)
    except (OSError, ValueError) as error:
        argparser.error(str(error))
    try:
        result = subprocess.run(plan.argv, cwd=plan.repository, stdin=subprocess.DEVNULL, check=False)
    except KeyboardInterrupt:
        return 130
    except OSError as error:
        print("runtime build could not start: " + str(error), file=sys.stderr)
        return 1
    if result.returncode:
        print("original runtime builder failed with exit status " + str(result.returncode)
              + "; its output is retained at " + str(plan.output), file=sys.stderr)
        return result.returncode if result.returncode > 0 else 128 - result.returncode
    try:
        result = completed_result(plan)
    except (OSError, ValueError, TypeError) as error:
        print("runtime result verification failed: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
