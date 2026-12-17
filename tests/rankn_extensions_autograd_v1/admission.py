"""Bind exact2431 to its complete2414 inverse and original native artifact gates."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CURRENT = ROOT / "tools/current_runtime"
SOURCE = "dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d"
NATIVE = "2acb37d9f07fd59990bb00a5f7a0a1837e814d7a4704445641807c46ea0a36c2"
BASE_SOURCE = "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"
BASE_NATIVE = "862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80"
COLD = ROOT / "tests/native_extensions_v3/cold_pair.py"
COLD_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
BASE_GATE = ROOT / "tests/rankn_strided_chained_autograd_native_v1/native.py"
BASE_GATE_SHA = "eb466730c42ff4f3f3132885a598c26b98aa96b6d05478c8874acc9e5de4f3c3"
STAGES = (("rounding", "rankn_rounding_v1", 2418),
          ("join_promotion", "rankn_join_promotion_v1", 2430),
          ("legacy_f64_rounding", "f64_rounding_nan_v1", 2431))
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete regular input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "unchanged complete input: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name, expected=None):
    raw = read(path)
    need(expected is None or sha(raw) == expected, "fixed complete helper: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(read(path) == raw, "complete helper unchanged during import")
    return value


def cold_reader():
    original = read(COLD)
    need(sha(original) == COLD_SHA, "complete original native artifact reader")
    edits = (
        (b'LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"',
         b'LINKER_SHA = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"', 1),
        (b'report["units_planned"] == 36', b'report["units_planned"] == 44', 1),
        (b'36-unit native build receipt', b'44-unit native build receipt', 1),
        (b'range(34)', b'range(42)', 1),
        (b'len(report["processes"]) == 37', b'len(report["processes"]) == 45', 1),
        (b'struct.pack("<3Q", 36, 4, 0)', b'struct.pack("<3Q", 44, 4, 0)', 1),
        (b'units=36', b'units=44', 2),
    )
    derived = original
    for before, after, count in edits:
        need(derived.count(before) == count and after not in derived, "exact artifact-reader derivation context")
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "exact artifact-reader inverse context")
        inverse = inverse.replace(after, before)
    need(inverse == original and read(COLD) == original, "complete original artifact reader inverse")
    reader = types.ModuleType("rankn_extensions2431_complete_artifact_reader")
    reader.__file__ = str(COLD)
    exec(compile(derived, str(COLD) + ":exact2431-units-and-image16", "exec", dont_inherit=True, optimize=0), reader.__dict__)
    proof = dict(original_sha256=COLD_SHA, derived_sha256=sha(derived), complete_original_inverse=True,
                 edits="only 44-unit counts and the pinned image16 linker", original_process_predicates_unchanged=True)
    return reader, proof


def source_paths():
    original = load(BASE_GATE, "extensions2431_original_chain_source_paths", BASE_GATE_SHA)
    paths = set(original.producer_paths())
    paths.update((Path(__file__).resolve(), COLD, BASE_GATE, CURRENT / "rankn_extensions_v1/build.py"))
    for _, package, _ in STAGES:
        paths.update(path for path in (CURRENT / package).iterdir() if path.is_file() and path.suffix in (".py", ".hepta", ".json"))
    paths.add(CURRENT / "opt_in_rounding_f64/rounding.hepta")
    paths.update((CURRENT / "rankn_join_v1/added").glob("rankn_join_*.hepta"))
    paths.update((CURRENT / "rankn_float_unary_v1/added").glob("rankn_*_unary_*.hepta"))
    return sorted(paths)


def bind(binary, outer_build_report, source_sha256, native_sha256):
    need(__debug__, "assertions enabled")
    need((source_sha256, native_sha256) == (SOURCE, NATIVE), "exact complete integrated2431 source and ELF")
    binary, outer_build_report = (Path(path).resolve(strict=True) for path in (binary, outer_build_report))
    directory = outer_build_report.parent
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        value = identity(path)
        if expected is not None:
            need(all(value[key] == expected[key] for key in ("bytes", "sha256")), "complete bound input: " + str(path))
        previous = inputs.setdefault(str(path), value)
        need(previous == value, "previously bound input unchanged")
        return path

    capture(outer_build_report)
    top = json.loads(read(outer_build_report))
    need(top["schema"] == "heptatorch.rankn-extensions.build.v1" and top["status"] == "PASS_NATIVE_BUILD_ONLY"
         and top["base"] == "chain2414" and top["parent_functions"] == 2414
         and top["parent_sha256"] == BASE_SOURCE and top["functions"] == 2431
         and top["source"]["sha256"] == SOURCE and top["native"]["sha256"] == NATIVE
         and isinstance(top["legacy_f64_rounding"], dict) and top["all_bound_inputs_unchanged"] is True
         and top["native_application_built"] is True,
         "complete exact integrated2431 outer build")
    for name, expected in top["inputs"].items():
        capture(name, expected)
    candidates = [Path(name) for name, expected in top["inputs"].items() if expected["sha256"] == BASE_SOURCE]
    need(len(candidates) == 1, "one exact original chain2414 source input")
    parent = capture(candidates[0])
    need(parent.name == "aggregate.hepta" and parent.parent.name == "composed",
         "chain2414 source remains attached to its original paired build")
    parent_report = capture(parent.parent.parent / "report.json")
    original_gate = load(BASE_GATE, "extensions2431_original_chain_build_gate", BASE_GATE_SHA)
    base_top = json.loads(read(parent_report))
    base_binary = Path(base_top["builds"]["native-first"]["path"]) / "heptatorch"
    base_proof = original_gate.bind(base_binary, parent_report, BASE_SOURCE, BASE_NATIVE)
    need(base_proof["functions"] == 2414 and base_proof["source_sha256"] == BASE_SOURCE
         and base_proof["native_sha256"] == BASE_NATIVE, "complete original paired2414 build proof")
    before_sources = {str(path.resolve()): identity(path) for path in source_paths()}
    source = parent
    stages, changed, added = [], set(), set()
    previous_count = 2414
    for label, package, count in STAGES:
        composer_path = capture(CURRENT / package / "compose.py")
        composer = load(composer_path, "extensions2431_recompose_" + label)
        previous_sha = identity(source)["sha256"]
        expected_source, regenerated = composer.compose(source, expected_parent_sha256=previous_sha)
        admission_path = capture(directory / label / "source-admission.json", top[label]["admission"])
        admission = json.loads(read(admission_path))
        need(admission == regenerated and admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
             and admission["complete_parent_inverse"] is True and admission["parent_source_sha256"] == previous_sha
             and admission["parent_functions"] == previous_count and admission["functions"] == count,
             "fresh entire source inverse and unchanged original admission: " + label)
        current = capture(directory / label / "aggregate.hepta", top[label]["source"])
        need(read(current) == expected_source and sha(expected_source) == admission["source_sha256"],
             "complete actual aggregate equals regenerated source: " + label)
        for name, expected in admission["inputs"].items():
            capture(name, expected)
        changed.update(admission["changed_parent_functions"])
        need(not added.intersection(admission["added_functions"]), "distinct exact native extensions")
        added.update(admission["added_functions"])
        stages.append(dict(name=label, parent_source_sha256=previous_sha,
                           source_sha256=admission["source_sha256"], functions=count,
                           source_admission=identity(admission_path), complete_parent_inverse=True,
                           changed_parent_functions=admission["changed_parent_functions"],
                           added_functions=admission["added_functions"]))
        source, previous_count = current, count

    aggregate = capture(directory / "aggregate.hepta", top["source"])
    need(read(aggregate) == read(source) and identity(aggregate)["sha256"] == SOURCE,
         "complete final source equals all three fresh inverse compositions")
    original = {match[1].decode(): match[0] for match in FUNCTION.finditer(read(parent))}
    final = {match[1].decode(): match[0] for match in FUNCTION.finditer(read(aggregate))}
    actual_changes = {name for name, body in original.items() if final.get(name) != body}
    need(len(original) == 2414 and len(final) == 2431 and len(added) == 17
         and set(final) == set(original) | added and actual_changes == changed,
         "every original2414 function is unchanged outside the exact three extension sites")

    need(binary == (directory / "native/heptatorch").resolve(strict=True), "selected exact linked2431 binary")
    native_reader, derivation = cold_reader()
    artifacts = native_reader.bind(directory / "native", 2431, "hiaextensions")
    need(artifacts["source_sha256"] == SOURCE and artifacts["native_sha256"] == NATIVE
         and artifacts["units"] == top["units"] == 44
         and identity(binary) == top["native"], "complete actual44-unit native build identity")
    for stage in top["stages"]:
        need(stage["returncode"] == 0 and stage["timed_out"] is False and stage["streams_complete"] is True,
             "original completed outer build process: " + stage["name"])
        for stream in ("stdout", "stderr"):
            capture(directory / "processes" / stage["name"] / (stream + ".bin"), stage[stream])
        need(stage["stderr"]["bytes"] == 0, "empty original build stderr")
    need(top["parent_route"] in ("provided_exact_chain2414", "reconstructed_chain2414"), "explicit original parent route")
    need([stage["name"] for stage in top["stages"]] == [
        *([] if top["parent_route"] == "provided_exact_chain2414" else ["chain2414"]),
        "rounding", "join_promotion", "legacy_f64_rounding", "partition", "native"],
        "complete declared original outer build sequence")
    need(before_sources == {str(path.resolve()): identity(path) for path in source_paths()},
         "all admission and inherited predicate sources unchanged")
    for path, expected in inputs.items():
        need(identity(path) == expected, "complete original input unchanged after full admission")
    return dict(functions=2431, source_sha256=SOURCE, native_sha256=NATIVE,
                outer_build_report=identity(outer_build_report), parent_build_report=identity(parent_report),
                exact_parent_source_sha256=BASE_SOURCE, original2414_build=base_proof,
                complete_native_artifacts=artifacts, native_reader_derivation=derivation,
                source_inverse_stages=stages, complete_parent_inverse=True,
                changed_original_functions=sorted(changed), added_functions=sorted(added),
                unchanged_original_functions=2414 - len(changed),
                complete_admission_inputs=inputs, source_files=before_sources,
                runtime_qualified=False, native_executed=False, full_pytorch_rewrite_complete=False)
