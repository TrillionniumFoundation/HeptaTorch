"""Explicit isolated optimizer source binding; original Runtime and Owner guards stay intact."""
import copy
import hashlib
import importlib.util
from pathlib import Path, PurePosixPath
import sys

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def pair(pin):
    return {key:pin[key] for key in ("bytes", "sha256")}

def read(context, pin):
    C, root, inputs = context["C"], context["root"], context["env"]["inputs"]
    path = root/pin["path"]
    raw = inputs.read(path, pin)
    C.need(identity(raw) == {key:pin[key] for key in ("bytes", "sha256", "blob_sha")},
           "whole candidate source binding including Git identity")
    return raw

def verify_binding(context):
    C, I = context["C"], context["I"]
    before = read(context, I["loading_before"])
    candidate = read(context, I["loading_candidate"])
    LC = C.decode(read(context, I["loading_component"]))
    C.need(LC["complete_before"].encode() == before
        and LC["complete_after"].encode() == candidate
        and LC["complete_restored"].encode() == before
        and LC["before"] == I["loading_before"] and LC["after"] == I["loading_candidate"]
        and len(LC["edits"]) == 4, "whole original four-method candidate component")
    value = before
    for row in LC["edits"]:
        C.need(identity(value) == row["current_before"], "exact loading intermediate before")
        offset = row["offset_in_current_before_bytes"]
        a, b = row["before"].encode(), row["after"].encode()
        C.need(value[offset:offset+len(a)] == a, "whole method at exact forward byte offset")
        value = value[:offset]+b+value[offset+len(a):]
        C.need(identity(value) == row["current_after"], "exact loading intermediate after")
    C.need(value == candidate, "complete four-method forward loading")
    for row in reversed(LC["edits"]):
        offset = row["offset_in_current_before_bytes"]
        a, b = row["before"].encode(), row["after"].encode()
        C.need(value[offset:offset+len(b)] == b, "whole method at exact inverse byte offset")
        value = value[:offset]+a+value[offset+len(b):]
    C.need(value == before, "complete original loading inverse")
    B = C.decode(read(context, I["binding_component"]))
    C.need(B["schema"] == "heptatorch.optimizer.typed-load.isolated-binding-component.v1"
        and B["loading_before"] == I["loading_before"]
        and B["loading_candidate"] == I["loading_candidate"]
        and B["loading_component"] == I["loading_component"]
        and [row["role"] for row in B["files"]] == ["source_spec", "runtime"],
        "one explicit candidate identity successor")
    results = {}
    pins = {"source_spec":(I["source_spec_before"], I["source_spec_candidate"]),
            "runtime":(I["runtime_before"], I["runtime_binding"])}
    for row in B["files"]:
        old, new = pins[row["role"]]
        C.need(row["before_pin"] == old and row["after_pin"] == new, "complete binding role pins")
        old_raw, new_raw = read(context, old), read(context, new)
        C.need(row["complete_before"].encode() == old_raw
            and row["complete_after"].encode() == new_raw
            and row["complete_restored"].encode() == old_raw, "whole embedded binding sources")
        edit = row["edit"]
        offset, a, b = edit["offset_in_current_before_bytes"], edit["before"].encode(), edit["after"].encode()
        C.need(old_raw.count(a) == 1 and old_raw[offset:offset+len(a)] == a
            and old_raw[:offset]+b+old_raw[offset+len(a):] == new_raw
            and new_raw[offset:offset+len(b)] == b
            and new_raw[:offset]+a+new_raw[offset+len(b):] == old_raw,
            "single complete identity edit and exact whole inverse")
        results[row["role"]] = (old_raw, new_raw)
    old_spec, new_spec = map(C.decode, results["source_spec"])
    restored = copy.deepcopy(new_spec)
    C.need(old_spec["optimizer_sources"]["_optimizer/loading.py"] == pair(I["loading_before"])
        and new_spec["optimizer_sources"]["_optimizer/loading.py"] == pair(I["loading_candidate"]),
        "actual old and candidate loading source identities")
    restored["optimizer_sources"]["_optimizer/loading.py"] = old_spec["optimizer_sources"]["_optimizer/loading.py"]
    C.need(C.encode(restored) == C.encode(old_spec), "no other source specification field changes")
    old_line = ('_SPEC = {"bytes":'+str(I["source_spec_before"]["bytes"])+',"sha256":"'+I["source_spec_before"]["sha256"]+'"}').encode()
    new_line = ('_SPEC = {"bytes":'+str(I["source_spec_candidate"]["bytes"])+',"sha256":"'+I["source_spec_candidate"]["sha256"]+'"}').encode()
    a, b = results["runtime"]
    C.need(a.count(old_line) == 1 and a.replace(old_line, new_line) == b
        and b.replace(new_line, old_line) == a, "all original Runtime method bytes unchanged")
    return B, before, candidate, results

