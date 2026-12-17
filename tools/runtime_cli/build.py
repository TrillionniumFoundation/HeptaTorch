#!/usr/bin/env python3
"""Select an explicit complete HIA runtime builder without changing the default."""

import argparse
from dataclasses import dataclass
import hashlib
import importlib.util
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
    extension_base: str | None = None
    legacy_f64_rounding: bool = False
    extension_generation: int = 1
    fixed_parent_schema: str | None = None
    component_sources: tuple[tuple[str, str], ...] = ()
    complete_reader: tuple[str, str] | None = None

    @property
    def report_path(self):
        return "build.json" if self.extension_base or self.fixed_parent_schema else "report.json"

    @property
    def uses_image16(self):
        return self.paired or self.extension_base == "chain2414" or self.fixed_parent_schema is not None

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
            "source_only_supported": not self.paired and self.complete_reader is None,
            "source_only_requires_parent": self.complete_reader is None and (self.extension_base == "chain2414" or self.fixed_parent_schema is not None),
            "native_build_requires_parent": self.fixed_parent_schema is not None,
            "fixed_parent_schema": self.fixed_parent_schema,
            "required_component_sources": dict(self.component_sources),
            "timeout_override_supported": self.complete_reader is None,
            "complete_receipt_reader": self.complete_reader[0] if self.complete_reader else None,
            "extension_base": self.extension_base,
            "legacy_f64_rounding": self.legacy_f64_rounding,
            "extension_generation": self.extension_generation,
            "default_stage_timeout_seconds": self.default_stage_timeout,
            "provided_parent_functions": self.parent_functions,
            "provided_parent_sha256": self.parent_sha256,
            "report_path": self.report_path,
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
        Profile(
            "extensions2035", "tools/current_runtime/rankn_extensions_v1/build.py",
            "Rank-N F32/F64 rounding and six-dtype cat/stack on common2019.",
            2035, "f6e1717ea1c350e843e800a4283362e6fcb73a3d99375fad1894b7f673cbedc2",
            "10f8f5001a0d4f67c67c0fa7c97de98c5431a4a37547e402a0ce5baefcc5d8b3",
            "PASS_NATIVE_BUILD_ONLY", False, 900,
            2019, "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
            "common2019", False,
        ),
        Profile(
            "extensions2431", "tools/current_runtime/rankn_extensions_v1/build.py",
            "Rank-N extensions and legacy F64 repair on chained strided autograd.",
            2431, "dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d",
            "2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2",
            "PASS_NATIVE_BUILD_ONLY", False, 3600,
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "chain2414", True,
        ),
        Profile(
            "extensions2455", "tools/current_runtime/rankn_extensions_v2/build.py",
            "Cumulative read-only validation, argmin/argmax and six-dtype copying with prior extensions.",
            2455, "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e",
            "f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb",
            "PASS_NATIVE_BUILD_ONLY", False, 3600,
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "chain2414", True, 2,
        ),
        Profile(
            "extensions2484", "tools/current_runtime/rankn_extensions_v3/build.py",
            "Cumulative six-dtype logical reductions and disjoint chained-layout AD with all prior extensions.",
            2484, "3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6",
            "8cb576ed678d6d27c56667c3abfd5b8136c5797bbba566e02df5cc72108ea919",
            "PASS_NATIVE_BUILD_ONLY", False, 3600,
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "chain2414", True, 3,
        ),
        Profile(
            "extensions2506", "tools/current_runtime/rankn_extensions_v4/build.py",
            "Cumulative differentiable F32 clone, chained-layout AD and six-dtype operations.",
            2506, "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14",
            "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1",
            "PASS_NATIVE_BUILD_ONLY", False, 3600,
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "chain2414", True, 4,
        ),
        Profile(
            "extensions2527", "tools/current_runtime/rankn_extensions_v5/build.py",
            "Cumulative six-dtype noAD minimum/maximum with all preceding clone and layout features.",
            2527, "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1",
            "bed909136ff7f3510550ab2fc01fd3a16edb01bb670356844019d18a8288ba2b",
            "PASS_NATIVE_BUILD_ONLY", False, 3600,
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "chain2414", True, 5,
        ),
        Profile(
            "extensions2537", "tools/current_runtime/rankn_extensions_v6/build.py",
            "Cumulative six-dtype mixed comparisons with Bool outputs and all preceding features.",
            2537, "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a",
            "1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42",
            "PASS_NATIVE_BUILD_ONLY", False, 3600,
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "chain2414", True, 6,
        ),
        Profile(
            "extensions2544", "tools/current_runtime/rankn_extensions_v7/build.py",
            "Cumulative six-dtype logical AND/OR/XOR with Bool outputs and all preceding features.",
            2544, "7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e",
            "7ac28346edef60e064a6ededc3ecc3c9b4088d5590473dedb879b06eddce62b5",
            "PASS_NATIVE_BUILD_ONLY", False, 3600,
            2414, "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
            "chain2414", True, 7,
        ),
        Profile(
            "common2699", "tools/current_runtime/rankn_retained_leaf_layout_v1/build.py",
            "Unified typed classification, logical operations and retained leaf layouts.",
            2699, "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503",
            "021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5",
            "PASS_COMPLETE_NATIVE_BUILD_ONLY", False, 1800,
            2678, "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7",
            fixed_parent_schema="heptatorch.common2699.build.v1",
        ),
        Profile(
            "common2711", "tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py",
            "F32 clone leaf overlap and retained-gradient layouts on common2699.",
            2711, "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53",
            "56f847253bbac1256714b503accb8465f25021ba073bf3b0d74aa45a2861c39d",
            "PASS_COMPLETE_NATIVE_BUILD_ONLY", False, 1800,
            2699, "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503",
            fixed_parent_schema="heptatorch.common2711.build.v1",
        ),
        Profile(
            "common2712", "tools/current_runtime/f64_leaf_seed_version_v1/build.py",
            "Dense F64 direct-leaf gradient Version repair on common2711.",
            2712, "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026",
            "dbd468dc988b3e323114cf6a0ba2a3846c09cb2c3c3c37102cb76f865ab06701",
            "PASS_COMPLETE_NATIVE_BUILD_ONLY", False, 1800,
            2711, "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53",
            fixed_parent_schema="heptatorch.common2712.build.v1",
        ),
        Profile(
            "common2757", "tools/current_runtime/common_frontier2757_v1/build.py",
            "Shared F32 and Half/BF16 clone, signed I64 gcd/lcm and F64 gradient Version runtime.",
            2757, "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3",
            "27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a",
            "PASS_COMPLETE_NATIVE_BUILD_ONLY", False, 1800,
            2711, "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53",
            fixed_parent_schema="heptatorch.common2757.build.v1",
            component_sources=(
                ("typed", "8b3ec3da3d283bb2c345883bef008b672e46deaec6b27680088067080399105e"),
                ("gcd", "c11d8cbfda0cac223ff2a8ef3d9619a05c48e75dedf4d5361a55c4e75aa5aea6"),
                ("f64", "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"),
            ),
            complete_reader=("tests/common_frontier2757_v1/binding.py",
                             "8321d1f69cd198c15be1023fc48716ddf7f664b66285913c172eea8dad68f12f"),
        ),
        Profile(
            "typed2765", "tools/current_runtime/typed_clone_inline_v1/build.py",
            "Scalar and rank1-through4 Half/BF16 clone gradients on the shared common2757 runtime.",
            2765, "500767f842d772ca4e4870e3ad63983d6c3a0ebba3259ab8abcb204df8fcee44",
            "723fed5a9e2832d1fc6497b0d51dd205a212c0b5964d1f483e8e243663f104f0",
            "PASS_COMPLETE_NATIVE_BUILD_ONLY", False, 1800,
            2757, "3683993a43f03bd068aac6f6fd7dbc2849f0a19e1e85b394204ddd7c1941ecd3",
            fixed_parent_schema="heptatorch.typed-inline-clone2765.build.v1",
            complete_reader=("tests/typed_clone_inline_v1/binding.py",
                             "0ac96c5e6661bbf67354cf68b179253d77679506a7e1f4b5b6d23b3a5a1da1b5"),
        ),
        Profile(
            "typedview2776", "tools/current_runtime/typed_clone_view_common2765_v1/build.py",
            "Direct rank5-through64 Half/BF16 leaf views and clone gradients on the shared typed2765 runtime.",
            2776, "89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2",
            "6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb",
            "PASS_COMPLETE_NATIVE_BUILD_ONLY", False, 1800,
            2765, "500767f842d772ca4e4870e3ad63983d6c3a0ebba3259ab8abcb204df8fcee44",
            fixed_parent_schema="heptatorch.typed-view-clone2776.build.v1",
            component_sources=(
                ("ancestor", "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"),
                ("view", "f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6"),
            ),
            complete_reader=("tests/typed_clone_view_common2765_v1/binding.py",
                             "74b21303c57b4fa9caa1119af77893a84ee76ed0ce27c9fc6b26ea3f40acb982"),
        ),
    )
}


