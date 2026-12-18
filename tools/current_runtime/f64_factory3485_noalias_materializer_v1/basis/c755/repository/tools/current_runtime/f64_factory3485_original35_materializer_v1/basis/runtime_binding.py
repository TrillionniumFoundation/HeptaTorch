"""Read the real image16 receipts through the complete fixed two-cold reader.

The caller receives the actual native/build.json unchanged. This bridge never
constructs a receipt in another producer's schema or transfers numerical PASS.
"""
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("image16 runtime binding: " + message)


def load(path, raw, role):
    value = types.ModuleType(role)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def read_config(bind):
    need(__debug__, "all original assertions enabled")
    bind(Path(__file__).resolve())
    raw = bind(HERE / "runtime-binding.json")
    config = json.loads(raw)
    need(config["schema"] == "heptatorch.successor-image16.runtime-binding.v1"
         and config["native_execution_performed"] is False
         and config["numerical_qualification_transferred"] is False,
         "explicit source/build admission scope")
    profile_path = HERE / "profile.py"
    profile_module = load(profile_path, bind(profile_path, config["profile_implementation_sha256"]),
                          "image16_current_complete_cold_admission")
    report_path = Path(config["admission_path"])
    receipt = json.loads(bind(report_path, config["admission_sha256"]))
    need(receipt["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and receipt["numerical_qualification_transferred"] is False,
         "entire actual two-cold receipt")
    return config, profile_module, receipt


def verify(bind):
    config, implementation, receipt = read_config(bind)
    before = receipt["profile"]
    row = receipt["source_inverse_implementation"]
    path = Path(row["path"])
    inverse = load(path, bind(path, row["sha256"]), "image16_current_complete_source_inverse")
    current, replay = implementation.admit_pair(
        before["build_directory"], before["second_build_directory"], inverse.verify,
        expected_build_sha256=(before["build_sha256"], before["second_build_sha256"]), bind=bind)
    need(current == before and replay["profile_sha256"] == receipt["profile_sha256"]
         and replay["source_inverse"] == receipt["source_inverse"]
         and replay["source_partition_proof"] == receipt["source_partition_proof"]
         and replay["complete_original_pair"] == receipt["complete_original_pair"],
         "both complete physical builds, all 168 artifact pairs and source proof replay")
    need(config["profile_sha256"] == receipt["profile_sha256"]
         and config["source_sha256"] == current["source_sha256"]
         and config["native_sha256"] == current["native_sha256"],
         "runtime configuration and actual profile agree")
    return current, replay


def admit_build(directory, bind, expected=None, *, manifest_path, manifest_raw,
                source_sha256, native_sha256, functions, units):
    profile, proof = verify(bind)
    directory = Path(directory).resolve(strict=True)
    need(directory == Path(profile["build_directory"])
         and expected in (None, profile["build_sha256"]), "exact primary actual native directory")
    need((source_sha256, native_sha256, functions, units) ==
         (profile["source_sha256"], profile["native_sha256"], profile["functions"], profile["units"]),
         "every original caller names the actual source, ELF and complete object population")
    need(Path(manifest_path).resolve(strict=True) == Path(profile["original_source_manifest"])
         and bind(Path(manifest_path), profile["manifest_sha256"]) == manifest_raw
         and bind(directory / "manifest.json", profile["manifest_sha256"]) == manifest_raw,
         "the actual original manifest and native copy retain their entire bytes")
    raw = bind(directory / "build.json", profile["build_sha256"])
    native = json.loads(raw)
    need(native == proof["actual_native_build"][0]
         and native["source_sha256"] == source_sha256 and native["native_sha256"] == native_sha256
         and native["functions"] == functions and native["units_planned"] == units,
         "return the original actual native producer receipt without rewriting any field")
    return native


def check_sources(manifest, source_root, bind):
    """Use the actual pinned portable parser after complete physical admission."""
    profile, proof = verify(bind)
    original = Path(profile["original_source_manifest"])
    need(Path(source_root).resolve(strict=True) == original.parent,
         "the actual source partition directory")
    raw = bind(original, profile["manifest_sha256"])
    need(json.loads(raw) == manifest, "the complete unchanged actual partition manifest")
    top = proof["actual_top_build"][0]
    portable_path = Path(top["support_root"]) / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
    config, implementation, receipt = read_config(bind)
    portable_raw = bind(portable_path, implementation.PORTABLE_SHA)
    portable = load(portable_path, portable_raw, "image16_actual_original_portable_source_parser")
    source, source_units, summary = portable.check_sources(manifest, original.parent, bind)
    actual = proof["actual_native_build"][0]
    need(all(actual[key] == value for key, value in summary.items())
         and sha(source) == profile["source_sha256"] and len(source_units) == profile["units"],
         "every original source, ordered unit, import and definition check matches the true receipt")
    return source, source_units, summary
