"""Bind common2757 through all four fixed sources and the complete cold artifact reader."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = HERE / "binding-lock.json"
COMPOSER = ROOT / "tools/current_runtime/common_frontier2757_v1/compose.py"
BUILDER = ROOT / "tools/current_runtime/common_frontier2757_v1/build.py"
APPLICATION = ROOT / "tools/current_runtime/linker_image16_v1/application_reader.py"
ORIGINAL_READER = ROOT / "tests/native_extensions_v3/cold_pair.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "whole ordinary input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, "whole input stable while read: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(read(path) == raw, "complete source unchanged while imported")
    return module


def source_paths():
    """All shared binder/composer/builder/reader producers; component sources come from build.json."""
    return [Path(__file__).resolve(), LOCK, COMPOSER, BUILDER, APPLICATION, ORIGINAL_READER]


def lock():
    value = json.loads(read(LOCK))
    need(value["schema"] == "heptatorch.common2757.complete-binding-lock.v1"
         and value["functions"] == 2757 and value["parent_functions"] == 2711
         and value["prefix"] == "hiafront2757" and value["maximum_units"] == 64,
         "explicit complete common2757 binding profile")
    need(set(value["sources"]) == {"parent", "typed", "gcd", "f64"}
         and {name: item["functions"] for name, item in value["sources"].items()}
             == dict(parent=2711, typed=2748, gcd=2719, f64=2712)
         and value["changed_parent_functions"] == 17 and value["added_functions"] == 46
         and value["unchanged_parent_functions"] == 2694,
         "exact four complete sources and disjoint function populations")
    for path, name in ((COMPOSER, "composer_sha256"), (BUILDER, "builder_sha256"),
                       (APPLICATION, "application_reader_sha256"),
                       (ORIGINAL_READER, "original_artifact_reader_sha256")):
        need(identity(path)["sha256"] == value[name], "fixed complete producer: " + str(path))
    return value


def source_inputs():
    fixed = lock()
    return dict(lock=fixed, sources={str(path.relative_to(ROOT)): identity(path) for path in source_paths()})


def record_identity(record, path, label):
    path = Path(path).resolve(strict=True)
    need(Path(record["path"]).resolve(strict=True) == path, label + ": canonical path")
    observed = identity(path)
    need(observed == {key: record[key] for key in ("bytes", "sha256")}, label + ": complete bytes")
    return observed


def outer_build(top, native, build_root, paths, fixed):
    """Read every real compose/partition/native terminal, request, stream and outer input."""
    need(top["all_inputs_unchanged"] is True and top["objects_reused"] is False
         and top["units"] == native["units_planned"]
         and top["native_processes"] == len(native["processes"]),
         "complete cold outer population and input preservation")
    support = Path(top["support_root"]).resolve(strict=True)
    actual_builder = Path(top["builder"]["path"]).resolve(strict=True)
    actual_composer = Path(top["composer"]["path"]).resolve(strict=True)
    actual_root = actual_builder.parent.parents[2]
    partitioner = support / "tools/current_runtime/integrated_is_set_to1317_v1"
    portable = support / "tools/current_runtime/linker_image16_v1/portable.py"
    compiler = Path(top["tools"]["compiler"]["path"]).resolve(strict=True)
    linker = Path(top["tools"]["linker_image16"]["path"]).resolve(strict=True)
    need(record_identity(top["tools"]["compiler"], compiler, "actual compiler")["sha256"]
         == fixed["compiler_sha256"] and
         record_identity(top["tools"]["linker_image16"], linker, "actual linker")["sha256"]
         == fixed["linker_sha256"], "full actual tool paths and bytes")
    expected_inputs = [actual_composer, actual_builder, paths["parent"], paths["typed"], paths["gcd"],
        paths["f64"], compiler, linker, partitioner / "partition_portable.py",
        partitioner / "build_portable.py", partitioner / "rng03.hepta", partitioner / "owners.hepta",
        portable, support / "tools/current_runtime/linker_image16_v1/native-lock.json",
        support / "tools/current_runtime/linker_input32_v1/portable.py",
        support / "tools/stack_budget/inspect_stack.py"]
    input_before = json.loads(read(build_root / "inputs-before.json"))
    input_after = json.loads(read(build_root / "inputs-after.json"))
    need(input_before == input_after == {str(path): identity(path) for path in expected_inputs},
         "every one of the exact sixteen complete outer inputs before and after")
    rows = top["processes"]
    need(len(rows) == 3, "all three actual outer processes are retained")
    python = rows[0]["argv"][0]
    flags = [python, "-I", "-S", "-B"]
    stages = [
        ("compose", 1200, [*flags, str(actual_composer), "--parent", str(paths["parent"]),
            "--typed", str(paths["typed"]), "--gcd", str(paths["gcd"]), "--f64", str(paths["f64"]),
            "--output", str(build_root / "composed")]),
        ("partition", 1200, [*flags, str(partitioner / "partition_portable.py"),
            "--runtime", str(build_root / "aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"),
            "--owners", str(partitioner / "owners.hepta"), "--name", "common-frontier2757-v1",
            "--prefix", "hiafront2757", "--output", str(build_root / "partition")]),
        ("cold-native", 1800, [*flags, str(portable), "--manifest", str(build_root / "partition/manifest.json"),
            "--source-root", str(build_root / "partition"), "--compiler", str(compiler),
            "--linker", str(linker), "--output", str(build_root / "native")]),
    ]
    result = {}
    for (name, timeout, argv), receipt in zip(stages, rows):
        directory = build_root / "processes" / name
        need(json.loads(read(directory / "terminal.json")) == receipt
             and receipt["argv"] == argv and receipt["exit_code"] == 0
             and receipt["timed_out"] is False and receipt["stdout_EOF"] is True
             and receipt["stderr_EOF"] is True and receipt["pid"] > 0,
             "actual exact outer process and complete zero-exit EOFs: " + name)
        request = json.loads(read(directory / "request.json"))
        need(request == dict(argv=argv, cwd=str(actual_root), timeout_seconds=timeout),
             "the original exact isolated subprocess request: " + name)
        for channel in ("stdout", "stderr"):
            need(identity(directory / channel) == receipt[channel],
                 "complete retained outer stream: " + name + "/" + channel)
        need(receipt["stderr"]["bytes"] == 0, "clean actual outer stderr: " + name)
        result[name] = {member: identity(directory / member)
                        for member in ("request.json", "terminal.json", "stdout", "stderr")}
    return dict(processes=result, inputs=input_before,
        inputs_before=identity(build_root / "inputs-before.json"),
        inputs_after=identity(build_root / "inputs-after.json"),
        all_three_outer_processes_read_completely=True, all_sixteen_outer_inputs_unchanged=True)


def bind(report_path, binary, parent_source=None, typed_source=None, gcd_source=None, f64_source=None):
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    build_root = report_path.parent.parent
    top_path = build_root / "build.json"
    admission_path = build_root / "source-admission.json"
    top_raw, native_raw, admission_raw = read(top_path), read(report_path), read(admission_path)
    top, native, saved_admission = map(json.loads, (top_raw, native_raw, admission_raw))
    before = source_inputs()
    fixed = before["lock"]
    need(top["schema"] == "heptatorch.common2757.build.v1"
         and top["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and top["functions"] == 2757,
         "actual complete common2757 outer cold report")
    need(top["native_build"]["sha256"] == sha(native_raw)
         and top["native_build"]["bytes"] == len(native_raw),
         "outer report binds the complete inner native report")
    need(top["runtime_qualified"] is False and top["full_pytorch_rewrite_complete"] is False
         and top["native_executed"] is False and top["Torch_executed"] is False
         and top["component_numerical_qualification_transferred"] is False,
         "the outer cold report does not claim numerical qualification")
    for label, path in (("source", build_root / "aggregate.hepta"), ("native", binary),
                        ("native_build", report_path), ("source_admission", admission_path)):
        record_identity(top[label], path, "actual outer " + label + " file")
    actual_builder = Path(top["builder"]["path"]).resolve(strict=True)
    actual_composer = Path(top["composer"]["path"]).resolve(strict=True)
    need(record_identity(top["builder"], actual_builder, "actual outer builder") == identity(BUILDER)
         and record_identity(top["composer"], actual_composer, "actual outer composer") == identity(COMPOSER),
         "actual recorded producer paths and the complete fixed current producer copies agree")
    need(set(top["components"]) == {"typed", "gcd", "f64"},
         "all three component sources are explicit in the actual build receipt")
    records = dict(parent=top["parent"], **top["components"])
    paths = {name: Path(item["path"]).resolve(strict=True) for name, item in records.items()}
    supplied = dict(parent=parent_source, typed=typed_source, gcd=gcd_source, f64=f64_source)
    for name, path in paths.items():
        current = identity(path)
        need(current == {key: records[name][key] for key in ("bytes", "sha256")}
             and current["sha256"] == fixed["sources"][name]["sha256"],
             "whole fixed " + name + " aggregate and its outer build identity")
        if supplied[name] is not None:
            need(Path(supplied[name]).resolve(strict=True) == path,
                 "explicit caller " + name + " source agrees with the actual build record")
    composer = load(COMPOSER, "common2757_complete_four_source_composer")
    source, admission = composer.compose(paths["parent"], paths["typed"], paths["gcd"], paths["f64"])
    need(admission == saved_admission and read(build_root / "composed/source-admission.json") == admission_raw,
         "every actual composition-admission field and unchanged original composed copy")
    need(admission["schema"] == "heptatorch.common2757.source-admission.v1"
         and admission["status"] == "PASS_COMPLETE_THREE_COMPONENT_COMMON2711_SOURCE_INVERSES"
         and admission["functions"] == 2757 and admission["parent_functions"] == 2711,
         "complete common2757 composition population")
    for key in ("complete_parent_source_inverse", "component_changes_disjoint",
                "all_component_function_bodies_preserved", "complete_original_dispatcher_preserved_as_gcd_alias",
                "native_call_graph_acyclic"):
        need(admission[key] is True, "complete composition proof: " + key)
    need(admission["checked_transplanted_calls"] == 583
         and len(admission["changed_parent_functions"]) == 17
         and len(admission["added_functions"]) == 46
         and admission["unchanged_parent_functions"] == 2694,
         "all transplanted call signatures and exact unchanged/changed/added populations")
    for name in ("typed", "gcd", "f64"):
        component = admission["components"][name]
        need(component["complete_source_inverse"] is True
             and component["functions"] == fixed["sources"][name]["functions"]
             and component["source"] == identity(paths[name]),
             "complete separate component source inverse: " + name)
    # Independently remove every added body and restore every old body.
    # This verifies all original separators as well as function contents.
    old = composer.functions(read(paths["parent"]), 2711)
    current = composer.functions(source, 2757)
    need(old.keys() <= current.keys(), "no parent function disappears")
    recovered = composer.FUNCTION.sub(
        lambda match: old.get(match[1].decode(), b""), source)
    need(recovered == read(paths["parent"]), "independent complete aggregate byte inverse")
    need(source == read(build_root / "aggregate.hepta") == read(build_root / "composed/aggregate.hepta")
         and len(source) == fixed["source_bytes"]
         and sha(source) == fixed["source_sha256"] == top["source"]["sha256"]
         == native["source_sha256"] == admission["source_sha256"],
         "all current source bytes agree with the fixed complete recomposition")
    need(binary == report_path.parent / "heptatorch", "the exact declared native ELF")
    image = identity(binary)
    need(image == {key: top["native"][key] for key in ("bytes", "sha256")}
         and image["sha256"] == native["native_sha256"],
         "outer, native and actual ELF identity agree")
    if fixed["native_sha256"] is not None:
        need(image["sha256"] == fixed["native_sha256"] and image["bytes"] == fixed["native_bytes"],
             "complete actual pinned common2757 ELF")
    need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["objects_reused"] is False
         and native["functions"] == 2757 and native["units_planned"] == fixed["native_units"]
         and 1 <= native["units_planned"] <= fixed["maximum_units"],
         "all units freshly compiled for this complete function population")
    need(top["tools"]["compiler"]["sha256"] == fixed["compiler_sha256"]
         and top["tools"]["linker_image16"]["sha256"] == fixed["linker_sha256"],
         "fixed native compiler and image16 linker")
    outer_proof = outer_build(top, native, build_root, paths, fixed)
    reader = load(APPLICATION, "common2757_complete_original_application_reader")
    profile_name = "common2757_complete_frontier"
    reader.PROFILES[profile_name] = dict(functions=2757, units=native["units_planned"],
        prefix=fixed["prefix"], source=fixed["source_sha256"], native=image["sha256"],
        linker=fixed["linker_sha256"])
    proof = reader.bind(report_path.parent, profile_name)
    objects = {name: item for name, item in proof["artifacts"].items() if name.endswith(".o")}
    need(len(objects) == native["units_planned"], "every cold native object is in the complete reader result")
    need(proof["source_sha256"] == fixed["source_sha256"] and proof["native_sha256"] == image["sha256"],
         "the complete original reader authenticated this recomposed source and actual ELF")
    need(read(top_path) == top_raw and read(report_path) == native_raw
         and read(admission_path) == admission_raw and source_inputs() == before,
         "all whole build reports and shared producers unchanged")
    for name, path in paths.items():
        need(identity(path) == {key: records[name][key] for key in ("bytes", "sha256")},
             "whole component unchanged after full native admission: " + name)
    return dict(proof, functions=2757, source_sha256=fixed["source_sha256"],
        native_sha256=image["sha256"], objects=objects,
        exact_full_artifact_reader=True, exact_source_reconstructed=True,
        all_four_complete_source_inverses=True, independent_complete_parent_byte_inverse=True,
        complete_source_admission=dict(bytes=len(admission_raw), sha256=sha(admission_raw)),
        complete_top_build=dict(bytes=len(top_raw), sha256=sha(top_raw)),
        component_sources={name: identity(path) for name, path in paths.items()},
        shared_binding_sources=before, complete_outer_build=outer_proof,
        component_numerical_qualification_transferred=False)


def bind_build(report_path, binary):
    """Original gcd/lcm gate call signature, with complete common2757 admission."""
    return bind(report_path, binary)
