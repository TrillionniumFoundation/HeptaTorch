"""SOURCE-only execution of the actual public backward method and original encoder.

These finite boundary stubs carry no tensors and compute no gradients. Actual
Torch/HIA lifecycle observations are collected by the separate native caller.
"""
import ast
import contextlib
import inspect
from pathlib import Path
import struct
import sys
import types

SCHEMA = "heptatorch.public-backward-retain-none.source-controls.v1"
STATUS = "PASS_COMPLETE_BACKWARD_RETAIN_NONE_SOURCE_ONLY"
NAMES = (
    ("f32-ordinary", "float32", False, True),
    ("f32-partial-session", "float32", True, False),
    ("f64-leaf", "float64", False, True),
    ("f64-nonleaf", "float64", False, False),
)
OMITTED = object()


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    import hashlib
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def exact(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(exact(left[key], right[key]) for key in left)
    if type(left) in (tuple, list):
        return len(left) == len(right) and all(exact(a, b) for a, b in zip(left, right))
    return left == right


def unique_replace(raw, before, after):
    before, after = before.encode(), after.encode()
    need(raw.count(before) == 1, "one exact complete source replacement")
    return raw.replace(before, after)


def method_source(raw):
    text = raw.decode("utf-8", "strict")
    parsed = ast.parse(text)
    cls = [node for node in parsed.body if isinstance(node, ast.ClassDef) and node.name == "Tensor"]
    need(len(cls) == 1, "one complete actual Tensor class")
    methods = [node for node in cls[0].body if isinstance(node, ast.FunctionDef) and node.name == "backward"]
    need(len(methods) == 1, "one complete public backward method")
    node = methods[0]
    lines = text.splitlines(keepends=True)
    return "".join(lines[node.lineno - 1:node.end_lineno])


def check_derivation(before14, after14, delta):
    need(type(before14) is dict and type(after14) is dict and len(before14) == 14
         and set(before14) == set(after14), "two complete client14 rosters")
    need(all(type(raw) is bytes for raw in before14.values())
         and all(type(raw) is bytes for raw in after14.values()), "complete original byte sources")
    need(exact({name: identity(raw) for name, raw in before14.items()}, delta["before14"])
         and exact({name: identity(raw) for name, raw in after14.items()}, delta["after14"]),
         "entire before and after14 pinned source identities")
    tensor = "heptatorch/_tensor.py"
    need(all(before14[name] == after14[name] for name in before14 if name != tensor),
         "other thirteen complete client files unchanged")
    value = before14[tensor]
    edits = delta["edits"]
    need(type(edits) is list and len(edits) == 2
         and [row["ordinal"] for row in edits] == [1, 2]
         and all(row["occurrences"] == 1 for row in edits), "exact two literal edits")
    for row in edits:
        value = unique_replace(value, row["before"], row["after"])
    need(value == after14[tensor], "whole Tensor forward derivation")
    for row in reversed(edits):
        value = unique_replace(value, row["after"], row["before"])
    need(value == before14[tensor], "whole Tensor inverse derivation")
    original, current = method_source(before14[tensor]), method_source(after14[tensor])
    need(original == delta["whole_before_backward"]
         and current == delta["whole_after_backward"], "whole original and successor method")
    restored = current
    for row in reversed(edits):
        old, new = row["before"].rstrip("\n"), row["after"].rstrip("\n")
        need(restored.count(new) == 1, "each method edit exactly once")
        restored = restored.replace(new, old)
    need(restored == original, "entire backward body outside normalization preserved")
    need(delta["HIA_modified"] is False and delta["False_and_True_paths_preserved"] is True
         and delta["create_graph_true_still_rejected"] is True, "fixed narrow source repair scope")
    return dict(whole_before14=delta["before14"], whole_after14=delta["after14"],
                entire_backward_before=original, entire_backward_after=current,
                other_thirteen_whole_files_identical=True,
                all_other_Tensor_bytes_identical=True, HIA_changed=False)


def invoke(package, mode, seed_present, retain=OMITTED, create=False):
    name, dtype_name, partial_session, leaf = mode
    tensor_handle = (1 << 32) | (1 << 24) | 123
    gradient_handle = (1 << 32) | (1 << 24) | 456
    wire = sys.modules[package.__name__ + "._native"]
    gradient = object()
    expected_partial = partial_session or (dtype_name == "float64" and not leaf)
    calls, packets = [], []

    class Native:
        def command(self, *command):
            calls.append(list(command))
            packet = wire._encode([command])
            need(type(packet) is bytes and len(packet) == 96, "whole original 96-byte backward request")
            need(packet == b"HTORCH03" + struct.pack("<3Q", 1, 96, 0)
                 + struct.pack("<8Q", *command, *([0] * (8 - len(command)))),
                 "independent exact complete original backward packet")
            packets.append(packet.hex())
            if expected_partial:
                return types.SimpleNamespace(value=0, payload=struct.pack("<4Q", 0, 1, 1, 0))
            return types.SimpleNamespace(value=1, payload=b"")

    class Session:
        def __init__(self):
            self._gate = contextlib.nullcontext()
            self._requires_partial_backward = partial_session
            self.native = Native()
            self.warning_reads = 0
        def _handle(self, value):
            if value is target:
                return tensor_handle
            need(value is gradient, "only explicit fixed seed object")
            return gradient_handle
        def _take_gradient_layout_warning(self):
            self.warning_reads += 1
            return None

    session = Session()
    target = types.SimpleNamespace(_session=session, dtype=getattr(package, dtype_name),
                                  ndim=0, requires_grad=True, is_leaf=leaf)
    arguments = dict(create_graph=create)
    if retain is not OMITTED:
        arguments["retain_graph"] = retain
    try:
        result = package.Tensor.backward(target, gradient if seed_present else None, **arguments)
        outcome = dict(kind="returned", return_is_None=result is None)
    except (TypeError, NotImplementedError, RuntimeError) as error:
        outcome = dict(kind="raised", error_type=type(error).__name__, error_message=str(error))
    return dict(mode=name, seed_present=seed_present, expected_opcode=58 if expected_partial else 57,
                command_calls=calls, complete_original_encoder_frames=packets,
                warning_reads=session.warning_reads, outcome=outcome)


def exercise(package):
    rows = []
    flags = (("default", OMITTED), ("False", False), ("True", True), ("None", None))
    for mode in NAMES:
        for seed_present in (False, True):
            for label, flag in flags:
                row = invoke(package, mode, seed_present, flag)
                rows.append(dict(id=mode[0] + "/seed-" + str(int(seed_present)) + "/" + label,
                                 group="supported-flags", retain_label=label, **row))
        for label, flag in flags:
            row = invoke(package, mode, False, flag, True)
            rows.append(dict(id=mode[0] + "/create-graph/" + label,
                             group="create-graph-refusal", retain_label=label, **row))
        for ordinal, flag in enumerate((0, 1, -1, 0.0, "", [], {})):
            row = invoke(package, mode, False, flag)
            rows.append(dict(id=mode[0] + "/invalid-retain/" + str(ordinal),
                             group="invalid-retain", retain_label=type(flag).__name__, **row))
        for flag in (False, True):
            for ordinal, create in enumerate((None, 0, 1, "False")):
                row = invoke(package, mode, False, flag, create)
                rows.append(dict(id=mode[0] + "/invalid-create/" + str(flag) + "/" + str(ordinal),
                                 group="invalid-create", retain_label=str(flag), **row))
    need(len(rows) == 108 and len({row["id"] for row in rows}) == 108, "all108 routing/refusal observations")
    return rows


def require_after(package, rows):
    signature = inspect.signature(package.Tensor.backward)
    need(signature.parameters["retain_graph"].default is None
         and signature.parameters["create_graph"].default is False,
         "public default retain is None; higher-order default remains False")
    need(len(rows) == 108, "entire fixed current source population")
    for row in rows:
        outcome, calls = row["outcome"], row["command_calls"]
        if row["group"] == "supported-flags":
            retain = int(row["retain_label"] == "True")
            expected = [row["expected_opcode"], (1 << 32) | (1 << 24) | 123,
                        ((1 << 32) | (1 << 24) | 456) if row["seed_present"] else 0, retain]
            need(exact(calls, [expected]) and row["warning_reads"] == 1
                 and exact(outcome, dict(kind="returned", return_is_None=True)),
                 "only the original correct 57/58 retain/seed command and success")
        else:
            wanted = "NotImplementedError" if row["group"] == "create-graph-refusal" else "TypeError"
            need(outcome["kind"] == "raised" and outcome["error_type"] == wanted
                 and calls == [] and row["complete_original_encoder_frames"] == []
                 and row["warning_reads"] == 0, "pre-native original unsupported/invalid refusal")


def verify(before14, after14, loader, delta, repository):
    derive = check_derivation(before14, after14, delta)
    with loader.import_client(before14, repository, "backward_none_source_before") as package:
        before = exercise(package)
    with loader.import_client(after14, repository, "backward_none_source_after") as package:
        after = exercise(package)
        require_after(package, after)
    unchanged, changed = [], []
    for old, new in zip(before, after):
        need(old["id"] == new["id"], "same complete ordered source case identity")
        if old["retain_label"] == "None":
            need(old["outcome"]["kind"] == "raised"
                 and old["outcome"]["error_type"] == "TypeError"
                 and old["outcome"]["error_message"] == "retain_graph must be bool"
                 and old["command_calls"] == [] and old["warning_reads"] == 0,
                 "complete original None rejection preserved as counterexample")
            changed.append(dict(id=old["id"], before=old, after=new))
        else:
            need(exact(old, new), "every original non-None path preserved in full")
            unchanged.append(old["id"])
    need(len(changed) == 12 and len(unchanged) == 96,
         "eight admitted None calls and four original higher-order refusals are the only changes")
    tensor = "heptatorch/_tensor.py"
    variants = (
        ("none-retains-instead-of-frees",
         'retain = 0 if retain_graph is None else _flag(retain_graph, "retain_graph")',
         'retain = 1 if retain_graph is None else _flag(retain_graph, "retain_graph")'),
        ("false-changed-to-true",
         'retain = 0 if retain_graph is None else _flag(retain_graph, "retain_graph")',
         'retain = 0 if retain_graph is None else 1 if retain_graph is False else _flag(retain_graph, "retain_graph")'),
        ("true-changed-to-false",
         'retain = 0 if retain_graph is None else _flag(retain_graph, "retain_graph")',
         'retain = 0 if retain_graph is None else 0 if retain_graph is True else _flag(retain_graph, "retain_graph")'),
        ("old-none-refusal-restored",
         'retain = 0 if retain_graph is None else _flag(retain_graph, "retain_graph")',
         'retain = _flag(retain_graph, "retain_graph")'),
        ("default-changed-to-true",
         "def backward(self, gradient=None, *, retain_graph=None, create_graph=False):",
         "def backward(self, gradient=None, *, retain_graph=True, create_graph=False):"),
    )
    mutants = []
    for ordinal, (name, old, new) in enumerate(variants):
        altered = dict(after14)
        altered[tensor] = unique_replace(after14[tensor], old, new)
        with loader.import_client(altered, repository, "backward_none_mutant_" + str(ordinal)) as package:
            observed = exercise(package)
            try:
                require_after(package, observed)
            except ValueError as error:
                rejection = dict(error_type=type(error).__name__, error_message=str(error))
            else:
                raise ValueError("changed normalization mutant was accepted: " + name)
        mutants.append(dict(name=name, complete_changed_tensor=identity(altered[tensor]),
                            observations=observed, rejection=rejection))
    need(len(mutants) == 5, "all five actual changed-source mutants rejected")
    return dict(schema=SCHEMA, status=STATUS, complete_derivation=derive,
                before_observations=before, after_observations=after,
                whole_before_observations=108, whole_after_observations=108,
                unchanged_observations=unchanged, changed_observations=changed,
                actual_mutant_controls=mutants, mutant_total=5,
                actual_CPython=True, actual_native_HIA=False, actual_Torch=False,
                synthetic_boundary_objects=True, gradients_computed=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)
