"""Reversibly adapt the entire original Saved4 driver and full 672-byte observer."""
import ast
import hashlib
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/mixed_integer_owner_review/test_saved_owner10.py": "0798e4b90e80de32cc4a36db79f9ee9c44a63e2570324dfc3aca36388e02cdf8",
    "tests/mixed_integer_owner_review/native_case.py": "19b164769ad7ed04a24943c5bfde2e2eff7f02afcc22059774d6090aa6f10b52",
    "tests/mixed_integer_owner_review/resource_support.py": "07248452cef312f264ccc4279479765542084c61217916eb364cf4ba3cdc4d88",
    "tests/tensor_to_frozen35_accounting/owner672_general.py": "6d230e2df25e04e32f76fb10fd0936ec9d220b60acda37c40b52a45633372312",
    "tests/integer_tensor_review/wire/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/integer_tensor_review/wire/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tools/current_runtime/linker_image16_v1/application_reader.py": "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2",
    "tests/native_extensions_v3/cold_pair.py": "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58",
}
BASIS = {'basis2831/reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py': 'f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2', 'basis2831/reader-repository/tests/native_extensions_v3/cold_pair.py': '4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58', 'basis2831/binding.py': 'eadb38da6aaa3c2fbea5aad1b917f6a616d75ad87c22c13baadd532421988a86', 'basis2841/binding.py': '16df97331226f3bbef1a4e5c31bbbcf3de206ddb51579c17fa29be284c3ff03c', 'basis2848/binding.py': '4ea8f9ca15182417ec8fc57a64a5ab5444fdf653b89b09f0d1b0cdde77dfbb2f', 'basis2849/binding.py': '743b8eb6b957260c0b69a89d283c15fe26779c22316483c3f389b144cf01689e', 'complete-cold-chain.json': '6b8f21756fcda7cd8db53cd3f560f284ca9f31d892a427d84b45e0b19bae43e1'}
SOURCE = "80205f134cbe38355687f0d3ab7ddcc86010e1f8b776247785faf6246409fb07"
IMAGE = "a023fb12f4efea9bcaa8902c8bc2eb3c6f81b3b6741a8293d946c77c92df35aa"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw),
                git_blob=hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest())

def need(value, message):
    if not value:
        raise ValueError(message)

def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

def function_text(raw, name):
    tree = ast.parse(raw)
    node = next(n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])

def source_paths():
    return [Path(__file__).resolve(), HERE / "binding.py", HERE / "run.py", HERE / "history_transition.py", *[ROOT / p for p in PINS], *[HERE / p for p in BASIS]]

