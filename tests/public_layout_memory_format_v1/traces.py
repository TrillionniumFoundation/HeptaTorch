"""Read every actual value/foreign callback and all lifetime journals without execution."""
import hashlib
import json
from pathlib import Path
import struct

U64 = (1 << 64) - 1
VALUE_SYMBOLS = ("heptatorch_layout_value", "heptatorch_memory_format_value")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def words(packed):
    need(type(packed) is bytes and len(packed) == 547*48,
         "the complete547 independently observed value metadata expansion")
    result = {}
    for position, (ordinal, family, operation, value, index, word) in enumerate(struct.iter_unpack("<6Q", packed)):
        key = family, operation, value, index
        need(position == ordinal and family in (0, 1) and operation < 11 and key not in result,
             "each whole actual metadata request occurs once")
        result[key] = word
    return result


def text(table, tag, family, operation, value):
    length = table[(family, operation, value, 0)]
    need(length >> 32 == 0 and 0 <= length <= 64, "actual complete native text length")
    return [(tag, family, operation, value, 0, length)] + [
        (tag, family, operation+1, value, index, table[(family, operation+1, value, index)])
        for index in range(length)]


def creation(table, tag=U64):
    result = []
    for family in (0, 1):
        count = table[(family, 10, 0, 0)]
        need(count in (8, 4) and count == (8 if family == 0 else 4),
             "the complete independent observed cardinalities match the selected frozen core")
        result.append((tag, family, 10, 0, 0, count))
        for value in range(count):
            for operation in (8, 9):
                result.append((tag, family, operation, value, 0,
                               table[(family, operation, value, 0)]))
            result += text(table, tag, family, 0, value)
            result += text(table, tag, family, 2, value)
    return result


def value_journal(directory, library, inputs, table):
    directory, library = Path(directory), Path(library)
    raw = inputs.read(directory / "value-calls.raw")
    need(raw and len(raw) % 56 == 0, "the complete actual seven-u64 native journal through EOF")
    records, counts = [], [0, 0]
    for position, (tag, sequence, family, operation, value, index, word) in enumerate(struct.iter_unpack("<7Q", raw)):
        key = family, operation, value, index
        need(sequence == position and key in table and word == table[key],
             "every actual complete HIA value request/result equals the independent reference word")
        records.append((tag, family, operation, value, index, word))
        counts[family] += 1
    expected_close = dict(schema="heptatorch.public-layout-memory-format.native-lifetime.v1",
        status="CLOSED_COMPLETE_REAL_NATIVE_VALUE_HANDLE",
        library=dict(path=str(library), **identity(inputs.read(library))),
        trace=dict(path=str(directory / "value-calls.raw"), **identity(raw)),
        actual_native_calls=len(records), by_export=dict(zip(VALUE_SYMBOLS, counts)),
        actual_dlopen_calls=1, actual_dlclose_calls=1, actual_dlsym_export_calls=2,
        raw_record_format="<7Q", raw_values_modified=False,
        all_value_metadata_obtained_from_actual_HIA=True,
        CPython_adapter_loading_is_separate=True)
    need(inputs.json(directory / "value-close.json") == expected_close,
         "entire actual close receipt binds this exact full journal, image and handle")
    prefix = creation(table)
    need(records[:len(prefix)] == prefix, "complete actual C-API construction callback order")
    return records, dict(complete_raw=identity(raw), native_close=expected_close,
        every_actual_native_word_compared_to_independent_reference=True), len(prefix)


def whole_texts(records, table, *, allowed_reducer=True):
    position = 0
    while position < len(records):
        tag, family, operation, value, index, word = records[position]
        if operation == 8:
            need(allowed_reducer and family == 1 and index == 0 and word == 1,
                 "only the actual memory-format method reads its own native reducer role")
            position += 1
            need(position < len(records) and records[position][:4] == (tag, family, 6, value),
                 "a native reducer role is immediately followed by its full qualified text")
            continue
        need(operation == 6 and index == 0, "each complete repr/reducer transaction begins with native length")
        expected = text(table, tag, family, 6, value)
        need(records[position:position+len(expected)] == expected,
             "every native string includes all of its real bytes in the original order")
        position += len(expected)
    need(position == len(records), "no truncated final native text transaction")


def maps(path, library, inputs, present):
    raw = inputs.read(path)
    rows = [row for row in raw.decode("utf-8").splitlines() if str(library) in row]
    need(bool(rows) is present, "whole actual mapping snapshot has the required real library lifetime")
    return dict(path=str(path), **identity(raw), matching_rows=rows)


