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


def original_command_route(bind, group):
    """Qualify the actual HIA entry and dispatch guards for an original group."""
    configuration(bind)
    path = HERE / 'command_routes.py'
    raw = read(path, bind=bind)
    implementation = types.ModuleType('canonical_current_actual_command_routes')
    implementation.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), implementation.__dict__)
    return implementation.original_command_route(bind, group)


def resource_original_domain(bind):
    """Qualify the unchanged resource domain against the actual current HIA."""
    configuration(bind)
    path = HERE / 'command_routes.py'
    raw = read(path, bind=bind)
    implementation = types.ModuleType('canonical_current_actual_resource_routes')
    implementation.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), implementation.__dict__)
    return implementation.resource_original_domain(bind)


def actual_fe_owner_paths(names, bind):
    """Bind FE owner paths across the actual aggregate and linked rounding unit."""
    configuration(bind)
    path = HERE / 'fe_routes.py'
    raw = read(path, bind=bind)
    implementation = types.ModuleType('canonical_current_actual_fe_paths')
    implementation.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), implementation.__dict__)
    return implementation.actual_fe_owner_paths(names, bind)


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
    config, inventory = configuration(bind)
    profile = json.loads(read(HERE / "actual-profile.json", config["actual_profile_sha256"], bind))
    contract = json.loads(read(HERE / "source-transition.json", config["source_transition_sha256"], bind))
    delta = read(HERE / "delta.hepta", config["delta_sha256"], bind)
    canonical = read(Path(config["original_repository"]) / "tools/current_runtime/source/runtime.hepta",
                     inventory["canonical_source_sha256"], bind)
    implementation = read(HERE / "transition.py", config["transition_implementation_sha256"], bind)
    module = types.ModuleType("canonical_current_complete_source_inverse")
    module.__file__ = str(HERE / "transition.py")
    exec(compile(implementation, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(profile["source_sha256"] == contract["source_sha256"] == sha(actual_source)
         and profile["functions"] == contract["functions"] and profile["units"] == contract["units"] == 17,
         "the actual source, profile and complete inheritance proof must agree")
    return module.restore(actual_source, canonical, delta, contract)


def bind_actual_build(directory, inputs):
    """Exercise the actual derived original cold-build reader, including all17 objects."""
    config, _ = configuration(inputs.bind)
    profile = json.loads(read(HERE / "actual-profile.json", config["actual_profile_sha256"], inputs.bind))
    path = HERE.parents[2] / "tools/current_runtime/qualification.py"
    raw = read(path, config["derived_qualification_sha256"], inputs.bind)
    module = types.ModuleType("canonical_current_actual_cold_build")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need((module.SOURCE, module.IMAGE, module.FUNCTIONS, module.UNITS) ==
         (profile["source_sha256"], profile["native_sha256"], profile["functions"], 17),
         "the actual current source/image/functions/17-object profile")
    built = module.admit_build(Path(directory), inputs.bind, profile["build_sha256"])
    source = read(Path(directory) / "runtime.hepta", profile["source_sha256"], inputs.bind)
    canonical, inverse = restore_canonical(source, inputs.bind)
    return built, canonical, inverse
