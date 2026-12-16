"""Pure complete selected candidate rows; every original observation predicate remains."""
import json
import re

def need(ok, reason):
    if not ok:
        raise ValueError("complete layout-memory-format rows: " + reason)


def type_record(value):
    need(type(value) is dict and set(value) == {"module", "name", "qualname"}
         and all(type(item) is str and item for item in value.values()),
         "complete actual Python type identity")


def hex_record(value):
    need(type(value) is str and re.fullmatch(r"(?:[0-9a-f]{2})*", value) is not None,
         "complete canonical unnormalized byte string")
    return bytes.fromhex(value)


def result(value, references):
    need(type(value) is dict and "python_type" in value and "value_kind" in value,
         "entire actual returned Python object record")
    type_record(value["python_type"])
    kind = value["value_kind"]
    base = {"python_type", "value_kind"}
    if kind == "public_value":
        need(set(value) == base | {"family", "object_ref"}
             and value["family"] in ("layout", "memory_format")
             and type(value["object_ref"]) is int and value["object_ref"] >= 0
             and value["python_type"] == dict(module="torch", name=value["family"], qualname=value["family"]),
             "actual exact public value type and opaque identity relation")
        key, fact = value["object_ref"], (value["family"], value["python_type"])
        need(key not in references or references[key] == fact,
             "every occurrence of an actual object retains the same exact type")
        references[key] = fact
        return
    if kind == "tensor":
        need(set(value) == base, "actual tensor result without an implicit repr call")
        return
    need(type(value.get("repr")) is str, "complete actual representation of an ordinary result")
    base.add("repr")
    if kind == "bool":
        need(set(value) == base | {"value"} and type(value["value"]) is bool, "actual Boolean")
    elif kind == "integer":
        need(set(value) == base | {"decimal"} and type(value["decimal"]) is str
             and re.fullmatch(r"(?:0|-?[1-9][0-9]*)", value["decimal"]) is not None,
             "complete arbitrary-precision decimal integer")
    elif kind == "text":
        need(set(value) == base | {"value", "utf8_hex"} and type(value["value"]) is str
             and hex_record(value["utf8_hex"]) == value["value"].encode("utf-8", "surrogatepass"),
             "separate complete Unicode and UTF8 strings")
    elif kind == "float":
        need(set(value) == base | {"hex"} and type(value["hex"]) is str
             and float.fromhex(value["hex"]).hex() == value["hex"], "actual exact float")
    elif kind == "bytes":
        need(set(value) == base | {"bytes_hex"}, "complete byte-like result")
        hex_record(value["bytes_hex"])
    elif kind == "type":
        need(set(value) == base | {"module", "name", "qualname"}
             and all(type(value[key]) is str for key in ("module", "name", "qualname")),
             "actual returned type metadata")
    elif kind in ("tuple", "list"):
        need(set(value) == base | {"items"} and type(value["items"]) is list,
             "complete actual tuple/list elements")
        for item in value["items"]:
            result(item, references)
    elif kind == "dict":
        need(set(value) == base | {"items"} and type(value["items"]) is list,
             "complete original-order dictionary items")
        for pair in value["items"]:
            need(type(pair) is list and len(pair) == 2, "whole actual dictionary pair")
            result(pair[0], references)
            result(pair[1], references)
    elif kind == "callable":
        need(set(value) == base | {"module", "name", "qualname", "bound_self", "declaring_type"}
             and all(value[key] is None or type(value[key]) is str
                     for key in ("module", "name", "qualname")),
             "complete actual callable identity and ordinary receiver relationships")
        for key in ("bound_self", "declaring_type"):
            if value[key] is not None:
                result(value[key], references)
    else:
        need(kind in ("none", "not_implemented", "other") and set(value) == base,
             "complete ordinary singleton/foreign result")


def exception(value, references):
    need(type(value) is dict and set(value) == {
        "python_type", "message", "message_utf8_hex", "repr", "args_repr",
        "args", "attributes_repr", "traceback"}, "all original exception fields")
    type_record(value["python_type"])
    need(all(type(value[key]) is str for key in
             ("message", "message_utf8_hex", "repr", "args_repr", "attributes_repr", "traceback"))
         and hex_record(value["message_utf8_hex"]) ==
             value["message"].encode("utf-8", errors="surrogatepass")
         and value["traceback"].startswith("Traceback (most recent call last):\n")
         and type(value["args"]) is list,
         "complete original exception text, UTF8 and unfiltered traceback")
    for argument in value["args"]:
        result(argument, references)