def foreign(directory, library, inputs, table, original_traces, cases, extents):
    prefix = original_traces.initial(table, False)
    expected = list(prefix)
    need(extents["metadata"]["first"]["foreign_object"] == len(prefix)
         and extents["metadata"]["after"]["foreign_object"] == len(prefix),
         "the unchanged complete old dtype construction is the entire metadata-phase foreign prefix")
    positions = {row["index"]: row for row in extents["observations"]}
    partition = cases.partition()
    for request in cases.requests():
        if partition[request["index"]] != "object":
            continue
        extent = positions[request["index"]]
        need(extent["first"]["foreign_argument"] == extent["after"]["foreign_argument"] == 0
             and extent["first"]["foreign_object"] == len(expected),
             "every foreign dtype request retains its exact original argument/metadata journal extent")
        recipes = list(request["args"]) + [item for pair in request["kwargs"] for item in pair]
        for recipe in recipes:
            if recipe["kind"] != "dtype":
                continue
            scalars = []
            for scalar in range(47):
                length = table[(1, 0, scalar, 0)]
                value = bytes(table[(1, 1, scalar, offset)] for offset in range(length)).decode("ascii")
                if value == recipe["value"]:
                    scalars.append(scalar)
            need(len(scalars) == 1, "foreign dtype recipe resolves through complete independent original metadata")
            expected += original_traces.text(0, scalars[0], request["index"], table)
        need(extent["after"]["foreign_object"] == len(expected),
             "the actual foreign-only repr makes precisely its complete original callback sequence")
    raw = inputs.read(directory / "foreign-object-calls.raw")
    need(len(raw) == len(expected)*56 and inputs.read(directory / "foreign-argument-calls.raw") == b"",
         "complete old argument stream stays empty and every real foreign metadata record is retained")
    counts = [0, 0]
    for position, (tag, sequence, domain, operation, value, index, word) in enumerate(struct.iter_unpack("<7Q", raw)):
        need(sequence == position and (tag, domain, operation, value, index, word) == expected[position]
             and word == table[(domain, operation, value, index)],
             "the whole unchanged foreign dtype callback sequence matches actual reference values")
        counts[domain] += 1
    close = inputs.json(directory / "foreign-native-close.json")
    need(close == dict(schema="heptatorch.public-dtype-object.native-lifetime.v1",
        status="CLOSED_COMPLETE_REAL_NATIVE_DTYPE_HANDLE", actual_native_calls=0,
        by_export=dict(zip(original_traces.ARGUMENT_SYMBOLS, [0]*5)),
        actual_object_native_calls=len(expected),
        object_by_export=dict(zip(original_traces.OBJECT_SYMBOLS, counts)),
        library=str(library), library_sha256=identity(inputs.read(library))["sha256"],
        argument_trace=str(directory / "foreign-argument-calls.raw"),
        object_trace=str(directory / "foreign-object-calls.raw"),
        actual_dlopen_calls=1, actual_dlclose_calls=1, actual_dlsym_export_calls=7,
        native_export_counter_scope="five original argument exports plus property and metadata",
        CPython_adapter_loads_are_separate=True), "complete unchanged original dtype lifetime receipt")
    return dict(complete_raw=identity(raw), actual_native_calls=len(expected), native_close=close,
        complete_original_dtype_semantic_words_and_callback_order_equal=True)


