"""Finite actual F32 backward(inputs) lifecycle plan; no derivative implementation."""
import math
import struct

SCHEMA = "heptatorch.public-backward-inputs.lifecycle-cases.v1"
CASE_COUNT = 35
BACKWARD_ATTEMPTS = 48

def need(ok, message):
    if not ok:
        raise ValueError(message)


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


def case_plan():
    def step(targets, form="tuple", retain="default", expected="success"):
        return dict(kind="backward-inputs", targets=list(targets), form=form,
                    retain=retain, expected=expected)
    def row(label, graph="square", shape=(), targets=("x",), form="tuple", steps=None):
        values = (1.0, -2.0, 3.0) if shape else (2.0,)
        desc = lambda words, grad: dict(shape=list(shape),
            logical_hex=struct.pack("<" + str(len(words)) + "f", *words).hex(),
            requires_grad=grad)
        return dict(id="float32/" + label, dtype="float32", dtype_code=0, width=4,
            graph=graph, x=desc(values, True),
            z=desc((3.0, 4.0, -1.0) if shape else (3.0,), True),
            u=desc((7.0, 8.0, 9.0) if shape else (7.0,), True),
            seed=(desc((1.0, -2.0, 0.5), False) if shape else None),
            initial_gradient=desc((5.0, 6.0, 7.0) if shape else (5.0,), False),
            steps=steps if steps is not None else [step(targets, form)])
    def invalid_target_row(label, targets):
        value = row(label, "add-mul", steps=[
            step(targets, expected="requires-grad-error"), step(("x",))])
        value["z"]["requires_grad"] = False
        return value
    rows = [
        row("leaf-output-implicit", "leaf", targets=("x",), form="tensor"),
        row("leaf-output-explicit-vector", "leaf", (3,)),
        row("square-implicit-Tensor", form="tensor"),
        row("square-explicit-list", shape=(3,), form="list"),
        row("add-mul-first-only", "add-mul", targets=("x",)),
        row("add-mul-second-only", "add-mul", targets=("z",)),
        row("add-mul-both", "add-mul", targets=("x", "z")),
        row("add-mul-reversed", "add-mul", targets=("z", "x"), form="list"),
        row("duplicate-leaf", targets=("x", "x")),
        row("unused-leaf", targets=("u",)),
        row("used-and-unused", targets=("x", "u")),
        row("unused-and-used", targets=("u", "x")),
        row("selected-nonleaf", "add-mul", targets=("p",), form="tensor"),
        row("selected-output", "add-mul", targets=("y",)),
        row("selected-nonleaf-and-leaf", "add-mul", targets=("p", "x")),
        row("selected-output-and-leaf", "add-mul", targets=("y", "z")),
        row("duplicate-nonleaf", "add-mul", targets=("p", "p")),
        row("dict-values", "add-mul", targets=("x", "z"), form="dict"),
        row("generator", "add-mul", targets=("x", "z"), form="generator"),
        row("leaf-accumulate-and-release", steps=[
            step(("x",), retain="True"), step(("x",), retain="True"),
            step(("x",), retain="None"), step(("x",), retain="None", expected="released-graph-error")]),
        row("nonleaf-accumulate-and-release", "add-mul", steps=[
            step(("p",), retain="True"), step(("p",), retain="None"),
            step(("p",), retain="None", expected="oracle-selected-node-lifecycle")]),
        row("output-accumulate-and-release", "add-mul", steps=[
            step(("y",), retain="True"), step(("y",), retain="None"),
            step(("y",), retain="None", expected="oracle-selected-node-lifecycle")]),
        row("selected-leaf-reset", steps=[
            step(("x",), retain="True"), dict(kind="reset-grad", target="x"),
            step(("x",), retain="None")]),
        row("selected-nonleaf-reset", "add-mul", steps=[
            step(("p",), retain="True"), dict(kind="reset-grad", target="p"),
            step(("p",), retain="None")]),
        row("preexisting-selected-gradient", steps=[
            dict(kind="assign-grad", target="x"), step(("x",))]),
        row("preexisting-unused-gradient", steps=[
            dict(kind="assign-grad", target="u"), step(("u",))]),
        row("pre-retained-unselected-intermediate", "add-mul", steps=[
            dict(kind="retain-grad", target="p"), step(("x",))]),
        row("Saved-leaf-version", steps=[
            dict(kind="mutate-no-grad", target="x"), step(("x",), expected="saved-version-error")]),
        row("Saved-selected-nonleaf", "add-mul", steps=[
            dict(kind="mutate-no-grad", target="x"),
            step(("p",), expected="oracle-selected-node-version")]),
        row("Saved-below-selected-output", "add-mul", steps=[
            dict(kind="mutate-no-grad", target="x"),
            step(("y",), expected="oracle-selected-node-version")]),
        row("two-branches-partial-Saved", "two-squares", steps=[
            dict(kind="mutate-no-grad", target="x"),
            step(("x", "z"), expected="saved-version-error")]),
        row("unused-after-release", steps=[
            step(("x",), retain="None"), step(("u",), retain="None")]),
        invalid_target_row("nonleaf-then-requires-grad-false", ("p", "z")),
        invalid_target_row("requires-grad-false-then-nonleaf", ("z", "p")),
        row("unused-nonleaf-then-reachable", "add-mul-unused-nonleaf", steps=[
            step(("v",)), step(("x",))]),
    ]
    need(len(rows) == CASE_COUNT and len({r["id"] for r in rows}) == CASE_COUNT,
         "all35 finite selected-input lifecycle rows")
    attempts = [s for r in rows for s in r["steps"] if s["kind"] == "backward-inputs"]
    need(len(attempts) == BACKWARD_ATTEMPTS, "all48 actual targeted public backward attempts")
    need(all(1 <= len(s["targets"]) <= 2 and s["form"] in
             ("tensor", "tuple", "list", "dict", "generator") for s in attempts),
         "explicit complete supported selected-input forms and cardinality")
    return rows