def active_binding(C, I, raw):
    value = C.decode(raw)
    C.need(C.encode(value) == raw and set(value) == {"schema","profile","spec","activation","native"}
        and value["schema"] == "heptatorch.public.training3997.runtime-profile.v1"
        and value["spec"] == pair(I["source_spec_before"])
        and type(value["activation"]) is dict and type(value["native"]) is dict,
        "complete canonical original installed active profile")
    activation = value["activation"]
    C.need(activation["status"] == "ADMITTED_UNIFIED3997_LOWLEVEL_TRAINING_UNEXECUTED"
        and activation["old_image_qualification_transferred"] is False
        and activation["Module_application_qualified"] is False
        and activation["Optimizer_application_qualified"] is False,
        "original low-level-only admission remains explicitly unqualified")
    after = copy.deepcopy(value)
    after["spec"] = pair(I["source_spec_candidate"])
    restored = copy.deepcopy(after)
    restored["spec"] = value["spec"]
    encoded = C.encode(after)
    C.need(C.encode(restored) == raw and after["activation"] == activation
        and after["native"] == value["native"], "whole active profile inverse and unchanged admission")
    return encoded, dict(complete_before_utf8=raw.decode(), complete_after_utf8=encoded.decode(),
        complete_restored_utf8=C.encode(restored).decode(), before_identity=identity(raw),
        after_identity=identity(encoded), changed_fields=["spec"],
        complete_original_activation=activation, complete_original_native=value["native"],
        original_complete_admission_preserved=True, original_qualification_flags_preserved=True)

def stage_candidate(context, installation_path, output):
    C, I, root, inputs = context["C"], context["I"], context["root"], context["env"]["inputs"]
    B, old_loader, loader, bindings = verify_binding(context)
    raw, fact = C.whole(installation_path)
    inputs.read(installation_path, fact["identity"])
    installed = C.decode(raw)
    C.validate_installation_context(inputs, context["spec"], installed,
                                   Path(installed["native_source_repository"]))
    C.need(installed["source_root"] == str(root) and len(installed["dtype_runtime_directories"]) == 2,
           "complete original installation root and both dtype cold directories")
    original = Path(installed["package_root"])
    C.need(original.is_absolute() and original.resolve(strict=True) == original and original.is_dir(),
           "actual original installed package root")
    for path, wanted in installed["complete_inputs_after"].items():
        C.need(C.whole(path, wanted["identity"])[1] == wanted, "whole original installation input custody")
        inputs.read(path, wanted["identity"])
    expected = dict(installed["installed_files"])
    expected.update(installed["unchanged_original_dtype_files"])
    public = C.decode(read(context, I["public_contract"]))
    C.need(set(installed["installed_files"]) == set(public["installed_package"])
        and set(installed["unchanged_original_dtype_files"]) ==
        {"heptatorch/values.py","heptatorch/profiles/dtype-spec.json",
         "heptatorch/profiles/public_dtype_object_v1.json"},
        "all23 public installed files and three unchanged dtype members")
    actual = set()
    for path in (original/"heptatorch").rglob("*"):
        C.need(not path.is_symlink() and (path.is_file() or path.is_dir()), "ordinary complete installed tree")
        if path.is_file():
            actual.add(path.relative_to(original).as_posix())
    actual.add("heptatorch_optimizer.py")
    C.need(actual == set(expected), "complete original installed file census")
    destination = output/"candidate-package"
    C.need(destination.resolve() == destination and not destination.exists(), "fresh canonical candidate copy")
    destination.mkdir(parents=True)
    replacements = {
        "heptatorch/_optimizer/loading.py":(old_loader, loader),
        "heptatorch/profiles/training-source-spec.json":bindings["source_spec"],
        "heptatorch/tensors.py":bindings["runtime"],
    }
    rows, active = [], None
    for relative in sorted(actual):
        path = original/relative
        before, before_fact = C.whole(path, expected[relative]["identity"])
        C.need(before_fact == expected[relative], "full original physical installed member")
        inputs.read(path, before_fact["identity"])
        if relative in replacements:
            old, chosen = replacements[relative]
            C.need(before == old, "actual installed member matches fixed whole before")
        elif relative == "heptatorch/profiles/training-runtime.json":
            C.need(before == installed["complete_installed_runtime_profile"].encode(),
                   "entire original dynamically installed profile")
            chosen, active = active_binding(C, I, before)
            C.need(active["complete_original_native"] == installed["native"]
                and active["complete_original_activation"]["complete_admission"] == installed["complete_native_admission"],
                "unchanged actual same-image installer admission")
        else:
            chosen = before
        after_fact = C.write_bytes(destination/relative, chosen)
        C.need(C.whole(path)[1] == before_fact, "original installation unchanged during copy")
        row = dict(relative=relative, complete_before=before_fact, complete_after=after_fact,
            original_identity=identity(before), candidate_identity=identity(chosen), changed=before != chosen)
        if row["changed"]:
            row.update(complete_before_utf8=before.decode(), complete_after_utf8=chosen.decode())
        rows.append(row)
    C.need(sorted(row["relative"] for row in rows if row["changed"]) ==
           sorted(B["exact_changed_installed_paths"]), "one loading implementation and three identity bindings")
    result = dict(schema="heptatorch.optimizer.typed-load.isolated-copy.v1",
        status="ISOLATED_OPTIMIZER_SOURCE_COPY_ONLY",
        original_installation=dict(fact=fact, value=installed),
        original_package_root=str(original), candidate_package_root=str(destination),
        loading_candidate=I["loading_candidate"], binding_component=I["binding_component"],
        complete_files=rows, complete_dynamic_active_binding=active,
        actual_values_module_path=str(original/"heptatorch/values.py"),
        canonical_installation_modified=False, original_Runtime_methods_modified=False,
        original_optimizer_runtime_modified=False, candidate_installation_admitted=False,
        full_Optimizer_qualified=False, actual_native=False)
    saved = C.write(output/"candidate-copy-manifest.json", result)
    return result, saved

