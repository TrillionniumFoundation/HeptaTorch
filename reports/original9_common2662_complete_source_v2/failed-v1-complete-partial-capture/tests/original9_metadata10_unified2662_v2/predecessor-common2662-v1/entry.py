#!/usr/bin/env python3
"""Strict exact2662 admission for the complete original ten metadata recipes."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
_CURRENT_GUARD=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('original9_complete_source_guard',_CURRENT_GUARD)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
CAT4_PATH=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_cat4_unified2662_v1/entry.py')
CAT4_SHA = "b655e7960ff81ec4546d5a304db63f883d59b816e5de881aadf83cfb81a0eb5b"
spec = importlib.util.spec_from_file_location("metadata10_exact2662_cat4_admission", CAT4_PATH)
cat4 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = cat4
spec.loader.exec_module(cat4)
base, image = cat4.base, cat4.image
base.read(CAT4_PATH, CAT4_SHA)
IMAGE_PATH, IMAGE_SHA = cat4.IMAGE_PATH, cat4.IMAGE_SHA
FOLDER = "tests/current_runtime_metadata10/"
PINS = dict(cat4.PINS, **{
    FOLDER + "common.py": "0684b2cd764ea61de02079d1cdc7be65d9ac3ba1ecbf8e81eef4d1e098156d6b",
    FOLDER + "worker.py": "3ae9a9e0dc9a603d1cabf20af40bc9b662867a8024b6a9b010f5cc4baecbf858",
    FOLDER + "qualify.py": "a37ec19494d624e36f01014eb9761dff200da99e15bbb2e79a70b0c5ba7ee5c9",
    FOLDER + "readback.py": "e6204f409cb153a64f165aa150bc3c2f0c225e6eb05dc9715e4e1a53ec8a2b59",
    FOLDER + "source.json": "e1019b0629106cbd7b439967536f0a7b5768ed921ce3503d722371793a92eb18",
    FOLDER + "frozen/native_v2.py": "8d001a8d44c353e186204146c9e5e030a23e0b1959f5a0e045a61a0cb021bef6",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/logical_reductions/cases.py": "347bb0d518fc34d589a6018a49729a18f62ce0b29cc2cc028952da38c64b57a5",
    "tests/logical_reductions/native.py": "f6d5d2a3112df5193c3df4e3f78ce734ad69f6340068d8ecc63c48ec23575355",
})
NEW_ADMIT = b'''def admit(repository,build,expected,inputs):
    pins=source_manifest(inputs)
    for name,pin in pins['dependencies'].items():
        path=repository/name;raw=inputs.bind(path,pin['sha256'])
        require(len(raw)==pin['bytes'] and stat.S_IMODE(path.stat().st_mode)==pin['mode'],'original dependency bytes/mode')
    built,bodies=EXACT_BINDING.bind_build(build,expected,inputs)
    require(built['source_sha256']==EXACT_SOURCE and built['native_sha256']==EXACT_IMAGE
            and built['functions']==2662 and built['units']==built['units_planned']==51
            and len(bodies)==2662,'complete independently admitted exact2662 source/image')
    return pins,built
'''


def derive(repository, kind):
    relative = FOLDER + {"common": "common.py", "worker": "worker.py",
        "qualify": "qualify.py", "driver": "frozen/native_v2.py"}[kind]
    raw = base.read(Path(repository) / relative, PINS[relative])
    if kind == "common":
        edits = [
            (base.function_span(raw, "admit"), NEW_ADMIT.rstrip(b"\n"), 1,
             "replace only fixed800 image admission with complete exact2662 Profile"),
            (base.function_span(raw, "adapt_driver"),
             b"def adapt_driver(built,inputs):\n    return EXACT_DRIVER(built,inputs)\n", 1,
             "regenerate complete original driver with source/image pins and explicit admission loader only"),
            (b"    raw=inputs.bind(path,expected)\n    spec=importlib.util.spec_from_file_location(name,path)",
             b"    raw=inputs.bind(path,expected)\n    selected=EXACT_ROUTE(path,name)\n"
             b"    if selected is not None:return selected\n"
             b"    spec=importlib.util.spec_from_file_location(name,path)", 1,
             "route only four explicitly selected complete admission dependencies after original byte binding"),
        ]
        allowed = {"admit", "adapt_driver", "load"}
    elif kind == "driver":
        edits = [
            (b"8fcd7ac16f0b2bf09207120cd7806ff0384708ce0b59301881caec8cadb23794", image.SOURCE.encode(), 1,
             "actual exact2662 source identity literal"),
            (b"3b11781b08fe1d5f28ec595292eac1123f652acc63be8149fd08b884608b4319", image.IMAGE.encode(), 1,
             "actual exact2662 native identity literal"),
            (b"def load(path, name):\n", b"def load(path, name):\n"
             b"    import exact2662_metadata10_routes\n"
             b"    selected = exact2662_metadata10_routes.route(path, name)\n"
             b"    if selected is not None:\n        return selected\n", 1,
             "two original admission modules selected explicitly; complete native main remains byte-identical"),
        ]
        allowed = {"load"}
    else:
        module_name = "metadata10_worker_common" if kind == "worker" else "metadata10_qualification_common"
        old = ("_spec=importlib.util.spec_from_file_location('" + module_name + "',HERE/'common.py')\n"
               "common=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(common)").encode()
        edits = [(old, b"common=EXACT_COMMON", 1, "load the complete inverse-proven original common module")]
        allowed = set()
        if kind == "qualify":
            edits.extend([
                (b"argv==report['worker_argv'] and len(argv)==13", b"argv==report['worker_argv'] and len(argv)==17", 1,
                 "exact actual wrapper argument count includes config and native-stage pairs"),
                (b"and argv[1:4]==['-I','-S','-B'] and argv[4]==str(HERE/'worker.py'),",
                 b"and argv[1:4]==['-I','-S','-B'] and argv[4]==str(EXACT_ENTRY)\n"
                 b"        and argv[5:9]==['--admission-config',str(EXACT_CONFIG),'--stage','native'],", 1,
                 "actual executed wrapper path/config/stage are bound without rewriting process records"),
                (b"pairs=list(zip(argv[5::2],argv[6::2]))", b"pairs=list(zip(argv[9::2],argv[10::2]))", 1,
                 "all four original worker option/value pairs remain exactly compared"),
                (b"entire executed v2 reader must invert by precisely two identity literals",
                 b"entire executed v2 reader must invert by two identity literals and the explicit admission loader", 1,
                 "accurate diagnostic for the additional reversible loader admission"),
            ])
            allowed = {"qualify_metadata10"}
    body, proof = base.edited(raw, edits, allowed_functions=allowed)
    if kind in ("worker", "driver"):
        base.need(base.function_span(body, "main") == base.function_span(raw, "main"),
                  "entire original worker/driver native main remains byte-identical")
    if kind == "common":
        for name in ("source_manifest", "reference_package", "comparison_function", "single_xz"):
            base.need(base.function_span(body, name) == base.function_span(raw, name),
                      "entire original recipe/reference/numerical helper unchanged: " + name)
    proof.update(original_path=relative, actual_source_sha256=image.SOURCE, actual_native_sha256=image.IMAGE,
        all_ten_original_recipes_and_expected_fields_unchanged=True,
        all_original_numerical_metadata_Owner_EOF_and_cleanup_predicates_unchanged=True,
        original_worker_recorded_argv_not_rewritten=True, original_FAIL_report_not_reclassified=True,
        previous_PASS_transferred=False)
    return body, proof


def planned(repository):
    result = cat4.planned(repository)
    for kind in ("common", "worker", "qualify", "driver"):
        body, proof = derive(repository, kind)
        result["metadata10-" + kind + ".py"] = body
        result["metadata10-" + kind + "-inverse.json"] = image.json_bytes(proof)
    return result


def install(config_path):
    admission, profile, binding, unused_native, unused_qualifier = cat4.install(config_path)
    config = profile.config
    for name, raw in planned(profile.repository).items():
        pin = config["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
            and base.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}
            and base.read(path, pin["sha256"]) == raw
            and config["producers"][str(path)] == base.identity(raw), "whole regenerated metadata10 admission source")
        profile.retain(name, raw)
    root = profile.repository
    binding_path = root / "tests/current_runtime_original35/binding.py"
    adapter_path = root / "tests/current_runtime270.py"
    adapter = base.module(cat4.derive(root, "adapter")[0], adapter_path, "exact2662_metadata10_original270_admission",
        dict(EXACT_STATE_HEADER=lambda bodies, inputs: cat4.state_header_proof(profile, bodies, inputs)))
    choices = {binding_path: binding, adapter_path: adapter}

    def route(path, name):
        path = Path(path).resolve(strict=True)
        if path not in choices:
            return None
        relative = str(path.relative_to(root))
        base.read(path, PINS[relative])
        chosen = choices[path]
        sys.modules[name] = chosen
        return chosen

    routes = types.ModuleType("exact2662_metadata10_routes")
    routes.route = route
    sys.modules[routes.__name__] = routes

    def driver(built, inputs):
        base.need(built["source_sha256"] == image.SOURCE and built["native_sha256"] == image.IMAGE,
                  "driver uses the actual strict2662 admitted image")
        path = root / FOLDER / "frozen/native_v2.py"
        original = inputs.bind(path, PINS[FOLDER + "frozen/native_v2.py"])
        body, proof = derive(root, "driver")
        return body, dict(original_sha256=base.sha(original), derived_sha256=base.sha(body),
            whole_source_inverse_exact=True, complete_inverse=proof,
            recipes_numerics_metadata_comparison_and_cleanup_unchanged=True,
            original_startup_synchronization_unchanged=True,
            only_source_image_literals_changed=False, additional_change_is_admission_loader_only=True)

    common_path = root / FOLDER / "common.py"
    common = base.module(derive(root, "common")[0], common_path, "exact2662_metadata10_complete_common",
        dict(EXACT_BINDING=binding, EXACT_SOURCE=image.SOURCE, EXACT_IMAGE=image.IMAGE,
             EXACT_DRIVER=driver, EXACT_ROUTE=route))
    choices[common_path] = common
    worker_path = root / FOLDER / "worker.py"
    worker = base.module(derive(root, "worker")[0], worker_path, "exact2662_metadata10_complete_worker",
        dict(EXACT_COMMON=common))
    choices[worker_path] = worker
    qualifier = base.module(derive(root, "qualify")[0], root / FOLDER / "qualify.py",
        "exact2662_metadata10_complete_qualifier", dict(EXACT_COMMON=common, EXACT_ENTRY=HERE / "entry.py",
        EXACT_CONFIG=Path(config_path).resolve(strict=True)))
    return admission, profile, binding, worker, qualifier


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    parser.add_argument("--stage", choices=("native", "qualify"), required=True)
    args, rest = parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    admission, profile, binding, worker, qualifier = install(args.admission_config)
    inputs = binding.Inputs()
    profile.admit_build(profile.build_directory, inputs.bind)
    selected = worker if args.stage == "native" else qualifier
    sys.argv = [str(selected.__file__)] + rest
    result = selected.main()
    base.need(inputs.recheck() == [], "all complete admission bytes unchanged after original gate")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
