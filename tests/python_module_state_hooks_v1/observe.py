#!/usr/bin/env python3
"""Run the same checkpoint-composition observations against either backend.

The control cases contain no Tensor arithmetic.  The native cases require an
explicit HIA binary; Torch supplies the independently executed reference.
"""
from collections import OrderedDict
from contextlib import contextmanager
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys


def attempt(call):
    try:
        value = call()
        return {"returned": value}
    except Exception as error:
        return {"error": type(error).__name__, "message": str(error)}


def mapping(value):
    return {"items": list(value.items()),
            "metadata": list(getattr(value, "_metadata", {}).items())}


def incompatible(value):
    return {"missing": list(value.missing_keys),
            "unexpected": list(value.unexpected_keys), "repr": repr(value)}


def cases(nn):
    """Fixed cases; definitions are shared by the reference and candidate."""
    result = OrderedDict()

    def case(name):
        def register(function):
            result[name] = function
            return function
        return register

    def plain(name):
        value = nn.Module()
        value.label = name
        return value

    class Extra(nn.Module):
        def __init__(self, value, label="extra", events=None):
            super().__init__()
            self.value, self.label, self.events = value, label, events

        def get_extra_state(self):
            if self.events is not None:
                self.events.append(["get", self.label, self.value])
            return self.value

        def set_extra_state(self, value):
            if self.events is not None:
                self.events.append(["set", self.label, value])
            self.value = value

    @case("save_tree_hook_order")
    def save_tree_hook_order():
        events = []
        root = Extra({"root": 1}, "root", events)
        root.left = Extra([2, 3], "left", events)
        root.left.deep = Extra(None, "deep", events)
        root.right = Extra("right", "right", events)
        root.add_module("absent", None)
        for module in root.modules():
            module.register_state_dict_pre_hook(
                lambda m, p, k: events.append(["pre", m.label, p, k]))
            module.register_state_dict_post_hook(
                lambda m, d, p, md: events.append(
                    ["post", m.label, p, list(d), dict(md)]))
        saved = root.state_dict(prefix="model.", keep_vars=True)
        return {"events": events, "state": mapping(saved)}

    @case("shared_child_save_visits")
    def shared_child_save_visits():
        events = []
        root, child = plain("root"), Extra(5, "shared", events)
        root.first = child
        root.second = child
        child.register_state_dict_pre_hook(lambda m, p, k: events.append(["pre", p]))
        child.register_state_dict_post_hook(lambda m, d, p, md: events.append(["post", p]))
        return {"state": mapping(root.state_dict()), "events": events}

    @case("save_handle_remove_and_context")
    def save_handle_remove_and_context():
        events, module = [], plain("root")
        first = module.register_state_dict_pre_hook(lambda *args: events.append("first"))
        last = module.register_state_dict_post_hook(lambda *args: events.append("last"))
        with module.register_state_dict_pre_hook(lambda *args: events.append("context")):
            module.state_dict()
        first.remove()
        first.remove()
        module.state_dict()
        last.remove()
        module.state_dict()
        return events

    @case("save_pre_return_ignored")
    def save_pre_return_ignored():
        module = Extra(4)
        module.register_state_dict_pre_hook(lambda *args: {"ignored": 9})
        return mapping(module.state_dict())

    @case("save_public_post_mutates_in_place")
    def save_public_post_mutates_in_place():
        module = Extra({"v": 3})
        def post(m, state, prefix, metadata):
            state[prefix + "renamed"] = state.pop(prefix + "_extra_state")
            metadata["schema"] = "custom"
        module.register_state_dict_post_hook(post)
        destination = OrderedDict([("existing", 7)])
        destination._metadata = OrderedDict([("old", {"version": 8})])
        returned = module.state_dict(destination=destination, prefix="p.")
        return {"same": returned is destination, "state": mapping(returned)}

    @case("save_post_non_none_preserves_destination")
    def save_post_non_none_preserves_destination():
        module = Extra(5)
        def post(m, state, prefix, metadata):
            state["hook_added"] = 6
            return state
        module.register_state_dict_post_hook(post)
        destination = OrderedDict()
        outcome = attempt(lambda: module.state_dict(destination=destination))
        return {"outcome": outcome, "destination": mapping(destination)}

    @case("save_metadata_before_pre_hook")
    def save_metadata_before_pre_hook():
        module = Extra(1)
        module._version = 3
        module.register_state_dict_pre_hook(lambda m, p, k: setattr(m, "_version", 7))
        first = module.state_dict()
        second = module.state_dict()
        return [mapping(first), mapping(second)]

    @case("save_subclass_local_override")
    def save_subclass_local_override():
        events = []
        class Custom(Extra):
            def _save_to_state_dict(self, destination, prefix, keep_vars):
                events.append([prefix, keep_vars])
                destination[prefix + "before"] = "before"
                super()._save_to_state_dict(destination, prefix, keep_vars)
                destination[prefix + "after"] = "after"
        root = plain("root")
        root.child = Custom(9)
        return {"events": events, "state": mapping(root.state_dict(keep_vars=True))}

    @case("save_subclass_public_override")
    def save_subclass_public_override():
        events = []
        class Custom(Extra):
            def state_dict(self, *args, **kwargs):
                events.append([sorted(kwargs), kwargs.get("prefix"), kwargs.get("keep_vars")])
                saved = super().state_dict(*args, **kwargs)
                saved[kwargs.get("prefix", "") + "override"] = True
                return {"ignored_child_replacement": 1}
        root = plain("root")
        root.child = Custom(9)
        return {"events": events, "state": mapping(root.state_dict())}

    @case("save_private_root_replacement")
    def save_private_root_replacement():
        root = Extra(5)
        root._register_state_dict_hook(lambda m, d, p, md: {"replacement": 8})
        return root.state_dict()

    @case("save_private_child_replacement_ignored")
    def save_private_child_replacement_ignored():
        root = plain("root")
        root.child = Extra(5)
        root.child._register_state_dict_hook(lambda m, d, p, md: {"replacement": 8})
        return mapping(root.state_dict())

    @case("save_public_private_registration_conflict")
    def save_public_private_registration_conflict():
        root = plain("root")
        def hook(*args):
            return None
        handle = root.register_state_dict_post_hook(hook)
        outcome = attempt(lambda: root._register_state_dict_hook(hook))
        handle.remove()
        return {"outcome": outcome, "marked": getattr(hook, "_from_public_api", None)}

    @case("save_public_callable_without_attributes")
    def save_public_callable_without_attributes():
        class Hook:
            __slots__ = ()
            def __call__(self, *args):
                return None
        return attempt(lambda: plain("root").register_state_dict_post_hook(Hook()))

    @case("save_failure_after_earlier_child")
    def save_failure_after_earlier_child():
        events, destination = [], OrderedDict()
        root = plain("root")
        root.first, root.second = Extra(1), Extra(2)
        def fail(*args):
            events.append("fail")
            raise ValueError("deliberate pre failure")
        root.second.register_state_dict_pre_hook(fail)
        root.register_state_dict_post_hook(lambda *args: events.append("root-post"))
        outcome = attempt(lambda: root.state_dict(destination=destination))
        return {"outcome": outcome, "state": mapping(destination), "events": events}

    @case("load_tree_hook_order")
    def load_tree_hook_order():
        events = []
        root = Extra(0, "root", events)
        root.left = Extra(0, "left", events)
        root.left.deep = Extra(0, "deep", events)
        root.right = Extra(0, "right", events)
        for module in root.modules():
            def pre(m, state, prefix, md, strict, missing, unexpected, errors):
                events.append(["pre", m.label, prefix, list(state), dict(md), strict])
            def post(m, keys):
                events.append(["post", m.label, list(keys.missing_keys), list(keys.unexpected_keys)])
            module.register_load_state_dict_pre_hook(pre)
            module.register_load_state_dict_post_hook(post)
        source = OrderedDict([("_extra_state", 1), ("left._extra_state", 2),
                              ("left.deep._extra_state", 3), ("right._extra_state", 4)])
        source._metadata = OrderedDict((name, {"version": version}) for name, version in
                                      [("", 11), ("left", 12), ("left.deep", 13), ("right", 14)])
        returned = root.load_state_dict(source)
        return {"events": events, "outcome": incompatible(returned), "source": mapping(source)}

    @case("shared_child_load_visits")
    def shared_child_load_visits():
        events, root = [], plain("root")
        child = Extra(0, "shared", events)
        root.first, root.second = child, child
        child.register_load_state_dict_pre_hook(lambda m, s, p, *a: events.append(["pre", p]))
        child.register_load_state_dict_post_hook(lambda m, k: events.append(["post", m.value]))
        outcome = root.load_state_dict({"first._extra_state": 1, "second._extra_state": 2})
        return {"outcome": incompatible(outcome), "events": events, "final": child.value}

    @case("load_pre_rewrites_copy")
    def load_pre_rewrites_copy():
        source, module, events = {"legacy": 7}, Extra(0), []
        def pre(m, state, prefix, metadata, strict, missing, unexpected, errors):
            events.append([state is source, strict])
            state[prefix + "_extra_state"] = state.pop(prefix + "legacy") * 2
            return {"ignored": True}
        module.register_load_state_dict_pre_hook(pre)
        returned = module.load_state_dict(source)
        return {"outcome": incompatible(returned), "value": module.value,
                "source": source, "events": events}

    @case("load_pre_parent_changes_reach_child")
    def load_pre_parent_changes_reach_child():
        root, events = plain("root"), []
        root.child = Extra(0)
        def pre(m, state, prefix, *args):
            state["child._extra_state"] = 12
            state["child.extra"] = 8
        def child_pre(m, state, prefix, *args):
            events.append([type(state).__name__, list(state)])
            del state["child.extra"]
        root.register_load_state_dict_pre_hook(pre)
        root.child.register_load_state_dict_pre_hook(child_pre)
        return {"outcome": incompatible(root.load_state_dict({})), "value": root.child.value,
                "events": events}

    @case("load_post_clear_errors")
    def load_post_clear_errors():
        module, events = Extra(1), []
        def post(m, keys):
            events.append([list(keys.missing_keys), list(keys.unexpected_keys)])
            keys.missing_keys.clear()
            keys.unexpected_keys.clear()
        module.register_load_state_dict_post_hook(post)
        return {"outcome": incompatible(module.load_state_dict({"unknown": 9})), "events": events}

    @case("load_post_add_strict_errors")
    def load_post_add_strict_errors():
        module = plain("root")
        def post(m, keys):
            keys.missing_keys.append("required")
            keys.unexpected_keys.append("surplus")
        module.register_load_state_dict_post_hook(post)
        return attempt(lambda: module.load_state_dict({}))

    @case("load_post_add_nonstrict_errors")
    def load_post_add_nonstrict_errors():
        module = plain("root")
        def post(m, keys):
            keys.missing_keys.append("required")
            keys.unexpected_keys.append("surplus")
        module.register_load_state_dict_post_hook(post)
        return incompatible(module.load_state_dict({}, strict=False))

    @case("load_post_non_none")
    def load_post_non_none():
        module = Extra(0)
        module.register_load_state_dict_post_hook(lambda m, keys: {"bad": True})
        outcome = attempt(lambda: module.load_state_dict({"_extra_state": 5}))
        return {"outcome": outcome, "value": module.value}

    @case("load_hook_removal_context")
    def load_hook_removal_context():
        module, events = plain("root"), []
        first = module.register_load_state_dict_pre_hook(lambda *args: events.append("first"))
        last = module.register_load_state_dict_post_hook(lambda *args: events.append("last"))
        with module.register_load_state_dict_post_hook(lambda *args: events.append("context")):
            module.load_state_dict({})
        first.remove()
        first.remove()
        module.load_state_dict({})
        last.remove()
        module.load_state_dict({})
        return events

    @case("load_private_pre_without_module")
    def load_private_pre_without_module():
        module, events = Extra(0), []
        def pre(state, prefix, metadata, strict, missing, unexpected, errors):
            events.append([list(state), prefix, dict(metadata), strict])
            state["_extra_state"] = 6
        module._register_load_state_dict_pre_hook(pre)
        return {"outcome": incompatible(module.load_state_dict({})), "events": events,
                "value": module.value}

    @case("load_private_pre_with_module")
    def load_private_pre_with_module():
        module, events = Extra(0), []
        def pre(m, state, prefix, *args):
            events.append(m is module)
            state["_extra_state"] = 6
        module._register_load_state_dict_pre_hook(pre, with_module=True)
        return {"outcome": incompatible(module.load_state_dict({})), "events": events}

    @case("load_pre_error_messages_continue")
    def load_pre_error_messages_continue():
        module, events = Extra(0), []
        def pre(m, state, prefix, metadata, strict, missing, unexpected, errors):
            events.append(["pre", strict])
            errors.append("user supplied checkpoint error")
        module.register_load_state_dict_pre_hook(pre)
        module.register_load_state_dict_post_hook(lambda *args: events.append(["post"]))
        outcome = attempt(lambda: module.load_state_dict({"_extra_state": 9}, strict=False))
        return {"outcome": outcome, "events": events, "value": module.value}

    @case("load_failure_preserves_earlier_child")
    def load_failure_preserves_earlier_child():
        root, events = plain("root"), []
        root.first, root.second = Extra(0), Extra(0)
        def fail(*args):
            events.append("failure")
            raise ValueError("deliberate load failure")
        root.second.register_load_state_dict_pre_hook(fail)
        root.register_load_state_dict_post_hook(lambda *args: events.append("root-post"))
        outcome = attempt(lambda: root.load_state_dict({"first._extra_state": 1, "second._extra_state": 2}))
        return {"outcome": outcome, "values": [root.first.value, root.second.value], "events": events}

    @case("load_child_post_modifies_global_errors")
    def load_child_post_modifies_global_errors():
        root, events = plain("root"), []
        root.first, root.second = Extra(0), Extra(0)
        def post(m, keys):
            events.append([list(keys.missing_keys), list(keys.unexpected_keys)])
            keys.missing_keys.clear()
        root.second.register_load_state_dict_post_hook(post)
        return {"outcome": incompatible(root.load_state_dict({})), "events": events}

    @case("extra_state_only_save_and_load")
    def extra_state_only_save_and_load():
        source = {"nested": [1, True, None, "text"]}
        first, second = Extra(source), Extra(None)
        state = first.state_dict()
        outcome = second.load_state_dict(state)
        return {"same_export": state["_extra_state"] is source,
                "same_import": second.value is source,
                "state": mapping(state), "outcome": incompatible(outcome)}

    @case("extra_state_inherited_override")
    def extra_state_inherited_override():
        class Inherited(Extra):
            pass
        module = Inherited(3)
        saved = module.state_dict()
        module.load_state_dict({"_extra_state": 4})
        return {"state": mapping(saved), "value": module.value}

    @case("extra_state_instance_override_ignored")
    def extra_state_instance_override_ignored():
        module = plain("root")
        module.get_extra_state = lambda: "instance-only"
        module.set_extra_state = lambda value: setattr(module, "value", value)
        return {"state": mapping(module.state_dict()),
                "load": incompatible(module.load_state_dict({"_extra_state": 9}, strict=False)),
                "has_value": hasattr(module, "value")}

    @case("extra_state_getter_only")
    def extra_state_getter_only():
        class Getter(nn.Module):
            def get_extra_state(self):
                return 5
        module = Getter()
        saved = module.state_dict()
        return {"state": mapping(saved), "load": attempt(lambda: module.load_state_dict(saved))}

    @case("extra_state_setter_only_missing")
    def extra_state_setter_only_missing():
        class Setter(nn.Module):
            def set_extra_state(self, value):
                self.value = value
        module = Setter()
        return {"state": mapping(module.state_dict()),
                "strict": attempt(lambda: module.load_state_dict({})),
                "nonstrict": incompatible(module.load_state_dict({}, strict=False))}

    @case("extra_state_setter_only_present")
    def extra_state_setter_only_present():
        class Setter(nn.Module):
            def set_extra_state(self, value):
                self.value = value
        module = Setter()
        outcome = module.load_state_dict({"_extra_state": 8})
        return {"outcome": incompatible(outcome), "value": module.value}

    @case("extra_state_base_errors")
    def extra_state_base_errors():
        module = plain("root")
        return {"get": attempt(module.get_extra_state),
                "set": attempt(lambda: module.set_extra_state({}))}

    @case("extra_state_getter_failure")
    def extra_state_getter_failure():
        class Broken(nn.Module):
            def get_extra_state(self):
                raise LookupError("failed extra state")
        root, destination = plain("root"), OrderedDict()
        root.first, root.second = Extra(7), Broken()
        return {"outcome": attempt(lambda: root.state_dict(destination=destination)),
                "state": mapping(destination)}

    @case("extra_state_setter_failure")
    def extra_state_setter_failure():
        class Broken(nn.Module):
            def set_extra_state(self, value):
                self.started = value
                raise LookupError("failed extra restore")
        module, events = Broken(), []
        module.register_load_state_dict_post_hook(lambda *args: events.append("post"))
        outcome = attempt(lambda: module.load_state_dict({"_extra_state": 7}))
        return {"outcome": outcome, "started": module.started, "events": events}

    @case("load_none_child_and_null_state")
    def load_none_child_and_null_state():
        root = Extra(1)
        root.add_module("absent", None)
        return {"outcome": incompatible(root.load_state_dict({"_extra_state": None})),
                "value": root.value}

    @case("load_metadata_alias_and_no_metadata")
    def load_metadata_alias_and_no_metadata():
        events, module = [], Extra(0)
        source = OrderedDict([("_extra_state", 1)])
        source._metadata = OrderedDict([("", {"version": 4})])
        def pre(m, state, prefix, metadata, *args):
            events.append([dict(metadata), hasattr(state, "_metadata")])
            metadata["hook"] = True
        module.register_load_state_dict_pre_hook(pre)
        module.load_state_dict(source)
        module.load_state_dict({"_extra_state": 2})
        return {"events": events, "source": mapping(source)}

    @case("load_custom_local_override")
    def load_custom_local_override():
        events = []
        class Custom(Extra):
            def _load_from_state_dict(self, state, prefix, metadata, strict, missing, unexpected, errors):
                events.append(["override", prefix])
                super()._load_from_state_dict(state, prefix, metadata, strict, missing, unexpected, errors)
        module = Custom(0)
        module.register_load_state_dict_pre_hook(lambda *args: events.append(["pre"]))
        module.register_load_state_dict_post_hook(lambda *args: events.append(["post"]))
        return {"outcome": incompatible(module.load_state_dict({"_extra_state": 5})),
                "events": events, "value": module.value}

    @case("ordinary_state_regression")
    def ordinary_state_regression():
        root = plain("root")
        root.child = plain("child")
        root.register_parameter("missing_parameter", None)
        root.register_buffer("missing_buffer", None)
        return {"state": mapping(root.state_dict()),
                "load": incompatible(root.load_state_dict({})),
                "unexpected": incompatible(root.load_state_dict({"unknown": 9}, strict=False))}

    return result


