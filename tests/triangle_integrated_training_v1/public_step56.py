#!/usr/bin/env python3
"""Run the unchanged public-step56 predicates on the strictly bound common2322 image."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL_HERE = HERE.parent / "typed_owned_sgd_pytorch_v1"
ORIGINAL = ORIGINAL_HERE / "run.py"
ORIGINAL_SHA = "f109fc7a17a83a444f583936d708f328d183a2a7e3866fd0de47d29dd4870c73"


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def derive():
    original = ORIGINAL.read_bytes()
    if identity(original)["sha256"] != ORIGINAL_SHA:
        raise ValueError("the complete original public-step coordinator changed")
    edits = [
        (b'("application", "reference-root", "atomic-records", "output")',
         b'("application", "parent-application", "reference-root", "atomic-records", "output")',
         1, "require the original complete parent build as a separate admission input"),
        (b'HERE / "case.py"', b'PUBLIC_ORIGINAL / "case.py"', 2, "reuse the exact original case predicates"),
        (b'HERE / "derive.py"', b'PUBLIC_ORIGINAL / "derive.py"', 2, "reuse the exact original actual-state audit derivation"),
        (b'HERE / "owner_replay.py"', b'PUBLIC_ORIGINAL / "owner_replay.py"', 2, "reuse the exact original complete Owner replayer"),
        (b'HERE / "original-inputs.json"', b'PUBLIC_ORIGINAL / "original-inputs.json"', 1,
         "reuse the whole original population/source/reference lock"),
        (b'        before, _ = helper.bind_application(application, args.build_repository.resolve(strict=True), inherited_lock)',
         b'        before, _ = PUBLIC_BINDING(application, args.parent_application.resolve(strict=True), args.build_repository.resolve(strict=True), inherited_lock, helper, output / "build-before.json")',
         1, "admit the complete fixed common2322 source and paired native products before execution"),
        (b'        after, _ = helper.bind_application(application, args.build_repository.resolve(strict=True), inherited_lock)',
         b'        after, _ = PUBLIC_BINDING(application, args.parent_application.resolve(strict=True), args.build_repository.resolve(strict=True), inherited_lock, helper, output / "build-after.json")',
         1, "recheck every complete common build input after execution"),
        (b'qualification_producers=pins, all_parent_training_gates_qualified=False,',
         b'qualification_producers=pins, coordinator_derivation=PUBLIC_DERIVATION, all_parent_training_gates_qualified=False,',
         1, "bind the complete new image-admission derivation"),
        (b'    current = None\n    try:\n',
         b'    for path, expected in EXTRA_SOURCE_PINS.items():\n'
         b'        need(identity(Path(path)) == expected, "complete original/new admission producer")\n'
         b'    pins.update(EXTRA_SOURCE_PINS)\n'
         b'    dump(output / "coordinator-derivation.json", PUBLIC_DERIVATION)\n'
         b'    (output / "derived-public-coordinator.py").write_bytes(DERIVED_COORDINATOR)\n'
         b'    current = None\n    try:\n',
         1, "preserve the whole executed coordinator and all admission-source identities"),
        (b'PASS_PUBLIC_MODE1_STEP56_ON_CAPTURED2305', b'PASS_PUBLIC_MODE1_STEP56_ON_INTEGRATED2322', 1,
         "label this new actual native execution separately"),
    ]
    changed, log = original, []
    for old, new, count, reason in edits:
        if changed.count(old) != count or new in changed:
            raise ValueError("exact bounded public coordinator edit: " + reason)
        changed = changed.replace(old, new)
        log.append(dict(reason=reason, occurrences=count, removed=identity(old), added=identity(new)))
    inverse = changed
    for old, new, count, reason in reversed(edits):
        if inverse.count(new) != count:
            raise ValueError("unique complete public coordinator inverse: " + reason)
        inverse = inverse.replace(new, old)
    if inverse != original:
        raise ValueError("the inverse must recover every original public coordinator byte")
    proof = dict(schema="heptatorch.triangle-integrated.public56-coordinator-derivation.v1",
        original=identity(original), derived=identity(changed), complete_original_inverse=True,
        original_population_or_reference_modified=False, public_frontend_modified=False,
        original_numeric_state_owner_exception_predicates_modified=False,
        original_complete_owner_replayer_modified=False, edits=log)
    return changed, proof


def main():
    body, proof = derive()
    binding_path = HERE / "binding.py"
    spec = importlib.util.spec_from_file_location("common2322_public_step_admission", binding_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    extra = {str(path): identity(path.read_bytes()) for path in (ORIGINAL, binding_path, HERE / "inputs.json")}
    namespace = dict(__file__=str(Path(__file__).resolve()), __name__="common2322_original_public_step_gate",
        PUBLIC_ORIGINAL=ORIGINAL_HERE, PUBLIC_BINDING=module.bind_application,
        PUBLIC_DERIVATION=proof, DERIVED_COORDINATOR=body, EXTRA_SOURCE_PINS=extra)
    exec(compile(body, str(HERE / "derived-public-coordinator.py"), "exec", dont_inherit=True, optimize=0), namespace)
    namespace["main"]()


if __name__ == "__main__":
    main()
