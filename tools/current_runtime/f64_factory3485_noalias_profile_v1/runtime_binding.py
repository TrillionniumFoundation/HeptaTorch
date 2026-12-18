"""Read unchanged final3485 physical cold inputs without installing source audit hooks.

The complete source predicates were actually run by profile.admit_pair in a
dedicated process. This reader rechecks their entire fixed physical context,
every cold file and both original native-artifact readers. It does not transfer
numerical qualification or create a new native receipt.
"""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
APPLICATION_READER = "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"

def need(ok, message):
    if not ok:
        raise ValueError("final3485 current native binding: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def verify(profile, bind):
    need(__debug__ and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12), "same source-reader Python minor and enabled original assertions")
    need(profile["numerical_qualification_granted"] is False
         and profile["historical_native_PASS_transferred"] is False
         and profile["original_receipt_bytes_modified"] is False, "explicit source/build-only profile")
    own = Path(__file__).resolve()
    need(sha(bind(own, profile["runtime_binding_sha256"])) == profile["runtime_binding_sha256"],
         "complete actual runtime reader")
    path = HERE / "profile.py"
    P = module(path, bind(path, profile["profile_implementation_sha256"]), "final3485_current_profile_helpers")
    inputs = P.Inputs(bind)
    inputs.bind(own, P.RUNTIME_BINDING_SHA)
    inputs.bind(path, profile["profile_implementation_sha256"])
    P.fixed_sources(inputs)
    need((profile["source_sha256"], profile["functions"], profile["units"], profile["cold_profile"],
          profile["cold_consumer_lock_sha256"]) ==
         (P.SOURCE, P.FUNCTIONS, P.UNITS, P.COLD_PROFILE, P.COLD_LOCK_SHA), "exact final source and locked producer")
    original_inputs = profile["complete_physical_input_records"]
    need(type(original_inputs) is dict and original_inputs, "complete actual source/cold input population")
    for spelling, record in original_inputs.items():
        inputs.record(Path(spelling), record)
    directories = [Path(profile["build_directory"]), Path(profile["second_build_directory"])]
    tops = [Path(profile["top_build_directory"]), Path(profile["second_top_build_directory"])]
    need(all(d == top / "native" for d, top in zip(directories, tops, strict=True))
         and directories[0] != directories[1], "both exact independent actual cold directories")
    inventories = profile["complete_cold_tree_inventories"]
    need(len(inventories) == 2, "both complete original cold populations")
    for top, inventory in zip(tops, inventories, strict=True):
        need(inventory["root"] == str(top) and P.tree_paths(top) == set(inventory["files"])
             and all(str(top / name) in original_inputs for name in inventory["files"]),
             "every actual cold file and no added or omitted artifact")
    outer = [P.parse(inputs.bind(top / "build.json", digest)) for top, digest in zip(tops,
             (profile["top_build_sha256"], profile["second_top_build_sha256"]), strict=True)]
    builds = [P.parse(inputs.bind(directory / "build.json", digest)) for directory, digest in zip(directories,
              (profile["build_sha256"], profile["second_build_sha256"]), strict=True)]
    artifacts, contexts = [], []
    for index, (directory, top, built) in enumerate(zip(directories, outer, builds, strict=True)):
        package, lock = P.backend(inputs, top["consumer_package"])
        reader = P.load(package / "binding.py", "final3485_current_complete_artifact_reader_" + str(index),
                        inputs, lock["files"]["binding.py"]["sha256"])
        K = reader.custody()
        builder = P.load(package / "build.py", "final3485_current_complete_cold_context_" + str(index),
                         inputs, lock["files"]["build.py"]["sha256"])
        context, derived, original = reader.context_from_top(K, builder, top, Path(top["source_package"]),
            top["source_report_sha256"], top["successor_source_report_sha256"], P.COLD_LOCK_SHA)
        need(P.sha(P.encoded(context)) == profile["complete_source_context_sha256"][index],
             "entire fixed current source proof, files, source populations and physical identities")
        P.bind_context_records(inputs, context)
        artifact = reader.artifact_bind(directory, Path(top["prepared_source_root"]),
            Path(top["successor_source_root"]), Path(top["parent_consumer_package"]), P.COLD_LOCK_SHA)
        need(P.sha(P.encoded(artifact)) == profile["complete_artifact_binding_sha256"][index]
             and artifact["native_sha256"] == built["native_sha256"] == profile["native_sha256"],
             "entire original actual artifact reader result recomputed")
        need(top["native_build"]["path"] == str(directory / "build.json")
             and P.parse(inputs.record(directory / "build.json", top["native_build"])) == built,
             "whole actual outer-to-inner receipt binding")
        for spelling, row in built["inputs"].items():
            inputs.record(Path(spelling), row)
        artifacts.append(artifact)
        contexts.append(context)
    need(builds[0]["units"] == builds[1]["units"], "both actual complete ordered object inventories")
    pair_path = Path(outer[0]["prepared_source_root"]) / (
        "source/repository/tools/current_runtime/linker_image16_v1/application_reader.py")
    application = P.load(pair_path, "final3485_runtime_original_full_pair_reader", inputs, APPLICATION_READER)
    application.PROFILES[reader.PROFILE_NAME] = dict(functions=P.FUNCTIONS, units=P.UNITS, prefix=P.PREFIX,
                                                    source=P.SOURCE, linker=K.LINKER)
    pair_reader, pair_inverse = application.reader(reader.PROFILE_NAME)
    pair = pair_reader.check(*directories, P.FUNCTIONS, P.PREFIX)
    need(pair["compared_files"] == 96 and pair["actual_artifacts_compared_byte_for_byte"] is True
         and pair["shared_artifact_inodes_rejected"] is True
         and pair["native_sha256"] == profile["native_sha256"],
         "every one of96 current native products compared byte for byte with independent file identities")
    inputs.recheck()
    for top, inventory in zip(tops, inventories, strict=True):
        need(P.tree_paths(top) == set(inventory["files"]), "complete original cold population remains unchanged")
    return P, inputs, builds, dict(complete_current_artifact_readers=artifacts,
        complete_original_pair=pair, complete_original_pair_reader_inverse=pair_inverse,
        complete_source_context_sha256=[P.sha(P.encoded(value)) for value in contexts],
        all_original_source_proof_inputs_rechecked=True, all_inputs_unchanged=True,
        source_predicates_reexecuted_in_runtime_process=False, original_source_audit_hooks_installed=False,
        native_execution_performed=False, compiler_executed=False, numerical_qualification_transferred=False)

