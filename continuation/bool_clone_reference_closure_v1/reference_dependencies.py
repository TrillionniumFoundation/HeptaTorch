"""Resolve the unchanged reference preparation imports before any cold build.

The actual oracle is stopped only inside this separate SOURCE probe at its
first Torch import. The later unchanged preparation executes the whole oracle.
"""
import builtins
import importlib.util
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/bool_clone_reference_closure_v1/"
DYNAMIC_PATH = "tests/rankn_expand_v1/reference.py"
ORACLE_PATH = "tests/layout_extensions_v1/oracle.py"
DYNAMIC_IDENTITY = {
    "blob_sha": "8cc31bd773615cd486794d19902ee39ada6c2d25",
    "bytes": 19646,
    "sha256": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"}
REQUIRED_PATHS = (
    "continuation/i64_incremental_native_v1/prepare_reference.sh",
    "compatibility/pytorch-oracle-lock.json",
    "compatibility/pytorch-reference-requirements.txt",
    "tools/strict_private_reference_v1/dependencies.py",
    ORACLE_PATH, DYNAMIC_PATH, "compatibility/pytorch-official-wheel-members.json",
    "tools/strict_private_reference_v1/prepare.py",
    "tools/strict_private_reference_v1/private-site-packages.pth",
    "tests/rankn_float_copysign_v1/reference_environment.py",
    "tests/pinned_reference_custody.py",
    "tests/private_reference_single_link_v1/source_controls.py",
    "tools/private_reference_single_link_v1/prepare.py",
    "tests/pytorch_oracle.py", "compatibility/upstream-lock.json",
    "tests/current_runtime_process.py")


def require(value, message):
    if not value:
        raise ValueError(message)


def load_module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def oracle_import_probe(root, raw, dynamic_raw, missing=False):
    """Call the original oracle.main, preserving its actual dynamic loader."""
    require(type(missing) is bool and "torch" not in sys.modules,
            "SOURCE probe starts without actual Torch")
    oracle = load_module(raw, root / ORACLE_PATH, "bool_source_original_layout_oracle")
    require(oracle.ROOT == root and callable(oracle.main), "original oracle root and entry")
    original_import = builtins.__import__
    original_spec = importlib.util.spec_from_file_location
    original_module = importlib.util.module_from_spec
    original_argv = sys.argv
    original_meta_path = tuple(sys.meta_path)
    original_capability = os.environ.get("ATEN_CPU_CAPABILITY")
    specs, modules, torch_boundaries = [], [], []
    probe_root = root / PREFIX / "UNUSED_SOURCE_PROBE"
    require(not probe_root.exists() and not probe_root.is_symlink(), "SOURCE probe creates no input tree")

    class BeforeTorchBoundary(Exception):
        pass

    def import_before_torch(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "torch" or name.startswith("torch."):
            torch_boundaries.append({"name": name, "fromlist": list(fromlist or ()), "level": level})
            raise BeforeTorchBoundary("SOURCE boundary before first real Torch import")
        return original_import(name, globals, locals, fromlist, level)

    def traced_spec(name, location, *args, **kwargs):
        require(name == "layout_oracle_custody" and Path(location) == root / DYNAMIC_PATH
                and not args and not kwargs, "one exact original dynamic import")
        specs.append({"name": name, "path": str(location)})
        if missing:
            raise FileNotFoundError("SOURCE negative missing fixed dynamic module")
        spec = original_spec(name, location)
        require(spec is not None and spec.origin == str(root / DYNAMIC_PATH)
                and spec.loader is not None, "actual original SourceFileLoader spec")
        return spec

    def traced_module(spec):
        require(spec.name == "layout_oracle_custody"
                and spec.origin == str(root / DYNAMIC_PATH),
                "one exact original module_from_spec")
        value = original_module(spec)
        modules.append(value)
        return value

    outcome = None
    try:
        builtins.__import__ = import_before_torch
        importlib.util.spec_from_file_location = traced_spec
        importlib.util.module_from_spec = traced_module
        sys.argv = [str(root / ORACLE_PATH), "--wheel", str(probe_root / "unused.whl"),
                    "--install-report", str(probe_root / "unused-install.json"),
                    "--output", str(probe_root / "unused-output.json")]
        try:
            oracle.main()
        except BeforeTorchBoundary as error:
            require(not missing and str(error) == "SOURCE boundary before first real Torch import",
                    "only positive SOURCE probe reaches deliberate before-Torch boundary")
            outcome = "COMPLETE_DYNAMIC_LOAD_REACHED_BEFORE_TORCH_BOUNDARY"
        except FileNotFoundError as error:
            require(missing and str(error) == "SOURCE negative missing fixed dynamic module",
                    "only the declared SOURCE missing dependency refusal")
            outcome = "MISSING_DYNAMIC_DEPENDENCY_REFUSED_BEFORE_TORCH"
        else:
            raise ValueError("SOURCE oracle probe must never complete actual oracle execution")
    finally:
        builtins.__import__ = original_import
        importlib.util.spec_from_file_location = original_spec
        importlib.util.module_from_spec = original_module
        sys.argv = original_argv
        if original_capability is None:
            os.environ.pop("ATEN_CPU_CAPABILITY", None)
        else:
            os.environ["ATEN_CPU_CAPABILITY"] = original_capability
    require(builtins.__import__ is original_import
            and importlib.util.spec_from_file_location is original_spec
            and importlib.util.module_from_spec is original_module
            and sys.argv is original_argv and tuple(sys.meta_path) == original_meta_path
            and os.environ.get("ATEN_CPU_CAPABILITY") == original_capability
            and "torch" not in sys.modules and not probe_root.exists(),
            "entire SOURCE import/argv/environment boundary restored without Torch or files")
    require(specs == [{"name": "layout_oracle_custody", "path": str(root / DYNAMIC_PATH)}],
            "original main really attempted its exact dynamic dependency")
    if missing:
        require(not modules and not torch_boundaries, "missing dependency cannot reach Torch boundary")
        return {"control": "original-oracle-missing-dynamic-dependency",
                "expected_rejection": True, "outcome": outcome, "dynamic_specs": specs,
                "complete_dynamic_module_loaded": False, "Torch_import_attempts": 0}
    require(len(modules) == 1 and torch_boundaries == [{"name": "torch", "fromlist": [], "level": 0}],
            "one whole dynamic module completes before first real Torch import")
    target = modules[0]
    require(target.__file__ == str(root / DYNAMIC_PATH)
            and target.VERSION == "2.15.0+cpu"
            and target.GIT == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
            and all(type(getattr(target, name, None)) is types.FunctionType
                    and getattr(target, name).__code__.co_filename == str(root / DYNAMIC_PATH)
                    for name in ("need", "file_identity", "installed_members")),
            "complete unchanged custody library actually loaded by original oracle")
    require((root / DYNAMIC_PATH).read_bytes() == dynamic_raw,
            "actual dynamically imported complete source remains unchanged")
    return {"control": "original-oracle-complete-dynamic-dependency",
            "expected_rejection": False, "outcome": outcome, "dynamic_specs": specs,
            "complete_dynamic_module_loaded": True, "Torch_import_attempts": 1,
            "Torch_import_deliberately_blocked_for_SOURCE_only": True}


def source_controls(A, custody, root, W):
    """Bind the full declared preparation closure and exercise its import boundary."""
    root = Path(root)
    require(__debug__ and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and Path.cwd() == root, "original isolated same-job SOURCE process")
    original_pin = W["original_workflow"]
    require(original_pin == {
        "path": PREFIX + "retained/original-workflow-input.json",
        "blob_sha": "18639c741636a312f09d0d21c84a6fa2576b9fab",
        "bytes": 64276,
        "sha256": "f3bca3895cb85ad4de016558a7f40c00c2b019727cb7619dec7f049788a645ed"},
        "entire actual-failed workflow contract fixed independently")
    baseline = A.decode(custody.read(root / original_pin["path"], original_pin))
    changed_fields = {"programs", "execution", "console", "files",
                      "file_count", "python_count", "full_file_bytes"}
    require(set(W) == set(baseline) | {"original_workflow", "reference_dependencies"}
            and all(A.same(W[key], baseline[key]) for key in baseline if key not in changed_fields),
            "every original numeric, source, reference, carrier, budget and deadline field unchanged")
    require(W["execution"] == dict(
        job="bool-clone-reference-closure", runner="ubuntu-24.04", machine="x86_64",
        current_checkout=".bool-clone-closure-current",
        retained_checkout=".bool-clone-closure-retained",
        scope_basename="heptatorch-bool-clone-reference-closure"),
        "independent new job and paths")
    require(set(W["programs"]) == set(baseline["programs"]) | {"reference_dependencies"}
            and all(W["programs"][name] == baseline["programs"][name]
                    for name in baseline["programs"] if name not in ("runner", "cold", "emit")),
            "all original supervisors, prepare shell and readers unchanged")
    require(W["programs"]["runner"]["path"] == PREFIX + "run_native.py"
            and W["programs"]["cold"]["path"] == PREFIX + "cold_images.py"
            and W["programs"]["emit"]["path"] == PREFIX + "emit_outputs.py"
            and W["programs"]["reference_dependencies"]["path"] == PREFIX + "reference_dependencies.py",
            "four exact new source entry paths")
    own_pin = W["programs"]["reference_dependencies"]
    require(Path(__file__).absolute() == root / own_pin["path"],
            "executing the complete fixed dependency SOURCE entry")
    custody.read(root / own_pin["path"], own_pin)
    files = {pin["path"]: pin for pin in W["files"]}
    old_files = {pin["path"]: pin for pin in baseline["files"]}
    require(len(files) == len(W["files"]) and len(old_files) == 73
            and all(files.get(path) == pin for path, pin in old_files.items()),
            "all73 previously executed input files retained byte-for-byte")
    new_names = {PREFIX + "run_native.py", PREFIX + "cold_images.py",
                 PREFIX + "emit_outputs.py", PREFIX + "reference_dependencies.py",
                 original_pin["path"], DYNAMIC_PATH}
    require(set(files) - set(old_files) == new_names and len(files) == 79
            and files[DYNAMIC_PATH] == dict(path=DYNAMIC_PATH, **DYNAMIC_IDENTITY),
            "only six explicit dependency/source additions to original73")
    original_roles = baseline["console"]["roles"]
    new_role = ["reference-dependency-SOURCE", "reference-dependency-source.json"]
    require(W["console"]["roles"] == original_roles[:1] + [new_role] + original_roles[1:]
            and len(W["console"]["roles"]) == 137
            and all(W["console"][key] == baseline["console"][key]
                    for key in baseline["console"] if key != "roles")
            and W["console"]["one_shared_budget_bytes"] == 2 * 1024 * 1024,
            "all136 original roles retained and original2MiB total budget unchanged")
    closure = W["reference_dependencies"]
    require(closure["schema"] == "heptatorch.bool-clone.reference-import-closure.v1"
            and closure["dynamic_module"] == files[DYNAMIC_PATH]
            and len(closure["repository_files"]) == len(REQUIRED_PATHS) == 16
            and {p["path"] for p in closure["repository_files"]} == set(REQUIRED_PATHS)
            and all(p == files[p["path"]] for p in closure["repository_files"]),
            "full fixed preparation import/custody source closure")
    raw = {path: custody.read(root / path, files[path]) for path in REQUIRED_PATHS}
    for path, body in raw.items():
        if path.endswith(".py"):
            compile(body, str(root / path), "exec", dont_inherit=True, optimize=0)
    require(A.identity(raw[DYNAMIC_PATH]) == DYNAMIC_IDENTITY,
            "entire original missing dynamic module")
    positive = oracle_import_probe(root, raw[ORACLE_PATH], raw[DYNAMIC_PATH], False)
    negative = oracle_import_probe(root, raw[ORACLE_PATH], raw[DYNAMIC_PATH], True)
    require(positive["complete_dynamic_module_loaded"] is True
            and positive["expected_rejection"] is False
            and negative["expected_rejection"] is True,
            "actual positive and missing-dependency SOURCE paths")

    modules = {}
    for name, path in (
        ("dependencies", "tools/strict_private_reference_v1/dependencies.py"),
        ("strict_prepare", "tools/strict_private_reference_v1/prepare.py"),
        ("independent_prepare", "tools/private_reference_single_link_v1/prepare.py")):
        modules[name] = load_module(raw[path], root / path, "bool_closure_" + name)
    oracle_lock, numpy, dependency_pins = modules["dependencies"].fixed()
    lock_pin = files["compatibility/pytorch-oracle-lock.json"]
    requirements_pin = files["compatibility/pytorch-reference-requirements.txt"]
    require(dependency_pins == dict(oracle_lock_sha256=lock_pin["sha256"],
                                    support_requirements_sha256=requirements_pin["sha256"])
            and oracle_lock["git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
            and modules["strict_prepare"].ROOT == root
            and modules["strict_prepare"].ENVIRONMENT ==
                files["tests/rankn_float_copysign_v1/reference_environment.py"]["sha256"]
            and modules["strict_prepare"].WHEEL == oracle_lock["wheel"]["sha256"],
            "actual original prepare/dependency relative roots and unchanged pins")
    independent = modules["independent_prepare"]
    require(independent.H == files["tests/pinned_reference_custody.py"]
            and independent.V == files["tests/rankn_float_copysign_v1/reference_environment.py"],
            "complete original independent-preparation dynamic bindings")
    loaded = []
    C = independent.module(root, independent.H, "bool_closure_original_custody", loaded)
    V = independent.module(root, independent.V, "bool_closure_original_environment", loaded)
    require(len(loaded) == 2 and callable(C.prepare_installed) and callable(C.wheel_anchor)
            and callable(V.verify) and "torch" not in sys.modules,
            "both later original dynamic modules really import without Torch")
    anchor = A.decode(raw["compatibility/pytorch-official-wheel-members.json"])
    immutable = C.immutable_members(anchor)
    require(len(immutable) == 12567 and C.WHEEL_MEMBERS ==
            files["compatibility/pytorch-official-wheel-members.json"]["sha256"]
            and C.SUPPORT == files["tests/pytorch_oracle.py"]["sha256"]
            and C.LOCK == lock_pin["sha256"]
            and C.INVENTORY == files["compatibility/upstream-lock.json"]["sha256"]
            and C.REQUIREMENTS == requirements_pin["sha256"]
            and C.SUPERVISOR == files["tests/current_runtime_process.py"]["sha256"],
            "all later original custody source identities close over checked-in files")
    for path in REQUIRED_PATHS:
        require(custody.read(root / path, files[path]) == raw[path],
                "complete SOURCE dependency bytes unchanged after actual module loads")
    require("torch" not in sys.modules, "no actual Torch import during dependency SOURCE")
    return dict(schema="heptatorch.bool-clone.reference-dependency-source.v1",
        status="PASS_COMPLETE_REFERENCE_DEPENDENCY_SOURCE_ONLY",
        original_workflow=original_pin,
        complete_repository_files={path: files[path] for path in REQUIRED_PATHS},
        actual_original_oracle_prefix_controls=[positive, negative],
        control_total=2, positive=1, negative=1,
        complete_later_original_loader_observations=loaded,
        original_dependency_lock_return=dict(oracle=oracle_lock, numpy=numpy, pins=dependency_pins),
        original_immutable_anchor_member_count=len(immutable),
        original_oracle_full_execution_performed=False,
        original_oracle_and_prepare_source_bytes_unchanged=True,
        complete_original_source_and_numeric_configuration_unchanged=True,
        original_all136_console_roles_retained=True, one_shared_console_bytes=2 * 1024 * 1024,
        original_all14_limits_and_all_deadlines_unchanged=True,
        actual_CPython_SOURCE=True, actual_Torch=False, actual_HIA=False,
        wheel_archive_verified_here=False, private_installation_verified_here=False,
        numerical_reference_executed=False, native_numeric_qualification=False,
        qualification=False)
