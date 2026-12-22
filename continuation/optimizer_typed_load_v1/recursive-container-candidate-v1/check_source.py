"""Finite load_state_dict SOURCE controls; no Torch/native Tensor execution."""
from __future__ import annotations
import argparse
import ast
from collections import OrderedDict, defaultdict, namedtuple
from collections.abc import Iterable, Mapping
from contextlib import ExitStack
from copy import deepcopy
from itertools import chain
import hashlib
import json
import numbers
import os
from pathlib import Path
import stat
import struct
import sys
import threading
import traceback
from types import SimpleNamespace
from typing import Any, TypeVar, cast

SCHEMA = "heptatorch.optimizer.typed-load.recursive-container-source-controls.v1"
PASS = "PASS_RECURSIVE_CONTAINER_SOURCE_CONTROLS"
_T = TypeVar("_T")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() +
                                     b"\0" + raw).hexdigest())

def check_pin(raw, pin):
    result = identity(raw)
    need(all(result[k] == pin[k] for k in ("bytes", "sha256", "blob_sha")),
         "complete source identity: " + pin.get("path", "embedded"))
    return result

def read_whole(root, pin):
    relative = Path(pin["path"])
    need(not relative.is_absolute() and ".." not in relative.parts,
         "repository-relative source path")
    path = root / relative
    need(stat.S_ISREG(path.lstat().st_mode), "regular source file")
    need(path.resolve().is_relative_to(root), "source remains inside repository")
    raw = path.read_bytes()
    check_pin(raw, pin)
    return raw.decode("utf-8")

def exception(error):
    return dict(type=type(error).__module__ + "." + type(error).__qualname__,
                message=str(error), notes=list(getattr(error, "__notes__", ())),
                traceback="".join(traceback.format_exception(error)))

def save(path, value):
    raw = encode(value)
    temporary = path.with_name(path.name + ".new")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    need(path.read_bytes() == raw, "complete report readback")
    return identity(raw)

def extract_class(raw, name, methods=None, bases=()):
    tree = ast.parse(raw)
    found = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name]
    need(len(found) == 1, "unique source class " + name)
    selected = [deepcopy(n) for n in found[0].body if isinstance(n, ast.FunctionDef)
                and (methods is None or n.name in methods)]
    if methods is not None:
        need({n.name for n in selected} == set(methods), "complete selected methods")
    for function in selected:
        # Import-time wrappers alone are omitted. Method bodies, signatures
        # and zero-argument super() remain intact inside their original class.
        function.decorator_list = []
    return ast.ClassDef(name=name,
                        bases=[ast.Name(id=x, ctx=ast.Load()) for x in bases],
                        keywords=[], body=selected, decorator_list=[],
                        type_params=deepcopy(found[0].type_params))

def extract_functions(raw, names):
    found = [deepcopy(n) for n in ast.parse(raw).body
             if isinstance(n, ast.FunctionDef) and n.name in names]
    need({n.name for n in found} == set(names), "complete selected globals")
    for node in found:
        node.decorator_list = []
    return found

def execute_nodes(nodes, namespace, filename):
    module = ast.Module(body=[ast.ImportFrom(module="__future__",
                      names=[ast.alias(name="annotations")], level=0)] + nodes,
                      type_ignores=[])
    ast.fix_missing_locations(module)
    exec(compile(module, filename, "exec"), namespace)

class NeverTensor:
    def __new__(cls, *args, **kwargs):
        raise AssertionError("SOURCE controls cannot instantiate a Tensor")

class NeverStateEntry:
    pass

class ProbeFailure(RuntimeError):
    pass

class ScalarCallRecord:
    """A constructor-call record, without any Tensor numerical API."""
    def __init__(self, ordinal, word, owner):
        self.ordinal = ordinal
        self.word = word
        self._runtime = owner
        self._closed = False
    def close(self):
        self._runtime.events.append(["record-close", self.ordinal])
        self._closed = True

class Boundary:
    def __init__(self, events, failure=None, fail_at=0, code=0):
        self.events = events
        self._lock = threading.RLock()
        self._broken = False
        self.failure, self.fail_at, self.code = failure, fail_at, code
        self.calls, self.records = [], []
    def _check_open(self):
        need(self._lock._is_owned(), "real RLock held at open check")
        self.events.append(["open"])
    def _from_bytes_locked(self, raw, shape, code, requires_grad):
        need(self._lock._is_owned(), "real RLock held at scalar-call seam")
        need(shape == () and not requires_grad, "literal scalar call")
        self.calls.append(dict(raw_hex=raw.hex(), shape=[], code=code,
                               requires_grad=requires_grad))
        self.events.append(["scalar-call", len(self.calls)])
        if self.failure is not None and len(self.calls) == self.fail_at:
            raise self.failure
        result = ScalarCallRecord(len(self.calls), raw.hex(), self)
        self.records.append(result)
        return result