def admit_build(directory, bind, expected=None, *, profile, manifest_path, manifest_raw,
                source_sha256, native_sha256, functions, units):
    P, inputs, builds, proof = verify(profile, bind)
    directory = Path(directory)
    need(directory == Path(profile["build_directory"]) and expected in (None, profile["build_sha256"]),
         "the exact primary actual build and expected unchanged receipt")
    need((source_sha256, native_sha256, functions, units) ==
         (P.SOURCE, profile["native_sha256"], P.FUNCTIONS, P.UNITS),
         "every original caller names the actual final source, image and complete population")
    need(str(Path(manifest_path)) == profile["original_source_manifest"]
         and inputs.bind(Path(manifest_path), profile["manifest_sha256"]) == manifest_raw
         and inputs.bind(directory / "manifest.json", profile["manifest_sha256"]) == manifest_raw,
         "entire original partition manifest and actual native copy")
    raw = inputs.bind(directory / "build.json", profile["build_sha256"])
    native = P.parse(raw)
    need(native == builds[0] and native["source_sha256"] == P.SOURCE
         and native["native_sha256"] == native_sha256
         and native["functions"] == P.FUNCTIONS and native["units_planned"] == P.UNITS,
         "return the actual original producer receipt without constructing or rewriting it")
    inputs.recheck()
    return native

def check_sources(manifest, source_root, bind, *, profile):
    """Keep the complete portable parser for every original Generator consumer."""
    P, inputs, builds, proof = verify(profile, bind)
    original = Path(profile["original_source_manifest"])
    need(Path(source_root) == original.parent
         and P.parse(inputs.bind(original, profile["manifest_sha256"])) == manifest,
         "the original actual partition input and its complete manifest")
    parser_path = HERE / "basis/build_portable.py"
    parser = P.load(parser_path, "final3485_generator_original_portable_parser", inputs,
                    "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71")
    source, units, summary = parser.check_sources(manifest, original.parent, inputs.bind)
    need(sha(source) == P.SOURCE and len(units) == P.UNITS
         and all(builds[0][key] == value for key, value in summary.items()),
         "every original parser summary field equals the actual final native producer receipt")
    inputs.recheck()
    return source, units, summary

