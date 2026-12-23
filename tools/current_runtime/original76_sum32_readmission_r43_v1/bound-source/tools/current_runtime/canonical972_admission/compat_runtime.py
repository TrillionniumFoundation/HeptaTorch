#!/usr/bin/env python3
"""Explicit actual-source admission and separately labelled historical source proofs."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import types

HERE = Path(__file__).resolve().parent
ORIGINAL_INPUTS_SHA256 = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
ADDITIONAL_ORIGINAL_INPUTS = {
    "tests/current_runtime_original35/observer.py":
    "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None, bind=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "regular canonical admission input: " + str(path))
    raw = bind(path, expected) if bind else path.read_bytes()
    need(expected is None or sha(raw) == expected, "admission input changed: " + str(path))
    return raw


def configuration(bind=None):
    raw = read(HERE / "run-config.json", bind=bind)
    config = json.loads(raw)
    need(config["schema"] == "heptatorch.canonical-current-isolated-admission.v1"
         and config["native_execution_performed_by_preparation"] is False
         and config["whole_pytorch_rewrite_complete"] is False,
         "explicit actual current profile and source-only preparation")
    read(HERE / "runtime.py", config["runtime_implementation_sha256"], bind)
    need(config['helper_inputs'] and config['component_admission_inputs'],
         'complete actual preparation and native component source inventories')
    repository = HERE.parents[2]
    for relative, digest in config['helper_inputs'].items():
        path = Path(relative)
        need(not path.is_absolute() and '..' not in path.parts,
             'repository-relative declared admission helper')
        read(repository / path, digest, bind)
    for spelling, digest in config['component_admission_inputs'].items():
        read(Path(spelling), digest, bind)
    original = json.loads(read(HERE / "original-inputs.json", ORIGINAL_INPUTS_SHA256, bind))
    need(original["original_group_count"] == 35 and original["original_case_count"] == 16365
         and original["additional_f64_view_cases"] == 1124
         and original["additional_f64_view_sessions"] == 1175,
         "the original complete qualification denominators remain required")
    need(len(original['original_files']) == 205
         and config['additional_original_inputs'] == ADDITIONAL_ORIGINAL_INPUTS
         and not set(original['original_files']).intersection(ADDITIONAL_ORIGINAL_INPUTS),
         'the unchanged historical205 source domain plus exactly one fixed constructor observer')
    return config, original


def original_source_pins(config, inventory):
    need(config['additional_original_inputs'] == ADDITIONAL_ORIGINAL_INPUTS,
         'only the exact additional constructor source is registered')
    return {**inventory['original_files'], **ADDITIONAL_ORIGINAL_INPUTS}


def profile(bind=None):
    config, _ = configuration(bind)
    return json.loads(read(HERE / "actual-profile.json", config["actual_profile_sha256"], bind))


def actual_source(bind):
    actual = profile(bind)
    return read(Path(actual["build_directory"]) / "runtime.hepta", actual["source_sha256"], bind)


def canonical_source(bind):
    return restore_canonical(actual_source(bind), bind)


def unchanged_native_functions(names, bind):
    """Prove a named historical owner path still has its exact actual HIA bodies."""
    actual = actual_source(bind)
    canonical, inverse = restore_canonical(actual, bind)
    pattern = rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n"
    old = {m[1].decode(): m[0] for m in re.finditer(pattern, canonical, re.M | re.S)}
    new = {m[1].decode(): m[0] for m in re.finditer(pattern, actual, re.M | re.S)}
    names = sorted(set(names))
    need(names and all(name in old and name in new and old[name] == new[name] for name in names),
         "every selected historical owner-path body must remain exact in the actual native source")
    return dict(actual_current_source_inverse=inverse,
                unchanged_actual_body_sha256={name: sha(new[name]) for name in names},
                actual_source_sha256=sha(actual), canonical_source_sha256=sha(canonical),
                scope="only the explicitly listed native owner-path functions",
                numerical_qualification_transferred=False)


def explicit972_module(key, bind):
    """Load the separately frozen physical972 producer admission by its real path."""
    config, _ = configuration(bind)
    row = config[key]
    path = Path(row["path"])
    raw = read(path, row["sha256"], bind)
    need(len(raw) == row["bytes"], "complete separately bound actual972 admission")
    implementation = types.ModuleType("canonical972_" + key)
    implementation.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), implementation.__dict__)
    return implementation


def original_command_route(bind, group):
    """Qualify actual972 command bodies for the unchanged original request domain."""
    routes = explicit972_module("actual972_routes", bind)
    return routes.original_command_route(bind, group)

def resource_original_domain(bind):
    """Qualify the exact original resource requests against the physical972 source."""
    return explicit972_module("actual972_routes", bind).resource_original_domain(bind)

def actual_fe_owner_paths(names, bind):
    """Require all99 original FE bodies and the physical21-object build."""
    return explicit972_module("actual972_routes", bind).actual_fe_owner_paths(names, bind)

def restore_observer(relative, actual, bind):
    """Restore every original observer byte through the recorded exact edits."""
    config, inventory = configuration(bind)
    derivations = json.loads(read(HERE / "derivations.json", config["derivations_sha256"], bind))
    registered = original_source_pins(config, inventory)
    need(relative in derivations["files"] and relative in registered,
         "one registered original and explicit derived observer")
    row = derivations["files"][relative]
    need(sha(actual) == row["derived_sha256"], "complete derived observer identity")
    restored = actual
    for stage in reversed(row["stages"]):
        need(sha(restored) == stage["derived_sha256"], "complete derivation stage output")
        for edit in reversed(stage["replacements"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and restored.count(after) == 1,
                 "one complete observer inverse anchor")
            restored = restored.replace(after, before, 1)
        need(sha(restored) == stage["original_sha256"], "complete derivation stage inverse")
    original = read(original_path(relative, bind), registered[relative], bind)
    need(restored == original and sha(original) == row["original_sha256"],
         "every original observer byte and order restored")
    return original, {
        "schema": "heptatorch.canonical-current-observer-inverse.v1",
        "original_sha256": sha(original), "derived_sha256": sha(actual),
        "whole_file_inverse_exact": True, "stages": len(row["stages"]),
        "derivations_sha256": config["derivations_sha256"],
        "native_execution_performed": False, "historical_PASS_transferred": False,
    }


def historical_bind(bind):
    """Read original Python source for explicitly historical source proofs only.

    The actual derived file and the separate original physical file are both
    bound. Only declared Python source derivations can be reversed here; native
    output, reference data, reports and manifests always use the real reader.
    """
    config, inventory = configuration(bind)
    repository = HERE.parents[2]
    registered = original_source_pins(config, inventory)

    def source_only(path, expected=None):
        path = Path(path).absolute()
        try:
            relative = path.relative_to(repository).as_posix()
        except ValueError:
            return bind(path, expected)
        if relative in registered and path.suffix == '.py':
            actual = bind(path)
            if sha(actual) != registered[relative]:
                original, _ = restore_observer(relative, actual, bind)
                need(expected is None or sha(original) == expected,
                     'the historical source proof requires its complete original Python bytes')
                return original
        return bind(path, expected)

    return source_only


def original_path(relative, bind=None):
    config, inventory = configuration(bind)
    registered = original_source_pins(config, inventory)
    need(relative in registered, "unregistered original source input: " + relative)
    path = Path(config["original_repository"]) / relative
    read(path, registered[relative], bind)
    return path


def historical_module(relative, name, bind):
    """Load true original bytes at their true original path for source proofs."""
    path = original_path(relative, bind)
    raw = read(path, bind=bind)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def restore_canonical(actual_source, bind):
    """Prove actual972 ancestry; retain recovered933/800 as explicit historical subjects."""
    config, inventory = configuration(bind)
    current_profile = profile(bind)
    implementation = explicit972_module("actual972_runtime", bind)
    frozen_profile = implementation.profile(bind)
    need(all(current_profile[key] == frozen_profile[key] for key in frozen_profile),
         "the isolated profile names the complete independently frozen actual972 build")
    need(current_profile["functions"] == 972 and current_profile["units"] == 21
         and sha(actual_source) == current_profile["source_sha256"],
         "actual972 source and full21-object profile are mandatory")
    canonical, ancestry = implementation.source_ancestry(actual_source, types.SimpleNamespace(bind=bind))
    expected = read(Path(config["original_repository"]) / "tools/current_runtime/source/runtime.hepta",
                    inventory["canonical_source_sha256"], bind)
    need(canonical == expected, "the complete original physical800 source is recovered")
    routes = explicit972_module("actual972_routes", bind)
    return canonical, routes.source_inverse(canonical, ancestry)

def bind_actual_build(directory, inputs):
    """Execute both complete physical972 readers, retaining all21 objects and22 processes."""
    config, _ = configuration(inputs.bind)
    current_profile = profile(inputs.bind)
    need(Path(directory).resolve(strict=True) == Path(current_profile["build_directory"]),
         "the caller must name the explicit actual972 build directory")
    path = HERE.parents[2] / "tools/current_runtime/qualification.py"
    raw = read(path, config["derived_qualification_sha256"], inputs.bind)
    module = types.ModuleType("canonical972_original_complete_cold_build")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need((module.SOURCE, module.IMAGE, module.FUNCTIONS, module.UNITS) ==
         (current_profile["source_sha256"], current_profile["native_sha256"], 972, 21),
         "the actual972 source/image/functions/21-object profile")
    built = module.admit_build(Path(directory), inputs.bind, current_profile["build_sha256"])
    implementation = explicit972_module("actual972_runtime", inputs.bind)
    physical, reader_inverse = implementation.bind_actual_build(Path(directory), inputs)
    need(built == physical and len(built["units"]) == 21 and len(built["processes"]) == 22,
         "both full original readers agree on every actual build field and physical entity")
    source = read(Path(directory) / "runtime.hepta", current_profile["source_sha256"], inputs.bind)
    canonical, inverse = restore_canonical(source, inputs.bind)
    return built, canonical, inverse
