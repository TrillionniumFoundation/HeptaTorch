"""Pure full layout/memory-format object, trace, serialization and lifetime admission."""
import hashlib
import json
from pathlib import Path
import sys
import types

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(left, right):
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == \
           json.dumps(right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def address_base(actual, exports):
    need(type(actual) is dict and set(actual) == {row["name"] for row in exports}
         and all(type(value) is int and value > 0 for value in actual.values()),
         "every original selected dlsym address is retained as an exact integer")
    bases = {actual[row["name"]]-row["value"] for row in exports}
    need(len(bases) == 1, "all selected actual wrappers come from one whole admitted native image")
    return bases.pop()


def source_paths(report, reference_proof, serialization_source, inputs):
    prefix = Path(reference_proof["complete_cpp_custody"]["complete_private_before"]["prefix"]).resolve(strict=True)
    expected = prefix / "lib/python3.12/site-packages/torch/serialization.py"
    need(serialization_source == expected, "the actual original reference and native observer use the same official serialization file")
    pairs = []
    need(set(report["standard_library_sources"]) == {"copy", "copyreg", "pickle"},
         "all ordinary Python serialization implementation sources are retained")
    for name in ("copy", "copyreg", "pickle"):
        row = report["standard_library_sources"][name]
        path = Path(row["path"]).resolve(strict=True)
        raw = inputs.read(path)
        original = prefix / "lib/python3.12" / (name+".py")
        need(row == dict(path=str(path), **identity(raw)) and inputs.read(original) == raw,
             "host/private standard-library code is wholly identical before pathname comparison")
        pairs.append(dict(reference=str(original), candidate=str(path), source=identity(raw)))
    raw = inputs.read(expected)
    pairs.append(dict(reference=str(expected), candidate=str(serialization_source), source=identity(raw)))
    return pairs


def module_scope_custody(records, expected_exceptional_exits):
    """Validate every saved ordinary module identity and order without loading it."""
    need(type(records) is list and type(expected_exceptional_exits) is list
         and len(records) == len(expected_exceptional_exits),
         "all actual module scopes and their success/exception exits are retained")
    order = ["torch._utils", "torch.serialization", "torch"]
    results = []
    def mapping(rows):
        need(type(rows) is list, "complete ordered sys.modules census")
        result = {}
        for row in rows:
            need(type(row) is dict and set(row) == {"name", "object_identity", "python_type"}
                 and type(row["name"]) is str and row["name"] not in result
                 and type(row["object_identity"]) is int and 0 < row["object_identity"] < 1 << 64
                 and type(row["python_type"]) is dict
                 and set(row["python_type"]) == {"module", "name"}
                 and all(type(text) is str for text in row["python_type"].values()),
                 "one exact original module name, identity and type per ordered entry")
            result[row["name"]] = row
        return result
    for record, exceptional in zip(records, expected_exceptional_exits):
        need(type(record) is dict and set(record) == {
             "schema", "complete_before", "scope_module_order", "scope_module_identities",
             "completed", "prior_reducer_identity", "scope_reducer_identity",
             "complete_installed", "exceptional_exit", "complete_after",
             "ordinary_modules_added_during_body", "restored_reducer_identity",
             "all_original_modules_restored"}
             and record["schema"] == "heptatorch.public-layout-memory-format.module-scope.v1"
             and record["scope_module_order"] == order
             and record["completed"] is True and record["all_original_modules_restored"] is True
             and type(exceptional) is bool and record["exceptional_exit"] is exceptional,
             "every complete actual scope schema, original module order and exit kind")
        before, during, after = [mapping(record[name]) for name in
            ("complete_before", "complete_installed", "complete_after")]
        selected = record["scope_module_identities"]
        need(type(selected) is dict and set(selected) == set(order)
             and all(type(value) is int and 0 < value < 1 << 64 for value in selected.values())
             and len(set(selected.values())) == 3,
             "three distinct actual module objects retain one exact context graph")
        planned = dict(before)
        for name in order:
            planned[name] = dict(name=name, object_identity=selected[name],
                                python_type=dict(module="builtins", name="module"))
        need(record["complete_installed"] == list(planned.values())
             and [name for name in during if name in order] == order,
             "the entire installed module census equals original entries plus only the three actual replacements")
        need([row for row in record["complete_after"] if row["name"] in before] ==
             record["complete_before"] and all(after[name] == row for name, row in before.items())
             and all((name in after) == (name in before) for name in order),
             "every original module identity/type/order and absent original scope slot is restored")
        added = [name for name in after if name not in before]
        need(record["ordinary_modules_added_during_body"] == added
             and not any(name == "torch" or name.startswith("torch.") for name in added),
             "all ordinary body imports are explicitly retained and no private Torch slot escapes")
        old, new = record["prior_reducer_identity"], record["scope_reducer_identity"]
        need((old is None or (type(old) is int and 0 < old < 1 << 64))
             and type(new) is int and 0 < new < 1 << 64
             and type(record["restored_reducer_identity"]) is type(old)
             and record["restored_reducer_identity"] == old,
             "the actual copyreg registration restores its complete previous identity or absence")
        results.append(dict(complete_before_entries=len(before), complete_installed_entries=len(during),
            complete_after_entries=len(after), added_ordinary_modules=added,
            all_original_ordered_entries_restored=True, exceptional_exit=exceptional,
            complete_actual_record=record))
    return dict(schema="heptatorch.public-layout-memory-format.module-scope-readback.v1",
        actual_scope_count=len(records), complete_scopes=results,
        current_process_modules_changed=False, module_objects_or_pickle_executed=False)


def read(directory, library, inspection, reference_proof, actual, metadata_packed, old_words,
         modules, inputs, call_adapter, dtype_adapter, object_adapter, serialization_source):
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "independent object admission starts without Torch or any retained candidate extension")
    directory, library, serialization_source = [Path(path).resolve(strict=True)
        for path in (directory, library, serialization_source)]
    capture, cases, rows_reader = modules["capture"], modules["cases"], modules["rows"]
    comparison, traces, loader = modules["compare"], modules["traces"], modules["loader"]
    serialization, observer = modules["serialization"], modules["observer"]
    common, original_traces = modules["common"], modules["original_traces"]
    report = inputs.json(directory / "report.json")
    need(report["schema"] == "heptatorch.public-layout-memory-format.candidate-observation.v1"
         and report["status"] == "OBSERVED_COMPLETE6773_LAYOUT_MEMORY_FORMAT_OBJECTS_AND_LIFETIMES"
         and report["actual_object_requests"] == 6773 and report["complete_reference_requests"] == 7043
         and report["unimplemented_factory_requests"] == 270
         and report["actual_public_bindings"] == 13 and report["actual_canonical_objects"] == 12
         and report["actual_Torch_executed"] is False and report["actual_native_executed"] is True
         and report["expected_values_loaded_by_candidate"] is False
         and report["host_C_API_object_allocation_and_reference_counting"] is True
         and report["value_metadata_supplied_by_HIA"] is True
         and report["documented_CPython_Full_API"] == "3.12"
         and report["Limited_or_Stable_ABI_claimed"] is False
         and report["complete_original_dtype_gates_replaced"] is False
         and report["complete_original_dtype_route_unchanged"] is True
         and report["pure_HIA_CPython_frontend_qualified"] is False
         and report["global_torch_installation_qualified"] is False
         and report["Tensor_or_factory_qualified"] is False
         and report["backend_factory_requests_qualified"] == 0
         and report["public_acceptance_promoted"] is False
         and report["all_complete_inputs_unchanged"] is True
         and type(report["started_ns"]) is type(report["finished_ns"]) is int
         and report["finished_ns"] >= report["started_ns"],
         "entire actual bounded object observation without metadata-to-object qualification transfer")
    wanted = [str(Path(sys.executable).resolve()), "-I", "-S", "-B",
        str(Path(capture.__file__).resolve()), "--library", str(library),
        "--sha256", identity(inputs.read(library))["sha256"],
        "--call-adapter", call_adapter["path"], "--call-adapter-sha256", call_adapter["sha256"],
        "--dtype-adapter", dtype_adapter["path"], "--dtype-adapter-sha256", dtype_adapter["sha256"],
        "--object-adapter", object_adapter["path"], "--object-adapter-sha256", object_adapter["sha256"],
        "--serialization-source", str(serialization_source), "--output", str(directory)]
    process = report["process"]
    need(set(process) == {"pid", "ppid", "argv", "executable", "version"}
         and process["argv"] == wanted and type(process["pid"]) is int and process["pid"] > 0
         and type(process["ppid"]) is int and process["ppid"] > 0
         and process["executable"] == wanted[0] and process["version"] == sys.version
         and report["Python"] == identity(inputs.read(wanted[0]))
         and report["source"] == identity(inputs.read(capture.__file__)),
         "whole original actual child argv, Python/source identities and owning process relation")
    need(report["sources"] == capture.SOURCE_PINS, "the entire candidate source census")
    for path, expected in capture.SOURCE_PINS.items():
        inputs.read(capture.ROOT / path, expected)
    need(report["binaries"] == {str(path): identity(inputs.read(path)) for path in
         (library, call_adapter["path"], dtype_adapter["path"], object_adapter["path"])},
         "all native/old/new host binaries were read completely by the actual child")
    need(reference_proof["schema"] == "heptatorch.layout-memory-format.reference-readback.v1"
         and reference_proof["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_CUSTODY"
         and reference_proof["population"]["python_rows"] == 7043
         and reference_proof["population"]["cpp_rows"] == 24
         and reference_proof["population"]["actual_reference_processes"] == 4
         and reference_proof["Torch_executed_by_reader"] is False,
         "complete fresh private CPP/Python custody was independently admitted without filtering")
    actual_observer, observer_proof = observer.load(serialization)
    need(same(report["complete_actual_observer_source"], observer_proof)
         and report["whole_frozen_observer_used"] is True,
         "the actual receiver used every complete original observer CodeType with only its module guard changed")
    del actual_observer
    raw_serialization = inputs.read(serialization_source)
    serialized = report["serialization_source"]
    compiled = compile(raw_serialization, str(serialization_source), "exec", dont_inherit=True, optimize=0)
    getters = [value for value in compiled.co_consts if isinstance(value, types.CodeType)
               and value.co_name == value.co_qualname == "_get_layout"]
    need(len(getters) == 1 and same(serialized["complete_original_callable"], serialization.code_record(getters[0]))
         and serialized["original_source"] == dict(path=str(serialization_source), **identity(raw_serialization))
         and serialized["original_complete_getter"] == identity(serialization._UPSTREAM_GETTER.encode("utf-8"))
         and serialized["whole_original_getter_code_unchanged"] is True
         and serialized["actual_Torch_module_executed"] is False
         and serialized["per_context_cache"] is True
         and serialized["public_torch_self_binding_preserved"] is True
         and serialized["actual_global_registration_performed_here"] is False,
         "complete original official getter body and CodeType retain their real source/line semantics")
    contract_path = "tests/layout_memory_format_reference_v1/reference-contract.json"
    contract = json.loads(inputs.read(capture.ROOT / contract_path, capture.SOURCE_PINS[contract_path]))
    for name in ("serialization.py", "__init__.py"):
        expected = {key: contract["required_official_members"]["torch/"+name][key]
                    for key in ("bytes", "sha256")}
        inputs.read(serialization_source.parent / name, expected)
    need(serialized["upstream_self_binding_source"] == dict(
        repository="pytorch/pytorch", commit=contract["wheel_git_commit"], path="torch/__init__.py",
        **{key: contract["required_official_members"]["torch/__init__.py"][key] for key in ("bytes", "sha256")}),
         "the private self binding is backed by the complete actual official initializer")
    global_sources = serialization.global_source_records(serialization_source, inputs.read)
    need(serialized["complete_global_lookup_source"] == global_sources,
         "the whole private official initializer and _utils source bind the actual lookup graph")
    main_scope = module_scope_custody(report["complete_serialization_scope_custody"], [False])
    main_record = report["complete_serialization_scope_custody"][0]
    need(main_record["prior_reducer_identity"] is None
         and not any(row["name"] == "torch" or row["name"].startswith("torch.")
                     for row in main_record["complete_before"]),
         "the entire primary observation starts from the admitted Torch-free module environment")
    rows_raw, row_proof = rows_reader.read(directory, contract, inputs, common, cases)
    records = [json.loads(line) for line in rows_raw.splitlines()]
    bindings = inputs.json(directory / "object-bindings.json")
    identities = inputs.json(directory / "object-identities.json")
    paths = source_paths(report, reference_proof, serialization_source, inputs)
    compared = comparison.compare(actual, records, bindings, identities, paths, cases)
    table = traces.words(metadata_packed)
    journals = traces.read(directory, library, inputs, table, old_words, original_traces, cases, bindings)
    need(report["value_native_close"] == journals["main_value"]["native_close"]
         and report["foreign_native_close"] == journals["unchanged_foreign_dtype"]["native_close"]
         and report["actual_additional_lifetime_contexts"] == 9 and report["actual_main_HIA_handles"] == 2
         and report["actual_value_contexts"] == 10
         and report["actual_dlopen_calls"] == report["actual_dlclose_calls"] == journals["actual_dlopen_calls"] == 11
         and report["actual_dlsym_export_calls"] == journals["actual_dlsym_export_calls"] == 27
         and same(report["partial_construction"], inputs.json(directory / "partial-construction.json"))
         and same(report["lifetime_controls"], inputs.json(directory / "lifetime-controls.json"))
         and len(report["main_gc_collections"]) == 3,
         "all main/additional handles and original partial/lifetime records match their complete raw journals")
    exports = inspection["exports"]
    need([row["name"] for row in exports] == [
        "heptatorch_can_cast", "heptatorch_promote_types", "heptatorch_dtype_bind",
        "heptatorch_dtype_keyword", "heptatorch_dtype_finish", "heptatorch_native_can_cast",
        "heptatorch_native_promote_types", "heptatorch_dtype_property", "heptatorch_dtype_object",
        "heptatorch_layout_value", "heptatorch_memory_format_value"],
         "complete unchanged eleven-export native image")
    addresses = report["loaded_symbol_addresses"]
    need(set(addresses) == {"value", "foreign_dtype"}, "two complete independent main wrapper sets")
    value_base = address_base(addresses["value"], exports[9:])
    foreign_base = address_base(addresses["foreign_dtype"], exports[:5]+exports[7:9])
    need(value_base == foreign_base, "both actual main contexts use the same admitted full native image")
    snapshots = {when: inputs.read(directory / ("maps-"+when+".txt")) for when in ("before", "loaded", "after")}
    main_mapping = loader.verify_maps(snapshots, library, inspection, value_base)
    lifetime = report["lifetime_controls"]
    mappings = []
    for key in ("complete_retained_owner_records", "complete_independent_owner_records"):
        for row in lifetime[key]:
            folder = directory / "lifetimes" / row["mode"]
            base = address_base(row["loaded_symbol_addresses"], exports[9:])
            raw = {when: inputs.read(folder / ("maps-"+when+".txt")) for when in ("before", "loaded", "after")}
            mapped = loader.verify_maps(raw, library, inspection, base)
            if key == "complete_retained_owner_records":
                kept = [value for value in loader.maps(inputs.read(folder / "maps-retained-owner.txt"))
                        if value["path"].startswith(str(library))]
                need(kept == mapped["loaded"], "all same native mapped bytes survive while the last owner is alive")
            mappings.append(mapped)
    isolation = lifetime["complete_isolation_record"]
    scopes = isolation["complete_serialization_scope_custody"]
    need(type(scopes) is dict and set(scopes) == {"first", "second"},
         "both independent native contexts retain their full nested/exceptional module records")
    first_scopes = module_scope_custody(scopes["first"], [False, True])
    second_scopes = module_scope_custody(scopes["second"], [False])
    outer, nested, exceptional = scopes["first"][0], scopes["second"][0], scopes["first"][1]
    need(outer["prior_reducer_identity"] is None and exceptional["prior_reducer_identity"] is None
         and nested["prior_reducer_identity"] == outer["scope_reducer_identity"]
         and exceptional["scope_module_identities"] == outer["scope_module_identities"]
         and all(nested["scope_module_identities"][name] != outer["scope_module_identities"][name]
                 for name in outer["scope_module_identities"])
         and {row["name"]: row["object_identity"] for row in nested["complete_before"]
              if row["name"] in outer["scope_module_identities"]} == outer["scope_module_identities"],
         "the complete nested scope restores the exact other context and the exceptional scope restores absence")
    folder = directory / "lifetimes/two-contexts"
    bases = [address_base(isolation["loaded_symbol_addresses"][name], exports[9:]) for name in ("first", "second")]
    need(bases[0] == bases[1], "both simultaneous independent handles own the same complete HIA image")
    isolated = loader.verify_maps({when: inputs.read(folder / ("maps-"+when+".txt"))
                                   for when in ("before", "loaded", "after")}, library, inspection, bases[0])
    kept = [value for value in loader.maps(inputs.read(folder / "maps-after-first-close.txt"))
            if value["path"].startswith(str(library))]
    need(kept == isolated["loaded"], "the second actual handle retains all full mappings after the first release")
    expected_names = ("object-rows.jsonl", "object-bindings.json", "object-identities.json",
        "object-trace-extents.json", "partial-construction.json", "lifetime-controls.json",
        "value-calls.raw", "value-close.json", "foreign-argument-calls.raw", "foreign-object-calls.raw",
        "foreign-native-close.json", "maps-before.txt", "maps-loaded.txt", "maps-after.txt")
    need(report["output_files"] == {name: identity(inputs.read(directory / name)) for name in expected_names}
         and {path.name for path in directory.iterdir()} == set(expected_names) | {"report.json", "lifetimes"},
         "the entire exact main evidence inventory, raw records and reports remain intact")
    retained = []
    for path in sorted((directory / "lifetimes").rglob("*")):
        if path.is_file():
            retained.append(dict(path=path.relative_to(directory).as_posix(), **identity(inputs.read(path))))
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "the pure complete reader never loads the candidate extension or reexecutes Torch")
    return dict(schema="heptatorch.public-layout-memory-format.object-readback.v1",
        status=("PASS_COMPLETE6773_LAYOUT_MEMORY_FORMAT_OBJECTS_AND_LIFETIMES"
                if compared["mismatch_count"] == 0 else "FAIL_COMPLETE_LAYOUT_MEMORY_FORMAT_OBJECT_DIFFERENCES"),
        complete_actual_report=report, actual_argv=wanted, complete_actual_source=observer_proof,
        complete_global_lookup_source=global_sources,
        complete_module_scope_custody=dict(main=main_scope, first=first_scopes, second=second_scopes),
        complete_reference_custody=reference_proof, complete_original_reference_rows=7043,
        complete_object_requests=6773, complete_binding_names=13, complete_canonical_objects=12,
        complete_raw_candidate_rows=row_proof, complete_object_comparison=compared,
        complete_native_journals=journals, complete_main_mapping=main_mapping,
        complete_lifetime_mappings=mappings, complete_isolation_mapping=isolated,
        complete_lifetime_artifacts=retained,
        actual_new_value_native_calls=journals["actual_value_calls"],
        actual_unchanged_foreign_dtype_calls=journals["actual_foreign_dtype_calls"],
        actual_HIA_calls=journals["actual_value_calls"]+journals["actual_foreign_dtype_calls"],
        actual_additional_lifetime_contexts=9, actual_main_contexts=2,
        actual_dlopen_calls=11, actual_dlclose_calls=11, actual_dlsym_export_calls=27,
        actual_partial_construction_attempts=6, actual_wrong_host_context_controls=3,
        factory_reference_requests_retained=270, factory_candidate_credit=0,
        global_Torch_namespace_or_factory_qualified=False,
        original_complete_dtype_gates_replaced=False,
        full_static_type_or_immortal_reference_count_parity_qualified=False,
        pure_HIA_CPython_frontend_qualified=False, public_acceptance_promoted=False,
        reader_unpickled_data=False, reader_native_executed=False, reader_Torch_executed=False)
