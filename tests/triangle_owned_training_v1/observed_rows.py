def validate_rows(rows, recipes, validate_snapshot, digest, need):
    counts = dict(success=0, error=0, backward_success=0, backward_error=0)

    def tensor(value):
        validate_snapshot(value)
        need(value["dtype"] == 0 and value["width"] == 4, "complete actual F32 training snapshot")
        meta = value["identity"]
        need(all(type(meta[key]) is int and meta[key] > 0 for key in ("tensor_impl", "storage_impl")),
             "actual Tensor and Storage implementation identities")
        need(all(type(meta[key]) is bool for key in ("is_leaf", "is_view", "base_is_input", "requires_grad"))
             and meta["version"] == value["version"], "complete observed Tensor identity and Version")
        need(meta["grad_fn"] is None or isinstance(meta["grad_fn"], str), "actual gradient function identity")

    def state(value):
        need(set(value) == {"parameter", "gradient", "optimizer_state_exists", "optimizer_state_fields", "momentum_buffer"},
             "complete observed optimizer/parameter/gradient state")
        tensor(value["parameter"])
        meta = value["parameter"]["identity"]
        need(meta["is_leaf"] and meta["requires_grad"] and meta["grad_fn"] is None,
             "actual parameter remains a trainable leaf")
        for key in ("gradient", "momentum_buffer"):
            if value[key] is not None:
                tensor(value[key])
                need(value[key]["shape"] == value["parameter"]["shape"]
                     and not value[key]["identity"]["requires_grad"]
                     and value[key]["identity"]["grad_fn"] is None,
                     "observed first-order gradient or optimizer buffer")
        need(type(value["optimizer_state_exists"]) is bool, "observed optimizer state presence")
        fields = value["optimizer_state_fields"]
        if value["optimizer_state_exists"]:
            need(isinstance(fields, list) and fields == sorted(set(fields))
                 and set(fields) <= {"momentum_buffer"}, "literal actual SGD state fields")
            need(("momentum_buffer" in fields) == (value["momentum_buffer"] is not None),
                 "actual state field and buffer agree")
        else:
            need(fields is None and value["momentum_buffer"] is None, "absent actual optimizer state")

    for recipe, row in zip(recipes, rows):
        need(row["id"] == recipe["id"] and row["recipe"] == recipe and row["recipe_sha256"] == digest(recipe),
             "entire actual training recipe and original order")
        need(row["actual_torch_executed"] is True and row["native_executed"] is False,
             "actual independent Torch training observation")
        outcome = row["outcome"]
        need(outcome["status"] == "success" and outcome["manually_supplied_parameter_gradient"] is False,
             "complete successful trajectory with actual backward-generated gradients")
        counts["success"] += 1
        initial = outcome["initial"]
        state(initial)
        need(initial["gradient"] is None and initial == outcome["initial_none"]
             and outcome["initial_step_returned_none"] is True, "complete initial no-gradient optimizer step")
        tensor(row["input_before"])
        need(row["input_before"] == initial["parameter"]
             and all(row["input_before"][key] == recipe["input"][key]
                     for key in ("dtype", "shape", "strides", "offset", "width", "physical_hex")),
             "actual leaf matches every complete raw input recipe field")
        steps = outcome["backward"]
        need(len(steps) == len(recipe["seeds"]) == 4, "all four complete real training steps")
        previous = outcome["initial_none"]
        for index, (step, seed_recipe) in enumerate(zip(steps, recipe["seeds"])):
            need(step["index"] == index and step["status"] == "success", "actual ordered backward success")
            counts["backward_success"] += 1
            for key in ("input_before", "after_backward", "after_step", "after_zero_grad", "after_none_step"):
                state(step[key])
            need(step["input_before"] == previous and previous["gradient"] is None,
                 "continuous actual multi-step trajectory without a supplied gradient")
            tensor(step["output"])
            tensor(step["seed"])
            need(step["output"]["shape"] == previous["parameter"]["shape"]
                 and not step["output"]["shares_storage"]
                 and step["output"]["identity"]["requires_grad"]
                 and step["output"]["identity"]["grad_fn"] is not None,
                 "actual independent triangular graph output")
            need(all(step["seed"][key] == seed_recipe[key]
                     for key in ("dtype", "shape", "strides", "offset", "width", "physical_hex"))
                 and not step["seed"]["identity"]["requires_grad"], "complete raw actual first-order seed")
            need(step["after_backward"]["parameter"] == previous["parameter"]
                 and step["after_backward"]["gradient"] is not None, "actual backward-generated leaf gradient")
            need(step["after_step"]["gradient"] == step["after_backward"]["gradient"]
                 and step["step_returned_none"] is True, "actual optimizer result and unchanged genuine gradient")
            cleared = step["after_zero_grad"]
            need(cleared["gradient"] is None and step["zero_grad_set_to_none"] is True
                 and all(cleared[key] == step["after_step"][key] for key in cleared if key != "gradient"),
                 "actual zero_grad clears only the leaf gradient binding")
            need(step["none_step_returned_none"] is True and step["after_none_step"] == cleared,
                 "actual no-gradient step preserves all remaining state")
            previous = step["after_none_step"]
        need(outcome["final"] == previous and row["input_after"] == previous["parameter"]
             and row["external_input_after_hex"] == previous["parameter"]["physical_hex"],
             "complete final parameter and original external Storage bytes")
        need(outcome["optimizer_calls"] == 9 and outcome["parameter_updates"] == 4
             and outcome["none_gradient_steps"] == 5, "complete actual training call counts")
    return counts
