def validate_rows(rows, recipes, validate_snapshot, digest, need):
    counts = dict(success=0, error=0, backward_success=0, backward_error=0)
    dtype_names = {0: "torch.float32", 1: "torch.bool", 2: "torch.int64",
                   4: "torch.float64", 5: "torch.float16", 6: "torch.bfloat16"}
    snapshot_fields = {"dtype", "torch_dtype", "shape", "strides", "offset", "numel", "width",
                       "storage_bytes", "logical_hex", "physical_hex", "version", "shares_storage", "identity"}
    identity_fields = {"tensor_impl", "storage_impl", "storage_data_ptr", "tensor_data_ptr", "version",
                       "is_view", "base_is_input", "requires_grad", "grad_fn", "is_leaf", "python_object",
                       "base_tensor_impl"}

    def tensor(value, source):
        need(set(value) == snapshot_fields, "complete literal Tensor snapshot fields")
        validate_snapshot(value)
        need(value["torch_dtype"] == dtype_names[value["dtype"]], "actual Torch dtype and raw byte width")
        meta = value["identity"]
        need(set(meta) == identity_fields, "complete observed Tensor implementation and base identity")
        need(all(type(meta[key]) is int and meta[key] > 0
                 for key in ("tensor_impl", "storage_impl", "python_object")),
             "positive actual Tensor, Storage and Python identities")
        need(all(type(meta[key]) is int and meta[key] >= 0
                 for key in ("storage_data_ptr", "tensor_data_ptr", "version")),
             "actual data pointers and Version")
        need(all(type(meta[key]) is bool for key in ("is_view", "base_is_input", "requires_grad", "is_leaf")),
             "literal observed view and autograd flags")
        need(meta["version"] == value["version"] and meta["requires_grad"] is False
             and meta["grad_fn"] is None and meta["is_leaf"] is True,
             "actual no-autograd write observations and complete Version")
        need(meta["base_tensor_impl"] is None or
             (type(meta["base_tensor_impl"]) is int and meta["base_tensor_impl"] > 0),
             "literal observed base identity or absence")
        need(meta["is_view"] == (meta["base_tensor_impl"] is not None)
             and meta["base_is_input"] == (meta["base_tensor_impl"] == source["identity"]["tensor_impl"]),
             "actual view and source-base flags agree with recorded identities")
        need(type(value["shares_storage"]) is bool
             and value["shares_storage"] == (meta["storage_impl"] == source["identity"]["storage_impl"]),
             "actual shared Storage flag agrees with recorded implementation identities")

    def chain(value, entries, source):
        need(isinstance(entries, list) and len(entries) < 128, "complete observed finite base chain")
        previous, seen = value, {value["identity"]["tensor_impl"]}
        for base in entries:
            tensor(base, source)
            identifier = base["identity"]["tensor_impl"]
            need(identifier not in seen and previous["identity"]["base_tensor_impl"] == identifier,
                 "every actual base link, without duplicate or omitted intermediate bases")
            need(base["identity"]["storage_impl"] == value["identity"]["storage_impl"]
                 and base["version"] == value["version"],
                 "recorded base and view share Storage and observed Version")
            seen.add(identifier)
            previous = base
        need(previous["identity"]["base_tensor_impl"] is None, "complete base chain ends at its actual root")

    def state(value, recipe):
        need(set(value) == {"source", "destination", "source_bases", "destination_bases",
                           "external_source_hex", "external_destination_hex", "relationships"},
             "complete source, destination, retained bases and external bytes")
        source, destination = value["source"], value["destination"]
        tensor(source, source)
        tensor(destination, source)
        chain(source, value["source_bases"], source)
        chain(destination, value["destination_bases"], source)
        named = [source, destination] + value["source_bases"] + value["destination_bases"]
        for first in named:
            for second in named:
                fm, sm = first["identity"], second["identity"]
                if fm["tensor_impl"] == sm["tensor_impl"]:
                    need(first == second, "every recorded occurrence of the same actual Tensor agrees")
                if fm["storage_impl"] == sm["storage_impl"]:
                    need(first["physical_hex"] == second["physical_hex"]
                         and first["storage_bytes"] == second["storage_bytes"]
                         and fm["storage_data_ptr"] == sm["storage_data_ptr"],
                         "all actual aliases contain the identical complete physical Storage")
        relationships = value["relationships"]
        expected = dict(source_is_destination=source["identity"]["python_object"] == destination["identity"]["python_object"],
            shared_storage=source["identity"]["storage_impl"] == destination["identity"]["storage_impl"],
            shared_external=recipe["alias"] != "separate",
            source_base_is_destination=source["identity"]["base_tensor_impl"] == destination["identity"]["tensor_impl"],
            destination_base_is_source=destination["identity"]["base_tensor_impl"] == source["identity"]["tensor_impl"],
            equal_observed_version=source["version"] == destination["version"])
        need(set(relationships) == set(expected)
             and all(type(item) is bool for item in relationships.values()) and relationships == expected,
             "all observed object, Storage, base and Version relationships")
        for label, operand in (("source", "input"), ("destination", "destination")):
            raw = bytes.fromhex(value["external_" + label + "_hex"])
            need(len(raw) == len(bytes.fromhex(recipe[operand]["physical_hex"])),
                 "complete original external buffer retained after success or failure")
        if relationships["shared_external"]:
            need(value["external_source_hex"] == value["external_destination_hex"],
                 "both recorded aliases of the external byte buffer agree")

    for recipe, row in zip(recipes, rows):
        need(set(row) == {"id", "recipe", "recipe_sha256", "actual_torch_executed", "native_executed",
                         "before", "after", "outcome"}, "all complete actual write observation fields")
        need(row["id"] == recipe["id"] and row["recipe"] == recipe and row["recipe_sha256"] == digest(recipe),
             "entire fixed raw recipe and original order, including overlap diagnostics")
        need(row["actual_torch_executed"] is True and row["native_executed"] is False,
             "actual independent Torch write observation")
        before, after = row["before"], row["after"]
        state(before, recipe)
        state(after, recipe)
        for label, operand in (("source", "input"), ("destination", "destination")):
            original, final = before[label], after[label]
            need(all(original[key] == recipe[operand][key]
                     for key in ("dtype", "shape", "strides", "offset", "width", "physical_hex"))
                 and before["external_" + label + "_hex"] == recipe[operand]["physical_hex"],
                 "every initial raw operand, physical Storage and external buffer exactly matches its recipe")
            need(all(original["identity"][key] == final["identity"][key]
                     for key in ("python_object", "tensor_impl")),
                 "source and destination references still name the same actual Tensor objects")
            if original["identity"]["storage_impl"] == final["identity"]["storage_impl"]:
                need(after["external_" + label + "_hex"] == final["physical_hex"],
                     "all bytes of each retained original external Storage agree with the final actual Tensor")
        need(before["source"]["identity"]["is_view"] is recipe["source_retained_view"]
             and before["destination"]["identity"]["is_view"] is recipe["destination_retained_view"],
             "the actual original construction retains precisely the requested views")
        need(before["relationships"]["shared_storage"] == (recipe["alias"] != "separate")
             and before["relationships"]["source_is_destination"] == (recipe["alias"] == "same-object"),
             "original frozen object and Storage relationships are actually constructed")
        outcome = row["outcome"]
        need(outcome["status"] in ("success", "error"), "literal actual write result")
        counts[outcome["status"]] += 1
        need(isinstance(outcome["warnings"], list), "all actual warning records retained")
        for warning in outcome["warnings"]:
            need(set(warning) == {"category", "category_module", "message", "filename", "lineno"}
                 and all(isinstance(warning[key], str) for key in
                         ("category", "category_module", "message", "filename"))
                 and type(warning["lineno"]) is int and warning["lineno"] > 0,
                 "complete literal actual warning provenance")
        if outcome["status"] == "error":
            need(set(outcome) == {"status", "exception_type", "exception_module", "message", "warnings"}
                 and all(isinstance(outcome[key], str) for key in ("exception_type", "exception_module", "message")),
                 "complete literal actual exception without an invented return value")
            # Preserve and validate the actual after-state even if an error partially writes.
            continue
        need(set(outcome) == {"status", "result", "result_bases", "result_is_source", "result_is_destination", "warnings"},
             "complete actual return Tensor and object relationships")
        result = outcome["result"]
        tensor(result, after["source"])
        chain(result, outcome["result_bases"], after["source"])
        for label in ("source", "destination"):
            flag = outcome["result_is_" + label]
            need(type(flag) is bool and flag == (result["identity"]["python_object"] == after[label]["identity"]["python_object"]),
                 "actual returned Python object identity agrees with the complete snapshot")
            if flag:
                need(result == after[label] and outcome["result_bases"] == after[label + "_bases"],
                     "the actual returned alias has the same complete final Tensor and base chain")
    return counts