COMPONENT_FLAGS = tuple(dict.fromkeys(
    name for profile in PROFILES.values() for name, unused in profile.component_sources
))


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
            "report": str(self.output / self.profile.report_path),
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
    result.add_argument("--linker-image16", type=Path, help="Pinned image16 linker for larger profiles.")
    result.add_argument("--parent", type=Path, help="Exact parent HIA source named by the selected profile.")
    for name in COMPONENT_FLAGS:
        result.add_argument("--" + name, type=Path,
                            help="Exact " + name + " HIA source for profiles that require this component.")
    result.add_argument("--source-only", action="store_true",
                        help="Compose source without native tools; fixed-parent profiles require their exact parent.")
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
    component_names = {name for name, unused in profile.component_sources}
    for name in COMPONENT_FLAGS:
        value = getattr(args, name)
        if name in component_names and value is None:
            raise ValueError(profile.name + " requires its exact --" + name)
        if name not in component_names and value is not None:
            raise ValueError(profile.name + " does not accept --" + name)
    if profile.complete_reader:
        if args.source_only:
            raise ValueError("--source-only is not supported by " + profile.name)
        if args.timeout is not None:
            raise ValueError(profile.name + " preserves its fixed stage timeouts; --timeout is not supported")
    if profile.fixed_parent_schema:
        if args.parent is None:
            raise ValueError(profile.name + " requires its exact --parent")
        if args.linker is not None:
            raise ValueError(profile.name + " uses --linker-image16 and does not accept --linker")
    if args.source_only:
        if profile.paired:
            raise ValueError("--source-only is not supported by " + profile.name)
        if any(getattr(args, name) is not None for name in
               ("compiler", "linker", "linker_image16")):
            raise ValueError("--source-only does not accept native tools")
        if profile.extension_base == "chain2414" and args.parent is None:
            raise ValueError("source-only " + profile.name + " requires its exact --parent")
    elif args.compiler is None:
        raise ValueError("--compiler is required for a native build")
    if args.parent is not None and profile.parent_sha256 is None:
        raise ValueError(profile.name + " does not accept --parent")
    if profile.uses_image16:
        if not args.source_only and args.linker_image16 is None:
            raise ValueError("--linker-image16 is required for " + profile.name)
        if not args.source_only and args.parent is None and args.linker is None:
            raise ValueError("--linker is required to reconstruct the parent; or supply its exact --parent")
    else:
        if args.linker_image16 is not None:
            raise ValueError(profile.name + " does not accept --linker-image16")
        if not args.source_only and args.linker is None:
            raise ValueError("--linker is required for " + profile.name)
    repository = absolute(args.repo_root or ROOT, caller)
    output = absolute(args.output, caller)
    # A virtual environment may select its environment through the executable's
    # symlink location. Preserve that path while still making it absolute.
    interpreter = absolute(args.python or sys.executable, caller, resolve_symlinks=False)
    command = [str(interpreter), "-I", "-S", "-B", str(repository / profile.builder)]
    if profile.extension_base:
        command.extend(["--base", profile.extension_base])
        if profile.legacy_f64_rounding and profile.extension_generation == 1:
            command.append("--legacy-f64-rounding")
        if args.source_only:
            command.append("--source-only")
    elif profile.fixed_parent_schema and args.source_only:
        command.append("--source-only")
    inputs = []
    for name in ("compiler", "linker", "linker_image16", "parent",
                 *(name for name, unused in profile.component_sources)):
        value = getattr(args, name)
        if value is not None:
            path = absolute(value, caller)
            inputs.append((name, path))
            command.extend(["--" + name.replace("_", "-"), str(path)])
    command.extend(["--output", str(output)])
    if profile.complete_reader:
        command.extend(["--repo-root", str(repository)])
    if args.timeout is not None or profile.extension_base == "chain2414":
        command.extend(["--timeout", str(args.timeout if args.timeout is not None else profile.default_stage_timeout)])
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
        expected = (plan.profile.parent_sha256 if name == "parent" else
                    dict(plan.profile.component_sources).get(name, TOOL_SHA256.get(name)))
        if identity(path)["sha256"] != expected:
            raise ValueError("fixed " + name.replace("_", "-") + " identity differs: " + str(path))
        if name in TOOL_SHA256 and not os.access(path, os.X_OK):
            raise ValueError("native tool is not executable: " + str(path))


