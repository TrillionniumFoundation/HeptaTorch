def observe(torch, row):
    import struct
    parameter, external = custody.make_tensor(torch, row["input"])
    parameter.requires_grad_(True)
    need(parameter.is_leaf and parameter.requires_grad and parameter.grad_fn is None,
         "genuine actual leaf parameter")
    lr, momentum, dampening, weight_decay = [struct.unpack("<f", struct.pack("<I", value))[0]
                                           for value in row["configuration"][:4]]
    optimizer = torch.optim.SGD([parameter], lr=lr, momentum=momentum,
        dampening=dampening, weight_decay=weight_decay, nesterov=False,
        maximize=False, foreach=False, fused=False, differentiable=False)

    def state():
        value = optimizer.state.get(parameter)
        buffer = None if value is None else value.get("momentum_buffer")
        return dict(parameter=tensor_state(parameter, parameter),
            gradient=None if parameter.grad is None else tensor_state(parameter.grad, parameter),
            optimizer_state_exists=parameter in optimizer.state,
            optimizer_state_fields=None if value is None else sorted(value),
            momentum_buffer=None if buffer is None else tensor_state(buffer, parameter))

    initial = state()
    need(initial["gradient"] is None, "the actual parameter initially has no gradient")
    need(optimizer.step() is None, "actual initial all-None optimizer step returns None")
    initial_none = state()
    need(initial_none == initial, "initial no-gradient step leaves actual tensors and state unchanged")
    op = torch.tril if row["action"] == 1 else torch.triu
    attempts = []
    for index, seed_recipe in enumerate(row["seeds"]):
        before = state()
        need(before["gradient"] is None, "each new graph starts after actual set_to_none zero_grad")
        output = op(parameter, diagonal=row["diagonal"])
        seed, seed_external = custody.make_tensor(torch, seed_recipe)
        output_before, seed_before = tensor_state(output, parameter), tensor_state(seed, seed)
        output.backward(seed, retain_graph=False, create_graph=False)
        after_backward = state()
        need(after_backward["parameter"] == before["parameter"]
             and after_backward["gradient"] is not None,
             "actual backward generates a gradient and preserves the parameter")
        need(tensor_state(output, parameter) == output_before
             and tensor_state(seed, seed) == seed_before,
             "actual first-order backward preserves output and seed")
        step_return = optimizer.step()
        need(step_return is None, "actual owned SGD step returns None")
        after_step = state()
        need(after_step["gradient"] == after_backward["gradient"],
             "actual optimizer preserves the genuine gradient")
        optimizer.zero_grad(set_to_none=True)
        after_clear = state()
        need(after_clear["gradient"] is None, "actual optimizer clears the leaf binding to None")
        none_return = optimizer.step()
        after_none = state()
        need(none_return is None and after_none == after_clear,
             "actual all-None optimizer step leaves parameter and optimizer state unchanged")
        need(bytes(seed_external).hex() == seed_recipe["physical_hex"], "all original seed bytes unchanged")
        attempts.append(dict(index=index, status="success", input_before=before,
            output=output_before, seed=seed_before, after_backward=after_backward,
            step_returned_none=True, after_step=after_step, zero_grad_set_to_none=True,
            after_zero_grad=after_clear, none_step_returned_none=True, after_none_step=after_none))
    return dict(id=row["id"], recipe=row, recipe_sha256=fixtures.digest(row),
        actual_torch_executed=True, native_executed=False,
        input_before=initial["parameter"], input_after=state()["parameter"],
        external_input_after_hex=bytes(external).hex(),
        outcome=dict(status="success", initial=initial, initial_none=initial_none,
            initial_step_returned_none=True, backward=attempts, final=state(),
            optimizer_calls=9, parameter_updates=4, none_gradient_steps=5,
            manually_supplied_parameter_gradient=False))