def warnings(values):
    need(type(values) is list, "all actual warning records including an empty sequence")
    for value in values:
        need(type(value) is dict and set(value) == {
            "category", "message", "message_utf8_hex", "message_repr", "filename",
            "lineno", "line", "source_repr"}, "complete original warning fields")
        type_record(value["category"])
        need(all(type(value[key]) is str for key in
                 ("message", "message_utf8_hex", "message_repr", "filename", "source_repr"))
             and hex_record(value["message_utf8_hex"]) ==
                 value["message"].encode("utf-8", errors="surrogatepass")
             and type(value["lineno"]) is int and value["lineno"] > 0
             and (value["line"] is None or type(value["line"]) is str),
             "actual original warning text and byte encoding without normalization")


def outcome(value, references):
    need(type(value) is dict and value.get("kind") in ("returned", "raised"),
         "one complete actual returned or raised outcome")
    if value["kind"] == "returned":
        need(set(value) == {"kind", "result"}, "entire actual return branch")
        result(value["result"], references)
    else:
        need(set(value) == {"kind", "exception"}, "entire actual exception branch")
        exception(value["exception"], references)


def argument(recipe, value, bindings, references):
    result(value, references)
    kind = recipe["kind"]
    names = {
        "str": ("builtins", "str"), "str_codepoints": ("builtins", "str"),
        "str_subclass": ("__main__", "StringSubclass"),
        "int": ("builtins", "int"), "int_subclass": ("__main__", "IntSubclass"),
        "float": ("builtins", "float"), "float_subclass": ("__main__", "FloatSubclass"),
        "bool": ("builtins", "bool"), "bytes": ("builtins", "bytes"),
        "bytearray": ("builtins", "bytearray"), "memoryview": ("builtins", "memoryview"),
        "none": ("builtins", "NoneType"), "tuple": ("builtins", "tuple"),
        "list": ("builtins", "list"), "dict": ("builtins", "dict"),
        "object": ("__main__", "OrdinaryObject"), "index_only": ("__main__", "IndexOnly"),
        "int_only": ("__main__", "IntOnly"), "str_only": ("__main__", "StrOnly"),
        "dtype": ("torch", "dtype"), "public_type": ("builtins", "type"),
    }
    if kind == "binding":
        binding = bindings[recipe["value"]]
        need(value == dict(python_type=binding["python_type"], value_kind="public_value",
                           family=binding["request"]["family"], object_ref=binding["object_ref"]),
             "argument is the exact actual requested public binding")
        return
    need(kind in names, "all declared ordinary argument recipes")
    module, name = names[kind]
    need(value["python_type"] == dict(module=module, name=name, qualname=name),
         "actual argument type remains distinct from equal-looking input types")
    if kind in ("str", "str_subclass", "str_codepoints"):
        text = "".join(chr(item) for item in recipe["value"]) if kind == "str_codepoints" else recipe["value"]
        need(value["value_kind"] == "text" and value["value"] == text, "complete requested Unicode")
    elif kind in ("int", "int_subclass"):
        need(value["value_kind"] == "integer" and value["decimal"] == recipe["value"],
             "complete requested integer without narrowing")
    elif kind == "bool":
        need(value["value_kind"] == "bool" and value["value"] is recipe["value"], "actual bool input")
    elif kind in ("bytes", "bytearray", "memoryview"):
        need(value["value_kind"] == "bytes" and value["bytes_hex"] == recipe["value"],
             "complete requested bytes distinct from Unicode")
    elif kind == "none":
        need(value["value_kind"] == "none", "actual None input")
    elif kind in ("float", "float_subclass"):
        need(value["value_kind"] == "float" and value["hex"] == float(recipe["value"]).hex(),
             "complete requested float input")
    elif kind in ("tuple", "list", "dict"):
        need(value["value_kind"] == kind and value["items"] == [], "actual empty container input")
    elif kind == "public_type":
        need(value["value_kind"] == "type" and value["module"] == "torch"
             and value["name"] == value["qualname"] == recipe["value"], "actual requested public class")
    elif kind == "dtype":
        need(value["value_kind"] == "other" and value["repr"] == "torch." + recipe["value"],
             "actual requested foreign dtype singleton")
    else:
        need(value["value_kind"] == "other", "complete declared protocol/foreign object input")