def recheck_copy(context, manifest_path, wanted_sha256):
    C, I, inputs = context["C"], context["I"], context["env"]["inputs"]
    raw, fact = C.whole(manifest_path)
    C.need(fact["identity"]["sha256"] == wanted_sha256, "caller-bound whole candidate copy manifest")
    inputs.read(manifest_path, fact["identity"])
    M = C.decode(raw)
    B, old_loader, loader, bindings = verify_binding(context)
    C.need(M["schema"] == "heptatorch.optimizer.typed-load.isolated-copy.v1"
        and M["status"] == "ISOLATED_OPTIMIZER_SOURCE_COPY_ONLY"
        and M["loading_candidate"] == I["loading_candidate"]
        and M["binding_component"] == I["binding_component"]
        and M["canonical_installation_modified"] is False
        and M["candidate_installation_admitted"] is False
        and M["full_Optimizer_qualified"] is False,
        "explicit isolated candidate source scope")
    saved = M["original_installation"]
    original_raw, original_fact = C.whole(saved["fact"]["path"], saved["fact"]["identity"])
    C.need(original_fact == saved["fact"] and C.decode(original_raw) == saved["value"],
           "entire unchanged original installation report")
    inputs.read(saved["fact"]["path"], saved["fact"]["identity"])
    installed = saved["value"]
    C.validate_installation_context(inputs, context["spec"], installed,
                                   Path(installed["native_source_repository"]))
    original, copied = Path(M["original_package_root"]), Path(M["candidate_package_root"])
    C.need(original.resolve(strict=True) == original and copied.resolve(strict=True) == copied
        and original != copied and str(original) == installed["package_root"],
        "distinct canonical original and candidate packages")
    expected = dict(installed["installed_files"])
    expected.update(installed["unchanged_original_dtype_files"])
    rows = M["complete_files"]
    C.need(len(rows) == len({row["relative"] for row in rows})
        and {row["relative"] for row in rows} == set(expected),
        "complete unique installed and candidate inventory")
    replacements = {
        "heptatorch/_optimizer/loading.py":(old_loader, loader),
        "heptatorch/profiles/training-source-spec.json":bindings["source_spec"],
        "heptatorch/tensors.py":bindings["runtime"],
    }
    for row in rows:
        relative = PurePosixPath(row["relative"])
        C.need(str(relative) == row["relative"] and not relative.is_absolute()
            and ".." not in relative.parts and "\\" not in row["relative"],
            "normalized candidate member")
        before, old_fact = C.whole(original/relative)
        after, new_fact = C.whole(copied/relative)
        C.need(old_fact == row["complete_before"] == expected[row["relative"]]
            and new_fact == row["complete_after"]
            and identity(before) == row["original_identity"]
            and identity(after) == row["candidate_identity"]
            and (before != after) is row["changed"], "whole unchanged original and actual candidate files")
        if row["relative"] in replacements:
            a, b = replacements[row["relative"]]
            C.need(before == a and after == b, "whole fixed candidate source loaded")
        elif row["relative"] == "heptatorch/profiles/training-runtime.json":
            chosen, active = active_binding(C, I, before)
            C.need(before == installed["complete_installed_runtime_profile"].encode()
                and after == chosen and active == M["complete_dynamic_active_binding"],
                "whole dynamic active profile and original activation preserved")
        else:
            C.need(before == after, "every other installed byte remains identical")
        if row["changed"]:
            C.need(row["complete_before_utf8"].encode() == before
                and row["complete_after_utf8"].encode() == after, "complete changed source bodies retained")
        inputs.read(original/relative, old_fact["identity"])
        inputs.read(copied/relative, new_fact["identity"])
    C.need(sorted(row["relative"] for row in rows if row["changed"]) ==
           sorted(B["exact_changed_installed_paths"]), "exact four candidate copy changes")
    actual = set()
    for path in (copied/"heptatorch").rglob("*"):
        C.need(not path.is_symlink() and (path.is_dir() or path.is_file()), "ordinary complete copy tree")
        if path.is_file():
            actual.add(path.relative_to(copied).as_posix())
    actual.add("heptatorch_optimizer.py")
    C.need(actual == set(expected), "no additional or omitted candidate source files")
    return M, fact