def read(directory, library, inputs, table, old_words, original_traces, cases, bindings):
    directory, library = Path(directory).resolve(strict=True), Path(library).resolve(strict=True)
    records, main, cursor = value_journal(directory, library, inputs, table)
    extents = inputs.json(directory / "object-trace-extents.json")
    need(set(extents) == {"metadata", "observations"}, "all primary and initial metadata callback extents")
    metadata = extents["metadata"]
    expected_metadata = []
    primary_map = {}
    for family in (0, 1):
        for value in range(table[(family, 10, 0, 0)]):
            raw = bytes(row[-1] for row in text(table, 100000, family, 0, value)[1:])
            primary_map[(family, raw.decode("ascii"))] = value
    for entry in bindings["namespace_entries"]:
        row = next(value for value in bindings["bindings"]
                   if value["request"]["name"] == entry["binding_name"])
        family = 0 if entry["family"] == "layout" else 1
        value = primary_map[(family, row["primary"])]
        expected_metadata += text(table, 100000, family, 6, value)*2
    need(metadata["first"]["value"] == cursor
         and metadata["after"]["value"] == cursor+len(expected_metadata)
         and records[cursor:cursor+len(expected_metadata)] == expected_metadata,
         "all13 initial namespace snapshots make the complete real repr/str callbacks")
    cursor += len(expected_metadata)
    partition = cases.partition()
    selected = [row for row in cases.requests() if partition[row["index"]] == "object"]
    need(len(extents["observations"]) == len(selected) == 6773,
         "every selected request has one complete real journal boundary")
    for extent, request in zip(extents["observations"], selected):
        need(set(extent) == {"index", "first", "after"} and extent["index"] == request["index"]
             and set(extent["first"]) == set(extent["after"]) == {"value", "foreign_argument", "foreign_object"}
             and all(type(number) is int and number >= 0
                     for side in ("first", "after") for number in extent[side].values())
             and extent["first"]["value"] == cursor
             and cursor <= extent["after"]["value"] <= len(records),
             "full actual native extents are contiguous and not synthesized or reordered")
        segment = records[cursor:extent["after"]["value"]]
        need(all(row[0] == request["index"] for row in segment),
             "every actual callback retains the original unrenumbered request index")
        whole_texts(segment, table)
        cursor = extent["after"]["value"]
    partial = inputs.json(directory / "partial-construction.json")
    planning = []
    actual_names = []
    for family in (0, 1):
        for value in range(table[(family, 10, 0, 0)]):
            planning += text(table, 10000, family, 6, value)
            strings = [bytes(row[-1] for row in text(table, 0, family, operation, value)[1:]).decode("ascii")
                       for operation in (0, 2)]
            actual_names.append(dict(family=family, value=value, primary=strings[0], alias=strings[1]))
    complete = creation(table)
    need(partial["schema"] == "heptatorch.public-layout-memory-format.partial-construction.v1"
         and partial["complete_actual_native_names"] == actual_names
         and partial["complete_successful_creation_metadata_calls"] == len(complete)
         and partial["planning_trace"] == dict(first=cursor, after=cursor+len(planning))
         and records[cursor:cursor+len(planning)] == planning,
         "the entire partial-failure plan derives from actual independently observed names")
    cursor += len(planning)
    points = (1, 2, 17, 64, 128, len(complete))
    need(len(partial["failures"]) == partial["complete_partial_failure_controls"] == 6
         and len(partial["context_controls"]) == partial["complete_host_context_controls"] == 3,
         "all six partial failures and three ordinary host association refusals remain")
    for index, (row, at) in enumerate(zip(partial["failures"], points)):
        expected = creation(table, 10001+index)[:at-1]
        message = "original layout/memory-format creation exception " + str(at)
        error = row["exception"]
        need(row["index"] == index and row["fail_at_actual_callback"] == at
             and row["actual_completed_HIA_callbacks"] == at-1
             and row["original_exception_identity_preserved"] is True
             and row["partial_backend_released"] is True and len(row["collections"]) == 3
             and row["trace_extent"] == dict(first=cursor, after=cursor+len(expected))
             and records[cursor:cursor+len(expected)] == expected
             and error["python_type"] == dict(module="builtins", name="RuntimeError", qualname="RuntimeError")
             and error["message"] == message and error["repr"] == "RuntimeError("+repr(message)+")"
             and error["args_repr"] == repr((message,)),
             "each exact original exception, native prefix and ordinary cleanup is retained")
        cursor += len(expected)
    need(cursor == len(records) and partial["actual_HIA_callbacks"] == sum(at-1 for at in points)
         and partial["all_original_exception_identities_preserved"] is True
         and partial["all_partial_backend_references_released"] is True
         and partial["controls_are_host_C_API_infrastructure"] is True
         and partial["controls_are_Torch_observations"] is False
         and partial["original_dtype_partial_controls_replaced"] is False,
         "complete main journal EOF and original separate host-control scope")
    need([row["name"] for row in partial["context_controls"]] ==
         ["noncallable-backend", "wrong-context", "wrong-value-owner"]
         and all(row["exception"]["python_type"] ==
                 dict(module="builtins", name="TypeError", qualname="TypeError")
                 for row in partial["context_controls"]),
         "all real wrong-host-object refusals remain literal exceptions")
    main["maps"] = [maps(directory / ("maps-"+name+".txt"), library, inputs, present)
                    for name, present in (("before", False), ("loaded", True), ("after", False))]
    foreign_proof = foreign(directory, library, inputs, old_words, original_traces, cases, extents)
    lifetime = inputs.json(directory / "lifetime-controls.json")
    need(lifetime["schema"] == "heptatorch.public-layout-memory-format.lifetime-controls.v1"
         and lifetime["retained_owner_modes"] == 4 and lifetime["backend_independent_owner_modes"] == 3
         and lifetime["isolation_contexts"] == 2 and lifetime["actual_CPython_contexts"] == 9
         and lifetime["actual_dlopen_calls"] == lifetime["actual_dlclose_calls"] == 9
         and lifetime["actual_dlsym_export_calls"] == 18
         and lifetime["original_complete_dtype_lifetime_controls_replaced"] is False,
         "the entire additional static-type/context matrix never replaces old dtype controls")
    journals = []
    for kind, modes, key in (
        ("retained", ("layout-instance", "memory-instance", "bound-memory-reducer", "layout-getter"),
         "complete_retained_owner_records"),
        ("independent", ("layout-type", "memory-type", "memory-descriptor"),
         "complete_independent_owner_records")):
        need(len(lifetime[key]) == len(modes), "every declared whole ownership record")
        for mode, row in zip(modes, lifetime[key]):
            folder = directory / "lifetimes" / mode
            need(inputs.json(folder / "report.json") == row and row["mode"] == mode
                 and row["complete_context_and_backend_released"] is True,
                 "the complete independently archived ownership report")
            values, proof, start = value_journal(folder, library, inputs, table)
            need(row["native_close"] == proof["native_close"], "same whole retained-context close receipt")
            if kind == "retained":
                need(row["survives_namespace_drop_and_GC"] is True
                     and row["actual"]["canonical_identity"] is True
                     and row["actual"]["trace_extent"] == dict(first=start, after=len(values))
                     and len(values) > start and len(row["first_collections"]) == len(row["last_collections"]) == 3,
                     "actual retained object/method/getter survives GC and makes fresh native calls")
                whole_texts(values[start:], table)
                proof["maps"] = [maps(folder / ("maps-"+name+".txt"), library, inputs, present) for name, present in
                    (("before", False), ("loaded", True), ("retained-owner", True), ("after", False))]
            else:
                need(values == creation(table) and len(row["collections"]) == 3
                     and row["type_or_descriptor_remains_usable"] is True
                     and row["actual_host_exception"]["type"] == dict(module="builtins", name="TypeError")
                     and row["old_heap_dtype_lifetime_contract_relabelled"] is False,
                     "a shared static type/descriptor survives without a backend and performs no released call")
                proof["maps"] = [maps(folder / ("maps-"+name+".txt"), library, inputs, present) for name, present in
                                 (("before", False), ("loaded", True), ("after", False))]
            journals.append(proof)
    isolation = lifetime["complete_isolation_record"]
    folder = directory / "lifetimes/two-contexts"
    need(inputs.json(folder / "report.json") == isolation
         and isolation["complete_first_context_released_with_second_alive"] is True
         and isolation["complete_second_context_and_backend_released"] is True
         and isolation["actual_dlopen_calls"] == isolation["actual_dlclose_calls"] == 2
         and isolation["actual_dlsym_export_calls"] == 4
         and len(isolation["first_collections"]) == len(isolation["last_collections"]) == 3,
         "complete two-context independent release and surviving-second-context receipt")
    facts = isolation["actual"]
    need(all(facts[key] is True for key in ("shared_types", "distinct_contexts", "distinct_all_canonical_values",
             "receiver_exact_owner", "independent_caches", "nested_scope_restored",
             "original_scope_exception_identity_preserved", "cross_context_copy_identity_preserved")),
         "all actual cross-context ownership and nested/exceptional scope predicates")
    for index, name in enumerate(("first", "second")):
        values, proof, start = value_journal(folder / name, library, inputs, table)
        extent = facts[name+"_trace_extent"]
        need(extent["first"] == start and start < extent["after"] <= len(values)
             and (extent["after"] == len(values) if name == "first" else extent["after"] < len(values))
             and isolation["native_closes"][index] == proof["native_close"],
             "both whole real native journals retain independent handles and post-first-close activity")
        whole_texts(values[start:], table)
        journals.append(proof)
    isolation_maps = [maps(folder / ("maps-"+name+".txt"), library, inputs, present) for name, present in
                      (("before", False), ("after-first-close", True), ("after", False))]
    need(len(journals) == 9, "all nine additional real context journals are read through complete EOF")
    return dict(schema="heptatorch.public-layout-memory-format.complete-native-journals.v1",
        status="PASS_COMPLETE_NATIVE_VALUE_FOREIGN_AND_LIFETIME_JOURNALS",
        main_value=main, unchanged_foreign_dtype=foreign_proof, lifetime_value_journals=journals,
        isolation_maps=isolation_maps,
        actual_value_calls=sum(row["native_close"]["actual_native_calls"] for row in [main]+journals),
        actual_foreign_dtype_calls=foreign_proof["actual_native_calls"],
        actual_dlopen_calls=11, actual_dlclose_calls=11, actual_dlsym_export_calls=27,
        complete_main_requests=6773, actual_additional_contexts=9,
        every_native_result_compared_to_fresh_independent_actual_words=True,
        complete_original_dtype_lifetime_matrix_replaced=False,
        no_record_filtered_or_renumbered=True, native_or_Torch_executed_by_reader=False)
