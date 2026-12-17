#!/usr/bin/env python3
"""Explicit complete2662 admission around the unchanged original Cat4 comparisons."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_CURRENT_GUARD=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('original9_complete_source_guard',_CURRENT_GUARD)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
IMAGE_PATH=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
IMAGE_SHA = "259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
spec = importlib.util.spec_from_file_location("cat4_exact2662_image", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
base = image.base
base.read(IMAGE_PATH, IMAGE_SHA)
PINS = {
    "tests/current_runtime_cat4/run.py": "97fc3c409bb64228c8202b6f4a4d840d2467c5b70b268a898a741d1aed5a54fc",
    "tests/current_runtime_cat4/qualify.py": "2d72ca5c8b8e92684e27b30505f32c9e8294ae27554311a68ae1eee6a31f4576",
    "tests/current_runtime_cat4/packet.py": "874c40452fdfe9b1827ef3352b79b0d49f4842b7ee608aa2290582509e2a3e36",
    "tests/current_runtime_cat4/transport.py": "1619952a094057ebd4b837b03e65c287b90bd0283b44482d32585f2bdfbaed0f",
    "tests/current_runtime_cat4/cases.json": "f8f635548b1e9fd421c9b1af44dc57d82b33f8d3e8a476c19fa906ee4b095d5e",
    "tests/current_runtime270.py": "2e54cfb121ca56d641c0feca30ede4992d1fad505f7a4ea5bd399e966a4392d7",
    "tests/current_runtime_original35/binding.py": "29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a",
    "tests/current_runtime_fixtures.py": "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b",
}
ORIGINAL_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
NEW_BIND = b'''def bind_build(directory, expected, inputs):
    """Bind every complete actual2662 source/product/process before original Cat4."""
    directory = Path(directory).resolve(strict=True)
    admitted = EXACT_PROFILE.admit_build(directory, inputs.bind, expected)
    require(admitted["source_sha256"] == EXACT_PROFILE.SOURCE
        and admitted["native_sha256"] == EXACT_PROFILE.IMAGE
        and admitted["functions"] == 2662 and len(admitted["units"]) == 51,
        "entire actual2662 image and42 units")
    source = inputs.bind(directory / "runtime.hepta", admitted["source_sha256"])
    matches = FUNCTION.findall(source)
    bodies = {name.decode(): body for body, name in matches}
    require(len(bodies) == len(matches) == 2662, "complete unique actual2662 function census")
    built = dict(admitted, units=51, units_planned=51, complete_core_bodies_matched=2662)
    return built, bodies
'''


def state_header_proof(profile, bodies, inputs):
    original = inputs.bind(profile.repository / "tools/current_runtime/source/runtime.hepta", ORIGINAL_SOURCE)
    unused, old = base.split_hia(original, 800)
    actual, delegate = bodies["state_header"], bodies["ua2019_state_header"]
    base.need(base.sha(actual) == "53f91fb22e2363dc607c2d8a9a1b343e2875b3b4540be72f8035b82a06680c86"
        and base.sha(delegate) == "2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb",
        "entire actual2662 state wrapper and delegated checker")
    before, after = b"fn state_header(", b"fn ua2019_state_header("
    base.need(delegate.count(after) == old["state_header"].count(before) == 1
        and delegate.replace(after, before, 1) == old["state_header"]
        and old["state_header"].replace(before, after, 1) == delegate,
        "sole name change restores every original state checker byte")
    return dict(actual_wrapper=base.identity(actual), actual_delegated_checker=base.identity(delegate),
        original_checker=base.identity(old["state_header"]), complete_original_checker_inverse_exact=True,
        only_checker_function_name_changed=True, runtime_qualification_inferred=False)


def derive(repository, kind):
    relative = {"binding": "tests/current_runtime_original35/binding.py",
                "adapter": "tests/current_runtime270.py", "native": "tests/current_runtime_cat4/run.py",
                "qualify": "tests/current_runtime_cat4/qualify.py"}[kind]
    raw = base.read(Path(repository) / relative, PINS[relative])
    if kind == "binding":
        edits = [(base.function_span(raw, "bind_build"), NEW_BIND.rstrip(b"\n"), 1,
                  "strict entire exact2662 paired source/ELF/products/process admission")]
        allowed = {"bind_build"}
    elif kind == "adapter":
        edits = [(b"    state = source_tag(bodies, 'init_state', 'state_header')",
            b"    exact_state_header = EXACT_STATE_HEADER(bodies, inputs)\n"
            b"    state = source_tag(bodies, 'init_state', 'ua2019_state_header')", 1,
            "unchanged original tag extraction against the entire actual renamed original checker"),
            (b"        functions=count, units=build['units_planned'],",
             b"        functions=count, units=build['units_planned'], actual_state_header_binding=exact_state_header,", 1,
             "record complete actual wrapper and original checker inverse")]
        allowed = {"make_bindings"}
    elif kind == "native":
        edits = [(b"def load(path, name):\n", b"def load(path, name):\n"
            b"    selected = EXACT_ROUTE(path, name)\n"
            b"    if selected is not None:\n"
            b"        return selected\n", 1,
            "explicit two selected admission dependencies; the entire native main remains unchanged")]
        allowed = {"load"}
    else:
        edits = [(b"    raw = inputs.bind(path, expected)\n    spec = importlib.util.spec_from_file_location(name, path)",
            b"    raw = inputs.bind(path, expected)\n"
            b"    selected = EXACT_ROUTE(path, name)\n"
            b"    if selected is not None:\n"
            b"        return selected\n"
            b"    spec = importlib.util.spec_from_file_location(name, path)", 1,
            "rebind only the same two complete admission modules after exact original byte binding")]
        allowed = {"load_bound"}
    body, proof = base.edited(raw, edits, allowed_functions=allowed)
    if kind == "native":
        base.need(base.function_span(body, "main") == base.function_span(raw, "main"),
                  "whole original native main is byte-identical")
    if kind == "qualify":
        for name in ("qualify_cat4", "read_owner", "read_transport", "check_original_package", "main"):
            base.need(base.function_span(body, name) == base.function_span(raw, name),
                      "whole original physical/numerical/Owner/pure function unchanged: " + name)
    proof.update(actual_source_sha256=image.SOURCE, actual_native_sha256=image.IMAGE,
        original_path=relative, original_four_fixture_inputs_and_outputs_unchanged=True,
        original_three_success_one_capacity_control_classification_unchanged=True,
        original_numeric_owner_error_and_EOF_predicates_unchanged=True, previous_PASS_transferred=False)
    return body, proof


def planned(repository):
    result = {}
    body, proof = image.derive()
    result["exact2662-derived-profile.py"] = body
    result["exact2662-profile-inverse.json"] = image.json_bytes(proof)
    for kind in ("binding", "adapter", "native", "qualify"):
        body, proof = derive(repository, kind)
        result["cat4-" + kind + ".py"] = body
        result["cat4-" + kind + "-inverse.json"] = image.json_bytes(proof)
    return result


def install(config_path):
    admission = image.install(config_path)
    profile = admission.Profile(config_path)
    config = profile.config
    for name, raw in planned(profile.repository).items():
        pin = config["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
            and base.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}
            and base.read(path, pin["sha256"]) == raw
            and config["producers"][str(path)] == base.identity(raw), "whole regenerated Cat4 admission source")
        profile.retain(name, raw)
    root = profile.repository
    bindings_path = root / "tests/current_runtime_original35/binding.py"
    adapter_path = root / "tests/current_runtime270.py"
    binding = base.module(derive(root, "binding")[0], bindings_path, "binding", dict(EXACT_PROFILE=profile))
    fixture_path = root / "tests/current_runtime_fixtures.py"
    fixtures = base.module(base.read(fixture_path, PINS["tests/current_runtime_fixtures.py"]), fixture_path,
                          "current_runtime_fixtures")
    adapter = base.module(derive(root, "adapter")[0], adapter_path, "exact2662_cat4_original270_admission",
        dict(EXACT_STATE_HEADER=lambda bodies, inputs: state_header_proof(profile, bodies, inputs)))

    def route(path, name):
        path = Path(path).resolve(strict=True)
        choices = {bindings_path: (binding, PINS["tests/current_runtime_original35/binding.py"]),
                   adapter_path: (adapter, PINS["tests/current_runtime270.py"])}
        if path not in choices:
            return None
        chosen, expected = choices[path]
        base.read(path, expected)
        sys.modules[name] = chosen
        return chosen

    folder = root / "tests/current_runtime_cat4"
    for name in ("packet", "transport"):
        path = folder / (name + ".py")
        base.module(base.read(path, PINS["tests/current_runtime_cat4/" + name + ".py"]), path, name)
    native = base.module(derive(root, "native")[0], folder / "run.py", "exact2662_cat4_complete_native",
                         dict(EXACT_ROUTE=route))
    qualifier = base.module(derive(root, "qualify")[0], folder / "qualify.py", "exact2662_cat4_complete_pure",
                            dict(EXACT_ROUTE=route))
    return admission, profile, binding, native, qualifier


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    parser.add_argument("--stage", choices=("native", "qualify"), required=True)
    args, rest = parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    admission, profile, binding, native, qualifier = install(args.admission_config)
    inputs = binding.Inputs()
    profile.admit_build(profile.build_directory, inputs.bind)
    selected = native if args.stage == "native" else qualifier
    sys.argv = [str(selected.__file__)] + rest
    result = selected.main()
    base.need(inputs.recheck() == [], "all complete admission bytes unchanged after original gate")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
