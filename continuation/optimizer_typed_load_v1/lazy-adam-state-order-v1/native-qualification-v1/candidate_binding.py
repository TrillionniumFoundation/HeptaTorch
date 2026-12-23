"""Explicit isolated optimizer source binding; original Runtime and Owner guards stay intact."""
import copy
import hashlib
import importlib.util
from pathlib import Path, PurePosixPath
import sys

PARENT_NUMERIC_INPUT = {
    "path": "continuation/optimizer_typed_load_v1/admitted-generator-observation-v1/native-progress-v1/complete-inputs.json",
    "blob_sha": "2c3e734422ffee8a303dd4ced84f2ec2a1296a12",
    "bytes": 55715,
    "sha256": "2494ace3045eb7a737f3626f1db959da81d7b1a7fd39b6e78ae0e07226b23e8d"
}

PARENT_BINDING_PROGRAM = {
    "path": "continuation/optimizer_typed_load_v1/native-qualification-v1/candidate_binding.py",
    "blob_sha": "c99c33dd0129a6fe0349ba2e85d120e55eccdd9b",
    "bytes": 20834,
    "sha256": "01e901c49c74ae883481cbcc73f192a648ee26393611fbb5ea8bf1ee0fdff93e"
}

PARENT_BINDING_COMPONENT = {
    "path": "continuation/optimizer_typed_load_v1/native-qualification-v1/complete-isolated-binding-component.json",
    "blob_sha": "084bf10f96d2d09e519ef4c26efb71ea42bbad02",
    "bytes": 483468,
    "sha256": "30920fde5bcb563c28d7efeee4c3a8a2fb9474c33c02eec0b48cdd910025f776"
}

OWNED_BEFORE = {
    "path": "tools/public_tensor_training_f64_mse_reductions_v1/package/heptatorch/_optimizer/owned.py",
    "blob_sha": "043b1a61fac7ec7270c6e53a8665132908a7efc6",
    "bytes": 16157,
    "sha256": "f89b8dc789f8c52bc7b677c7cc46c7f6b996cbb6b92406c69bd97669144796e3"
}

OWNED_CANDIDATE = {
    "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/candidate-owned.py",
    "blob_sha": "bfc8e1700229aa5694f4d56f161cd667e8ae6722",
    "bytes": 21261,
    "sha256": "d18e4d05670ae9689c83045ddb3acae1feb95a30d20f0740b163999d11d49efe"
}

