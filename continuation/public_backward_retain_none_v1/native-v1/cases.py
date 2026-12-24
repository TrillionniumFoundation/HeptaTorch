"""Fixed finite public backward lifecycle plan; contains no derivative implementation."""
import math
import struct

SCHEMA = "heptatorch.public-backward-retain-none.lifecycle-cases.v1"
DTYPES = (("float32", 0, 4, "f"), ("float64", 4, 8, "d"))
SPECS = (
    ("implicit-default", "scalar-square", (("backward", "default", "success"),)),
    ("implicit-False", "scalar-square", (("backward", "False", "success"),)),
    ("implicit-None", "scalar-square", (("backward", "None", "success"),)),
    ("explicit-default", "vector-square", (("backward", "default", "success"),)),
    ("explicit-False", "vector-square", (("backward", "False", "success"),)),
    ("explicit-None", "vector-square", (("backward", "None", "success"),)),
    ("retain-then-default", "scalar-square",
     (("backward", "True", "success"), ("backward", "default", "success"),
      ("backward", "default", "released-graph-error"))),
    ("retain-then-None", "scalar-square",
     (("backward", "True", "success"), ("backward", "None", "success"),
      ("backward", "None", "released-graph-error"))),
    ("repeat-with-retain", "scalar-square",
     (("backward", "True", "success"), ("backward", "True", "success"),
      ("backward", "None", "success"), ("backward", "None", "released-graph-error"))),
    ("non-retained-repeat", "scalar-square",
     (("backward", "None", "success"), ("backward", "None", "released-graph-error"))),
    ("grad-reset-then-backward", "scalar-square",
     (("backward", "True", "success"), ("reset-grad", "x", "success"),
      ("backward", "None", "success"))),
    ("saved-version-default", "scalar-square",
     (("mutate-no-grad", "x", "success"), ("backward", "default", "saved-version-error"))),
    ("saved-version-None", "scalar-square",
     (("mutate-no-grad", "x", "success"), ("backward", "None", "saved-version-error"))),
    ("shared-leaf-add-mul", "add-mul", (("backward", "None", "success"),)),
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def case_plan():
    rows = []
    for name, code, width, fmt in DTYPES:
        for label, graph, steps in SPECS:
            values = (1.0, -2.0, 3.0) if graph == "vector-square" else (2.0,)
            shape = [3] if graph == "vector-square" else []
            row = dict(id=name + "/" + label, dtype=name, dtype_code=code, width=width,
                       graph=graph, x=dict(shape=shape,
                       logical_hex=struct.pack("<" + str(len(values)) + fmt, *values).hex(),
                       requires_grad=True),
                       steps=[dict(kind=k, argument=a, expected=e) for k, a, e in steps])
            row["z"] = (dict(shape=[], logical_hex=struct.pack("<" + fmt, 3.0).hex(),
                             requires_grad=True) if graph == "add-mul" else None)
            row["seed"] = (dict(shape=[3], logical_hex=struct.pack("<3" + fmt, 1.0, -2.0, 0.5).hex(),
                                requires_grad=False) if graph == "vector-square" else None)
            row["mutation_value"] = 3 if label.startswith("saved-version-") else None
            rows.append(row)
    need(len(rows) == 28 and len({row["id"] for row in rows}) == 28, "complete28 original lifecycle cases")
    attempts = [step for row in rows for step in row["steps"] if step["kind"] == "backward"]
    need(len(attempts) == 46 and sum(s["expected"] == "success" for s in attempts) == 34
         and sum(s["expected"] == "released-graph-error" for s in attempts) == 8
         and sum(s["expected"] == "saved-version-error" for s in attempts) == 4,
         "complete46 actual backward attempts:34 success/8 released/4 version")
    need(sum(s["argument"] == "None" for s in attempts) == 22, "all22 actual None backward attempts")
    return rows


def metadata_contract(value):
    names = {"dtype", "width", "shape", "strides", "offset", "storage_bytes", "numel",
             "logical_hex", "physical_hex", "requires_grad", "is_leaf", "version"}
    need(type(value) is dict and set(value) == names, "complete12 public Tensor snapshot fields")
    need(type(value["dtype"]) is int and value["dtype"] in (0, 4)
         and type(value["width"]) is int and value["width"] == (4 if value["dtype"] == 0 else 8),
         "exact F32/F64 word width")
    need(type(value["shape"]) is list and type(value["strides"]) is list
         and len(value["shape"]) == len(value["strides"]) <= 1
         and all(type(x) is int and 0 <= x < 1 << 63 for x in value["shape"] + value["strides"]),
         "finite scalar/vector shape and strides")
    need(all(type(value[k]) is int and 0 <= value[k] < 1 << 64
             for k in ("offset", "storage_bytes", "numel", "version"))
         and type(value["requires_grad"]) is bool and type(value["is_leaf"]) is bool,
         "strict current data/version/gradient metadata types")
    need(type(value["logical_hex"]) is str and type(value["physical_hex"]) is str
         and bytes.fromhex(value["logical_hex"]).hex() == value["logical_hex"]
         and bytes.fromhex(value["physical_hex"]).hex() == value["physical_hex"]
         and len(bytes.fromhex(value["logical_hex"])) == value["numel"] * value["width"]
         and len(bytes.fromhex(value["physical_hex"])) == value["storage_bytes"]
         and math.prod(value["shape"]) == value["numel"],
         "all logical and physical original bytes retained")


def raw_error(error):
    value = dict(type=type(error).__name__, module=type(error).__module__, message=str(error))
    if hasattr(error, "status"):
        status = error.status
        need(type(status) is int, "actual native error status remains exact integer")
        value["native_status"] = status
    return value


def execute_case(api, case):
    """Both adapters execute these operations through their actual public Tensor APIs."""
    record = dict(case=case, status="ENTERED", snapshots={}, steps=[], original_errors=[])
    api.partial_case = record
    x = api.tensor(case["x"], case["dtype"], "x")
    z = api.tensor(case["z"], case["dtype"], "z") if case["z"] is not None else None
    if z is None:
        y = api.multiply(x, x, "square")
    else:
        product = api.multiply(x, z, "product")
        y = api.add(product, x, "shared-add")
    seed = api.tensor(case["seed"], case["dtype"], "seed") if case["seed"] is not None else None
    tensors = {"x": x, "y": y}
    if z is not None:
        tensors["z"] = z
    if seed is not None:
        tensors["seed"] = seed
    record["snapshots"]["after-forward"] = {
        name: api.snapshot(value, "forward-" + name) for name, value in tensors.items()}
    leaves = {"x": x}
    if z is not None:
        leaves["z"] = z
    previous_grad = {}
    for ordinal, step in enumerate(case["steps"]):
        label = "step-" + str(ordinal)
        event = dict(ordinal=ordinal, request=step)
        record["steps"].append(event)
        if step["kind"] == "mutate-no-grad":
            result = api.mutate_no_grad(x, case["mutation_value"], label)
            need(result is x, "public in-place mutation returns the same Tensor")
            event["outcome"] = "success"
            event["leaf"] = api.snapshot(x, label + "-mutated-x")
        elif step["kind"] == "reset-grad":
            old = previous_grad.get("x")
            need(old is not None, "actual first gradient exists before reset")
            api.reset_grad(x, label)
            missing = api.gradient(x, label + "-reset-read")
            need(missing is None, "actual public grad=None clears the binding")
            event["outcome"] = "success"
            event["old_public_gradient"] = api.snapshot(old, label + "-old-held-gradient")
            event["binding_cleared"] = True
        else:
            need(step["kind"] == "backward", "only declared actual public backward operation")
            try:
                result = api.backward(y, seed, step["argument"], label)
            except RuntimeError as error:
                event["outcome"] = "RuntimeError"
                record["original_errors"].append(dict(step=ordinal, **raw_error(error)))
                need(step["expected"] in ("released-graph-error", "saved-version-error"),
                     "unexpected actual backward RuntimeError")
                api.validate_expected_error(error, step["expected"])
            else:
                need(result is None and step["expected"] == "success",
                     "expected exact successful public backward return")
                event["outcome"] = "success"
            grads, relations = {}, {}
            for name, leaf in leaves.items():
                current = api.gradient(leaf, label + "-grad-" + name)
                old = previous_grad.get(name)
                relations[name] = ("missing" if current is None else
                                   "first" if old is None else "same" if current is old else "new")
                grads[name] = None if current is None else api.snapshot(current, label + "-value-" + name)
                if current is not None:
                    previous_grad[name] = current
            event["gradients"] = grads
            event["gradient_public_identity_relationship"] = relations
            event["leaves"] = {name: api.snapshot(value, label + "-leaf-" + name)
                               for name, value in leaves.items()}
    record["status"] = "PASS_ACTUAL_PUBLIC_BACKWARD_CASE"
    for value in record["snapshots"]["after-forward"].values():
        metadata_contract(value)
    for event in record["steps"]:
        if "leaf" in event:
            metadata_contract(event["leaf"])
        if "old_public_gradient" in event:
            metadata_contract(event["old_public_gradient"])
        for value in event.get("gradients", {}).values():
            if value is not None:
                metadata_contract(value)
        for value in event.get("leaves", {}).values():
            metadata_contract(value)
    return record


def comparable(record):
    need(record["status"] == "PASS_ACTUAL_PUBLIC_BACKWARD_CASE", "complete actual public case")
    return {name: record[name] for name in ("case", "status", "snapshots", "steps")}


def validate_case(record, case):
    need(type(record) is dict and set(record) == {
        "case", "status", "snapshots", "steps", "original_errors"},
        "whole fixed lifecycle case record")
    need(record["case"] == case and record["status"] == "PASS_ACTUAL_PUBLIC_BACKWARD_CASE"
         and len(record["steps"]) == len(case["steps"]), "whole original case identity and chronology")
    need(list(record["snapshots"]) == ["after-forward"], "complete initial snapshot stage")
    names = {"x", "y"} | ({"z"} if case["z"] is not None else set()) | (
            {"seed"} if case["seed"] is not None else set())
    need(set(record["snapshots"]["after-forward"]) == names, "all actual initial tensors")
    errors = []
    for ordinal, (wanted, event) in enumerate(zip(case["steps"], record["steps"])):
        need(event["ordinal"] == ordinal and event["request"] == wanted,
             "every actual operation has its original planned identity")
        if wanted["kind"] == "backward":
            need(event["outcome"] == ("success" if wanted["expected"] == "success" else "RuntimeError")
                 and set(event) == {"ordinal", "request", "outcome", "gradients",
                    "gradient_public_identity_relationship", "leaves"},
                 "whole actual backward success/refusal object")
            leaf_names = {"x"} | ({"z"} if case["z"] is not None else set())
            need(set(event["gradients"]) == set(event["gradient_public_identity_relationship"])
                 == set(event["leaves"]) == leaf_names, "all leaf gradients and identity relationships")
            if wanted["expected"] != "success":
                errors.append(ordinal)
        elif wanted["kind"] == "mutate-no-grad":
            need(set(event) == {"ordinal", "request", "outcome", "leaf"}
                 and event["outcome"] == "success", "whole actual in-place mutation")
        else:
            need(wanted["kind"] == "reset-grad"
                 and set(event) == {"ordinal", "request", "outcome", "old_public_gradient", "binding_cleared"}
                 and event["outcome"] == "success" and event["binding_cleared"] is True,
                 "whole actual public gradient reset and held old gradient")
        for value in list(event.get("gradients", {}).values()) + list(event.get("leaves", {}).values()):
            if value is not None:
                metadata_contract(value)
        for field in ("leaf", "old_public_gradient"):
            if field in event:
                metadata_contract(event[field])
    need([row["step"] for row in record["original_errors"]] == errors,
         "every actual expected failure retains its original complete error")
    for row in record["original_errors"]:
        need(type(row["type"]) is str and type(row["module"]) is str and type(row["message"]) is str
             and set(row) in ({"step", "type", "module", "message"},
                              {"step", "type", "module", "message", "native_status"}),
             "complete original error type/message/status without fabricated equivalence")
    for value in record["snapshots"]["after-forward"].values():
        metadata_contract(value)
    return comparable(record)