class ReferenceBoundary:
    def __init__(self, failure=None, fail_at=0, code=0):
        self.events, self.calls, self.records = [], [], []
        self.failure, self.fail_at, self.code = failure, fail_at, code
        self.float32, self.float64 = "recorded-float32", "recorded-float64"
        self.Tensor = NeverTensor
    def get_default_dtype(self):
        return self.float64 if self.code == 4 else self.float32
    def is_tensor(self, value):
        return False
    def tensor(self, number, *, dtype, device=None):
        code = 4 if dtype == self.float64 else 0
        raw = struct.pack("<d" if code == 4 else "<f", number)
        self.calls.append(dict(raw_hex=raw.hex(), shape=[], code=code,
                               requires_grad=False))
        self.events.append(["scalar-call", len(self.calls)])
        if self.failure is not None and len(self.calls) == self.fail_at:
            raise self.failure
        result = ScalarCallRecord(len(self.calls), raw.hex(), self)
        self.records.append(result)
        return result

def load_classes(raws, official):
    common = dict(Mapping=Mapping, Iterable=Iterable, ExitStack=ExitStack,
                  deepcopy=deepcopy, struct=struct, numbers=numbers,
                  Tensor=NeverTensor, _StateEntry=NeverStateEntry)
    execute_nodes(extract_functions(raws["options"], {"real", "f32word", "f64word"}) +
                  extract_functions(raws["state"], {"raw_state"}),
                  common, "fixed-native-scalar-and-raw-state-functions")
    native = {}
    namespaces = {}
    for label in ("before", "provisional", "candidate"):
        namespace = dict(common)
        execute_nodes(extract_functions(raws[label], {"_tensors"}) +
                      [extract_class(raws[label], "_StateLoading")], namespace,
                      "fixed-" + label + "-loading-complete-methods")
        native[label] = namespace["_StateLoading"]
        namespaces[label] = namespace

    namespace = dict(torch=ReferenceBoundary(), Iterable=Iterable, deepcopy=deepcopy,
                     OrderedDict=OrderedDict, defaultdict=defaultdict, chain=chain,
                     cast=cast, _T=_T, Any=Any, StateDict=dict)
    execute_nodes(
        extract_functions(official["torch/optim/optimizer.py"], {"_get_scalar_dtype"}) +
        [extract_class(official["torch/optim/optimizer.py"], "Optimizer",
                       {"load_state_dict", "__setstate__"})],
        namespace, "fixed-Torch-Optimizer-complete-selected-methods")
    for name, parent, path in (("SGD", "Optimizer", "torch/optim/sgd.py"),
                                ("Adam", "Optimizer", "torch/optim/adam.py"),
                                ("AdamW", "Adam", "torch/optim/adamw.py")):
        execute_nodes([extract_class(official[path], name, {"__setstate__"}, [parent])],
                      namespace, path + ":complete-__setstate__")
    return native, namespaces, namespace

def make_native(base, algorithm=2, groups=2, *, failure=None, fail_at=0, code=0,
                membership_failure=None, install_failure=None):
    class NativeFixture(base):
        def _membership_locked(self):
            need(self._runtime._lock._is_owned(), "real sorted Owner lock is held")
            self.events.append(["membership"])
            if membership_failure is not None:
                raise membership_failure
        def _replace_all_state(self, values, replacement_groups):
            need(self._runtime._lock._is_owned(), "lock held at recording import seam")
            self.events.append(["install-state-and-groups"])
            if install_failure is not None:
                raise install_failure
            self._state = values
            self.param_groups = replacement_groups
        @staticmethod
        def _note(primary, label, secondary):
            primary.add_note(label + ": " + type(secondary).__name__ + ": " + str(secondary))

    fixture = NativeFixture()
    fixture._busy, fixture._algorithm = False, algorithm
    fixture.events = []
    fixture._runtime = Boundary(fixture.events, failure, fail_at, code)
    fixture._backend = SimpleNamespace(default_scalar_dtype_locked=lambda: code)
    fixture.parameters = [object() for _ in range(groups)]
    fixture.param_groups = [dict(params=[p], original=index)
                            for index, p in enumerate(fixture.parameters)]
    fixture._state = {"before": {"sentinel": 1}}
    fixture.defaults = {}
    fixture._locations = {p: (i, 0) for i, p in enumerate(fixture.parameters)}
    fixture._members = [[(0, 0, (), 0, 4)] for _ in fixture.parameters]
    return fixture

def make_reference(namespace, algorithm=2, groups=2, *, failure=None, fail_at=0, code=0):
    boundary = ReferenceBoundary(failure, fail_at, code)
    namespace["torch"] = boundary
    base = namespace["AdamW"] if algorithm == 2 else namespace["SGD"]
    class ReferenceFixture(base):
        def _patch_step_function(self):
            self.events.append(["patch-step-recording-seam"])
    fixture = object.__new__(ReferenceFixture)
    fixture.events = boundary.events
    fixture.parameters = [object() for _ in range(groups)]
    fixture.param_groups = [dict(params=[p], original=index)
                            for index, p in enumerate(fixture.parameters)]
    fixture.state = {"before": {"sentinel": 1}}
    fixture.defaults = {}
    fixture._optimizer_load_state_dict_pre_hooks = OrderedDict()
    fixture._optimizer_load_state_dict_post_hooks = OrderedDict()
    fixture.boundary = boundary
    return fixture