OWNED_COMPONENT = {
    "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/derivation-code.json",
    "blob_sha": "b871f8b4fc9cf9611f3015ff880e71f64e9eedb6",
    "bytes": 80293,
    "sha256": "02e0426a22750a4a5f6ee9b5558a353870a869ac332586581fd1b31c5a8aa42c"
}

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
    current = I["lazy_adam_binding"]
    C.need(current["parent_numeric_input"] == PARENT_NUMERIC_INPUT
        and current["parent_binding_program"] == PARENT_BINDING_PROGRAM
        and current["parent_binding_component"] == PARENT_BINDING_COMPONENT,
        "exact complete executed optimizer30 parent binding")
    parent_input = C.decode(read(context, PARENT_NUMERIC_INPUT))
    C.need(parent_input["binding_component"] == PARENT_BINDING_COMPONENT
        and parent_input["roles"]["candidate_binding"] == PARENT_BINDING_PROGRAM,
        "unchanged complete parent input binds its original stager")
    for name in ("loading_before", "loading_candidate", "loading_component",
                 "source_spec_before", "runtime_before", "public_contract", "values_source"):
        C.need(I[name] == parent_input[name], "whole original binding ancestor " + name)
    parent_path = context["root"]/PARENT_BINDING_PROGRAM["path"]
    parent_raw = read(context, PARENT_BINDING_PROGRAM)
    parent_namespace = dict(__name__="optimizer_lazy_state_original_binding",
                            __file__=str(parent_path))
    exec(compile(parent_raw, str(parent_path), "exec", dont_inherit=True, optimize=0),
         parent_namespace)
    parent_context = dict(context, I=parent_input)
    parent_component, before, candidate, parent_results = parent_namespace["verify_binding"](parent_context)
    C.need(parent_component == C.decode(read(context, PARENT_BINDING_COMPONENT)),
           "entire original binding component re-executed unchanged")
    C.need(I["owned_before"] == OWNED_BEFORE and I["owned_candidate"] == OWNED_CANDIDATE
        and I["owned_component"] == OWNED_COMPONENT,
        "one explicitly fixed lazy-state implementation and whole three-edit proof")
    owned_before, owned_after = read(context, OWNED_BEFORE), read(context, OWNED_CANDIDATE)
    owned_proof = C.decode(read(context, OWNED_COMPONENT))
    C.need(owned_proof["before"] == OWNED_BEFORE and owned_proof["after"] == OWNED_CANDIDATE
        and owned_proof["complete_before"].encode() == owned_before
        and owned_proof["complete_after"].encode() == owned_after
        and owned_proof["complete_inverse"].encode() == owned_before
        and len(owned_proof["edits"]) == 3,
        "complete original owned source and current exact inverse")
    value = owned_before
    for edit in owned_proof["edits"]:
        C.need(set(edit) == {"before", "after"}, "closed whole owned edit")
        a, b = edit["before"].encode(), edit["after"].encode()
        C.need(a and b and value.count(a) == 1, "unique entire owned before literal")
        value = value.replace(a, b)
    C.need(value == owned_after, "whole owned three-edit forward endpoint")
    for edit in reversed(owned_proof["edits"]):
        a, b = edit["before"].encode(), edit["after"].encode()
        C.need(value.count(b) == 1, "unique entire owned inverse literal")
        value = value.replace(b, a)
    C.need(value == owned_before, "entire original owned source restored")
    B = C.decode(read(context, I["binding_component"]))
    C.need(B["schema"] == "heptatorch.optimizer.lazy-adam-state.isolated-binding-component.v1"
        and B["parent_numeric_input"] == PARENT_NUMERIC_INPUT
        and B["parent_binding_program"] == PARENT_BINDING_PROGRAM
        and B["parent_binding_component"] == PARENT_BINDING_COMPONENT
        and B["owned_before"] == OWNED_BEFORE and B["owned_candidate"] == OWNED_CANDIDATE
        and B["owned_component"] == OWNED_COMPONENT
        and B["loading_before"] == I["loading_before"]
        and B["loading_candidate"] == I["loading_candidate"]
        and B["loading_component"] == I["loading_component"]
        and B["original_Runtime_methods_changed"] is False
        and B["original_optimizer_runtime_changed"] is False
        and B["original_HIA_and_Owner_changed"] is False
        and B["original_core_functions"] == 4005
        and B["original_native_definitions"] == 4033
        and B["canonical_installation_modified"] is False
        and B["candidate_optimizer_qualified"] is False
        and [row["role"] for row in B["files"]] == ["source_spec", "runtime"],
        "closed two-identity successor over the original4005 image")
    current_results = {}
    pins = {"source_spec":(parent_input["source_spec_candidate"], I["source_spec_candidate"]),
            "runtime":(parent_input["runtime_binding"], I["runtime_binding"])}
    for row in B["files"]:
        old, new = pins[row["role"]]
        C.need(row["before_pin"] == old and row["after_pin"] == new,
               "exact current identity successor endpoints")
        old_raw, new_raw = read(context, old), read(context, new)
        C.need(row["complete_before"].encode() == old_raw
            and row["complete_after"].encode() == new_raw
            and row["complete_restored"].encode() == old_raw,
            "complete embedded current identity binding bodies")
        edit = row["edit"]
        offset, a, b = edit["offset_in_current_before_bytes"], edit["before"].encode(), edit["after"].encode()
        C.need(old_raw.count(a) == 1 and old_raw[offset:offset+len(a)] == a
            and old_raw[:offset]+b+old_raw[offset+len(a):] == new_raw
            and new_raw.count(b) == 1 and new_raw[offset:offset+len(b)] == b
            and new_raw[:offset]+a+new_raw[offset+len(b):] == old_raw,
            "one exact identity edit and whole inverse")
        C.need(old_raw == parent_results[row["role"]][1],
               "whole original binding endpoint is the current binding parent")
        current_results[row["role"]] = (old_raw, new_raw)
    old_spec, new_spec = map(C.decode, current_results["source_spec"])
    restored = copy.deepcopy(new_spec)
    C.need(old_spec["optimizer_sources"]["_optimizer/owned.py"] == pair(OWNED_BEFORE)
        and new_spec["optimizer_sources"]["_optimizer/owned.py"] == pair(OWNED_CANDIDATE)
        and new_spec["optimizer_sources"]["_optimizer/loading.py"] == pair(I["loading_candidate"]),
        "complete exact owned identity and unchanged loading implementation")
    restored["optimizer_sources"]["_optimizer/owned.py"] = old_spec["optimizer_sources"]["_optimizer/owned.py"]
    C.need(C.encode(restored) == C.encode(old_spec), "no other current source specification field changes")
    old_line = ('_SPEC = {"bytes":'+str(parent_input["source_spec_candidate"]["bytes"])+',"sha256":"'+parent_input["source_spec_candidate"]["sha256"]+'"}').encode()
    new_line = ('_SPEC = {"bytes":'+str(I["source_spec_candidate"]["bytes"])+',"sha256":"'+I["source_spec_candidate"]["sha256"]+'"}').encode()
    a, b = current_results["runtime"]
    C.need(a.count(old_line) == b.count(new_line) == 1
        and a.replace(old_line, new_line) == b and b.replace(new_line, old_line) == a,
        "all original Runtime and Tensor methods remain complete and unchanged")
    C.need(B["exact_changed_installed_paths"] ==
        parent_component["exact_changed_installed_paths"] + ["heptatorch/_optimizer/owned.py"]
        and B["functional_source_changed"] ==
        parent_component["functional_source_changed"] + ["heptatorch/_optimizer/owned.py"]
        and B["identity_only_source_changed"] == parent_component["identity_only_source_changed"],
        "the exact original four installed changes plus one owned implementation")
    results = {role:(parent_results[role][0], current_results[role][1])
               for role in ("source_spec", "runtime")}
    results["owned"] = (owned_before, owned_after)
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
        "heptatorch/_optimizer/owned.py":bindings["owned"],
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
           sorted(B["exact_changed_installed_paths"]), "exact loading and owned implementations plus three identity bindings")
    result = dict(schema="heptatorch.optimizer.typed-load.isolated-copy.v1",
        status="ISOLATED_OPTIMIZER_SOURCE_COPY_ONLY",
        original_installation=dict(fact=fact, value=installed),
        original_package_root=str(original), candidate_package_root=str(destination),
        loading_candidate=I["loading_candidate"], binding_component=I["binding_component"],
        owned_candidate=I["owned_candidate"], owned_component=I["owned_component"],
        owned_lazy_state_order_changed=True, source_numeric_qualification_transferred=False,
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
        and M["owned_candidate"] == I["owned_candidate"]
        and M["owned_component"] == I["owned_component"]
        and M["owned_lazy_state_order_changed"] is True
        and M["source_numeric_qualification_transferred"] is False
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
        "heptatorch/_optimizer/owned.py":bindings["owned"],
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
           sorted(B["exact_changed_installed_paths"]), "exact five candidate copy changes including current owned source")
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
        owned = sys.modules["heptatorch._optimizer.owned"]
        C.need(Path(owned.__file__) == copied/"heptatorch/_optimizer/owned.py"
            and C.whole(owned.__file__)[0] == read(context, I["owned_candidate"]),
            "actual imported complete corrected owned optimizer implementation")
        for optimizer in (package.optim.SGD, package.optim.AdamW):
            C.need(owned._OwnedOptimizer in optimizer.__mro__,
                   "both original optimizer classes retain actual owned inheritance")
            for method in ("_adam_state_strides", "_initialize_adam_state_locked", "step"):
                C.need(getattr(optimizer, method) is getattr(owned._OwnedOptimizer, method),
                       "actual corrected owned methods are inherited without adapters")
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
