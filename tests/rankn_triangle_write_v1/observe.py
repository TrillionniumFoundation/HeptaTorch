def observe(torch, row):
    import warnings

    source, source_external = custody.make_tensor(torch, row["input"])
    if row["source_retained_view"]:
        source = source.expand(tuple(-1 for _ in row["input"]["shape"]))
    alias = row["alias"]
    if alias == "separate":
        destination, destination_external = custody.make_tensor(torch, row["destination"])
        if row["destination_retained_view"]:
            destination = destination.expand(tuple(-1 for _ in row["destination"]["shape"]))
    else:
        destination_external = source_external
        if alias == "same-object":
            destination = source
        elif alias == "identity-view":
            destination = source.expand(tuple(-1 for _ in row["input"]["shape"]))
        elif alias in ("partial-alias", "transpose-alias"):
            operand = row["destination"]
            destination = source.as_strided(operand["shape"], operand["strides"], operand["offset"])
        else:
            raise ValueError("one explicitly frozen actual Storage relationship")

    def tensor(value):
        result = custody.snapshot(value, row["input"]["dtype"], source)
        result["identity"] = custody.identity(value, source)
        result["identity"].update(is_leaf=value.is_leaf, python_object=id(value),
            base_tensor_impl=None if value._base is None else int(value._base._cdata))
        return result

    def bases(value):
        chain, seen = [], {int(value._cdata)}
        base = value._base
        while base is not None:
            identifier = int(base._cdata)
            need(identifier not in seen and len(chain) < 128, "finite observed actual base chain")
            seen.add(identifier)
            chain.append(tensor(base))
            base = base._base
        return chain

    def state():
        return dict(source=tensor(source), destination=tensor(destination),
            source_bases=bases(source), destination_bases=bases(destination),
            external_source_hex=bytes(source_external).hex(),
            external_destination_hex=bytes(destination_external).hex(),
            relationships=dict(source_is_destination=source is destination,
                shared_storage=source.untyped_storage()._cdata == destination.untyped_storage()._cdata,
                shared_external=source_external is destination_external,
                source_base_is_destination=source._base is destination,
                destination_base_is_source=destination._base is source,
                equal_observed_version=source._version == destination._version))

    before = state()
    outcome = {}
    with warnings.catch_warnings(record=True) as actual_warnings:
        warnings.simplefilter("always")
        try:
            if row["mode"] == "out":
                operation = torch.tril if row["action"] == 1 else torch.triu
                result = operation(source, diagonal=row["diagonal"], out=destination)
            else:
                operation = source.tril_ if row["action"] == 1 else source.triu_
                result = operation(diagonal=row["diagonal"])
        except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as exc:
            outcome.update(status="error", exception_type=type(exc).__name__,
                exception_module=type(exc).__module__, message=str(exc))
        else:
            outcome.update(status="success", result=tensor(result), result_bases=bases(result),
                result_is_source=result is source, result_is_destination=result is destination)
    outcome["warnings"] = [dict(category=warning.category.__name__,
        category_module=warning.category.__module__, message=str(warning.message),
        filename=warning.filename, lineno=warning.lineno) for warning in actual_warnings]
    return dict(id=row["id"], recipe=row, recipe_sha256=fixtures.digest(row),
        actual_torch_executed=True, native_executed=False,
        before=before, after=state(), outcome=outcome)