def completed_fixed_parent_result(plan, report):
    """Verify the original image16 receipt format against this exact profile."""
    profile = plan.profile
    expected_status = "PASS_COMPLETE_SOURCE_ONLY" if plan.source_only else profile.build_status
    if report.get("schema") != profile.fixed_parent_schema or report.get("status") != expected_status:
        raise ValueError("fixed-parent build schema or status differs")
    if report.get("functions") != profile.functions:
        raise ValueError("fixed-parent function census differs")
    for name in ("native_executed", "runtime_qualified", "full_pytorch_rewrite_complete"):
        if report.get(name) is not False:
            raise ValueError("original build-only scope changed: " + name)

    def verified(record, path):
        path = Path(path).resolve()
        actual = {"path": str(path), **identity(path)}
        if record != actual:
            raise ValueError("recorded complete file changed: " + str(path))
        return actual

    source = verified(report.get("source"), plan.output / profile.source_path)
    if source["sha256"] != profile.source_sha256:
        raise ValueError("complete source does not match the selected profile")
    inputs = dict(plan.inputs)
    parent = verified(report.get("parent"), inputs["parent"])
    if parent["sha256"] != profile.parent_sha256:
        raise ValueError("fixed parent identity differs after the build")
    verified(report.get("builder"), plan.repository / profile.builder)
    driver = plan.repository / "tools/current_runtime/rankn_logical_not_v2/build.py"
    verified(report.get("original_build_driver"), driver)
    verified(report.get("source_admission"), plan.output / "source-admission.json")
    admission = json.loads((plan.output / "source-admission.json").read_bytes())
    if (admission.get("functions") != profile.functions
            or admission.get("parent_functions") != profile.parent_functions
            or admission.get("source_sha256") != profile.source_sha256
            or admission.get("parent_source_sha256") != profile.parent_sha256):
        raise ValueError("complete source admission differs from the selected composition")

    expected_tools = () if plan.source_only else ("compiler", "linker_image16")
    if set(report.get("tools", {})) != set(expected_tools):
        raise ValueError("fixed-parent tool population differs")
    for name in expected_tools:
        actual = verified(report["tools"][name], inputs[name])
        if actual["sha256"] != TOOL_SHA256[name]:
            raise ValueError("native tool identity differs after the build: " + name)
    processes = report.get("processes", [])
    expected_processes = [] if plan.source_only else ["partition", "native"]
    if [p.get("name") for p in processes] != expected_processes:
        raise ValueError("fixed-parent build process population differs")
    for process in processes:
        if (process.get("exit_code") != 0 or process.get("timed_out") is not False
                or process.get("stdout_EOF") is not True or process.get("stderr_EOF") is not True):
            raise ValueError("incomplete original build process: " + process["name"])
        for stream in ("stdout", "stderr"):
            actual = verified(process.get(stream), plan.output / (process["name"] + "." + stream))
            if stream == "stderr" and actual["bytes"]:
                raise ValueError("original build process wrote stderr: " + process["name"])

    products = []
    if not plan.source_only:
        native_path = plan.output / "native/heptatorch"
        product = verified(report.get("native"), native_path)
        if product["sha256"] != profile.native_sha256 or not os.access(native_path, os.X_OK):
            raise ValueError("native image differs from the selected fixed profile")
        verified(report.get("native_build"), plan.output / "native/build.json")
        native = json.loads((plan.output / "native/build.json").read_bytes())
        if (native.get("schema") != "heptatorch.complete-runtime-build.v1"
                or native.get("status") != "PASS_NATIVE_BUILD_ONLY"
                or native.get("functions") != profile.functions
                or native.get("complete_core_bodies_matched") != profile.functions
                or native.get("source_sha256") != profile.source_sha256
                or native.get("native_sha256") != profile.native_sha256
                or native.get("all_inputs_unchanged") is not True
                or native.get("objects_reused") is not False
                or native.get("link_exit") != 0
                or native.get("units_planned") != report.get("units")
                or native.get("compiler_sha256") != TOOL_SHA256["compiler"]
                or native.get("linker_sha256") != TOOL_SHA256["linker_image16"]):
            raise ValueError("complete native build receipt differs from the fixed profile")
        for name in ("historical_runtime_executed", "result_executable_executed",
                     "torch_executed", "runtime_qualified", "full_pytorch_rewrite_complete"):
            if native.get(name) is not False:
                raise ValueError("native build-only scope changed: " + name)
        units = native.get("units_planned")
        if (type(units) is not int or units <= 0
                or len(native.get("units", [])) != units
                or len(native.get("processes", [])) != units + 1):
            raise ValueError("native unit or process population differs")
        products.append(product)
    elif any(key in report for key in ("native", "native_build", "units")):
        raise ValueError("source-only receipt unexpectedly claims native products")
    return {
        "status": report["status"], "profile": profile.name, "functions": profile.functions,
        "original_report": {"path": str(plan.output / profile.report_path),
                            **identity(plan.output / profile.report_path)},
        "source": source, "native_products": products,
        "registered_native_sha256": profile.native_sha256,
        "builder_executed": True, "native_application_built": not plan.source_only,
        "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
        "canonical_default_changed": False,
    }