def selected_argument(tensors, names, form):
    values = tuple(tensors[name] for name in names)
    if form == "tensor":
        need(len(values) == 1, "one Tensor input")
        return values[0]
    if form == "tuple":
        return values
    if form == "list":
        return list(values)
    if form == "dict":
        return {str(index): value for index, value in enumerate(values)}
    need(form == "generator", "declared finite public inputs container")
    return (value for value in values)

def execute_case(api, case):
    record = dict(case=case, status="ENTERED", snapshots={}, steps=[],
                  original_errors=[], original_warnings=[])
    api.partial_case = record
    tensors = {name: api.tensor(case[name], case["dtype"], name) for name in ("x", "z", "u")}
    if case["graph"] == "leaf":
        output = tensors["x"]
    elif case["graph"] == "square":
        tensors["y"] = api.multiply(tensors["x"], tensors["x"], "square")
        output = tensors["y"]
    elif case["graph"] in ("add-mul", "add-mul-unused-nonleaf"):
        tensors["p"] = api.multiply(tensors["x"], tensors["z"], "product")
        tensors["y"] = api.add(tensors["p"], tensors["x"], "add")
        output = tensors["y"]
        if case["graph"] == "add-mul-unused-nonleaf":
            tensors["v"] = api.multiply(tensors["u"], tensors["u"], "unused-square")
    else:
        need(case["graph"] == "two-squares", "finite declared real graph")
        tensors["p"] = api.multiply(tensors["x"], tensors["x"], "first-square")
        tensors["q"] = api.multiply(tensors["z"], tensors["z"], "second-square")
        tensors["y"] = api.add(tensors["p"], tensors["q"], "join")
        output = tensors["y"]
    seed = api.tensor(case["seed"], case["dtype"], "seed") if case["seed"] is not None else None
    record["snapshots"]["after-forward"] = {
        name: api.snapshot(value, "forward-" + name) for name, value in tensors.items()}
    record["snapshots"]["retains-after-forward"] = {
        name: api.retains(value, "forward-retains-" + name) for name, value in tensors.items()}
    previous_grad = {}

    def observe(event, label):
        grads, relations, flags = {}, {}, {}
        for name, value in tensors.items():
            flags[name] = api.retains(value, label + "-retains-" + name)
            current = api.gradient(value, label + "-grad-" + name)
            old = previous_grad.get(name)
            relations[name] = ("missing" if current is None else "first" if old is None else
                               "same" if current is old else "new")
            grads[name] = None if current is None else api.snapshot(current, label + "-gradient-" + name)
            if current is not None:
                previous_grad[name] = current
        event["gradients"] = grads
        event["gradient_public_identity_relationship"] = relations
        event["retains_grad"] = flags
        event["tensors"] = {name: api.snapshot(value, label + "-tensor-" + name)
                            for name, value in tensors.items()}

    for ordinal, step in enumerate(case["steps"]):
        label = "step-" + str(ordinal)
        event = dict(ordinal=ordinal, request=step)
        record["steps"].append(event)
        if step["kind"] == "backward-inputs":
            inputs = selected_argument(tensors, step["targets"], step["form"])
            try:
                result = api.backward_inputs(output, seed, step["retain"], inputs, label)
            except RuntimeError as error:
                category = api.classify_backward_error(error)
                need(category in ("released-graph-error", "saved-version-error", "requires-grad-error"),
                     "only actual lifetime, Saved-version or untracked-target failures are expected")
                allowed = (step["expected"],) if not step["expected"].startswith("oracle-") else (
                    "released-graph-error", "saved-version-error")
                need(category in allowed, "actual fixed error belongs to the declared finite semantic domain")
                event["outcome"], event["error_kind"] = "RuntimeError", category
                record["original_errors"].append(dict(step=ordinal, **raw_error(error)))
            else:
                need(result is None and (step["expected"] == "success" or
                     step["expected"].startswith("oracle-")), "actual successful selected-input return")
                event["outcome"], event["error_kind"] = "success", None
        elif step["kind"] == "reset-grad":
            held = previous_grad.get(step["target"])
            need(held is not None, "real prior public gradient before reset")
            api.reset_grad(tensors[step["target"]], label)
            event["held_prior_gradient"] = api.snapshot(held, label + "-held-prior")
            event["outcome"] = "success"
        elif step["kind"] == "assign-grad":
            value = api.tensor(case["initial_gradient"], case["dtype"], label + "-gradient-input")
            api.assign_grad(tensors[step["target"]], value, label)
            event["outcome"] = "success"
        elif step["kind"] == "retain-grad":
            need(api.retain(tensors[step["target"]], label) is None, "actual public retain_grad return")
            event["outcome"] = "success"
        else:
            need(step["kind"] == "mutate-no-grad", "finite declared state-changing operation")
            value = tensors[step["target"]]
            need(api.mutate_no_grad(value, 3, label) is value, "same actual Tensor after in-place fill")
            event["outcome"] = "success"
        observe(event, label)
    record["original_warnings"] = list(api.warning_records)
    record["status"] = "PASS_ACTUAL_PUBLIC_BACKWARD_INPUTS_CASE"
    validate_case(record, case)
    return record


