"""Admit the exact 2776 source, all sixteen outer inputs and every cold artifact."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK = HERE / "binding-lock.json"
COMPOSER = ROOT / "tools/current_runtime/typed_clone_view_common2765_v1/compose.py"
BUILDER = ROOT / "tools/current_runtime/typed_clone_view_common2765_v1/build.py"
SOURCE_CHECKER = COMPOSER.parent / "basis-source-checker.py"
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
    return [Path(__file__).resolve(), LOCK, COMPOSER, BUILDER, SOURCE_CHECKER, APPLICATION, ORIGINAL_READER]


def lock():
    fixed = json.loads(read(LOCK))
    need(fixed["schema"] == "heptatorch.typed-view2776.complete-binding-lock.v1"
         and fixed["functions"] == 2776 and fixed["parent_functions"] == 2765
         and fixed["changed_parent_functions"] == 8 and fixed["added_functions"] == 11
         and fixed["unchanged_parent_functions"] == 2757
         and fixed["prefix"] == "hiaview2776" and fixed["outer_inputs"] == 16
         and fixed["outer_processes"] == 3, "the exact complete source and outer input population")
    need(type(fixed["native_units"]) is int and fixed["native_units"] > 0
         and fixed["native_processes"] == fixed["native_units"] + 1
         and isinstance(fixed["native"], dict) and fixed["native"]["bytes"] > 0
         and len(fixed["native"]["sha256"]) == 64,
         "native object count and ELF identity must come from an actual complete cold observation")
    need(fixed["source"] == dict(bytes=9081530,
             sha256="89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2")
         and fixed["parent"] == dict(bytes=9054234,
             sha256="500767f842d772ca4e4870e3ad63983d6c3a0ebba3259ab8abcb204df8fcee44")
         and fixed["ancestor"] == dict(bytes=9043306,
             sha256="42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea")
         and fixed["view"] == dict(bytes=9070666,
             sha256="f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6"),
         "all exact full parent, component and combined sources")
    for path, name in ((COMPOSER, "composer"), (BUILDER, "builder"), (SOURCE_CHECKER, "source_checker"),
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


def outer_build(top, native, build_root, parent, ancestor, view, fixed):
    need(top["all_inputs_unchanged"] is True and top["objects_reused"] is False
         and top["units"] == native["units_planned"] == fixed["native_units"]
         and top["native_processes"] == len(native["processes"]) == fixed["native_processes"],
         "all actual cold outer units, subprocesses and input preservation")
    support = Path(top["support_root"]).resolve(strict=True)
    actual_builder = Path(top["builder"]["path"]).resolve(strict=True)
    actual_composer = Path(top["composer"]["path"]).resolve(strict=True)
    actual_checker = actual_composer.parent / "basis-source-checker.py"
    need(record_identity(top["source_checker"], actual_checker, "actual source checker") == fixed["source_checker"],
         "complete original source checker used by the actual composer")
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
    expected_inputs = [actual_composer, actual_checker, actual_builder, parent, ancestor, view,
                       compiler, linker, *support_paths]
    input_before = json.loads(read(build_root / "inputs-before.json"))
    input_after = json.loads(read(build_root / "inputs-after.json"))
    need(len(expected_inputs) == len(set(expected_inputs)) == fixed["outer_inputs"]
         and input_before == input_after == {str(path): identity(path) for path in expected_inputs},
         "every one of sixteen complete outer inputs before and after")
    rows = top["processes"]
    need(len(rows) == fixed["outer_processes"], "every actual outer process retained")
    flags = [rows[0]["argv"][0], "-I", "-S", "-B"]
    stages = [
        ("compose", 1200, [*flags, str(actual_composer), "--parent", str(parent),
            "--ancestor", str(ancestor), "--view", str(view), "--output", str(build_root / "composed")]),
        ("partition", 1200, [*flags, str(partitioner / "partition_portable.py"),
            "--runtime", str(build_root / "aggregate.hepta"), "--rng", str(partitioner / "rng03.hepta"),
            "--owners", str(partitioner / "owners.hepta"), "--name", "typed-view-clone2776-v1",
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
        all_three_outer_processes_read_completely=True, all_sixteen_outer_inputs_unchanged=True)


def independent_source_inverses(source, parent, ancestor, view, admission, composer, checker):
    old, current, old_component, view_component = map(checker.functions, (parent, source, ancestor, view))
    need([len(old), len(current), len(old_component), len(view_component)] == [2765, 2776, 2732, 2743],
         "every complete source function inventory")
    changed = set(admission["changed_parent_functions"])
    expected = {"typedclone2711_source_valid", "typedclone2711_backward", "u1542_rankn_adview_view_valid",
                "rankn_descriptor_valid", "u1542_rankn_adview_or_original_descriptor_valid", "private_tensor",
                "tensor_row_release", "stridedretain60025_target_valid"}
    added = admission["added_functions"]
    expected_added = {composer.PREFIX + "previous_" + name for name in expected}
    expected_added.update(composer.PREFIX + suffix for suffix in ("view_valid", "view_selected", "view_structure"))
    need(changed == expected == set(composer.TARGETS.values())
         and set(added) == expected_added == set(current) - set(old) and len(added) == 11
         and {name for name in old if old[name] != current[name]} == changed,
         "exact eight changed, eleven added and 2757 byte-identical inherited functions")
    suffix = b"".join(current[name] for name in added)
    need(source.endswith(suffix), "every complete appended function and separator in order")
    recovered_parent = source[:-len(suffix)]
    aliases = {}
    for name in sorted(changed):
        alias = composer.PREFIX + "previous_" + name
        restored = composer.rename(current[alias], alias, name)
        need(restored == old[name] and recovered_parent.count(current[name]) == 1,
             "complete actual parent body restored from its successor alias: " + name)
        recovered_parent = recovered_parent.replace(current[name], restored, 1)
        aliases[name] = dict(alias=alias, bytes=len(restored), sha256=sha(restored))
    need(recovered_parent == parent, "all 9054234 parent bytes independently restored")

    def invert(body, rows):
        for row in reversed(rows):
            before, after = row["before"].encode(), row["after"].encode()
            need(type(row["count"]) is int and row["count"] > 0 and body.count(after) == row["count"],
                 "every complete counted component mapping inverse")
            body = body.replace(after, before)
        return body

    replacements = admission["replacement_body_derivations"]
    additions = admission["added_body_derivations"]
    need(set(replacements) == changed and set(additions) == set(added),
         "all original component mappings retained")
    reconstructed_view = ancestor
    for name in admission["changed_parent_functions"]:
        row = replacements[name]
        original_name = row["from"]
        need(composer.TARGETS[original_name] == name, "fixed entire component target mapping")
        restored = invert(current[name], row["edits"])
        need(restored == view_component[original_name] and reconstructed_view.count(old_component[original_name]) == 1,
             "complete view donor replacement recovered from actual successor")
        reconstructed_view = reconstructed_view.replace(old_component[original_name], restored, 1)
    donor_added = []
    for name in added:
        row = additions[name]
        restored = invert(current[name], row["edits"])
        need(restored == view_component[row["from"]], "entire donor addition restored from actual successor")
        reconstructed_view += restored
        donor_added.append(row["from"])
    need(reconstructed_view == view and set(donor_added) == set(view_component) - set(old_component),
         "all 9070666 donor bytes and every additional function independently restored")
    donor_suffix = b"".join(view_component[name] for name in donor_added)
    need(view.endswith(donor_suffix), "complete ordered donor suffix")
    recovered_ancestor = reconstructed_view[:-len(donor_suffix)]
    for name in composer.TARGETS:
        alias = composer.OLD_PREFIX + "previous_" + name
        restored = composer.rename(view_component[alias], alias, name)
        need(restored == old_component[name] and recovered_ancestor.count(view_component[name]) == 1,
             "complete component ancestor alias inverse")
        recovered_ancestor = recovered_ancestor.replace(view_component[name], restored, 1)
    need(recovered_ancestor == ancestor, "all 9043306 component ancestor bytes independently restored")
    return dict(parent=dict(bytes=len(recovered_parent), sha256=sha(recovered_parent)),
        view_donor=dict(bytes=len(reconstructed_view), sha256=sha(reconstructed_view)),
        component_ancestor=dict(bytes=len(recovered_ancestor), sha256=sha(recovered_ancestor)),
        all_eight_parent_aliases=aliases, unchanged_parent_functions=2757,
        complete_parent_byte_inverse=True, complete_view_donor_byte_inverse=True,
        complete_component_ancestor_byte_inverse=True, numerical_qualification_transferred=False)


def bind(report_path, binary, parent_source=None, ancestor_source=None, view_source=None):
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    build_root = report_path.parent.parent
    top_path, admission_path = build_root / "build.json", build_root / "source-admission.json"
    top_raw, native_raw, admission_raw = read(top_path), read(report_path), read(admission_path)
    top, native, saved_admission = map(json.loads, (top_raw, native_raw, admission_raw))
    before = source_inputs()
    fixed = before["lock"]
    need(top["schema"] == "heptatorch.typed-view-clone2776.build.v1"
         and top["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and top["functions"] == 2776,
         "entire actual typed-view2776 outer cold build")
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
    need(record_identity(top["parent"], parent, "whole common2765 parent") == fixed["parent"],
         "the exact complete common2765 parent aggregate")
    need(set(top["components"]) == {"ancestor", "view"}, "the exact two component sources")
    ancestor = Path(top["components"]["ancestor"]["path"]).resolve(strict=True)
    view = Path(top["components"]["view"]["path"]).resolve(strict=True)
    need(record_identity(top["components"]["ancestor"], ancestor, "whole typed2732 component ancestor") == fixed["ancestor"]
         and record_identity(top["components"]["view"], view, "whole typed2743 view donor") == fixed["view"],
         "both entire fixed typed component sources")
    for explicit, actual, label in ((parent_source, parent, "parent"), (ancestor_source, ancestor, "ancestor"),
                                    (view_source, view, "view")):
        if explicit is not None:
            need(Path(explicit).resolve(strict=True) == actual, "explicit " + label + " agrees with actual builder input")
    parent_raw, ancestor_raw, view_raw = read(parent), read(ancestor), read(view)
    actual_composer = Path(top["composer"]["path"]).resolve(strict=True)
    actual_checker = actual_composer.parent / "basis-source-checker.py"
    need(record_identity(top["source_checker"], actual_checker, "actual composition checker")
         == fixed["source_checker"], "fixed full actual checker before loading the original composer")
    composer = load(actual_composer, "typedview2776_complete_three_source_composer")
    source, admission = composer.compose(parent, ancestor, view)
    need(admission == saved_admission
         and read(build_root / "composed/source-admission.json") == admission_raw,
         "every complete recomputed admission field and both retained originals")
    need(admission["schema"] == "heptatorch.typed-view-common2776.source.v1"
         and admission["status"] == "PASS_COMPLETE_2765_AND_2743_SOURCE_INVERSES_ONLY"
         and admission["functions"] == 2776 and admission["parent_functions"] == 2765
         and admission["unchanged_parent_functions"] == 2757
         and len(admission["changed_parent_functions"]) == 8 and len(admission["added_functions"]) == 11,
         "complete explicitly partitioned source change")
    for key in ("whole_parent_source_inverse", "whole_view_donor_source_inverse",
                "whole_component_ancestor_source_inverse", "whole_native_callgraph_acyclic",
                "all_four_low_rank_clone_fixes_and_eight_helpers_unchanged",
                "all_eight_I64_GCD_LCM_functions_and_dispatcher_unchanged", "F64_seed_function_unchanged",
                "all_new_blocks_reachable", "all_new_direct_call_arities_checked"):
        need(admission[key] is True, "whole source inverse and unchanged implementation: " + key)
    checker = load(SOURCE_CHECKER, "typedview2776_independent_complete_function_reader")
    source_inverses = independent_source_inverses(
        source, parent_raw, ancestor_raw, view_raw, admission, composer, checker)
    need(source == read(build_root / "aggregate.hepta") == read(build_root / "composed/aggregate.hepta")
         and dict(bytes=len(source), sha256=sha(source)) == fixed["source"] == admission["source"]
         and sha(source) == native["source_sha256"], "all actual source bytes equal the fixed full recomposition")
    need(binary == report_path.parent / "heptatorch" and identity(binary) == fixed["native"]
         and native["native_sha256"] == fixed["native"]["sha256"], "the complete exact actual new ELF")
    need(native["status"] == "PASS_NATIVE_BUILD_ONLY" and native["objects_reused"] is False
         and native["functions"] == 2776 and native["units_planned"] == fixed["native_units"]
         and native["limits"]["image_bytes"] == 16777216, "all actual freshly compiled objects")
    outer = outer_build(top, native, build_root, parent, ancestor, view, fixed)
    reader = load(APPLICATION, "typedview2776_complete_original_native_artifact_reader")
    profile = "typedview2776_complete_actual"
    reader.PROFILES[profile] = dict(functions=2776, units=fixed["native_units"], prefix=fixed["prefix"],
        source=fixed["source"]["sha256"], native=fixed["native"]["sha256"], linker=fixed["linker"]["sha256"])
    proof = reader.bind(report_path.parent, profile)
    objects = {name: item for name, item in proof["artifacts"].items() if name.endswith(".o")}
    need(len(objects) == fixed["native_units"]
         and proof["source_sha256"] == fixed["source"]["sha256"]
         and proof["native_sha256"] == fixed["native"]["sha256"],
         "every complete cold object and original native predicate authenticates this exact source and ELF")
    need(read(top_path) == top_raw and read(report_path) == native_raw and read(admission_path) == admission_raw
         and read(parent) == parent_raw and read(ancestor) == ancestor_raw and read(view) == view_raw
         and source_inputs() == before,
         "every whole build report, parent and source producer unchanged after full admission")
    return dict(proof, functions=2776, objects=objects,
        exact_full_artifact_reader=True, exact_source_reconstructed=True,
        independent_complete_parent_byte_inverse=True, all_eight_complete_parent_alias_inverses=True,
        independent_complete_view_donor_byte_inverse=True, independent_complete_component_ancestor_byte_inverse=True,
        independent_source_inverses=source_inverses,
        complete_source_admission=dict(bytes=len(admission_raw), sha256=sha(admission_raw)),
        complete_top_build=dict(bytes=len(top_raw), sha256=sha(top_raw)),
        parent_source=identity(parent), component_sources=dict(ancestor=identity(ancestor), view=identity(view)),
        shared_binding_sources=before, complete_outer_build=outer,
        component_numerical_qualification_transferred=False)


def bind_build(report_path, binary):
    """Original numerical gate signature; eligibility is for the actual 2776 build."""
    return bind(report_path, binary)