VALUE_SNAPSHOTS = ("repr", "str", "hash", "type_name", "type_module",
                   "type_dict_keys", "type_owns_reduce", "own_reduce_descriptor")
TENSOR_SNAPSHOTS = ("repr", "shape", "dtype", "device", "layout", "stride")


def snapshot_records(rows, names, references):
    need(type(rows) is list and [item["operation"] for item in rows] == list(names),
         "every actual follow-up observation in exact source order")
    for item in rows:
        need(type(item) is dict and set(item) == {"operation", "outcome", "warnings"},
             "complete actual single getter/representation observation")
        outcome(item["outcome"], references)
        warnings(item["warnings"])


def raw_value(rows, name, kind):
    selected = [item for item in rows if item["operation"] == name]
    need(len(selected) == 1 and selected[0]["outcome"]["kind"] == "returned"
         and selected[0]["outcome"]["result"]["value_kind"] == kind,
         "complete actual primitive metadata observation: " + name)
    return selected[0]["outcome"]["result"]


def binding_metadata(observed, contract, cases, references, canonical):
    """Independently reconstruct every semantic summary from raw namespace/type observations."""
    need(type(observed) is dict and set(observed) == {
        "schema", "metadata_complete", "complete_namespace_keys", "namespace_entries",
        "bindings", "family_observations", "all_copy_pickle_outcomes_retained_in_python_rows",
        "source_order_mismatch_is_preserved", "registration_never_inferred_from_address_or_object_ref",
        "metadata_snapshot_calls", "returned_value_relations", "all_value_object_refs",
        "complete_namespace_keys_after"}
         and observed["schema"] == "heptatorch.layout-memory-format.actual-bindings.v1",
         "entire actual public binding and namespace receipt")
    keys, entries = observed["complete_namespace_keys"], observed["namespace_entries"]
    need(type(keys) is list and all(type(key) is str for key in keys)
         and len(keys) == len(set(keys)) and type(entries) is list
         and type(observed["complete_namespace_keys_after"]) is list
         and all(type(key) is str for key in observed["complete_namespace_keys_after"])
         and len(observed["complete_namespace_keys_after"]) == len(set(observed["complete_namespace_keys_after"])),
         "both complete original namespace key sequences")
    by_name, facts = {}, {}
    previous = -1
    for entry in entries:
        need(type(entry) is dict and set(entry) == {
            "namespace_position", "binding_name", "family", "object_ref", "python_type", "observations"}
             and type(entry["namespace_position"]) is int
             and previous < entry["namespace_position"] < len(keys)
             and keys[entry["namespace_position"]] == entry["binding_name"]
             and entry["binding_name"] not in by_name
             and entry["family"] in ("layout", "memory_format"),
             "complete original order of every captured exact-type namespace item")
        previous = entry["namespace_position"]
        value = dict(python_type=entry["python_type"], value_kind="public_value",
                     family=entry["family"], object_ref=entry["object_ref"])
        result(value, references)
        snapshot_records(entry["observations"], VALUE_SNAPSHOTS, references)
        representation = raw_value(entry["observations"], "repr", "text")["value"]
        string = raw_value(entry["observations"], "str", "text")["value"]
        type_name = raw_value(entry["observations"], "type_name", "text")["value"]
        type_module = raw_value(entry["observations"], "type_module", "text")["value"]
        dictionary = raw_value(entry["observations"], "type_dict_keys", "list")["items"]
        need(all(item["value_kind"] == "text" for item in dictionary), "all actual type-dictionary keys")
        dictionary_keys = [item["value"] for item in dictionary]
        own_reduce = "__reduce__" in dictionary_keys
        need(len(dictionary_keys) == len(set(dictionary_keys))
             and raw_value(entry["observations"], "type_owns_reduce", "bool")["value"] is own_reduce
             and entry["python_type"]["module"] == type_module == "torch"
             and entry["python_type"]["name"] == type_name == entry["family"],
             "own reducer membership and exact type are rederived from independent raw type-dictionary fields")
        descriptor = next(item for item in entry["observations"]
                          if item["operation"] == "own_reduce_descriptor")["outcome"]
        need(descriptor["kind"] == "returned"
             and (descriptor["result"]["value_kind"] == "callable" and
                  descriptor["result"]["name"] == "__reduce__" if own_reduce
                  else descriptor["result"]["value_kind"] == "none"),
             "actual own-method descriptor agrees with dictionary membership")
        by_name[entry["binding_name"]] = entry
        facts[entry["binding_name"]] = dict(repr=representation, str=string, type_owns_reduce=own_reduce)
    primary_by_ref = {}
    for name, entry in by_name.items():
        representation = facts[name]["repr"]
        primary = representation[6:] if representation.startswith("torch.") else None
        if primary in by_name and by_name[primary]["object_ref"] == entry["object_ref"]:
            primary_by_ref[entry["object_ref"]] = primary
    families = {}
    for family in ("layout", "memory_format"):
        selected = [entry for entry in entries if entry["family"] == family]
        unique = []
        for entry in selected:
            if entry["object_ref"] not in unique:
                unique.append(entry["object_ref"])
        order = [entry["binding_name"] for entry in selected
                 if primary_by_ref.get(entry["object_ref"]) == entry["binding_name"]]
        source_order = contract["source_registration_order"][family]
        families[family] = dict(unique_object_refs=unique, count=len(unique),
            actual_registration_order=order, source_registration_order=source_order,
            registration_order_matches_source=order == source_order)
    wanted = []
    for index, request in enumerate(cases.BINDINGS):
        need(request["name"] in by_name, "all declared binding inputs appear in actual namespace")
        entry = by_name[request["name"]]
        observed_values = facts[request["name"]]
        primary = primary_by_ref.get(entry["object_ref"])
        aliases = [row["binding_name"] for row in entries
                   if row["object_ref"] == entry["object_ref"] and row["binding_name"] != primary]
        alias = (aliases[0] if aliases else "") if len(aliases) <= 1 else None
        order = families[entry["family"]]["actual_registration_order"]
        position = order.index(primary) if primary in order else None
        texts = dict(primary=primary, alias=alias, repr=observed_values["repr"], str=observed_values["str"])
        own_reduce = observed_values["type_owns_reduce"]
        wanted.append(dict(request_index=index, request=request, object_ref=entry["object_ref"],
            python_type=entry["python_type"], primary=primary, alias=alias, aliases=aliases,
            repr=texts["repr"], str=texts["str"],
            text_utf8_hex={key: value.encode("utf-8", "surrogatepass").hex()
                           if type(value) is str else None for key, value in texts.items()},
            type_owns_reduce=own_reduce, reducer_kind=int(own_reduce),
            registration_position=position, family_count=families[entry["family"]]["count"],
            observations=entry["observations"]))
    complete = all(row["python_type"]["module"] == "torch"
                   and row["python_type"]["name"] == row["request"]["family"]
                   and all(type(row[key]) is str for key in ("primary", "alias", "repr", "str"))
                   and type(row["type_owns_reduce"]) is bool
                   and type(row["registration_position"]) is int for row in wanted)
    need(canonical(observed["bindings"]) == canonical(wanted)
         and canonical(observed["family_observations"]) == canonical(families)
         and observed["metadata_complete"] is complete
         and observed["metadata_snapshot_calls"] == sum(len(row["observations"]) for row in entries)
         and observed["all_copy_pickle_outcomes_retained_in_python_rows"] is True
         and observed["source_order_mismatch_is_preserved"] is True
         and observed["registration_never_inferred_from_address_or_object_ref"] is True,
         "every public metadata summary is recomputed; unequal source order remains unequal")
    return wanted, families

