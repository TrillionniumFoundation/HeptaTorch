#!/usr/bin/env python3
"""Run the unchanged native44 predicates with the separately pinned image16 linker."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
FRESH = ROOT / "tests/unified_autograd_fresh_v1/run.py"
FRESH_SHA = "6684898f40c1bb959a350ac42d251c1fd32ff78f9e618d94eb5f37ad5c8863ac"
BASE_SHA = "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
NEW_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(path):
    body = Path(path).read_bytes()
    return dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B without optimization")
    original_pin = pin(FRESH)
    wrapper_pin = pin(__file__)
    need(original_pin["sha256"] == FRESH_SHA, "complete original fresh30/native44 coordinator")
    spec = importlib.util.spec_from_file_location("typed_training_original_fresh44", FRESH)
    fresh = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fresh)
    need(pin(fresh.BASE_PATH)["sha256"] == BASE_SHA and fresh.base.LINKER_SHA == OLD_LINKER,
         "complete original native44 admission and its old tool identity")
    original_bind = fresh.base.bind_build
    selected = {}

    def bind_image16(inputs, binary, source_sha, binary_sha):
        inputs.read(Path(__file__).resolve(), wrapper_pin)
        inputs.read(FRESH, original_pin)
        build = inputs.json(binary.parent / "build.json")
        proof = build["linker_image16_derivation"]
        need(build["linker_sha256"] == NEW_LINKER and build["limits"]["image_bytes"] == 16777216
             and build["limits"]["link_bytes"] == 33554432 and build["limits"]["stack_bytes"] == 8388608
             and proof["selected_linker_sha256"] == NEW_LINKER and proof["selected_image_bytes"] == 16777216
             and proof["complete_original_source_inverse"]
             and proof["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"],
             "explicit reproduced image16 tool and complete original build-gate inverse")
        value = original_bind(inputs, binary, source_sha, binary_sha)
        selected.update(schema="heptatorch.typed-training.native44-image16-admission.v1",
                        status="PASS_PINNED_IMAGE16_BUILD_ADMISSION", native_sha256=binary_sha,
                        source_sha256=source_sha, original_fresh_source=original_pin,
                        original_native_admission_sha256=BASE_SHA, wrapper=wrapper_pin,
                        previous_linker_sha256=OLD_LINKER, selected_linker_sha256=NEW_LINKER,
                        original_numerical_owner_lifetime_and_rollback_predicates_unchanged=True)
        return value

    # The exact tool identity is the only selected constant. Every old build,
    # raw-source, object, process, Owner and numerical predicate still executes.
    fresh.base.LINKER_SHA = NEW_LINKER
    fresh.base.bind_build = bind_image16
    fresh.main()
    need(selected and pin(FRESH) == original_pin and pin(__file__) == wrapper_pin,
         "adapter and complete original producer unchanged")
    output = Path(sys.argv[sys.argv.index("--output") + 1])
    with (output / "image16-admission.json").open("x") as stream:
        json.dump(selected, stream, sort_keys=True, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