def load_candidate(context, manifest_path, wanted_sha256):
    C, I, inputs = context["C"], context["I"], context["env"]["inputs"]
    M, fact = recheck_copy(context, manifest_path, wanted_sha256)
    original, copied = Path(M["original_package_root"]), Path(M["candidate_package_root"])
    def public(name):
        return name in ("heptatorch", "heptatorch_optimizer") or name.startswith("heptatorch.")
    C.need(not any(public(name) for name in sys.modules), "fresh actual public package namespace")
    values_path = original/"heptatorch/values.py"
    values_raw = inputs.read(values_path, I["values_source"])
    C.need(identity(values_raw) == {key:I["values_source"][key] for key in ("bytes","sha256","blob_sha")}
        and C.whole(copied/"heptatorch/values.py")[0] == values_raw,
        "whole original canonical values implementation and unchanged copy")
    init_path = copied/"heptatorch/__init__.py"
    init_raw = inputs.read(init_path)
    spec = importlib.util.spec_from_file_location("heptatorch", init_path,
        submodule_search_locations=[str(copied/"heptatorch")])
    C.need(spec is not None and spec.loader is not None, "actual complete package import specification")
    package = importlib.util.module_from_spec(spec)
    sys.modules["heptatorch"] = package
    values_spec = importlib.util.spec_from_file_location("heptatorch.values", values_path)
    C.need(values_spec is not None and values_spec.loader is not None, "original values module specification")
    values = importlib.util.module_from_spec(values_spec)
    sys.modules["heptatorch.values"] = values
    package.values = values
    previous_path = list(sys.path)
    succeeded = False
    try:
        exec(compile(values_raw, str(values_path), "exec", dont_inherit=True, optimize=0), values.__dict__)
        sys.path.insert(0, str(copied))
        exec(compile(init_raw, str(init_path), "exec", dont_inherit=True, optimize=0), package.__dict__)
        C.need(Path(package.__file__) == init_path and package.values is values
            and values._ROOT == original and Path(values.__file__) == values_path
            and package.tensors._values is values, "original values physical root and actual public imports")
        expected = {str(copied/row["relative"]):row for row in M["complete_files"]}
        registered, imports = {}, []
        for name, value in list(sys.modules.items()):
            if not public(name):
                continue
            path = Path(value.__file__).absolute()
            C.need(path.resolve(strict=True) == path, "canonical imported public source")
            if name == "heptatorch.values":
                C.need(path == values_path, "one explicit unchanged original values origin")
            else:
                C.need(str(path) in expected, "every executable public module comes from the complete candidate copy")
                row = expected[str(path)]
                current, current_fact = C.whole(path)
                C.need(current_fact == row["complete_after"]
                    and identity(current) == row["candidate_identity"], "whole actual imported candidate source")
            inputs.read(path)
            registered[name] = value
            imports.append(dict(module=name, path=str(path), identity=identity(C.whole(path)[0])))
        loading = sys.modules["heptatorch._optimizer.loading"]
        C.need(Path(loading.__file__) == copied/"heptatorch/_optimizer/loading.py"
            and C.whole(loading.__file__)[0] == read(context, I["loading_candidate"]),
            "actual imported full candidate loading module")
        for optimizer in (package.optim.SGD, package.optim.AdamW):
            C.need(loading._StateLoading in optimizer.__mro__, "both actual optimizer classes use candidate mixin")
            for method in ("_cast_state_value_locked", "_loaded_defaults",
                           "_convert_loaded_steps_locked", "load_state_dict"):
                C.need(getattr(optimizer, method) is getattr(loading._StateLoading, method),
                       "actual inherited candidate method identity")
        C.need(package.tensors._SPEC == pair(I["source_spec_candidate"]),
               "actual Runtime binds candidate spec without changing any method")
        succeeded = True
        return package, registered, M, fact, imports
    finally:
        sys.path[:] = previous_path
        if not succeeded:
            for name in reversed(tuple(sys.modules)):
                if public(name):
                    del sys.modules[name]
