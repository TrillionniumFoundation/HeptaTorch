"""Admit the exact 2765 source, all thirteen outer inputs and every cold artifact."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = HERE / "binding-lock.json"
COMPOSER = ROOT / "tools/current_runtime/typed_clone_inline_v1/compose.py"
BUILDER = ROOT / "tools/current_runtime/typed_clone_inline_v1/build.py"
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
    need(stat.S_ISREG(before.st_mode), "entire ordinary file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "entire input stable during read: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "entire imported producer unchanged")
    return value


def source_paths():
    return [Path(__file__).resolve(), LOCK, COMPOSER, BUILDER, APPLICATION, ORIGINAL_READER]


def lock():
    fixed = json.loads(read(LOCK))
    need(fixed["schema"] == "heptatorch.typed-inline2765.complete-binding-lock.v1"
         and fixed["functions"] == 2765 and fixed["parent_functions"] == 2757
         and fixed["changed_parent_functions"] == 4 and fixed["added_functions"] == 8
         and fixed["unchanged_parent_functions"] == 2753
         and fixed["prefix"] == "hiatyped2765" and fixed["native_units"] == 53
         and fixed["native_processes"] == 54 and fixed["outer_inputs"] == 13
         and fixed["outer_processes"] == 3, "the exact complete actual 2765 population")
    for path, name in ((COMPOSER, "composer"), (BUILDER, "builder"),
                       (APPLICATION, "application_reader"), (ORIGINAL_READER, "original_artifact_reader")):
        need(identity(path) == fixed[name], "fixed complete producer: " + str(path))
    return fixed


def source_inputs():
    return dict(lock=lock(), sources={str(path.relative_to(ROOT)): identity(path) for path in source_paths()})


def record_identity(record, path, label):
    path = Path(path).resolve(strict=True)
    need(Path(record["path"]).resolve(strict=True) == path, label + ": exact canonical path")
    current = identity(path)
    need(current == {key: record[key] for key in ("bytes", "sha256")}, label + ": complete actual bytes")
    return current


def outer_build(top, native, build_root, parent, fixed):
    need(top["all_inputs_unchanged"] is True and top["objects_reused"] is False
         and top["units"] == native["units_planned"] == fixed["native_units"]
         and top["native_processes"] == len(native["processes"]) == fixed["native_processes"],
         "all actual cold outer units, subprocesses and input preservation")
    support = Path(top["support_root"]).resolve(strict=True)
    actual_builder = Path(top["builder"]["path"]).resolve(strict=True)
    actual_composer = Path(top["composer"]["path"]).resolve(strict=True)
    actual_root = actual_builder.parent.parents[2]
    partitioner = support / "tools/current_runtime/integrated_is_set_to1317_v1"
    portable = support / "tools/current_runtime/linker_image16_v1/portable.py"
    compiler = Path(top["tools"]["compiler"]["path"]).resolve(strict=True)
    linker = Path(top["tools"]["linker_image16"]["path"]).resolve(strict=True)
    need(record_identity(top["tools"]["compiler"], compiler, "actual compiler") == fixed["compiler"]
         and record_identity(top["tools"]["linker_image16"], linker, "actual linker") == fixed["linker"],
         "entire pinned actual compiler and image16 linker")
    support_paths = [partitioner / "partition_portable.py", partitioner / "build_portable.py",
        partitioner / "rng03.hepta", partitioner / "owners.hepta", portable,
        support / "tools/current_runtime/linker_image16_v1/native-lock.json",
        support / "tools/current_runtime/linker_input32_v1/portable.py",
        support / "tools/stack_budget/inspect_stack.py"]
    need({str(path.relative_to(support)): identity(path) for path in support_paths}
         == fixed["support_inputs"], "all eight complete fixed support inputs")
    expected_inputs = [actual_composer, actual_builder, parent, compiler, linker, *support_paths]
    input_before = json.loads(read(build_root / "inputs-before.json"))
    input_after = json.loads(read(build_root / "inputs-after.json"))
    need(len(expected_inputs) == len(set(expected_inputs)) == fixed["outer_inputs"]
         and input_before == input_after == {str(path): identity(path) for path in expected_inputs},
         "every one of thirteen complete outer inputs before and after")
    rows = top["processes"]
    need(len(rows) == fixed["outer_processes"], "every actual outer process retained")
    flags = [rows[0]["argv"][0], "-I", "-S", "-B"]
    stages = [
        ("compose", 1200, [*flags, str(actual_composer), "--parent", str(parent),
            "--output", str(build_root / "composed")]),
        ("partition", 1200, [*flags, str(partitioner / "partition_portable.py"),
            "--runtime", str(build_root / "aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"),
            "--owners", str(partitioner / "owners.hepta"), "--name", "typed-inline-clone2765-v1",
            "--prefix", fixed["prefix"], "--output", str(build_root / "partition")]),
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
             "actual complete zero-exit outer process and dual EOF: " + name)
        need(json.loads(read(directory / "request.json"))
             == dict(argv=argv, cwd=str(actual_root), timeout_seconds=timeout),
             "entire original isolated request: " + name)
        for channel in ("stdout", "stderr"):
            need(identity(directory / channel) == receipt[channel], "whole original stream: " + name + "/" + channel)
        need(receipt["stderr"]["bytes"] == 0, "empty actual outer stderr: " + name)
        result[name] = {member: identity(directory / member)
                       for member in ("request.json", "terminal.json", "stdout", "stderr")}
    return dict(processes=result, inputs=input_before,
        inputs_before=identity(build_root / "inputs-before.json"),
        inputs_after=identity(build_root / "inputs-after.json"),
        all_three_outer_processes_read_completely=True, all_thirteen_outer_inputs_unchanged=True)


def bind(report_path, binary, parent_source=None):
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    build_root = report_path.parent.parent
    top_path, admission_path = build_root / "build.json", build_root / "source-admission.json"
    top_raw, native_raw, admission_raw = read(top_path), read(report_path), read(admission_path)
    top, native, saved_admission = map(json.loads, (top_raw, native_raw, admission_raw))
    before = source_inputs()
    fixed = before["lock"]
    need(top["schema"] == "heptatorch.typed-inline-clone2765.build.v1"
         and top["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and top["functions"] == 2765,
         "entire actual inline2765 outer cold build")
    for key in ("runtime_qualified", "full_pytorch_rewrite_complete", "native_executed", "Torch_executed",
                "component_numerical_qualification_transferred"):
        need(top[key] is False, "no inherited numerical qualification: " + key)
    for label, path in (("source", build_root / "aggregate.hepta"), ("native", binary),
                        ("native_build", report_path), ("source_admission", admission_path)):
        record_identity(top[label], path, "actual outer " + label)
    need(record_identity(top["builder"], Path(top["builder"]["path"]), "actual builder") == fixed["builder"]
         and record_identity(top["composer"], Path(top["composer"]["path"]), "actual composer") == fixed["composer"],
         "actual producer paths agree with complete pinned current source copies")
    parent = Path(top["parent"]["path"]).resolve(strict=True)
    need(record_identity(top["parent"], parent, "whole common2757 parent") == fixed["parent"],
         "the exact complete common2757 parent aggregate")
    if parent_source is not None:
        need(Path(parent_source).resolve(strict=True) == parent, "explicit parent agrees with actual builder input")
    parent_raw = read(parent)
    composer = load(COMPOSER, "inline2765_complete_parent_composer")
    source, admission = composer.compose(parent)
    need(admission == saved_admission
         and read(build_root / "composed/source-admission.json") == admission_raw,
         "every complete recomputed admission field and both retained originals")
    need(admission["schema"] == "heptatorch.typed-inline-clone2765.source.v1"
         and admission["status"] == "PASS_COMPLETE_COMMON2757_INLINE_TYPED_CLONE_SOURCE_INVERSE"
         and admission["functions"] == 2765 and admission["parent_functions"] == 2757
         and admission["unchanged_parent_functions"] == 2753
         and admission["new_rank_range"] == [0, 4] and admission["new_dtypes"] == [5, 6]
         and admission["numerical_functions_modified"] is False,
         "complete explicitly partitioned source change")
    for key in ("complete_parent_source_inverse", "native_call_graph_acyclic",
                "all_original_high_rank_validator_bodies_preserved",
                "descriptor_storage_version_hold_and_graph_predicates_preserved"):
        need(admission[key] is True, "whole source inverse: " + key)
    old = composer.functions(parent_raw.decode(), 2757)
    current = composer.functions(source.decode(), 2765)
    changed = set(composer.SPECS)
    need(changed == set(admission["changed_functions"]) == {
        "typedclone2711_header", "typedclone2711_clone_selected",
        "typed_autograd217_gradient_valid", "typed_autograd217_shape_equal"}, "exact four changed functions")
    added = set(admission["added_functions"])
    need(len(added) == 8 and set(current) - set(old) == added
         and len(set(old) - changed) == 2753, "complete unchanged/changed/added function census")
    replacements = {}
    for name in changed:
        detail = admission["changed_functions"][name]
        alias = detail["previous_alias"]
        recovered = composer.rename(current[alias], alias, name)
        need(recovered == old[name], "independent complete actual old alias inverse: " + name)
        helper = current[detail["inline_function"]]
        for edit in reversed(detail["rank_edits"]):
            need(edit["count"] == helper.count(edit["after"]) == 1, "every exact inline rank inverse")
            helper = helper.replace(edit["after"], edit["before"], 1)
        need(composer.rename(helper, detail["inline_function"], name) == old[name],
             "every byte of actual inline helper except declared rank partition restores")
        replacements[name] = recovered
    for name in set(old) - changed:
        need(current[name] == old[name], "whole unchanged parent function: " + name)
    recovered = composer.FUNCTION.sub(lambda match: "" if match[1] in added
        else replacements.get(match[1], match[0]), source.decode()).encode()
    need(recovered == parent_raw, "independent entire parent inverse including every separator")
    need(source == read(build_root / "aggregate.hepta") == read(build_root / "composed/aggregate.hepta")
         and dict(bytes=len(source), sha256=sha(source)) == fixed["source"] == admission["source"]
         and sha(source) == native["source_sha256"], "all actual source bytes equal the fixed full recomposition")
    need(binary == report_path.parent / "heptatorch" and identity(binary) == fixed["native"]
         and native["native_sha256"] == fixed["native"]["sha256"], "the complete exact actual new ELF")
    need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["objects_reused"] is False
         and native["functions"] == 2765 and native["units_planned"] == fixed["native_units"]
         and native["limits"]["image_bytes"] == 16777216, "all actual freshly compiled objects")
    outer = outer_build(top, native, build_root, parent, fixed)
    reader = load(APPLICATION, "inline2765_complete_original_native_artifact_reader")
    profile = "inline2765_complete_actual"
    reader.PROFILES[profile] = dict(functions=2765, units=fixed["native_units"], prefix=fixed["prefix"],
        source=fixed["source"]["sha256"], native=fixed["native"]["sha256"], linker=fixed["linker"]["sha256"])
    proof = reader.bind(report_path.parent, profile)
    objects = {name: item for name, item in proof["artifacts"].items() if name.endswith(".o")}
    need(len(objects) == fixed["native_units"]
         and proof["source_sha256"] == fixed["source"]["sha256"]
         and proof["native_sha256"] == fixed["native"]["sha256"],
         "every complete cold object and original native predicate authenticates this exact source and ELF")
    need(read(top_path) == top_raw and read(report_path) == native_raw and read(admission_path) == admission_raw
         and read(parent) == parent_raw and source_inputs() == before,
         "every whole build report, parent and source producer unchanged after full admission")
    return dict(proof, functions=2765, objects=objects,
        exact_full_artifact_reader=True, exact_source_reconstructed=True,
        independent_complete_parent_byte_inverse=True, all_four_complete_validator_inverses=True,
        complete_source_admission=dict(bytes=len(admission_raw), sha256=sha(admission_raw)),
        complete_top_build=dict(bytes=len(top_raw), sha256=sha(top_raw)),
        parent_source=identity(parent), shared_binding_sources=before, complete_outer_build=outer,
        component_numerical_qualification_transferred=False)


def bind_build(report_path, binary):
    """Original numerical gate signature; eligibility is for the actual 2765 build."""
    return bind(report_path, binary)