def capture(call):
    try:
        return call(), None
    except BaseException as error:
        return None, error

def checkpoint(fixture, states=None, groups=None):
    if groups is None:
        groups = [dict(params=[100 + i], saved=i)
                  for i in range(len(fixture.parameters))]
    if states is None:
        states = {100 + i: {} for i in range(len(fixture.parameters))}
    return dict(state=states, param_groups=groups)

def state_of(fixture):
    return fixture._state if hasattr(fixture, "_state") else fixture.state

def stable(value, parameters=()):
    for index, parameter in enumerate(parameters):
        if value is parameter:
            return {"parameter_ordinal": index}
    if isinstance(value, ScalarCallRecord):
        return {"scalar_constructor_record": value.ordinal,
                "raw_hex": value.word, "closed": value._closed}
    if isinstance(value, dict):
        return {"type": type(value).__qualname__,
                "ordered_items": [[stable(k, parameters), stable(v, parameters)]
                                  for k, v in value.items()]}
    if isinstance(value, (tuple, list)):
        return {"type": type(value).__qualname__,
                "items": [stable(v, parameters) for v in value]}
    if isinstance(value, (set, frozenset)):
        return {"type": type(value).__qualname__,
                "items": sorted((stable(v, parameters) for v in value), key=repr)}
    if isinstance(value, (bytes, bytearray, memoryview)):
        return {"type": type(value).__qualname__, "hex": bytes(value).hex()}
    if isinstance(value, (int, float, str, bool)) or value is None:
        return value
    return {"opaque_type": type(value).__module__ + "." + type(value).__qualname__}

def visible(fixture):
    # Symbolic labels are only for this control's plain parameter tokens and
    # scalar-call records. No original runtime string/report is normalized.
    return dict(groups=stable(fixture.param_groups, fixture.parameters),
                state=stable(dict(state_of(fixture)), fixture.parameters),
                defaults=stable(fixture.defaults))

def invoke_pair(native_class, namespace, factory, *, algorithm=2, groups=2,
                failure=None, fail_at=0, code=0):
    n = make_native(native_class, algorithm, groups, failure=failure,
                    fail_at=fail_at, code=code)
    r = make_reference(namespace, algorithm, groups, failure=failure,
                       fail_at=fail_at, code=code)
    ni, ri = factory(n), factory(r)
    _, ne = capture(lambda: n.load_state_dict(ni))
    _, re = capture(lambda: r.load_state_dict(ri))
    return n, r, ni, ri, ne, re

def pair_observation(pair):
    n, r, ni, ri, ne, re = pair
    return dict(native=visible(n), reference=visible(r),
                native_error=None if ne is None else exception(ne),
                reference_error=None if re is None else exception(re),
                native_events=n.events, reference_events=r.events,
                native_scalar_calls=n._runtime.calls,
                reference_scalar_calls=r.boundary.calls)

def assert_pair(pair, observation, error_type=None):
    observation.update(pair_observation(pair))
    n, r, ni, ri, ne, re = pair
    need((ne is None and re is None) if error_type is None else
         (type(ne) is error_type and type(re) is error_type),
         "same successful or expected failing call class")
    need(visible(n) == visible(r), "ordered visible state/group/default equality")
    need(n._runtime.calls == r.boundary.calls, "scalar-constructor arguments equal")
    return pair

def cast_native(base, value):
    fixture = make_native(base, algorithm=0, groups=1)
    with fixture._runtime._lock:
        return fixture._cast_state_value_locked(fixture.parameters[0], value, [])

def cast_reference(namespace, value):
    fixture = make_reference(namespace, algorithm=0, groups=1)
    fixture.load_state_dict(checkpoint(fixture, {100: {"metadata": value}}))
    return fixture.state[fixture.parameters[0]]["metadata"]

def generator_in_error(error):
    current = error.__traceback__
    result = None
    while current is not None:
        if current.tb_frame.f_code.co_name == "_cast_state_value_locked":
            result = current.tb_frame.f_locals.get("items", result)
        current = current.tb_next
    return result

