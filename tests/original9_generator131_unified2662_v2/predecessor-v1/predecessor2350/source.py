"""Whole-source2350 derivations of every original Generator131 program."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEGACY_PATH = ROOT / "tests/common2019_generator131_v1/derive.py"
LEGACY_SHA = "d777b87e51c9ce65de43d13692fa3c037f8fa2f1a0ee2bc0ebb9dbe7dfffe204"
SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
IMAGE = "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
MANIFEST = "77ce49803878379177366c18c9b4d104f735520e820bdb31863afb912b8f529c"
BINDING = "5abbdace310251b87def7703fc7e3bf74765dab7728b96539d7bd11bcb66a835"
PRODUCTION_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
ABI_RUNTIME = "83b9bbed407dcdc1812c3293bbfacc6748f09b556a8203e4d19b61554b3c1539"
ABI_SESSION = "f771d0835a72c5d995a81566a4c2cb335efd321dcc489d02de59f597cc136dd0"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

_original = LEGACY_PATH.read_bytes()
if sha(_original) != LEGACY_SHA:
    raise ValueError("entire frozen2019 source derivation")
_initial_path = list(sys.path)
sys.path.insert(0, str(ROOT / "tests"))
try:
    _spec = importlib.util.spec_from_file_location("generator2350_entire_original2019_source", LEGACY_PATH)
    legacy = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(legacy)
finally:
    if sys.path != [str(ROOT / "tests")] + _initial_path:
        raise ValueError("only explicit source-derivation import path")
    sys.path[:] = _initial_path
if LEGACY_PATH.read_bytes() != _original:
    raise ValueError("whole original source producer remained unchanged")
read, require, encoded, Edit = legacy.read, legacy.require, legacy.encoded, legacy.Edit

def derive_files(parent, inputs=None):
    parent = Path(parent).resolve(strict=True)
    require(read(LEGACY_PATH, LEGACY_SHA, inputs) == _original, "full original derivation source")
    parent_proof = legacy.verify_qualifier(parent, inputs)
    old_manifest = json.loads(read(parent / "package-manifest.json", inputs=inputs))
    old = {name: read(parent / name, pin["sha256"], inputs) for name, pin in old_manifest["files"].items()}
    old["package-manifest.json"] = read(parent / "package-manifest.json", inputs=inputs)
    modes = {name: pin["mode"] for name, pin in old_manifest["files"].items()}
    modes["package-manifest.json"] = stat.S_IMODE((parent / "package-manifest.json").stat().st_mode)
    output = {"parent2019/" + name: raw for name, raw in old.items()}
    output.update({name: raw for name, raw in old.items() if name != "package-manifest.json"})
    output_modes = {"parent2019/" + name: mode for name, mode in modes.items()}
    output_modes.update({name: mode for name, mode in modes.items() if name != "package-manifest.json"})
    changes = {}
    e = Edit(old["admission.py"])
    for before, after in (
        (legacy.SOURCE, SOURCE), (legacy.IMAGE, IMAGE), (legacy.MANIFEST, MANIFEST),
        (legacy.BINDING, BINDING),
        ("8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417", PRODUCTION_LINKER),
        ("5d57806d400c6d961a0db6233c6b778958c58c4cbe5401cad835c8bbd211ae88", ABI_RUNTIME),
        ("ab88b780892a329d0ebca8b8e43302196018c8362db83a1caec08f80fdbbd24a", ABI_SESSION)):
        e.one(before, after)
    e.label("2019", "2350")
    e.one("binding_path=args.repository/'tests/common2350_generator131_v1/binding.py'",
          "binding_path=args.repository/'tests/triangle_write_views_original_generator131_v1/binding.py'")
    e.one("receipt['units_planned']==37", "receipt['units_planned']==42")
    e.one("len(receipt['units'])==37", "len(receipt['units'])==42")
    e.one("struct.pack('<3Q',37,4,0)", "struct.pack('<3Q',42,4,0)")
    e.one("'core_functions':2350,'units':37,'actual_cold_processes':38",
          "'core_functions':2350,'units':42,'actual_cold_processes':43")
    e.one("receipt['limits']==dict(builder.LIMITS,link_bytes=33554432)",
          "receipt['limits']==dict(builder.LIMITS,link_bytes=33554432,image_bytes=16777216)")
    output["admission.py"], changes["admission.py"] = e.done({"admit"})
    e = Edit(old["run.py"])
    e.label("2019", "2350")
    e.one("current37", "current42", 2)
    output["run.py"], changes["run.py"] = e.done({"package", "tensor_owner", "entry59", "main"})
    e = Edit(old["processes.py"])
    e.one("current37", "current42", 2)
    e.one("need(len(self.objects)==37,'full37 actual objects required by original entry qualification')",
          "need(len(self.objects)==42,'full42 actual objects required by original entry qualification')")
    output["processes.py"], changes["processes.py"] = e.done({"ToolAudit"})
    e = Edit(old["test_entry.py"])
    e.one("5d57806d400c6d961a0db6233c6b778958c58c4cbe5401cad835c8bbd211ae88", ABI_RUNTIME)
    e.one("ab88b780892a329d0ebca8b8e43302196018c8362db83a1caec08f80fdbbd24a", ABI_SESSION)
    output["test_entry.py"], changes["test_entry.py"] = e.done(set())
    adaptation = json.loads(old["adaptation.json"])
    row = adaptation["files"]["test_entry.py"]
    row["changes"] += changes["test_entry.py"]["edits"]
    row["derived_sha256"] = sha(output["test_entry.py"])
    if "derived_bytes" in row:
        row["derived_bytes"] = len(output["test_entry.py"])
    output["adaptation.json"] = encoded(adaptation)
    e = Edit(old["original_reader.py"])
    e.label("2019", "2350")
    e.one("from common2350_generator131_v1.derive import verify_qualifier",
          "from triangle_write_views_original_generator131_v1.source import verify_qualifier")
    e.one(legacy.SOURCE, SOURCE)
    e.one(legacy.IMAGE, IMAGE)
    e.one("current37", "current42", 10)
    e.one("len(objects) == 37", "len(objects) == 42")
    output["original_reader.py"], changes["original_reader.py"] = e.done(
        {"tensor_owner", "audit_generator_reports", "verify_current_object_links"})
    for name in ("pytorch_cpu_generator_oracle.py", "qualify.py", "client.py", "reference.py",
                 "reference.cpp", "controls.py", "observe.py", "probe.hia"):
        require(output[name] == old[name], "every complete original numerical, Owner, protocol and control program")
    binding = read(HERE / "binding.py", BINDING, inputs)
    proof = dict(schema="heptatorch.write-views2350.generator131.original-source-inverses.v1",
        original2019_manifest_sha256=sha(old["package-manifest.json"]),
        actual_current_source_sha256=SOURCE, actual_current_native_sha256=IMAGE,
        current_manifest_sha256=MANIFEST, current_binding_sha256=sha(binding), changes=changes,
        original_case_denominators=dict(oracle24=24, native11=11, entry59=59, dispatch=37),
        original_persistent_sessions=37, original94_plus_dispatch37_preserved=True,
        full_original_parent2019_800_and_740_sources_retained=True,
        explicit_dependency_replacements=[
            "entire actual provided-parent2350 paired image and42 actual units",
            "production image16 linker with unchanged native application source",
            "actual complete ABI input32/image16 cold pair; original59 ABI cases unchanged"],
        original_native_PASS_or_build_receipts_substituted=False, native_executed=False, Torch_executed=False)
    output["current2350-profile-inverse.json"] = encoded(proof)
    output_modes["current2350-profile-inverse.json"] = 0o644
    manifest = dict(schema="heptatorch.generator2350-original-qualification-source.v1",
        source_sha256=SOURCE, native_sha256=IMAGE,
        files={name: dict(bytes=len(raw), sha256=sha(raw), mode=output_modes[name])
               for name, raw in sorted(output.items())},
        source_profile_inverse_sha256=sha(output["current2350-profile-inverse.json"]),
        parent2019_manifest_sha256=sha(old["package-manifest.json"]),
        original_cases_and_controls_unchanged=True)
    return output, output_modes, manifest, proof, parent_proof

def verify_qualifier(package, inputs=None):
    package = Path(package).resolve(strict=True)
    files, modes, manifest, proof, parent = derive_files(package / "parent2019", inputs)
    raw = read(package / "package-manifest.json", inputs=inputs)
    require(json.loads(raw) == manifest, "whole actual2350 qualifier source manifest")
    actual = {str(path.relative_to(package)) for path in package.rglob("*") if path.is_file()}
    require(actual == set(files) | {"package-manifest.json"}, "every original and derived qualifier source")
    for name, expected in files.items():
        path = package / name
        require(read(path, sha(expected), inputs) == expected and stat.S_IMODE(path.stat().st_mode) == modes[name],
                "whole actual executed source, original mode and complete inverse: " + name)
    return dict(manifest_sha256=sha(raw), source_inverse=proof,
                parent2019_source_inverse=parent, original_cases_and_controls_unchanged=True)

def restore(parent, destination, inputs=None):
    destination = Path(destination)
    require(not destination.exists(), "fresh immutable2350 original qualification package")
    files, modes, manifest, proof, parent_proof = derive_files(parent, inputs)
    destination.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(modes[name])
    path = destination / "package-manifest.json"
    path.write_bytes(encoded(manifest))
    path.chmod(0o644)
    return verify_qualifier(destination, inputs)
