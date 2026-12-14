"""Replay complete typed-detach source inverses and bind the actual cold Owner unit."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

DERIVER = "7486026c76fb823c5ab4b3be2486db4ebdbd628382d297b384ac36773de95ee9"
MANIFEST = "4fc4571c2977faa000433f19f93a068d59155e8af689430c9162689618636f26"
OWNERS = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
BINDER = "12b619c3cb491e86e7d07ef9e3d378732dbb221646bf54f8a1a1ead453e44341"
HELPER = "b18fd909db2745709a88b16de8da95718c6993059cabd9a50db8db67d2f17bb6"
HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError("typed-detach successful-read source admission: " + message)


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def prove(repository, first, second, source_manifest, profile, inputs):
    repository = Path(repository)
    fixture = repository / "tests/rankn_kernels_original35/typed_detach_read_relocation_v1"
    manifest_raw = inputs.bind(fixture / "inputs-manifest.json", MANIFEST)
    manifest = json.loads(manifest_raw)
    expected_names = {
        "derivation.py", "derived-helper.py", "derived-typed_detach_integration.py",
        "derived-typed_detach_preparation.py", "installation-replacements.json",
        "original-helper.py", "original-native.py", "original-protocol.py",
        "original-typed_detach_integration.py", "original-typed_detach_preparation.py",
        "owners.hepta", "replay.py", "source-proof.json",
    }
    need(len(manifest["files"]) == 13
         and {r["path"] for r in manifest["files"]} == expected_names,
         "all thirteen fixed source fixtures, with no substituted member")
    members = {}
    for row in manifest["files"]:
        path = fixture / row["path"]
        raw = inputs.bind(path, row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"],
             "complete source fixture bytes and mode")
        members[row["path"]] = raw
    deriver_path = HERE / "typed_detach_read_relocation.py"
    deriver_raw = inputs.bind(deriver_path, DERIVER)
    need(deriver_raw == members["derivation.py"], "the complete reviewed deriver is executed")
    deriver = load(deriver_path, deriver_raw, "rankn_typed_detach_complete_read_relocation_inverse")
    derived, helper_proof = deriver.derive(members["original-helper.py"], members["owners.hepta"])
    current_helper = inputs.bind(HERE / "typed_detach_successors.py", HELPER)
    need(derived == current_helper == members["derived-helper.py"],
         "installed helper equals the complete one-condition derivation")
    installation = json.loads(members["installation-replacements.json"])
    expected_installers = {
        "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py",
        "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_preparation.py",
    }
    need(len(installation["files"]) == 2
         and {r["path"] for r in installation["files"]} == expected_installers,
         "only the two fixed source-identity installers are derived")
    installer_proofs = []
    for row in installation["files"]:
        name = Path(row["path"]).name
        original = members["original-" + name]
        current = inputs.bind(repository / row["path"], row["derived_sha256"])
        need(sha(original) == row["original_sha256"]
             and current == members["derived-" + name],
             "independently bound complete before and after installer files")
        restored = current
        for change in reversed(row["replacements"]):
            before, after = change["before"].encode(), change["after"].encode()
            need(change["count"] == 1 and restored.count(after) == 1,
                 "unique complete inverse installer anchor")
            restored = restored.replace(after, before, 1)
        need(restored == original, "every installer byte is restored to its fixed original")
        installer_proofs.append(dict(path=row["path"], original_sha256=sha(original),
            derived_sha256=sha(current), replacements=row["replacements"],
            whole_file_inverse_exact=True))
    owners = members["owners.hepta"]
    need(sha(owners) == OWNERS and len(owners) == 19708, "fixed complete transaction support unit")
    binder_path = HERE / "build_binding.py"
    binder = load(binder_path, inputs.bind(binder_path, BINDER),
                  "rankn_typed_detach_existing_complete_cold_receipt_reader")
    source_manifest_raw = inputs.bind(Path(source_manifest))
    source_units = {r["name"]: r for r in json.loads(source_manifest_raw)["units"]}
    bridges = []
    for directory, key in ((Path(first), "build_sha256"), (Path(second), "second_build_sha256")):
        build_raw = inputs.bind(directory / "build.json", profile[key])
        build = json.loads(build_raw)
        original_cold_receipt = binder.bind_build(directory / "build.json", directory / "heptatorch")
        need(original_cold_receipt["report_sha256"] == sha(build_raw)
             and original_cold_receipt["source_sha256"] == profile["source_sha256"]
             and original_cold_receipt["native_sha256"] == profile["native_sha256"],
             "the existing complete cold reader admits this exact actual profile")
        manifest_raw = inputs.bind(directory / "manifest.json", build["manifest_sha256"])
        need(manifest_raw == source_manifest_raw, "actual compiler input uses the complete fixed manifest")
        manifest_units = {r["name"]: r for r in json.loads(manifest_raw)["units"]}
        processes = {p["name"]: p for p in build["processes"]}
        need(len(processes) == len(build["processes"]) == 29, "all actual compiler and linker processes")
        need([u["name"] for u in build["units"]] == profile["object_order"]
             and len(build["units"]) == 28, "unchanged complete actual object order")
        owner_rows = [u for u in build["units"] if u["source_sha256"] == OWNERS]
        need(len(owner_rows) == 1, "one actual compiled Owner unit")
        owner_unit = owner_rows[0]
        name = owner_unit["name"]
        process = processes[name]
        actual_owners = inputs.bind(directory / (name + ".hepta"), OWNERS)
        need(actual_owners == owners and source_units[name]["sha256"] == OWNERS
             and manifest_units[name]["sha256"] == process["input_sha256"] == OWNERS
             and process["input_bytes"] == len(owners),
             "complete actual compiled Owner source, process input and both manifests coincide")
        for unit in build["units"]:
            unit_name = unit["name"]
            obj = inputs.bind(directory / (unit_name + ".o"), unit["object_sha256"])
            need(sha(obj) == profile["object_sha256"][unit_name]
                 == processes[unit_name]["stdout_sha256"]
                 and len(obj) == unit["object_bytes"] == processes[unit_name]["stdout_bytes"],
                 "each of all twenty-eight actual compiled object streams")
            need(inputs.bind(directory / (unit_name + ".stderr")) == b"",
                 "every actual compiler stderr remains empty")
        link = processes["link"]
        request = inputs.bind(directory / "link.request.bin", link["input_sha256"])
        image = inputs.bind(directory / "heptatorch", profile["native_sha256"])
        need(len(request) == link["input_bytes"]
             and sha(image) == link["stdout_sha256"] == build["native_sha256"]
             and len(image) == link["stdout_bytes"] == build["native_bytes"]
             and inputs.bind(directory / "link.stderr") == b"",
             "exact actual complete linker input, output and successful empty stderr")
        bridges.append(dict(build_directory=str(directory), build_sha256=sha(build_raw),
            original_complete_cold_receipt=original_cold_receipt,
            owner_unit=name, owner_source_bytes=len(owners), owner_source_sha256=OWNERS,
            owner_object_sha256=owner_unit["object_sha256"],
            owner_compiler_input_sha256=process["input_sha256"],
            owner_compiler_stdout_sha256=process["stdout_sha256"],
            manifest_sha256=sha(manifest_raw), complete_object_count=28,
            complete_process_count=29, link_request_sha256=sha(request),
            linked_image_sha256=sha(image)))
    return dict(schema="heptatorch.typed-detach.successful-read-source-cold-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSES_AND_ACTUAL_COLD_OWNER_BINDINGS_ONLY",
        helper=helper_proof, installers=installer_proofs, actual_cold_owner_bridges=bridges,
        fixture_manifest_sha256=MANIFEST,
        fixed_deriver_sha256=DERIVER, existing_build_reader_sha256=BINDER,
        original_complete_build_gates_retained_in_outer_preparation=True,
        successful_read_owner_bytes_still_required_equal=True,
        failure_pointer_and_owner_byte_requirements_unchanged=True,
        numerical_qualification_granted=False, native_executed=False, Torch_executed=False)