def completed_component_result(plan, report):
    """Use the original complete artifact reader for the exact selected native runtime."""
    profile = plan.profile
    if (plan.source_only or report.get("schema") != profile.fixed_parent_schema
            or report.get("status") != profile.build_status
            or report.get("functions") != profile.functions
            or not profile.complete_reader):
        raise ValueError("complete component build schema, mode or population differs")
    inputs = dict(plan.inputs)
    expected = dict(profile.component_sources, parent=profile.parent_sha256)
    expected.update({name: TOOL_SHA256[name] for name in ("compiler", "linker_image16")})
    if set(inputs) != set(expected):
        raise ValueError("complete component input population differs")
    records = dict(report.get("components", {}), parent=report.get("parent"))
    records.update(report.get("tools", {}))
    if set(records) != set(expected):
        raise ValueError("recorded component or tool population differs")
    for name, digest in expected.items():
        path = inputs[name].resolve()
        actual = {"path": str(path), **identity(path)}
        if records[name] != actual or actual["sha256"] != digest:
            raise ValueError("actual component input differs: " + name)
    reader_path = plan.repository / profile.complete_reader[0]
    reader_identity = identity(reader_path)
    if reader_identity["sha256"] != profile.complete_reader[1]:
        raise ValueError("complete component receipt reader differs")
    spec = importlib.util.spec_from_file_location("runtime_cli_exact_component_reader", reader_path)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    native_path = plan.output / "native/heptatorch"
    proof = reader.bind(plan.output / "native/build.json", native_path,
                        parent_source=inputs["parent"],
                        **{name + "_source": inputs[name] for name, unused in profile.component_sources})
    if (identity(reader_path) != reader_identity
            or proof.get("functions") != profile.functions
            or proof.get("source_sha256") != profile.source_sha256
            or proof.get("native_sha256") != profile.native_sha256
            or proof.get("exact_full_artifact_reader") is not True
            or proof.get("exact_source_reconstructed") is not True
            or proof.get("independent_complete_parent_byte_inverse") is not True
            or proof.get("component_numerical_qualification_transferred") is not False
            or not os.access(native_path, os.X_OK)):
        raise ValueError("complete component source and cold artifact admission differs")
    source = {"path": str(plan.output / profile.source_path),
              **identity(plan.output / profile.source_path)}
    product = {"path": str(native_path), **identity(native_path)}
    return {
        "status": report["status"], "profile": profile.name, "functions": profile.functions,
        "original_report": {"path": str(plan.output / profile.report_path),
                            **identity(plan.output / profile.report_path)},
        "source": source, "native_products": [product],
        "registered_native_sha256": profile.native_sha256,
        "builder_executed": True, "native_application_built": True,
        "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
        "canonical_default_changed": False, "complete_component_sources": records,
        "complete_artifact_reader": {"path": str(reader_path), **reader_identity},
        "native_units_verified": len(proof["objects"]),
        "complete_outer_build_verified": proof["complete_outer_build"]["all_three_outer_processes_read_completely"],
    }