def make_controls(native, namespaces, reference, validation):
    controls = []
    candidate = native["candidate"]
    def add(name, function):
        controls.append((name, function))

    def source_control(obs):
        obs.update(validation)
        need(validation["whole_four_method_forward_and_inverse"],
             "four complete source methods and inverse verified")
    add("complete-source-four-method-forward-inverse", source_control)

    for base_type in (tuple, list, set, frozenset):
        class EagerSubclass(base_type):
            pass
        def run(obs, base_type=base_type, subtype=EagerSubclass):
            obs["trials"] = []
            for constructor in (base_type, subtype):
                left_input, right_input = constructor([1, 2, 3]), constructor([1, 2, 3])
                left, le = capture(lambda: cast_native(candidate, left_input))
                right, re = capture(lambda: cast_reference(reference, right_input))
                obs["trials"].append(dict(constructor=constructor.__qualname__,
                    native=stable(left), reference=stable(right),
                    native_error=None if le is None else exception(le),
                    reference_error=None if re is None else exception(re)))
                need(le is None and re is None, "real eager constructors complete")
                need(type(left) is type(right) is constructor and left == right,
                     "real constructor preserves the concrete container type and values")
            legacy = cast_native(native["before"], subtype([1, 2, 3]))
            obs["legacy_result_type"] = type(legacy).__qualname__
            need(type(legacy) is base_type, "retained original loses subclass identity")
        add(base_type.__name__ + "-builtin-and-eager-subclass", run)

    def dictionary(obs):
        class MappingSubclass(dict):
            pass
        a = cast_native(candidate, MappingSubclass(a=1, b=(2, 3)))
        b = cast_reference(reference, MappingSubclass(a=1, b=(2, 3)))
        obs.update(native=stable(a), reference=stable(b))
        need(type(a) is type(b) is dict and a == b, "original dict branch remains plain dict")
    add("dict-subclass-original-plain-dict-rule", dictionary)

    def bytes_case(obs):
        value = bytes([0, 17, 255])
        a = cast_native(candidate, value)
        b = cast_reference(reference, value)
        obs.update(native=stable(a), reference=stable(b))
        need(type(a) is type(b) is bytes and a == b == value, "bytes constructor values")
    add("bytes-real-constructor", bytes_case)

    def bytearray_case(obs):
        value = bytearray([0, 17, 255])
        a = cast_native(candidate, value)
        b = cast_reference(reference, bytearray(value))
        legacy = cast_native(native["before"], value)
        obs.update(native=stable(a), reference=stable(b),
                   independent_native=a is not value, legacy_alias=legacy is value)
        need(type(a) is type(b) is bytearray and a == b == value and a is not value,
             "bytearray reconstructed independently")
        a[1] = 99
        obs["source_after_result_mutation"] = stable(value)
        need(value == bytearray([0, 17, 255]) and legacy is value,
             "new metadata copy is independent; original behavior retained as evidence")
    add("bytearray-independent-reconstruction", bytearray_case)

    def nested(obs):
        value = {"x": [1, (2, bytearray([3, 4]))], "y": {5, 6},
                 "z": frozenset([7, 8])}
        a, b = cast_native(candidate, value), cast_reference(reference, value)
        obs.update(native=stable(a), reference=stable(b))
        need(stable(a) == stable(b), "complete nested concrete reconstruction")
    add("nested-concrete-container-values", nested)

    def constructor_refusal(factory):
        def run(obs):
            _, a = capture(lambda: cast_native(candidate, factory()))
            _, b = capture(lambda: cast_reference(reference, factory()))
            obs.update(native_error=None if a is None else exception(a),
                       reference_error=None if b is None else exception(b))
            need(type(a) is type(b) is TypeError and str(a) == str(b),
                 "real constructor failure type and message")
            g = generator_in_error(a)
            obs["generator_closed"] = g is not None and g.gi_frame is None
            need(obs["generator_closed"], "refused constructor cannot retain live generator")
        return run
    add("range-original-constructor-refusal", constructor_refusal(lambda: range(3)))
    add("memoryview-original-constructor-refusal",
        constructor_refusal(lambda: memoryview(b"abc")))
    Pair = namedtuple("TwoFields", "left right")
    add("namedtuple-two-fields-original-error",
        constructor_refusal(lambda: Pair(1, 2)))

    def namedtuple_lazy(obs):
        One = namedtuple("OneField", "value")
        provisional = cast_native(native["provisional"], One(9))
        official = cast_reference(reference, One(9))
        obs["provisional_retains_generator"] = hasattr(provisional.value, "gi_frame")
        obs["reference_retains_generator"] = hasattr(official.value, "gi_frame")
        need(obs["provisional_retains_generator"] and obs["reference_retains_generator"],
             "actual lazy constructor counterexample")
        obs["provisional_late_values"] = list(provisional.value)
        obs["reference_late_values"] = list(official.value)
        _, error = capture(lambda: cast_native(candidate, One(9)))
        obs["candidate_error"] = None if error is None else exception(error)
        need(type(error) is TypeError, "lazy constructor outside finite owned profile")
        g = generator_in_error(error)
        obs["candidate_generator_closed"] = g is not None and g.gi_frame is None
        need(obs["candidate_generator_closed"], "no delayed recursive cast survives")
    add("single-field-namedtuple-lazy-counterexample-and-refusal", namedtuple_lazy)

    def custom_constructor(mode):
        def run(obs):
            held = []
            primary = ProbeFailure("constructor injected failure")
            class CustomList(list):
                def __init__(self, values):
                    held.append(values)
                    if mode == "partial":
                        list.__init__(self, [next(values)])
                    elif mode == "raise":
                        raise primary
                    elif mode == "partial-raise":
                        next(values)
                        raise primary
                    else:
                        list.__init__(self, values)
            source = list.__new__(CustomList)
            list.__init__(source, [1, 2, 3])
            result, error = capture(lambda: cast_native(candidate, source))
            obs.update(result=stable(result),
                       error=None if error is None else exception(error),
                       captured_generator_count=len(held),
                       generator_closed=[g.gi_frame is None for g in held])
            need(len(held) == 1 and held[0].gi_frame is None,
                 "all constructor exits close the real recursive generator")
            if mode == "eager":
                need(error is None and type(result) is CustomList and result == [1, 2, 3],
                     "eager constructor retains semantics")
            elif mode == "partial":
                need(type(error) is TypeError, "partial consumer is explicitly refused")
            else:
                need(error is primary, "finally close does not replace original failure")
        return run
    add("partial-consuming-subclass-refused", custom_constructor("partial"))
    add("raising-subclass-closes-escaped-generator", custom_constructor("raise"))
    add("partial-raising-subclass-keeps-primary", custom_constructor("partial-raise"))
    add("eager-subclass-generator-is-closed", custom_constructor("eager"))

    def deepcopy_before_count(obs):
        def factory(fixture):
            class Bomb:
                def __deepcopy__(self, memo):
                    fixture.events.append(["group-deepcopy"])
                    raise ProbeFailure("group deepcopy injected failure")
            return checkpoint(fixture, {}, [dict(params=[100], metadata=Bomb()),
                                             dict(params=[101])])
        pair = invoke_pair(candidate, reference, factory, groups=1)
        assert_pair(pair, obs, ProbeFailure)
        legacy = make_native(native["before"], groups=1)
        _, error = capture(lambda: legacy.load_state_dict(factory(legacy)))
        obs["legacy_error"] = None if error is None else exception(error)
        need(type(error) is ValueError, "old count-first ordering is retained as counterexample")
    add("group-deepcopy-before-count-validation", deepcopy_before_count)

    def absent_state_count(parameter_count=False):
        def run(obs):
            def factory(fixture):
                return {"param_groups": ([{"params": [100, 101]}] if parameter_count
                        else [{"params": [100]}, {"params": [101]}])}
            pair = invoke_pair(candidate, reference, factory, groups=1)
            assert_pair(pair, obs, ValueError)
            legacy = make_native(native["before"], groups=1)
            _, error = capture(lambda: legacy.load_state_dict(factory(legacy)))
            obs["legacy_error"] = None if error is None else exception(error)
            need(type(error) is KeyError, "old eager state access is retained as counterexample")
        return run
    add("group-count-before-missing-state", absent_state_count())
    add("parameter-count-before-missing-state", absent_state_count(True))

    def copy_order(obs):
        def factory(fixture):
            class CopyEvent:
                def __init__(self, number):
                    self.number = number
                def __deepcopy__(self, memo):
                    fixture.events.append(["group-deepcopy", self.number])
                    return self.number
            return checkpoint(fixture, groups=[
                dict(params=[100], copied=CopyEvent(0)),
                dict(params=[101], copied=CopyEvent(1))])
        pair = invoke_pair(candidate, reference, factory)
        assert_pair(pair, obs)
        n, r = pair[:2]
        need([e for e in n.events if e[0] == "group-deepcopy"] ==
             [e for e in r.events if e[0] == "group-deepcopy"] ==
             [["group-deepcopy", 0], ["group-deepcopy", 1]], "whole saved-group copy order")
        need(n.events.index(["group-deepcopy", 1]) <
             n.events.index(["install-state-and-groups"]), "copies complete before install")
    add("group-deepcopy-order-before-install", copy_order)

    def missing_state(obs):
        pair = invoke_pair(candidate, reference,
             lambda fixture: {"param_groups": checkpoint(fixture)["param_groups"]})
        assert_pair(pair, obs, KeyError)
        need(["install-state-and-groups"] not in pair[0].events,
             "missing state never reaches the native import seam")
    add("missing-state-refuses-before-install", missing_state)

    def names_and_global(obs):
        def factory(fixture):
            fixture.param_groups[0]["param_names"] = ["current-zero"]
            fixture.param_groups[1]["param_names"] = ["current-one"]
            return checkpoint(fixture, {100: {}, 101: {}, "global": {"epoch": 4}},
                  [dict(params=[100], lr=0.25),
                   dict(params=[101], lr=0.5, param_names=["saved-one"])])
        pair = invoke_pair(candidate, reference, factory)
        assert_pair(pair, obs)
        n, r, ni, ri = pair[:4]
        need(state_of(n)["global"] is ni["state"]["global"] and
             state_of(r)["global"] is ri["state"]["global"],
             "unmapped original metadata remains the same object")
        need(n.param_groups[0]["param_names"] == ["current-zero"] and
             n.param_groups[1]["param_names"] == ["saved-one"],
             "original name inheritance and override")
    add("param-names-and-unmapped-state", names_and_global)

    def defaults_case(algorithm):
        def run(obs):
            pair = invoke_pair(candidate, reference, checkpoint, algorithm=algorithm)
            assert_pair(pair, obs)
            if algorithm == 2:
                need(all(g["decoupled_weight_decay"] is True for g in pair[0].param_groups),
                     "AdamW final pass completes")
                legacy = make_native(native["before"])
                legacy.load_state_dict(checkpoint(legacy))
                obs["legacy_group_key_order"] = [list(g) for g in legacy.param_groups]
                need(list(legacy.param_groups[0]) != list(pair[0].param_groups[0]),
                     "original key-order discrepancy remains explicit")
        return run
    add("sgd-default-insertion-order", defaults_case(0))
    add("adamw-default-insertion-order", defaults_case(2))

    def explicit_options(obs):
        def factory(fixture):
            return checkpoint(fixture, groups=[
                dict(params=[100], fused=False, decoupled_weight_decay=False,
                     maximize=True, foreach=False, amsgrad=True),
                dict(params=[101], differentiable=False, capturable=False,
                     decoupled_weight_decay=False)])
        pair = invoke_pair(candidate, reference, factory)
        assert_pair(pair, obs)
        need(pair[0].param_groups[0]["maximize"] is True and
             pair[0].param_groups[0]["fused"] is False and
             all(g["decoupled_weight_decay"] is True for g in pair[0].param_groups),
             "explicit options retained except the original final AdamW overwrite")
    add("adamw-existing-options-and-final-overwrite", explicit_options)

    def missing_step(index):
        def run(obs):
            pair = invoke_pair(candidate, reference,
               lambda fixture: checkpoint(fixture,
                   {100: {"marker": 1} if index == 0 else {},
                    101: {"marker": 2} if index == 1 else {}}))
            assert_pair(pair, obs, KeyError)
            n = pair[0]
            need(["install-state-and-groups"] in n.events and
                 n.param_groups[index]["decoupled_weight_decay"] is False,
                 "state installed and current Adam defaults visible before failure")
            if index == 0:
                need("amsgrad" not in n.param_groups[1],
                     "later group has not yet acquired defaults")
            need(n.defaults == {"differentiable": False},
                 "base __setstate__ default precedes per-group work")
        return run
    add("missing-step-first-group-visible-progress", missing_step(0))
    add("missing-step-later-group-visible-progress", missing_step(1))

    def invalid_scalar(obs):
        class BadFloat:
            def __float__(self):
                raise ProbeFailure("float conversion injected failure")
        pair = invoke_pair(candidate, reference,
            lambda fixture: checkpoint(fixture, {100: {"step": BadFloat()}, 101: {}}))
        assert_pair(pair, obs, ProbeFailure)
        need(pair[0]._runtime.calls == [] and "amsgrad" not in pair[0].param_groups[1],
             "conversion failure occurs before constructor and later defaults")
    add("scalar-conversion-failure-progress", invalid_scalar)

    def constructor_failure(at):
        def run(obs):
            fault = ProbeFailure("scalar constructor injected failure")
            pair = invoke_pair(candidate, reference,
               lambda fixture: checkpoint(fixture,
                   {100: {"step": 3.0}, 101: {"step": 5.0}}),
               failure=fault, fail_at=at)
            assert_pair(pair, obs, ProbeFailure)
            n, r, _, _, ne, re = pair
            need(ne is re is fault, "original injected constructor failure is preserved")
            need(len(n._runtime.records) == len(r.boundary.records) == at - 1,
                 "only preceding scalar constructors completed")
            need(all(not record._closed for record in n._runtime.records),
                 "installed earlier scalar records are retained on later failure")
            need(all(g.get("decoupled_weight_decay") is not True for g in n.param_groups),
                 "AdamW final pass did not execute")
        return run
    add("first-scalar-constructor-failure", constructor_failure(1))
    add("later-scalar-constructor-failure-retains-first", constructor_failure(2))

    def successful_scalars(obs):
        obs["trials"] = []
        for code in (0, 4):
            detail = {}
            pair = invoke_pair(candidate, reference,
               lambda fixture: checkpoint(fixture,
                   {100: {"step": 3.0}, 101: {"step": 5.0}}), code=code)
            obs["trials"].append(detail)
            assert_pair(pair, detail)
            need(len(pair[0]._runtime.calls) == 2 and
                 all(g["decoupled_weight_decay"] is True for g in pair[0].param_groups),
                 "both constructor calls complete before final AdamW pass")
    add("scalar-call-encoding-and-final-adamw-pass", successful_scalars)

    def import_refusal(obs):
        fault = ProbeFailure("native transaction recording seam refused")
        n = make_native(candidate, install_failure=fault)
        before = visible(n)
        _, error = capture(lambda: n.load_state_dict(checkpoint(n)))
        obs.update(before=before, after=visible(n), events=n.events,
                   error=None if error is None else exception(error))
        need(error is fault and visible(n) == before and n._runtime.calls == [],
             "refused recording import preserves old public state and groups")
    add("native-import-seam-refusal-preserves-visible-state", import_refusal)

    def busy_membership(obs):
        n = make_native(candidate)
        n._busy = True
        _, busy = capture(lambda: n.load_state_dict(checkpoint(n)))
        fault = ProbeFailure("membership recording seam refused")
        other = make_native(candidate, membership_failure=fault)
        before = visible(other)
        _, error = capture(lambda: other.load_state_dict(checkpoint(other)))
        obs.update(busy_error=None if busy is None else exception(busy),
                   busy_events=n.events, membership_error=None if error is None else exception(error),
                   before=before, after=visible(other), events=other.events)
        need(type(busy) is RuntimeError and n.events == [] and
             error is fault and before == visible(other) and
             ["install-state-and-groups"] not in other.events,
             "original busy and membership barriers remain")
    add("original-busy-and-membership-barriers", busy_membership)

    def real_strings(obs):
        obs["trials"] = []
        method_code = candidate._cast_state_value_locked.__code__
        for value in ("", "keep", "unicode-\u03bb", "123"):
            captured, calls = [], []
            previous = sys.gettrace()
            def trace(frame, event, arg):
                if frame.f_code is method_code:
                    if event == "call":
                        calls.append(frame.f_locals.get("value"))
                    elif event == "return":
                        captured.append((frame.f_locals.get("items"), arg))
                return trace
            try:
                sys.settrace(trace)
                result = cast_native(candidate, value)
            finally:
                sys.settrace(previous)
            reference_value = cast_reference(reference, value)
            row = dict(input=value, native_result=result,
                       reference_result=reference_value,
                       recursive_call_inputs=calls,
                       returned_frame_count=len(captured))
            obs["trials"].append(row)
            need(len(captured) == 1 and len(calls) == 1 and calls[0] is value,
                 "pinned str constructor does not iterate recursive characters")
            generator, returned = captured[0]
            row["actual_generator_repr"] = str(generator)
            row["generator_code_qualname"] = generator.gi_code.co_qualname
            row["closed"] = generator.gi_frame is None
            need(returned == result == str(generator) and row["closed"],
                 "actual local generator repr is returned and generator is closed")
            need(type(result) is type(reference_value) is str and
                 result.startswith("<generator object ") and
                 reference_value.startswith("<generator object ") and
                 result != value and reference_value != value,
                 "both actual constructor rules replace the string with a real repr")
            # Keep both raw strings. Cross-process or cross-function addresses
            # and code qualnames are not erased, forged, or compared as equal.
        obs["original_strict_case_comparator_pass_claimed"] = False
    add("real-string-constructor-repr-and-unconsumed-generator", real_strings)
    return controls


