"""Finite CPython SOURCE controls; no native process or Torch import."""
import ast
import copy
import inspect
import itertools
import math
import types


def verify(C, inputs, spec):
    checks, adapter_events = [], []

    def need(ok, label):
        C.need(ok, label)
        checks.append({"label": label, "passed": True})

    public = inputs.module(C.HERE / "public.py", spec["local_inputs"]["public.py"],
                           "state_copy_source_adapter")
    need(str(inspect.signature(public.copy_state_)) == "(destination, source, *, no_grad)",
         "actual adapter callable requires an explicit keyword")
    class Gate:
        def __enter__(self):
            adapter_events.append("gate-enter")
        def __exit__(self, kind, value, trace):
            adapter_events.append("gate-exit")
    class Tensor:
        def __init__(self, session, handle):
            self._session, self._handle, self._released = session, handle, False
    class ProtocolError(RuntimeError):
        pass
    class Session:
        def __init__(self):
            self._gate, self.commands = Gate(), []
            self.native = self
            self.closed = False
            self.result = types.SimpleNamespace(value=17, payload=b"")
        def command(self, *words):
            self.commands.append(words)
            return self.result

    original_pin = spec["source_provenance"]["main_tensor"]
    original_raw = inputs.bind(C.relative(C.ROOT, original_pin["path"]), original_pin)
    original_tree = ast.parse(original_raw)
    classes = [node for node in original_tree.body if isinstance(node, ast.ClassDef) and node.name == "TensorSession"]
    need(len(classes) == 1, "one complete original TensorSession class")
    methods = [node for node in classes[0].body if isinstance(node, ast.FunctionDef) and node.name == "_handle"]
    need(len(methods) == 1, "one original live/session handle method")
    original_method = ast.get_source_segment(original_raw.decode("utf-8"), methods[0])
    scope = {"Tensor": Tensor, "ProtocolError": ProtocolError}
    body = ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(methods[0])], type_ignores=[]))
    exec(compile(body, original_pin["path"], "exec", dont_inherit=True, optimize=0), scope)
    Session._handle = scope["_handle"]

    def refusal(label, kind, callback, session, before):
        caught = None
        try:
            callback()
        except BaseException as error:
            caught = error
        need(type(caught) is kind and session.commands == before, label)
        return {"label": label, "type": type(caught).__name__, "message": str(caught)}

    session = Session()
    destination, source = Tensor(session, 17), Tensor(session, 23)
    need(public.copy_state_(destination, source, no_grad=True) is destination
         and session.commands == [(60200, 1, 1, 17, 23, 1, 0, 0)],
         "exact original eight-word native command and canonical public return")
    controls = []
    for value in (False, None, 0, 1, "true", [], {}):
        controls.append(refusal("explicit-bool-" + repr(value), ValueError,
            lambda value=value: public.copy_state_(destination, source, no_grad=value),
            session, list(session.commands)))
    controls.append(refusal("missing-explicit-no-grad", TypeError,
        lambda: public.copy_state_(destination, source), session, list(session.commands)))
    other = Tensor(Session(), 23)
    controls.append(refusal("cross-session-before-native", ValueError,
        lambda: public.copy_state_(destination, other, no_grad=True),
        session, list(session.commands)))
    source._released = True
    controls.append(refusal("released-source-before-native", ProtocolError,
        lambda: public.copy_state_(destination, source, no_grad=True),
        session, list(session.commands)))
    source._released = False
    session.closed = True
    controls.append(refusal("closed-session-before-native", ProtocolError,
        lambda: public.copy_state_(destination, source, no_grad=True),
        session, list(session.commands)))
    session.closed = False
    for value, payload in ((18, b""), (17, b"x")):
        session.result = types.SimpleNamespace(value=value, payload=payload)
        before = len(session.commands)
        caught = None
        try:
            public.copy_state_(destination, source, no_grad=True)
        except BaseException as error:
            caught = error
        need(type(caught) is RuntimeError and len(session.commands) == before + 1,
             "wrong native canonical response is refused without retry")
        controls.append({"label": "invalid-return", "value": value,
                         "payload_hex": payload.hex(), "type": type(caught).__name__,
                         "message": str(caught)})
    need(adapter_events.count("gate-enter") == adapter_events.count("gate-exit"),
         "every entered original session lock exits even on refusal")
    build = inputs.module(C.HERE / "build.py", spec["local_inputs"]["build.py"],
                          "state_copy_source_only_disabled_build")
    caught = None
    try:
        build.source_admission(spec, None, inputs)
    except BaseException as error:
        caught = error
    need(type(caught) is ValueError and "explicitly disabled" in str(caught),
         "actual build rejects the unqualified disabled contract before any source/native action")
    fixture = C.decode(inputs.bind(C.HERE / "cases.json", spec["local_inputs"]["cases.json"]))
    ids = [row["id"] for row in fixture["state_copy_cases"] + fixture["AD_lifetime_cases"]]
    need(len(ids) == len(set(ids)) == 55
         and len(fixture["state_copy_cases"]) == 50 and len(fixture["AD_lifetime_cases"]) == 5,
         "complete unique fixed native55 cases")
    widths = {int(k): value for k, value in fixture["dtype_widths"].items()}
    need(widths == {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2},
         "exact six raw-word native dtype widths")
    complete = []
    for case in fixture["state_copy_cases"]:
        tensors = {}
        for name, row in case["roots"].items():
            need(row["dtype"] in widths and len(row["shape"]) == len(row["strides"]) <= 4
                 and all(type(n) is int and n >= 0 for n in row["shape"] + row["strides"])
                 and type(row["requires_grad"]) is bool, "complete fixed geometry " + case["id"] + "/" + name)
            data = bytes.fromhex(row["physical_hex"])
            need(data.hex() == row["physical_hex"]
                 and len(data) == row["storage_elements"] * widths[row["dtype"]],
                 "canonical complete raw physical storage " + case["id"] + "/" + name)
            tensors[name] = dict(row, root=name)
        for view in case.get("views", []):
            row = dict(tensors[view["parent"]])
            row["shape"], row["strides"] = list(row["shape"]), list(row["strides"])
            row["offset"] += view["start"] * row["strides"][view["dimension"]]
            row["shape"][view["dimension"]] = view["length"]
            tensors[view["name"]] = row

        def addresses(row):
            return [row["offset"] + sum(a*b for a, b in zip(coordinates, row["strides"]))
                    for coordinates in itertools.product(*(range(n) for n in row["shape"]))]

        def logical(row):
            data, width = bytes.fromhex(row["physical_hex"]), widths[row["dtype"]]
            positions = addresses(row)
            need(len(positions) == math.prod(row["shape"])
                 and all(0 <= i <= row["storage_elements"] - 1 for i in positions),
                 "each finite expected raw word is in bounds " + case["id"])
            return b"".join(data[i*width:(i+1)*width] for i in positions)

        destination, source = tensors[case["destination"]], tensors[case["source"]]
        before = bytes.fromhex(destination["physical_hex"])
        expected = bytearray(before)
        source_bytes = logical(source)
        if not case["status"]:
            width = widths[destination["dtype"]]
            need(destination["dtype"] == source["dtype"] and destination["shape"] == source["shape"],
                 "accepted copy has exactly equal dtype and shape " + case["id"])
            for index, at in enumerate(addresses(destination)):
                expected[at*width:(at+1)*width] = source_bytes[index*width:(index+1)*width]
        need(bytes(expected).hex() == case["expected"]["destination_physical_hex"]
             and case["expected"]["version_delta"] == (0 if case["status"] else 1),
             "whole independent finite byte map and Version delta " + case["id"])
        after = dict(destination, physical_hex=bytes(expected).hex())
        need(logical(after).hex() == case["expected"]["destination_logical_hex"],
             "complete literal destination logical result " + case["id"])
        complete.append({"id": case["id"], "destination_before": before.hex(),
                         "destination_after": bytes(expected).hex(),
                         "source_before": source_bytes.hex(), "status": case["status"],
                         "version_delta": case["expected"]["version_delta"]})
    need(sum(bool(row["status"]) for row in complete) == 14,
         "all14 primitive-specific native refusals retained")
    by_id = {row["id"]: row for row in fixture["state_copy_cases"]}
    for label in ("self-tracked-leaf", "empty-tracked-leaf", "empty-0", "empty-2", "empty-4"):
        need(by_id[label]["expected"]["version_delta"] == 1,
             "no data-no-op bypasses shared Version: " + label)
    need(any(row["kind"] == "saved_version" and row["backward_status"] == 6
             for row in fixture["AD_lifetime_cases"]), "original Saved stale-Version status6 required")

    # Evaluate the actual composer's complete predicate on named NON_NATIVE bytes.
    # Storage metadata retains its Git identity; C.identity returns content fields.
    composer_raw = inputs.bind(C.HERE / "compose.py", spec["local_inputs"]["compose.py"])
    composer_tree = ast.parse(composer_raw, filename=str(C.HERE / "compose.py"))
    predicates = [node for node in ast.walk(composer_tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name) and node.func.value.id == "C"
        and node.func.attr == "need" and len(node.args) == 2
        and isinstance(node.args[1], ast.Constant)
        and node.args[1].value == "whole original Owner/probe qualification source"]
    need(len(predicates) == 1, "one complete production Owner/probe content predicate")
    predicate = compile(ast.fix_missing_locations(ast.Expression(
        body=copy.deepcopy(predicates[0].args[0]))),
        str(C.HERE / "compose.py") + "#NON_NATIVE-content-regression",
        "eval", dont_inherit=True, optimize=0)
    sample = b"NON_NATIVE complete Owner/probe identity sentinel\n"
    content = C.identity(sample)
    metadata = dict(content, blob_sha="1" * 40)
    identity_controls = []
    for label, pin, wanted in (
        ("valid-full-storage-pin", metadata, True),
        ("wrong-byte-extent", dict(metadata, bytes=content["bytes"] + 1), False),
        ("wrong-content-digest", dict(metadata, sha256="0" * 64), False),
    ):
        actual = eval(predicate, dict(C=C, joint=sample, spec={"owners_probe": pin}))
        need(type(actual) is bool and actual is wanted,
             "actual production content predicate " + label)
        identity_controls.append(dict(label=label, pin=pin, expected=wanted, actual=actual))
    need(metadata == dict(content, blob_sha="1" * 40),
         "content projection preserves the complete original storage pin")

    return {"schema": "heptatorch.state-copy60200.CPython-source-controls.v1",
            "status": "PASS_SOURCE_AND_NON_NATIVE_ADAPTER_ONLY",
            "complete_checks": checks, "complete_adapter_controls": controls,
            "complete_content_identity_controls": identity_controls,
            "complete_adapter_events": adapter_events, "complete_fixture_byte_maps": complete,
            "complete_original_handle_method": original_method,
            "handle_method_source": original_pin,
            "native_executed": False, "Torch_executed": False,
            "mock_is_not_actual_receipt": True}
