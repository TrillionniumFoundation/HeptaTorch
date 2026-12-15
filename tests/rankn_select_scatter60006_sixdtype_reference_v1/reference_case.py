"""Actual public aten.select_scatter lifecycles; outputs and aliases are never modeled."""
import traceback
import weakref


def execute(torch, pin, fixtures, arguments, snapshot, sample, order, control=False):
    values, weak = {}, {}
    observations, errors, releases = [], [], []
    control_observation = None
    operator = torch.ops.aten.select_scatter.default
    pin.need(str(operator._schema) == arguments.OPERATOR_SCHEMA, "exact public ATen declaration")

    def tensor(row):
        dtype = {0: torch.float32, 1: torch.bool, 2: torch.int64,
                 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[row["dtype"]]
        raw = bytearray.fromhex(row["physical_hex"])
        storage = torch.frombuffer(raw, dtype=dtype) if raw else torch.empty(0, dtype=dtype)
        # detach makes the declared independent input a public non-view root.
        # It does not rewrite bytes, strides, offsets, dtype or Version.
        return torch.as_strided(storage, row["shape"], row["strides"], row["offset"]).detach()

    def snapshots():
        return {name: snapshot(value, pin) for name, value in values.items()}

    def state():
        # Hold every actual public Storage wrapper simultaneously. Object identity
        # distinguishes empty shared Storage even when every data_ptr is zero.
        storages = {name: value.untyped_storage() for name, value in values.items()}
        identities = {name: dict(python_object=id(value), storage_object=id(storages[name]),
                                 storage_data_ptr=int(storages[name].data_ptr()),
                                 storage_bytes=int(storages[name].nbytes()))
                      for name, value in values.items()}
        relations = [dict(left=left, right=right, same_tensor=a is b,
                          same_storage=storages[left] is storages[right],
                          left_version=a._version, right_version=b._version)
                     for left, a in values.items() for right, b in values.items() if left != right]
        return dict(snapshots=snapshots(), identities=identities, relations=relations)

    def capture(stage):
        observations.append(dict(stage=stage, **state()))

    def call_arguments(test):
        # Keep the pre-call public wrappers alive across the comparison. A changed
        # input Storage then has a different identity; ordinary wrapper garbage
        # collection cannot masquerade as a tensor mutation.
        storage_guard = {name: value.untyped_storage() for name, value in values.items()}
        before = state()
        args = test["arguments"]
        try:
            returned = operator(values["base"], values[args["src_role"]], args["dim"], args["index"])
        except Exception as error:
            observed = dict(input=test, status="error", exception_type=type(error).__name__,
                            message=str(error), traceback=traceback.format_exc())
        else:
            output_weak = weakref.ref(returned)
            # This result is observational only for candidate-domain controls.
            # Record all17 fields and all directed relations before releasing it.
            values["observed_control_output"] = returned
            actual = state()
            observed = dict(input=test, status="returned", snapshot=snapshot(returned, pin),
                            returned_state=actual)
            del values["observed_control_output"], returned
            observed["returned_public_object_released"] = output_weak() is None
        after = state()
        observed.update(live_before=before, live_after=after,
                        live_before_sha256=fixtures.digest(before), live_after_sha256=fixtures.digest(after),
                        live_tensors_unchanged=before == after)
        del storage_guard
        return observed

    def result(status, **extra):
        return dict(input=sample, input_sha256=fixtures.digest(sample), release_order=order,
                    control=control, observations=observations, errors=errors, releases=releases,
                    control_observation=control_observation, status=status,
                    operator_schema=str(operator._schema),
                    snapshots=sum(len(x["snapshots"]) for x in observations),
                    fields=sum(len(x["snapshots"]) * 17 for x in observations),
                    relations=sum(len(x["relations"]) for x in observations),
                    relation_values=sum(len(x["relations"]) * 4 for x in observations), **extra)

    try:
        pin.need(order in (fixtures.CONTROL_RELEASE_ORDERS if control else fixtures.RELEASE_ORDERS),
                 "entire original release order")
        values["base"] = tensor(sample["base"])
        weak["base"] = weakref.ref(values["base"])
        capture("base-created")
        if sample["src_kind"] == "shared_select":
            values["src"] = values["base"].select(sample["dim"], sample["source_index"])
        else:
            pin.need(sample["src_kind"] == "independent", "original source construction")
            values["src"] = tensor(sample["src"])
        weak["src"] = weakref.ref(values["src"])
        capture("inputs-created")
        if control:
            control_observation = call_arguments(arguments.control(sample))
        else:
            values["output"] = operator(values["base"], values["src"], sample["dim"], sample["index"])
            weak["output"] = weakref.ref(values["output"])
            capture("scattered")
            with torch.no_grad():
                values["src"].fill_(0)
            capture("source-mutated")
            with torch.no_grad():
                values["output"].fill_(0)
            capture("output-mutated")
            for test in arguments.recipes(fixtures, sample):
                errors.append(call_arguments(test))
        for role in order.split("_"):
            del values[role]
            releases.append(dict(role=role, live_public_roles=list(values),
                                 weakref_alive={name: ref() is not None for name, ref in weak.items()}))
            if values:
                capture("survivors-after-" + role)
        return result("captured", all_public_objects_released=all(ref() is None for ref in weak.values()),
                      intermediate_python_wrapper_retention_is_observed_not_native_handle_equivalence=True)
    except Exception as error:
        return result("exception", exception_type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc(), live_public_roles=list(values))