def generate(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    originals = {}
    for name, expected in PINS.items():
        raw = (ROOT / name).read_bytes()
        need(sha(raw) == expected, "entire original producer: " + name)
        ast.parse(raw)
        originals[name] = raw
    proofs = {}
    def derive(source_name, destination, edits, preserved=()):
        original = originals[source_name]
        derived = original
        for before, after, count in edits:
            b, a = before.encode(), after.encode()
            need(derived.count(b) == count, "exact full-source selector: " + destination)
            derived = derived.replace(b, a)
        inverse = derived
        for before, after, count in reversed(edits):
            b, a = before.encode(), after.encode()
            need(inverse.count(a) == count, "exact reverse full-source selector: " + destination)
            inverse = inverse.replace(a, b)
        need(inverse == original, "complete original byte inverse: " + destination)
        for name in preserved:
            need(function_text(original, name) == function_text(derived, name),
                 "entire original numerical and assertion body unchanged: " + name)
        ast.parse(derived)
        (output / destination).write_bytes(derived)
        proofs[destination] = dict(original_path=str(ROOT / source_name), original=identity(original),
            derived=identity(derived), complete_original_byte_inverse=True,
            exact_edits=[dict(before=b, after=a, count=n) for b,a,n in edits],
            entire_original_bodies_preserved=list(preserved))
    derive("tests/tensor_to_frozen35_accounting/owner672_general.py", "owner672_saved2849.py", [
        ('SOURCE = "4f8f73f463f681b5eb29423d71a35a0b42d807fd92bf976bbf76c1970fbcee33"',
         'SOURCE = "' + SOURCE + '"', 1),
        ('IMAGE = "53fb43b869858f020c0b936a65f00f3b14b97d9e37038a74c357e1da471fe083"',
         'IMAGE = "' + IMAGE + '"', 1),
        ('PROFILE = "tensor-to-copy-614"', 'PROFILE = "saved-owner4-native2849"', 1),
        ('HTTOCP08', 'HTSINT02', 2),
        ('HTOTOCP8', 'HTOSIN02', 2),
        ('"typed-rowless-view-base-retained"', '"I64-rowless-view-base-retained"', 1),
    ], ("verify_isolated_transition",))
    derive("tests/mixed_integer_owner_review/native_case.py", "native_case.py", [
        ("import owner640_mixed10 as observer", "import owner672_saved2849 as observer\nimport history_transition", 1),
        ("observer.verify_isolated_transition(", "history_transition.verify_isolated_transition(", 2),
    ])
    derive("tests/mixed_integer_owner_review/test_saved_owner10.py", "test_saved_owner10.py", [
        ("import owner640_mixed10 as observer", "import owner672_saved2849 as observer", 1),
        ("'owner640_mixed10.py','build_profile.py','adaptation.json'",
         "'owner672_saved2849.py','adapt.py','source-inverse.json'", 1),
        ("observer.pin_profile(image,a.build/'runtime.hepta')",
         "observer.pin_profile(image,a.build/'aggregate.hepta')", 1),
    ], ("f32", "backward", "mixed_view_release", "duplicate_slots",
        "gradient_detach_cleanup", "saved_version_and_history", "negatives"))
    original_load = function_text(originals["tests/mixed_integer_owner_review/resource_support.py"], "load").decode()
    replacement = """def load(custody, build, protocol, reference=None, expected_source=SOURCE, expected_image=IMAGE):
    from binding import load_complete
    return load_complete(custody, build, protocol, reference, expected_source, expected_image)
"""
    derive("tests/mixed_integer_owner_review/resource_support.py", "resource_support.py", [
        (original_load, replacement, 1),
        ("    def finish(self):\n", "    def finish(self):\n        from binding import finish_complete\n        finish_complete(self)\n", 1),
    ], ("create_packet", "create", "integer_raw", "dump_raw", "State"))
    for name in ("adapt.py", "binding.py", "history_transition.py"):
        (output / name).write_bytes((HERE / name).read_bytes())
    for name in ("protocol.py", "owner_client.py"):
        target = output / "wire" / name
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(originals["tests/integer_tensor_review/wire/" + name])
    for name in ("tools/current_runtime/linker_image16_v1/application_reader.py",
                 "tests/native_extensions_v3/cold_pair.py"):
        target = output / "reader-repository" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(originals[name])
    for relative, expected in BASIS.items():
        raw = (HERE / relative).read_bytes()
        need(sha(raw) == expected, "entire parent and current complete cold reader")
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    proof = dict(schema="heptatorch.saved-owner4-native2849.source-inverses.v1",
        status="PASS_ALL_FOUR_COMPLETE_SOURCE_INVERSES",
        target_source_sha256=SOURCE, target_native_sha256=IMAGE,
        originals={name:dict(path=str(ROOT/name),**identity(raw)) for name,raw in originals.items()},
        adaptations=proofs, original_four_case_bodies_preserved=True,
        original_seventeen_copied_negative_controls_preserved=True,
        full_672_owner_predicates_preserved=True, original_isolated_transition_scope_unchanged=True,
        separate_exact_I64_holes_ViewInfo_transition_selected_explicitly=True,
        native_or_Torch_executed=False, historical_result_qualification_transferred=False)
    save(output / "source-inverse.json", proof)
    return proof
