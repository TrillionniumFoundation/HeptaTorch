"""Actual public aten.slice_backward observations; no modeled output rewrite."""
import traceback
import weakref


def execute(torch, pin, fixtures, arguments, snapshot, sample, order):
    row = sample["input"]
    dtype = {0: torch.float32, 1: torch.bool, 2: torch.int64,
             4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[row["dtype"]]
    backing = bytearray.fromhex(row["physical_hex"])
    storage = torch.frombuffer(backing, dtype=dtype) if backing else torch.empty(0, dtype=dtype)
    values = {"source": torch.as_strided(storage, row["shape"], row["strides"], row["offset"]).detach()}
    del storage
    weak = {"source": weakref.ref(values["source"])}
    observations, errors = [], []
    operator = torch.ops.aten.slice_backward.default
    pin.need(str(operator._schema) == arguments.OPERATOR_SCHEMA, "exact public ATen operator declaration")

    def snapshots():
        return {name: snapshot(value, pin) for name, value in values.items()}

    def capture(stage):
        observations.append(dict(stage=stage, snapshots=snapshots(),
            identities={name: dict(python_object=id(value),
                                   storage_data_ptr=int(value.untyped_storage().data_ptr()),
                                   storage_bytes=int(value.untyped_storage().nbytes()))
                        for name, value in values.items()}))

    try:
        capture("source-created")
        values["output"] = operator(values["source"], sample["input_sizes"], sample["dim"], sample["start"], sample["end"], sample["step"])
        weak["output"] = weakref.ref(values["output"])
        capture("copied")
        with torch.no_grad():
            values["source"].fill_(0)
        capture("source-mutated")
        with torch.no_grad():
            values["output"].fill_(0)
        capture("output-mutated")
        for test in arguments.recipes(sample):
            before = fixtures.digest(snapshots())
            args = test["arguments"]
            try:
                unexpected = operator(values["source"], args["input_sizes"], args["dim"], args["start"], args["end"], args["step"])
                error_row = dict(input=test, status="returned", snapshot=snapshot(unexpected, pin))
                del unexpected
            except Exception as error:
                error_row = dict(input=test, status="error", exception_type=type(error).__name__, message=str(error))
            after = fixtures.digest(snapshots())
            error_row.update(live_before_sha256=before, live_after_sha256=after, live_tensors_unchanged=before == after)
            errors.append(error_row)
        first, last = ("source", "output") if order == "source_then_output" else ("output", "source")
        del values[first]
        released_first = weak[first]() is None
        capture("survivor")
        del values[last]
        return dict(input=sample, input_sha256=fixtures.digest(sample), release_order=order,
                    observations=observations, errors=errors, status="captured",
                    operator_schema=str(operator._schema),
                    first_public_object_released=released_first,
                    all_public_objects_released=all(ref() is None for ref in weak.values()),
                    snapshots=sum(len(x["snapshots"]) for x in observations),
                    fields=sum(len(x["snapshots"]) * 17 for x in observations))
    except Exception as error:
        return dict(input=sample, input_sha256=fixtures.digest(sample), release_order=order,
                    observations=observations, errors=errors, status="exception",
                    operator_schema=str(operator._schema), exception_type=type(error).__name__,
                    message=str(error), traceback=traceback.format_exc(),
                    snapshots=sum(len(x["snapshots"]) for x in observations),
                    fields=sum(len(x["snapshots"]) * 17 for x in observations))