def observe(backend, binary=None, trace_root=None):
    package = importlib.import_module(backend)
    observations = OrderedDict()
    for name, function in cases(package.nn).items():
        observations[name] = attempt(function)
    return {"format": "heptatorch.module-state-hooks.observations.v1",
            "backend": backend, "backend_version": getattr(package, "__version__", None),
            "observer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "cases": observations}


def compare(reference, candidate):
    expected, actual = reference["cases"], candidate["cases"]
    if reference["observer_sha256"] != candidate["observer_sha256"]:
        raise ValueError("reference and candidate must use the identical observer")
    missing, extra = sorted(expected.keys() - actual.keys()), sorted(actual.keys() - expected.keys())
    differences = {key: {"reference": expected[key], "candidate": actual[key]}
                   for key in expected.keys() & actual.keys() if expected[key] != actual[key]}
    return {"cases": len(expected), "passed": len(expected) - len(missing) - len(differences),
            "missing": missing, "extra": extra, "differences": differences,
            "pass": not missing and not extra and not differences}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=("torch", "heptatorch"))
    parser.add_argument("--bindings", type=Path)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--trace-root", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists; preserve earlier observations")
    if args.backend:
        if args.bindings is not None:
            sys.path.insert(0, str(args.bindings.resolve()))
        record = observe(args.backend, args.binary, args.trace_root)
    else:
        if args.reference is None or args.candidate is None:
            parser.error("choose --backend or provide --reference and --candidate")
        record = compare(json.loads(args.reference.read_text()), json.loads(args.candidate.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: value for key, value in record.items()
                      if key not in ("cases", "differences")}, sort_keys=True))
    if "pass" in record:
        return 0 if record["pass"] else 1
    print(f"recorded {len(record['cases'])} cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