def validate_sources(root, specification):
    raws = {name: read_whole(root, pin)
            for name, pin in specification["files"].items()}
    check_pin(Path(__file__).read_bytes(), specification["program"])
    component = json.loads(raws["component"])
    need(component["complete_before"] == raws["before"] and
         component["complete_after"] == raws["candidate"],
         "component embeds the exact whole before and candidate")
    check_pin(raws["before"].encode(), component["before"])
    check_pin(raws["candidate"].encode(), component["after"])
    data = raws["before"].encode()
    need(len(component["edits"]) == 4, "exact four whole-method edits")
    for edit in component["edits"]:
        check_pin(data, edit["current_before"])
        offset = edit["offset_in_current_before_bytes"]
        before, after = edit["before"].encode(), edit["after"].encode()
        need(data[offset:offset + len(before)] == before, "complete forward method at exact offset")
        data = data[:offset] + after + data[offset + len(before):]
        check_pin(data, edit["current_after"])
    need(data == raws["candidate"].encode(), "whole candidate forward reconstruction")
    for edit in reversed(component["edits"]):
        offset = edit["offset_in_current_before_bytes"]
        before, after = edit["before"].encode(), edit["after"].encode()
        need(data[offset:offset + len(after)] == after, "complete inverse method at exact offset")
        data = data[:offset] + before + data[offset + len(after):]
    need(data == raws["before"].encode() == component["complete_restored"].encode(),
         "whole original inverse reconstruction")
    raws["provisional"] = component["minimal_safety_revision"]["complete_provisional_candidate"]
    check_pin(raws["provisional"].encode(),
              component["minimal_safety_revision"]["provisional_candidate"])
    bundle = json.loads(raws["official_bundle"])
    need(bundle["repository"] == "pytorch/pytorch" and bundle["tag"] == "v2.15.0"
         and len(bundle["files"]) == 4, "exact pinned four-source bundle")
    official = {}
    for row in bundle["files"]:
        check_pin(row["body"].encode(), row)
        official[row["path"]] = row["body"]
    need(set(official) == {"torch/optim/optimizer.py", "torch/optim/sgd.py",
                           "torch/optim/adam.py", "torch/optim/adamw.py"},
         "exact original optimizer source modules")
    compiled = []
    for name, source in dict(raws, **official).items():
        if name not in ("component", "official_bundle"):
            compile(source, name, "exec")
            compiled.append(dict(name=name, identity=identity(source.encode())))
    need(len({e["method"] for e in component["edits"]}) == 4 and
         {e["method"] for e in component["edits"]} == {
             "_cast_state_value_locked", "_loaded_defaults",
             "_convert_loaded_steps_locked", "load_state_dict"}, "exact method set")
    before_tree, after_tree = ast.parse(raws["before"]), ast.parse(raws["candidate"])
    before_global = {n.name: ast.dump(n, include_attributes=False)
                     for n in before_tree.body if isinstance(n, ast.FunctionDef)}
    after_global = {n.name: ast.dump(n, include_attributes=False)
                    for n in after_tree.body if isinstance(n, ast.FunctionDef)}
    need(before_global == after_global, "complete original Owner-discovery function unchanged")
    before_class = extract_class(raws["before"], "_StateLoading")
    after_class = extract_class(raws["candidate"], "_StateLoading")
    before_methods = {n.name: n for n in before_class.body}
    after_methods = {n.name: n for n in after_class.body}
    need(set(before_methods) == set(after_methods), "no new or missing source methods")
    need(ast.dump(before_methods["_cast_native_locked"], include_attributes=False) ==
         ast.dump(after_methods["_cast_native_locked"], include_attributes=False),
         "complete native Tensor/Owner cast body unchanged")
    return raws, official, dict(whole_four_method_forward_and_inverse=True,
        complete_module_compile_results=compiled,
        whole_native_cast_and_owner_discovery_unchanged=True,
        pinned_Torch_source_version=bundle["tag"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repository).resolve(strict=True)
    output = Path(args.output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    report_path = output / "source-report.json"
    report = dict(schema=SCHEMA, status="ENTERED", checks=[],
        actual_CPython=True, actual_native=False, actual_HIA=False,
        actual_Torch_import=False, actual_Tensor_operations=False,
        complete_original_method_bodies_executed=True,
        real_Python_container_constructors=True,
        actual_threading_RLock=True,
        native_transaction_and_scalar_constructor_recording_seams=True,
        original_cases_or_comparators_modified=False,
        original_strict_case21_22_PASS_claimed=False,
        string_addresses_normalized=False, code_qualnames_modified=False,
        original_process_error=None, complete_inputs={})
    exit_code = 1
    try:
        input_path = Path(args.input).resolve(strict=True)
        input_raw = input_path.read_bytes()
        specification = json.loads(input_raw)
        need(specification["schema"] ==
             "heptatorch.optimizer.typed-load.recursive-container-source-input.v1",
             "exact SOURCE control input schema")
        report["input"] = dict(path=str(input_path), identity=identity(input_raw))
        report["complete_inputs"] = specification["files"]
        save(report_path, report)
        raws, official, validation = validate_sources(root, specification)
        classes, namespaces, reference = load_classes(raws, official)
        controls = make_controls(classes, namespaces, reference, validation)
        names = [name for name, _ in controls]
        need(names == specification["expected_case_names"] and len(names) == len(set(names)),
             "complete fixed unique control population and order")
        report["expected_case_names"] = names
        for name, function in controls:
            row = dict(name=name, status="ENTERED", observed={})
            report["checks"].append(row)
            save(report_path, report)
            try:
                function(row["observed"])
                row["status"] = "PASS"
            except BaseException as error:
                row["status"] = "FAIL"
                row["complete_original_error"] = exception(error)
                save(report_path, report)
                raise
            save(report_path, report)
        need(all(row["status"] == "PASS" for row in report["checks"])
             and len(report["checks"]) == len(names), "all complete controls passed")
        for name, pin in specification["files"].items():
            need(read_whole(root, pin) == raws[name], "all source inputs unchanged after controls")
        check_pin(Path(__file__).read_bytes(), specification["program"])
        need(input_path.read_bytes() == input_raw, "fixed input unchanged")
        report["status"] = PASS
        report["complete_control_count"] = len(report["checks"])
        exit_code = 0
    except BaseException as error:
        report["status"] = "FAIL"
        report["original_process_error"] = exception(error)
    finally:
        report["original_exit_code"] = exit_code
        fact = save(report_path, report)
        print(json.dumps(dict(schema=SCHEMA, status=report["status"],
                              original_exit_code=exit_code,
                              complete_report_identity=fact), sort_keys=True))
    return exit_code

if __name__ == "__main__":
    raise SystemExit(main())
