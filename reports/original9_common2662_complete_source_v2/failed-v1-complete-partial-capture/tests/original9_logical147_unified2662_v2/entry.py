#!/usr/bin/env python3
"""Complete original logical147 bodies with explicit exact2662 image admission."""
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
spec = importlib.util.spec_from_file_location("logical147_exact2662_image", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
base = image.base
base.read(IMAGE_PATH, IMAGE_SHA)
QUALIFY_SHA = "e1d713f00f5a71920ee94b0fd617a8cb91209fa342849c1ac4ea8a96d4e4a25c"
NATIVE_SHA = "f6d5d2a3112df5193c3df4e3f78ce734ad69f6340068d8ecc63c48ec23575355"
CASES_SHA = "347bb0d518fc34d589a6018a49729a18f62ce0b29cc2cc028952da38c64b57a5"
REFERENCE_SHA = "fcdae0181548b0de2e13399d453d3319c2e0e2d4c7dcbcf20f1dcad2ad9b145f"
FINAL_SHA = "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"
OWNER_REL = "tests/wrapped_scalar_resource_review/portable07b/owner_view05.py"
OWNER_SHA = "e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501"
OLD_LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
EXACT_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def derive(repository, kind):
    root = Path(repository)
    folder = root / "tests/logical_reductions"
    if kind == "native":
        raw = base.read(folder / "native.py", NATIVE_SHA)
        body, proof = base.edited(raw, [(OLD_LINKER.encode(), EXACT_LINKER.encode(), 1,
            "exact immutable image16 linker already bound by the complete2662 paired-build proof")], allowed_functions=set())
        proof["every_original_function_and_class_byte_identical"] = True
    elif kind == "qualify":
        raw = base.read(folder / "qualify.py", QUALIFY_SHA)
        body, proof = base.edited(raw, [
            (b"        profile=module(profile_path,'logical_current_profile')", b"        profile=EXACT_PROFILE", 1,
             "strict whole2662 source, ELF, paired products and process admission"),
            (b"command=[sys.executable,'-E','-S','-B',str(script),'--repository',str(ROOT),",
             b"command=[sys.executable,'-I','-S','-B',str(EXACT_ENTRY),'--admission-config',str(EXACT_CONFIG),'--stage','native','--repository',str(ROOT),", 1,
             "pass the explicit bound image configuration to the unchanged original native case bodies"),
        ], allowed_functions={"main"})
    elif kind == "owner":
        raw = base.read(root / OWNER_REL, OWNER_SHA)
        changes = [
            ("c436e21c45355891f8423f174a47e7c40fc8e1d6aef9a112043fac8787255d7a", image.SOURCE, "actual whole source identity"),
            ("0799496559ffdfb051e34bc7a543db238b81d09c970a5cb4a8235151e0335b74", image.IMAGE, "actual whole ELF identity"),
            ("wrapped-scalar07b-658", "exact2662-logical147-original-owner", "separate original observer identity"),
            ("HTVSHP02", "HTSINT02", "actual state format tag"),
            ("HTOVSHP2", "HTOSIN02", "actual backing format tag"),
        ]
        body, proof = base.edited(raw, [(old.encode(), new.encode(), raw.count(old.encode()), label)
            for old, new, label in changes], allowed_functions={"pin_profile", "decode_owner"})
        base.need(base.function_span(raw, "verify_snapshot") == base.function_span(body, "verify_snapshot"),
                  "entire original full Owner predicate is byte-identical")
        proof["entire_original_owner_predicate_byte_identical"] = True
    else:
        raise ValueError("unknown logical producer")
    proof.update(actual_source_sha256=image.SOURCE, actual_native_sha256=image.IMAGE,
        original147_cases_or_expected_values_modified=False, original_numeric_owner_or_error_predicates_modified=False,
        original18_packet_or2_allocation_controls_modified=False, historical_PASS_transferred=False)
    return body, proof


def final_body(repository):
    raw = base.read(Path(repository) / "tests/qualify_current_runtime.py", FINAL_SHA)
    body = base.function_span(raw, "qualify_logical")
    proof = dict(complete_original_coordinator=base.identity(raw), extracted_complete_function=base.identity(body),
        entire_original_function_byte_identical=True, original_qualifier_predicates_modified=False,
        actual_source_sha256=image.SOURCE, actual_native_sha256=image.IMAGE)
    return body, proof


def planned(repository):
    result = {}
    body, proof = image.derive()
    result["exact2662-derived-profile.py"] = body
    result["exact2662-profile-inverse.json"] = image.json_bytes(proof)
    for kind in ("native", "qualify", "owner"):
        body, proof = derive(repository, kind)
        result["logical147-" + kind + ".py"] = body
        result["logical147-" + kind + "-inverse.json"] = image.json_bytes(proof)
    body, proof = final_body(repository)
    result["logical147-final-function.py"] = body
    result["logical147-final-function-binding.json"] = image.json_bytes(proof)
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
            and config["producers"][str(path)] == base.identity(raw), "complete regenerated logical admission source")
        profile.retain(name, raw)
    root = profile.repository / "tests/logical_reductions"
    cases = base.module(base.read(root / "cases.py", CASES_SHA), root / "cases.py", "cases")
    native = base.module(derive(profile.repository, "native")[0], root / "native.py", "exact2662_logical_original_native")
    qualifier = base.module(derive(profile.repository, "qualify")[0], root / "qualify.py", "exact2662_logical_original_qualifier",
        dict(EXACT_PROFILE=profile, EXACT_ENTRY=Path(__file__).resolve(), EXACT_CONFIG=profile.config_path))
    owner = base.module(derive(profile.repository, "owner")[0], profile.repository / OWNER_REL,
        "exact2662_logical_complete_original_owner")
    final = base.module(final_body(profile.repository)[0], profile.repository / "tests/qualify_current_runtime.py",
        "exact2662_logical_complete_final_function", dict(require=base.need, json=json, SOURCE=image.SOURCE, IMAGE=image.IMAGE))
    return admission, profile, cases, native, qualifier, owner, final


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    parser.add_argument("--stage", choices=("qualify", "native"), required=True)
    args, rest = parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    admission, profile, cases, native, qualifier, owner, final = install(args.admission_config)
    inputs = qualifier.Inputs()
    profile.admit_build(profile.build_directory, inputs.bind)
    module = qualifier if args.stage == "qualify" else native
    sys.argv = [str(module.__file__)] + rest
    result = module.main()
    inputs.recheck()
    return result


if __name__ == "__main__":
    raise SystemExit(main())