def comparable(record):
    need(record["status"] == "PASS_ACTUAL_PUBLIC_BACKWARD_INPUTS_CASE", "complete actual inputs case")
    return {name: record[name] for name in ("case", "status", "snapshots", "steps")}

def validate_case(record, case):
    need(type(record) is dict and set(record) == {
        "case", "status", "snapshots", "steps", "original_errors", "original_warnings"},
        "entire selected-input lifecycle observation")
    need(record["case"] == case and record["status"] == "PASS_ACTUAL_PUBLIC_BACKWARD_INPUTS_CASE"
         and len(record["steps"]) == len(case["steps"]), "whole35 original row and action order")
    names = {"x", "z", "u"} | (set() if case["graph"] == "leaf" else {"y"}) | (
        {"p", "v"} if case["graph"] == "add-mul-unused-nonleaf" else
        {"p"} if case["graph"] == "add-mul" else {"p", "q"} if case["graph"] == "two-squares" else set())
    need(set(record["snapshots"]) == {"after-forward", "retains-after-forward"}
         and set(record["snapshots"]["after-forward"]) == names
         and set(record["snapshots"]["retains-after-forward"]) == names,
         "all real original forward snapshots and retained flags")
    for value in record["snapshots"]["after-forward"].values():
        metadata_contract(value)
    need(all(type(flag) is bool for flag in record["snapshots"]["retains-after-forward"].values()),
         "all actual retained flags are booleans")
    errors = []
    for ordinal, (step, event) in enumerate(zip(case["steps"], record["steps"])):
        need(event["ordinal"] == ordinal and event["request"] == step,
             "exact original planned action identity and ordering")
        fields = {"ordinal", "request", "outcome", "gradients",
                  "gradient_public_identity_relationship", "retains_grad", "tensors"}
        if step["kind"] == "backward-inputs":
            fields.add("error_kind")
            allowed = ("success",) if step["expected"] == "success" else (
                "RuntimeError",) if not step["expected"].startswith("oracle-") else ("success", "RuntimeError")
            need(event["outcome"] in allowed, "declared finite actual backward outcome")
            if event["outcome"] == "success":
                need(event["error_kind"] is None, "no invented error on actual success")
            else:
                need(event["error_kind"] in ("released-graph-error", "saved-version-error", "requires-grad-error"),
                     "exact retained error semantic class")
                if not step["expected"].startswith("oracle-"):
                    need(event["error_kind"] == step["expected"], "fixed Saved/error expectation")
                errors.append(ordinal)
        elif step["kind"] == "reset-grad":
            fields.add("held_prior_gradient")
            metadata_contract(event["held_prior_gradient"])
        need(set(event) == fields, "all whole event fields, without omitted gradient or version state")
        for name in ("gradients", "gradient_public_identity_relationship", "retains_grad", "tensors"):
            need(set(event[name]) == names, "all selected and unselected original tensors observed")
        need(all(type(flag) is bool for flag in event["retains_grad"].values()),
             "complete boolean retained-gradient observations")
        for value in list(event["gradients"].values()) + list(event["tensors"].values()):
            if value is not None:
                metadata_contract(value)
        need(all(v in ("missing", "first", "same", "new")
                 for v in event["gradient_public_identity_relationship"].values()),
             "actual public gradient identity relationships")
    need([v["step"] for v in record["original_errors"]] == errors, "all actual original error objects retained")
    for row in record["original_errors"]:
        need(type(row) is dict and set(row) in ({"step", "type", "module", "message"},
             {"step", "type", "module", "message", "native_status"}) and
             type(row["type"]) is str and type(row["module"]) is str and
             type(row["message"]) is str, "all whole original error names and messages")
    need(type(record["original_warnings"]) is list and all(type(row) is dict and
         set(row) == {"category", "message", "filename", "lineno"} and
         type(row["category"]) is str and type(row["message"]) is str and
         type(row["filename"]) is str and type(row["lineno"]) is int
         for row in record["original_warnings"]), "whole actually observed warning evidence")
    return comparable(record)
