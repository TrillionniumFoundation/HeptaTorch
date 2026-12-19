#!/usr/bin/env python3
"""Install a source-owned dtype profile after the complete original pure gate.

This writes only a fresh heptatorch package below the fixed original checkout.
It never invokes a compiler, a native library, Torch, or an old application.
All runtime hashes are taken from the two complete original cold records and
their complete original input custody. There are no caller-provided hashes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import sysconfig
import traceback

HERE = Path(__file__).resolve().parent
FRONTEND = HERE.parents[1]
SPEC_PATH = FRONTEND / "heptatorch/profiles/dtype-spec.json"
SPEC_PIN = dict(bytes=2492, sha256="aa99a804f7bda1634346fb54088757b341ee64143c8c7cd5b9fb837e806b6145")
PACKAGE_FILES = ("heptatorch/__init__.py", "heptatorch/values.py",
    "heptatorch/profiles/dtype-spec.json", "heptatorch/profiles/public_dtype_object_v1.json")
FIELDS = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError("source-owned dtype installation: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(path.is_file(), "ordinary complete input")
    raw = path.read_bytes()
    after = path.stat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in FIELDS),
         "stable complete input: " + str(path))
    fact = identity(raw)
    need(expected is None or fact == expected, "complete source/receipt identity: " + str(path))
    return raw, dict(path=str(path), identity=fact,
        physical={key: getattr(after, key) for key in FIELDS})


def hash_whole(path, expected):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(path.is_file(), "ordinary original whole input")
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    after = path.stat()
    actual = dict(bytes=size, sha256=digest.hexdigest())
    need(set(expected) in ({"bytes", "sha256"}, {"bytes", "sha256", "mode"})
         and {key: expected[key] for key in ("bytes", "sha256")} == actual
         and ("mode" not in expected or stat.S_IMODE(after.st_mode) == expected["mode"])
         and size == before.st_size
         and all(getattr(before, key) == getattr(after, key) for key in FIELDS),
         "every byte and original file mode of the original pure input: " + str(path))
    return dict(path=str(path), identity=actual, original_expected=expected,
        physical={key: getattr(after, key) for key in FIELDS})


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")


def dump(path, value):
    raw = canonical(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(Path(path).read_bytes() == raw, "complete installation receipt readback")
    return identity(raw)


def install(args):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "the original isolated unoptimized CPython host")
    root, application, qualification = [Path(value).resolve(strict=True)
        for value in (args.legacy_root, args.application, args.qualification)]
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists(), "fresh installation evidence")
    output.mkdir(parents=True)
    destination = root / "heptatorch"
    need(root != FRONTEND and not destination.exists(), "fresh package in the fixed original checkout")
    contract_raw, contract_file = whole(HERE / "source-contract.json")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.public-dtype-frontend.source.v1"
         and contract["original_source_commit"] == "670904d2fa16aa29a18d986ae4f2b7d1a0842bf4",
         "the source-owned frontend contract")
    frontend = {}
    for relative, expected in contract["production_files"].items():
        _, frontend[relative] = whole(FRONTEND / relative, expected)
    spec_raw, _ = whole(SPEC_PATH, SPEC_PIN)
    spec = json.loads(spec_raw)
    need(spec["profile"] == "public_dtype_object_v1", "the one fixed profile")
    for relative, expected in spec["sources"].items():
        whole(root / relative, expected)
    for name in ("original_producer", "original_qualifier"):
        row = spec[name]
        whole(root / row["path"], {key: row[key] for key in ("bytes", "sha256")})
    original_raw, original_file = whole(application / "report.json")
    pure_raw, pure_file = whole(qualification)
    original, pure = json.loads(original_raw), json.loads(pure_raw)
    need(original["schema"] == "heptatorch.public-dtype-object.native-build.v1"
         and original["status"] == spec["original_producer"]["status"]
         and pure["schema"] == "heptatorch.public-dtype-object.qualification.v1"
         and pure["status"] == spec["original_qualifier"]["status"],
         "complete successful original producer and independent pure gate")
    need(original["source_preflight"] == pure["source_preflight"]
         and pure["source_preflight"]["status"] == "PASS_COMPLETE_DTYPE_OBJECT_SOURCE_ONLY"
         and original["cold_builds"] == 2
         and original["actual_export_arities"] == pure["actual_export_arities"] == [2, 2, 7, 2, 3, 2, 2, 3, 3],
         "the same complete original source, ABI and both cold records")
    for key in ("actual_native_domain_SysV_qualified", "actual_dtype_property_SysV_qualified",
                "actual_thin_Python_bridge_qualified", "all_complete_inputs_unchanged"):
        need(original[key] is True and pure[key] is True, "the complete original required gate: " + key)
    for key in ("old_image_qualification_transferred", "public_API_total_qualified",
                "pure_HIA_CPython_frontend_qualified", "native_schema_promoted",
                "production_registry_changed", "global_torch_installation_or_pickle_qualified",
                "public_acceptance_promoted"):
        need(original[key] is False and pure[key] is False, "the original bounded scope: " + key)
    need(pure["all_raw_words_reference_records_loader_maps_and_owned_processes_revalidated"] is True
         and pure["original_shared53824_and_scalar26912_retained"] is True
         and pure["original_actual_reference30186_retained"] is True
         and pure["original_public47_ABI_preserved"] is True
         and pure["native_executed"] is pure["Torch_reexecuted"] is pure["retained_producer_executed"] is False
         and original["public_qualification"] == pure["public_qualification"] == "HOLD",
         "the entire original pure readback retains its assertions and limited qualification")
    custody = {}
    for mapping in (original["inputs"], pure["inputs"]):
        for path, expected in mapping.items():
            need(set(expected) == {"bytes", "sha256", "mode"}, "complete original input identity and mode")
            if path in custody:
                need(custody[path]["original_expected"] == expected, "all repeated original input identities and modes agree")
            else:
                custody[path] = hash_whole(path, expected)
    need(str(root / spec["original_qualifier"]["path"]) in custody
         and custody[str(root / spec["original_qualifier"]["path"])]["identity"] ==
             {key: spec["original_qualifier"][key] for key in ("bytes", "sha256")}
         and custody[str(application / "report.json")]["identity"] == original_file["identity"],
         "actual original qualifier source and whole producer are in original custody")
    suffix = sysconfig.get_config_var("EXT_SUFFIX")
    need(type(suffix) is str and suffix.startswith(".") and suffix.endswith(".so")
         and "/" not in suffix and "\\" not in suffix, "the actual CPython extension suffix")
    relative_paths = dict(library=spec["library"],
        call_adapter="call-adapter/" + spec["adapter_modules"]["call_adapter"] + suffix,
        object_adapter="object-adapter/" + spec["adapter_modules"]["object_adapter"] + suffix)
    need(len(original["cold"]) == len(pure["complete_cold_readback"]) == len(pure["actual_cold_libraries"]) == 2,
         "the exact two complete cold populations")
    artifacts, cold_rows = None, []
    for index, name in enumerate(("first", "second")):
        directory = application / name
        produced, received = original["cold"][index], pure["complete_cold_readback"][index]
        need(produced["directory"] == received["directory"] == str(directory)
             and received["actual_export_arities"] == [2, 2, 7, 2, 3, 2, 2, 3, 3]
             and received["complete_argument_readback"]["actual_public_cases"] == 30186
             and received["complete_argument_readback"]["actual_native_calls"] == 361866
             and received["complete_object_readback"]["actual_property_observations"] == 329
             and received["complete_object_readback"]["actual_owner_modes"] == 4
             and received["invalid_object_controls"] == 41 and received["no_space_controls"] == 6
             and received["exact_capacity_controls"] == 1 and received["owned_processes"] == 11,
             "every original cold case/resource/Owner population remains required")
        rows = {}
        for role in spec["artifact_roles"]:
            path = directory / relative_paths[role]
            declared = produced["library"] if role == "library" else produced[role]["binary"]
            expected = {key: declared[key] for key in ("bytes", "sha256")}
            need(declared["path"] == str(path) and str(path) in custody
                 and custody[str(path)]["identity"] == expected,
                 "the original source-owned role is in full cold custody: " + role)
            actual = hash_whole(path, expected)
            if role == "library":
                need(received["library"] == str(path) and received["library_identity"] == expected
                     and pure["actual_cold_libraries"][index] == dict(path=str(path), **expected)
                     and produced["library"]["production_bytes_from_HIA_only"] is True,
                     "the complete HIA-produced nine-export library")
            else:
                proof = received["complete_" + role]
                need(proof["binary"] == declared and proof["actual_host_compile_processes"] == 1
                     and proof["native_dtype_decisions_in_adapter"] is False,
                     "the whole independent original host-adapter pure readback")
            rows[role] = dict(relative_path=relative_paths[role], **expected)
        need(artifacts is None or rows == artifacts, "all three complete binary identities agree across both cold builds")
        artifacts = rows
        cold_rows.append(dict(name=name, directory=str(directory), artifacts=rows))
    pending_raw, pending_file = whole(FRONTEND / "heptatorch/profiles/public_dtype_object_v1.json")
    pending = json.loads(pending_raw)
    need(pending == dict(schema="heptatorch.public.dtype-runtime-profile.v1",
         profile=spec["profile"], spec=SPEC_PIN, activation=None, artifacts=None),
         "the source package remains honestly pending before actual original qualification")
    activated = dict(pending)
    activated["artifacts"] = artifacts
    activated["activation"] = dict(schema="heptatorch.public.dtype-profile-activation.v1",
        source_commit=spec["original_source_commit"], admitter=identity(Path(__file__).read_bytes()),
        producer=original_file["identity"], qualification=pure_file["identity"],
        complete_original_input_census=len(custody), both_cold_artifacts_equal=True,
        original_producer_reexecuted_here=False,
        native_source=spec["sources"]["tools/current_runtime/public_dtype_object_v1/exports.hepta"],
        full_frontend_qualified=False, original_success_reclassified=False)
    active_raw = canonical(activated)
    destination.mkdir()
    installed = {}
    for relative in PACKAGE_FILES:
        source = FRONTEND / relative
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = active_raw if relative.endswith("/public_dtype_object_v1.json") else whole(source)[0]
        with target.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        installed[relative] = whole(target, identity(raw))[1]
    recovered = dict(json.loads(active_raw))
    recovered["activation"], recovered["artifacts"] = None, None
    need(recovered == pending, "the full pending profile is recovered by the only two activation fields")
    for relative, fact in frontend.items():
        need(whole(FRONTEND / relative, fact["identity"])[1] == fact,
             "the entire current frontend source remains unchanged")
    for path, fact in custody.items():
        need(hash_whole(path, fact["original_expected"]) == fact, "all complete original inputs and modes remain physically unchanged")
    result = dict(schema="heptatorch.public.dtype-installation.v1",
        status="ADMITTED_ORIGINAL_TWO_COLD_RUNTIME_PUBLIC_ENTRY_STILL_UNEXECUTED",
        original_root=str(root), frontend_root=str(FRONTEND), application=str(application),
        qualification= pure_file, producer=original_file, source_contract=contract_file,
        original_source_spec=spec, installed_package=installed, cold=cold_rows,
        complete_original_input_custody=custody, complete_frontend_sources=frontend,
        complete_pending_profile=pending_raw.decode("ascii"),
        complete_activated_profile=active_raw.decode("ascii"),
        complete_profile_inverse=True, exactly_activation_and_artifacts_changed=True,
        source_package_profile_unchanged=True, original_sources_unchanged=True,
        native_executed=False, Torch_executed=False, application_reexecuted=False,
        public_entry_executed=False, full_frontend_qualified=False, acceptance_registry_changed=False)
    dump(output / "installation.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("legacy-root", "application", "qualification", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        return install(args)
    except BaseException:
        output = Path(args.output).absolute()
        output.mkdir(parents=True, exist_ok=True)
        failure = output / "failure.json"
        if not failure.exists():
            dump(failure, dict(schema="heptatorch.public.dtype-installation-failure.v1",
                status="FAIL_PUBLIC_DTYPE_RUNTIME_INSTALLATION", traceback=traceback.format_exc(),
                native_executed=False, Torch_executed=False, public_entry_executed=False,
                full_frontend_qualified=False, acceptance_registry_changed=False))
        raise


if __name__ == "__main__":
    main()
