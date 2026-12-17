"""Keep the complete original native artifact predicate under two explicit capacity-test profiles."""
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
NEW_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PROFILES = {
    "parent2154": dict(functions=2154, units=39, prefix="hiadual", linker=OLD_LINKER,
        source="96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9",
        native="82de1da5493849ae5393a536727619cd039268a60192a6746fb9388a29654b93"),
    "padded2218": dict(functions=2218, units=55, prefix="hiaimage16pad", linker=NEW_LINKER,
        source="5f149239a07562aeb071226b04fbe9040000422fc0a1bbb0ec0cabda09895122"),
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reader(profile):
    selected = PROFILES[profile]
    units = selected["units"]
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA, "whole original native artifact reader")
    edits = [
        ('report["units_planned"] == 36', f'report["units_planned"] == {units}', 1),
        ('"complete fresh declared-profile, 36-unit native build receipt"',
         f'"complete fresh declared-profile, {units}-unit native build receipt"', 1),
        ('range(34)', f'range({units - 2})', 1),
        ('len(report["processes"]) == 37', f'len(report["processes"]) == {units + 1}', 1),
        ('struct.pack("<3Q", 36, 4, 0)', f'struct.pack("<3Q", {units}, 4, 0)', 1),
        ('units=36', f'units={units}', 2),
    ]
    if selected["linker"] != OLD_LINKER:
        edits.append(('LINKER_SHA = "' + OLD_LINKER + '"', 'LINKER_SHA = "' + selected["linker"] + '"', 1))
    derived = original
    for before, after, count in edits:
        need(derived.count(before.encode()) == count, "exact original artifact selector")
        derived = derived.replace(before.encode(), after.encode())
    inverse = derived
    for before, after, count in reversed(edits):
        need(inverse.count(after.encode()) == count, "exact inverse artifact selector")
        inverse = inverse.replace(after.encode(), before.encode())
    need(inverse == original and ORIGINAL.read_bytes() == original, "complete original artifact source inverse")
    module = types.ModuleType("image16_explicit_full_native_artifact_reader")
    module.__file__ = str(ORIGINAL)
    exec(compile(derived, str(ORIGINAL) + ":" + profile, "exec", dont_inherit=True, optimize=0), module.__dict__)
    proof = dict(original_sha256=ORIGINAL_SHA, derived_sha256=sha(derived),
        complete_original_source_inverse=True, selected_profile=profile, selected=selected,
        all_original_source_object_request_stream_tool_and_inode_predicates_preserved=True)
    return module, proof


def bind(directory, profile):
    directory = Path(directory).resolve(strict=True)
    selected = PROFILES[profile]
    module, proof = reader(profile)
    result = module.bind(directory, selected["functions"], selected["prefix"])
    need(result["source_sha256"] == selected["source"]
         and len(result["artifacts"]) == 3 * selected["units"] + 6,
         "complete explicitly selected source and artifact census")
    if "native" in selected:
        need(result["native_sha256"] == selected["native"], "whole pinned parent ELF")
    report = json.loads(module.read(directory / "build.json"))
    for name, expected in report["inputs"].items():
        need(module.identity(module.read(Path(name))) == expected, "complete external build input")
    if profile == "padded2218":
        portable = load(HERE / "portable.py", "image16_portable_admission_inverse")
        _, expected, _ = portable.derive()
        need(report["linker_image16_derivation"] == expected and report["limits"]["image_bytes"] == 16 << 20,
             "complete explicitly adapted portable builder")
        source = json.loads(module.read(directory.parent / "composed/source-admission.json"))
        need(source["source_sha256"] == selected["source"] and source["complete_parent_source_inverse"] is True
             and source["unchanged_parent_functions"] == 2154
             and source["object_or_ELF_metadata_modified"] is False,
             "actual HIA padding is source-only and retains the entire parent")
    result.update(artifact_reader_inverse=proof, external_inputs_rechecked=True,
                  source_profile_explicit=True, runtime_qualified=False)
    return result