def completed_result(plan):
    """Read the original receipt and actual products; add no qualification claim."""
    report_path = plan.output / plan.profile.report_path
    with report_path.open(encoding="utf-8") as stream:
        report = json.load(stream)
    if plan.profile.complete_reader:
        return completed_component_result(plan, report)
    if plan.profile.fixed_parent_schema:
        return completed_fixed_parent_result(plan, report)
    source_status = "PASS_SOURCE_BUILD_ONLY" if plan.profile.extension_base else "PASS_COMPLETE_SOURCE_BUILD_ONLY"
    expected_status = source_status if plan.source_only else plan.profile.build_status
    if report.get("status") != expected_status:
        raise ValueError("original build report did not succeed: " + str(report.get("status")))
    integrity_field = "all_bound_inputs_unchanged" if plan.profile.extension_base else "all_inputs_unchanged"
    if report.get("functions") != plan.profile.functions or report.get(integrity_field) is not True:
        raise ValueError("original function census or input recheck differs")
    if plan.profile.extension_generation in (2, 3, 4, 5, 6, 7):
        features = ["rounding", "join_promotion", "legacy_f64_rounding",
                    "readonly_validation", "arg_reduce", "to_copy"]
        if plan.profile.extension_generation >= 3:
            features.extend(["logical_reduce", "chained_layout"])
        if plan.profile.extension_generation >= 4:
            features.append("clone_autograd")
        if plan.profile.extension_generation >= 5:
            features.append("minmax")
        if plan.profile.extension_generation >= 6:
            features.append("mixed_compare")
        if plan.profile.extension_generation == 7:
            features.append("logical_binary")
        expected_schema = "heptatorch.rankn-extensions.build.v" + str(plan.profile.extension_generation)
        if (report.get("schema") != expected_schema
                or report.get("requested_features") != features):
            raise ValueError("cumulative feature selection differs from the fixed profile")
        for name in features:
            directory = plan.output / name
            stage = {"source": identity(directory / "aggregate.hepta"),
                     "admission": identity(directory / "source-admission.json")}
            if report.get(name) != stage:
                raise ValueError("complete cumulative source stage differs: " + name)
        for path, expected in report.get("inputs", {}).items():
            if identity(Path(path)) != expected:
                raise ValueError("complete cumulative build input changed: " + path)
    legacy_selection = report.get("legacy_f64_rounding")
    if plan.profile.extension_base and isinstance(legacy_selection, dict):
        # The first integrated builder records the completed stage under the
        # selection key. Admit that original format only after checking both
        # complete physical stage files against the recorded identities.
        directory = plan.output / "legacy_f64_rounding"
        stage = {"source": identity(directory / "aggregate.hepta"),
                 "admission": identity(directory / "source-admission.json")}
        if legacy_selection != stage:
            raise ValueError("legacy F64 stage differs from its complete physical files")
        legacy_selection = True
    if plan.profile.extension_base and (
            report.get("base") != plan.profile.extension_base
            or report.get("parent_sha256") != plan.profile.parent_sha256
            or report.get("parent_functions") != plan.profile.parent_functions
            or legacy_selection is not plan.profile.legacy_f64_rounding):
        raise ValueError("extension base or repair selection differs from the fixed profile")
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
            report_matches = (report.get("native") == product if plan.profile.extension_base
                              else product["sha256"] == report.get("native_sha256"))
            if not report_matches:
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
                       args.parent, args.timeout, args.python, args.source_only, args.dry_run,
                       *(getattr(args, name) for name in COMPONENT_FLAGS))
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
