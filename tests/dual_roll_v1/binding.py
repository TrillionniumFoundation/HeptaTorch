"""Explicit combined2174 artifact scope; retain every original artifact and stream predicate."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILES = {"dualroll2174": dict(functions=2174, units=39, prefix="hiadualroll",
    source_sha256="4594dce401a1428bed33ec6796b7ecf5b2df062a1cc15f8ee68dda60db4eccac",
    elf_sha256="f2e5a0dc48f12be9f41aa613e4701060fa4726445d10f38b3c1d865ed1298bc6",
    elf_bytes=8294400)}
ORIGINAL = "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
NEW_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
COMPOSER_SHA = "a99555b8c0ef54996c4adc10d39c763bf9e44b7a688fc76d5971ec5e5453d1ca"
WRAPPER_PROOFS = {}
EDITS = (
    (b'report["units_planned"] == 36', b'report["units_planned"] == 39', 1),
    (b'"complete fresh declared-profile, 36-unit native build receipt"',
     b'"complete fresh declared-profile, 39-unit native build receipt"', 1),
    (b'range(34)', b'range(37)', 1),
    (b'len(report["processes"]) == 37', b'len(report["processes"]) == 40', 1),
    (b'struct.pack("<3Q", 36, 4, 0)', b'struct.pack("<3Q", 39, 4, 0)', 1),
    (b'units=36', b'units=39', 2),
    (('LINKER_SHA = "' + OLD_LINKER + '"').encode(),
     ('LINKER_SHA = "' + NEW_LINKER + '"').encode(), 1),
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link complete input")
    raw = path.read_bytes()
    signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size, "stable complete input")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reader(repository):
    path = Path(repository) / ORIGINAL
    original = read(path)
    need(identity(original)["sha256"] == ORIGINAL_SHA, "whole fixed original artifact gate")
    derived = original
    for before, after, count in EDITS:
        need(derived.count(before) == count, "exact explicit unit/linker adaptation")
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(EDITS):
        need(inverse.count(after) == count, "exact explicit artifact-reader inverse")
        inverse = inverse.replace(after, before)
    need(inverse == original and read(path) == original, "whole original artifact-reader source inverse")
    module = types.ModuleType("dual_roll_complete_artifact_reader39_image16")
    module.__file__ = str(path) + ":explicit-dualroll2174-image16"
    exec(compile(derived, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    proof = dict(schema="heptatorch.dual-roll.artifact-reader-inverse.v1",
        original=identity(original), derived=identity(derived), complete_original_reader_inverse=True,
        original_file_unchanged=True, original_total_units=36, current_total_units=39,
        current_core_units=37, current_compile_and_link_processes=40, current_artifacts=123,
        selected_linker_sha256=NEW_LINKER, selected_image_limit_bytes=16 << 20,
        edits=[dict(before=a.decode(), after=b.decode(), count=n) for a, b, n in EDITS],
        all_original_stream_object_tool_inode_and_byte_predicates_preserved=True)
    return module, proof


def bind_build(repository, build, profile, inputs):
    repository, build = Path(repository).resolve(strict=True), Path(build).resolve(strict=True)
    need(repository == ROOT and profile in PROFILES, "explicit complete combined2174 profile")
    selected = PROFILES[profile]
    module, inverse = reader(repository)
    proof = module.bind(build, selected["functions"], selected["prefix"])
    need(proof["units"] == 39 and len(proof["artifacts"]) == 123, "all selected complete artifacts")
    need(proof["source_sha256"] == selected["source_sha256"]
         and proof["native_sha256"] == selected["elf_sha256"], "whole fixed combined source and ELF")
    need(len(read(build / "heptatorch")) == selected["elf_bytes"] <= 16 << 20,
         "whole actual image under explicit image16 limit")
    report = inputs.json(build / "build.json", proof["build_report"])
    need(report["limits"]["image_bytes"] == 16 << 20 and report["linker_sha256"] == NEW_LINKER,
         "separate image16 profile and pinned native linker")
    for path, fact in report["inputs"].items():
        inputs.read(Path(path), fact)
    portable_path = ROOT / "tools/current_runtime/linker_image16_v1/portable.py"
    portable = load(portable_path, "dual_roll_fixed_portable_inverse")
    _, portable_proof, _ = portable.derive()
    need(report["linker_image16_derivation"] == portable_proof, "entire original portable-builder inverse")
    candidate = inputs.json(build.parent / "candidate.json")
    need(candidate["status"] == "PASS_NATIVE_BUILD_ONLY" and candidate["functions"] == 2174
         and candidate["units"] == 39 and candidate["prefix"] == selected["prefix"]
         and candidate["source_sha256"] == selected["source_sha256"]
         and candidate["native_sha256"] == selected["elf_sha256"]
         and candidate["actual_build"] == proof["build_report"]
         and candidate["old_native_qualification_transferred"] is False,
         "complete combined build provenance without inherited native qualification")
    for path, fact in candidate["inputs"].items():
        inputs.read(Path(path), fact)
    admission_path = build.parent / "composed/source-admission.json"
    admission = inputs.json(admission_path, candidate["source_admission"])
    composer_path = ROOT / "tools/current_runtime/dual_roll_v1/compose.py"
    inputs.read(composer_path, dict(sha256=COMPOSER_SHA))
    composer = load(composer_path, "dual_roll_actual_complete_source_inverses")
    ancestor_paths = []
    for pin in (composer.PARENT_SHA, composer.COMMON_SHA, composer.DONOR_SHA):
        paths = [Path(path) for path, fact in admission["inputs"].items() if fact["sha256"] == pin]
        need(len(paths) == 1, "one complete separately pinned ancestry source")
        ancestor_paths.append(paths[0])
    reconstructed, source_proof = composer.compose(*ancestor_paths)
    need(reconstructed == read(build / "runtime.hepta") and source_proof == admission,
         "all complete parent, donor, common and SSA proofs freshly reproduced")
    for path, fact in admission["inputs"].items():
        inputs.read(Path(path), fact)
    inputs.read(build.parent / "composed/aggregate.hepta", identity(reconstructed))
    inputs.read(HERE / "binding.py")
    inputs.read(repository / ORIGINAL, dict(sha256=ORIGINAL_SHA))
    inputs.read(build / "manifest.json", proof["manifest"])
    for name, fact in proof["artifacts"].items():
        inputs.read(build / name, fact)
    for name, wrapper in WRAPPER_PROOFS.items():
        inputs.read(repository / name, wrapper["original"])
        inputs.read(HERE / "ad_regressions.py")
    inverse.update(complete_combined_source_inverse_reexecuted=True,
        source_admission=identity(read(admission_path)), numerical_regression_wrappers=dict(WRAPPER_PROOFS),
        all_external_build_inputs_rechecked=True, old_native_qualification_transferred=False)
    return proof, inverse, build / "heptatorch"