def read(directory, contract, inputs, common, cases):
    original = cases.original()
    complete_requests = original.requests()
    selection = cases.partition(complete_requests)
    requests = [row for row in complete_requests if selection[row["index"]] == "object"]
    need(len(complete_requests) == 7043 and len(requests) == 6773
         and original.census() == contract["request_census"],
         "complete original7043 and exact input-only6773 object partition")
    raw = inputs.read(directory / "object-rows.jsonl")
    binding_raw = inputs.read(directory / "object-bindings.json")
    observed_bindings = json.loads(binding_raw)
    references = {}
    bindings, families = binding_metadata(observed_bindings, contract, original,
                                         references, common.canonical)
    lines = raw.splitlines(keepends=True)
    need(len(lines) == len(requests) and all(line.endswith(b"\n") and line.strip() for line in lines),
         "all complete actual Python observation rows through EOF")
    counts = {operation: dict(returned=0, raised=0, warnings=0)
              for operation in contract["request_census"]["python_operations"]}
    names = tuple(dict.fromkeys((*VALUE_SNAPSHOTS, *TENSOR_SNAPSHOTS)))
    snapshot_counts = {name: dict(returned=0, raised=0, warnings=0) for name in names}
    relations = []
    serialization_calls = cleanup_calls = value_snapshots = tensor_snapshots = 0
    for index, (line, request) in enumerate(zip(lines, requests)):
        row = json.loads(line)
        need(type(row) is dict and set(row) == {
            "index", "request", "arguments", "outcome", "warnings", "snapshots", "details"}
             and type(row["index"]) is int and row["index"] == request["index"]
             and common.canonical(row["request"]) == common.canonical(request),
             "every complete actual recipe in its unfiltered original order")
        arguments = row["arguments"]
        need(type(arguments) is dict and set(arguments) == {"args", "kwargs"}
             and type(arguments["args"]) is list and type(arguments["kwargs"]) is list
             and len(arguments["args"]) == len(request["args"])
             and len(arguments["kwargs"]) == len(request["kwargs"]),
             "entire actual positional and ordered keyword arguments")
        for recipe, value in zip(request["args"], arguments["args"]):
            argument(recipe, value, bindings, references)
        for recipes, values in zip(request["kwargs"], arguments["kwargs"]):
            need(type(values) is list and len(values) == 2, "whole actual keyword key/value pair")
            for recipe, value in zip(recipes, values):
                argument(recipe, value, bindings, references)
        outcome(row["outcome"], references)
        warnings(row["warnings"])
        operation = request["operation"]
        counts[operation][row["outcome"]["kind"]] += 1
        counts[operation]["warnings"] += len(row["warnings"])
        returned_kind = (row["outcome"]["result"]["value_kind"]
                         if row["outcome"]["kind"] == "returned" else None)
        expected_snapshots = (VALUE_SNAPSHOTS if returned_kind == "public_value"
                              else TENSOR_SNAPSHOTS if returned_kind == "tensor" else ())
        snapshot_records(row["snapshots"], expected_snapshots, references)
        if returned_kind == "public_value":
            relations.append(dict(request_index=request["index"],
                                  object_ref=row["outcome"]["result"]["object_ref"]))
            value_snapshots += len(expected_snapshots)
        elif returned_kind == "tensor":
            tensor_snapshots += len(expected_snapshots)
        for item in row["snapshots"]:
            snapshot_counts[item["operation"]][item["outcome"]["kind"]] += 1
            snapshot_counts[item["operation"]]["warnings"] += len(item["warnings"])
        details = row["details"]
        need(type(details) is dict and {"serialization_calls", "cleanup"} <= set(details)
             and set(details) <= {"serialization_calls", "cleanup", "pickle_bytes_hex"}
             and type(details["serialization_calls"]) is list and type(details["cleanup"]) is list,
             "all original nested serialization and mutation-cleanup observations")
        if operation == "pickle_roundtrip":
            if "pickle_bytes_hex" in details:
                hex_record(details["pickle_bytes_hex"])
                need(details["serialization_calls"] == ["pickle.dumps", "pickle.loads"],
                     "complete actual pickle bytes and both nested calls; reader never unpickles")
            else:
                need(details["serialization_calls"] == ["pickle.dumps"]
                     and row["outcome"]["kind"] == "raised",
                     "a failed actual serialization attempt remains an observed exception")
            if row["outcome"]["kind"] == "returned":
                need("pickle_bytes_hex" in details, "successful roundtrip retains its entire pickle")
        else:
            need(details["serialization_calls"] == [] and "pickle_bytes_hex" not in details,
                 "no invented serialization calls outside actual roundtrip requests")
        expected_cleanup = 1 if operation == "setattr_probe" and row["outcome"]["kind"] == "returned" else 0
        need(len(details["cleanup"]) == expected_cleanup,
             "successful ordinary setattr has its full actual cleanup, without filtering cleanup errors")
        for item in details["cleanup"]:
            need(type(item) is dict and set(item) == {"operation", "outcome", "warnings"}
                 and item["operation"] == "delattr", "complete ordinary mutation cleanup observation")
            outcome(item["outcome"], references)
            warnings(item["warnings"])
        serialization_calls += len(details["serialization_calls"])
        cleanup_calls += len(details["cleanup"])
    need(set(references) == set(range(len(references)))
         and observed_bindings["returned_value_relations"] == relations
         and observed_bindings["all_value_object_refs"] == [
             dict(object_ref=index, python_type=references[index][1])
             for index in range(len(references))],
         "every actual opaque identity and successful primary return is independently reconstructed")
    report = json.loads(inputs.read(directory / "report.json"))
    snapshot_calls = sum(row["returned"]+row["raised"] for row in snapshot_counts.values())
    metadata_calls = observed_bindings["metadata_snapshot_calls"]
    observed = report["actual_observation_counts"]
    need(report["schema"] == "heptatorch.public-layout-memory-format.candidate-observation.v1"
         and report["status"] == "OBSERVED_COMPLETE6773_LAYOUT_MEMORY_FORMAT_OBJECTS_AND_LIFETIMES"
         and report["actual_object_requests"] == len(requests) == 6773
         and report["complete_reference_requests"] == len(complete_requests) == 7043
         and report["unimplemented_factory_requests"] == 270
         and report["population"] == json.loads(json.dumps(cases.census(), sort_keys=True,
                                                          separators=(",", ":"), allow_nan=False))
         and report["actual_public_bindings"] == len(bindings) == 13
         and report["actual_canonical_objects"] == len(references) == 12
         and observed["operation_counts"] == counts
         and observed["snapshot_counts"] == snapshot_counts
         and observed["returned"] == sum(row["returned"] for row in counts.values())
         and observed["raised"] == sum(row["raised"] for row in counts.values())
         and observed["warnings"] == sum(row["warnings"] for row in counts.values())
         and observed["actual_snapshot_calls"] == snapshot_calls == value_snapshots+tensor_snapshots
         and tensor_snapshots == 0
         and observed["metadata_snapshot_calls"] == metadata_calls
         and observed["serialization_subcalls"] == serialization_calls
         and observed["mutation_cleanup_calls"] == cleanup_calls
         and observed["serialization_subcalls_overlap_primary_requests"] is True
         and observed["all_selected_rows_written"] == len(requests)
         and observed["original_reference_rows_retained"] == len(complete_requests)
         and observed["factory_rows_retained_without_candidate_execution"] == 270
         and report["output_files"]["object-rows.jsonl"] == common.identity(raw)
         and report["output_files"]["object-bindings.json"] == common.identity(binding_raw)
         and report["actual_Torch_executed"] is False
         and report["actual_native_executed"] is True
         and report["expected_values_loaded_by_candidate"] is False
         and report["Tensor_or_factory_qualified"] is False
         and report["backend_factory_requests_qualified"] == 0
         and report["public_acceptance_promoted"] is False,
         "whole candidate report and exact recomputed selected counts, without discarding any failure")
    return raw, dict(python_requests=len(requests), operation_counts=counts,
        successful_value_results=len(relations), actual_value_objects=len(references),
        actual_snapshot_calls=snapshot_calls, snapshot_counts=snapshot_counts,
        public_value_snapshot_calls=value_snapshots, tensor_snapshot_calls=tensor_snapshots,
        metadata_snapshot_calls=metadata_calls, serialization_subcalls=serialization_calls,
        mutation_cleanup_calls=cleanup_calls, serialization_subcalls_overlap_primary_requests=True,
        actual_total_python_value_calls=len(requests)+snapshot_calls+metadata_calls,
        complete_binding_records=common.identity(binding_raw),
        complete_actual_binding_summary=observed_bindings,
        language_level_argument_rejections_are_recorded_call_attempts=True,
        native_public_dispatch_count_not_inferred=True,
        original_exception_outcomes_preserved_without_normalization=True,
        all_copy_pickle_outcomes_preserved=True, reader_unpickled_data=False,
        source_registration_order_equality_not_forced=True,
        Unicode_and_raw_byte_inputs_not_conflated=True,
        HIA_executed_by_reader=False, Torch_executed_by_reader=False,
        process_and_full_private_custody_require_calling_collector=True,
        complete_original_reference_requests=7043, factory_rows_retained_without_candidate_credit=270,
        candidate_object_rows_selected_by_inputs_only=True,
        tensor_factory_results_are_reference_only=True, public_qualification="HOLD")
