"""Conservative finite partitions of the frozen read-only HIA guard reader.

Every undecidable opaque comparison is split in both directions. A repeated
comparison of exactly the same operands has the same choice. No failed or
unfinished branch is discarded. This is source admission, never a tensor
interpreter or an expected-value generator for the original native tests.
"""
import hashlib
import itertools
import json
from pathlib import Path
import sys
import types

GUARD_SHA = "7a5295c1c8f99cae5a01dc65e09a8e689490551be939f44ce1bf147a45d1c7a5"
UNDECIDED = "bounded source guard: comparison is not decided by the declared complete bounds"
_IDS = itertools.count()


def need(value, message):
    if not value:
        raise ValueError("FE complete guard partition: " + message)


def load_guard(path=None):
    """Use a private module so the shared guard's comparison is never changed."""
    path = Path(path) if path is not None else Path(__file__).with_name("domain_guard.py")
    raw = path.read_bytes()
    need(len(raw) == 13667 and hashlib.sha256(raw).hexdigest() == GUARD_SHA,
         "the entire frozen bounded guard before import")
    name = "_fe99_private_guard_" + str(next(_IDS))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    finally:
        del sys.modules[name]
    need(path.read_bytes() == raw, "the frozen guard remained unchanged through import")
    return module


def serial(value, guard):
    if isinstance(value, guard.Symbol):
        return dict(symbol=value.name, offset=value.offset,
                    minimum=value.minimum, maximum=value.maximum)
    if isinstance(value, (list, tuple)):
        return [serial(v, guard) for v in value]
    if isinstance(value, dict):
        return {k: serial(v, guard) for k, v in value.items()}
    need(type(value) in (str, int, bool, type(None)), "complete explicitly serializable evidence")
    return value


class Split(Exception):
    def __init__(self, key, expression):
        self.key, self.expression = key, expression


def complete(guard, make_vm, name, arguments, check, *, entry=None,
             maximum_leaves=64, maximum_attempts=255):
    """Explore every opaque comparison partition and check every terminal.

    make_vm must create fresh readers/delegates and a fresh GuardVM on each
    replay. check is called with (value, vm) before a leaf can be admitted.
    An infeasible over-approximation that fails also fails this complete proof;
    the reader has no facility to guess away or suppress such a leaf.
    """
    need(type(maximum_leaves) is int and maximum_leaves > 0
         and type(maximum_attempts) is int and maximum_attempts > 0,
         "positive finite complete exploration budgets")
    original = guard.compare
    pending = [dict()]
    leaves, expressions, attempts = [], {}, 0
    try:
        while pending:
            need(attempts < maximum_attempts and len(leaves) < maximum_leaves,
                 "all branches must complete within the explicit exploration budget")
            choices = pending.pop()
            attempts += 1

            def compare(operation, a, b):
                try:
                    return original(operation, a, b)
                except ValueError as exc:
                    if str(exc) != UNDECIDED:
                        raise
                    expression = dict(operation=operation, left=serial(a, guard),
                                      right=serial(b, guard))
                    key = json.dumps(expression, sort_keys=True, separators=(",", ":"))
                    if key not in choices:
                        raise Split(key, expression) from None
                    return choices[key]

            guard.compare = compare
            vm = make_vm()
            try:
                value = vm.run(name, arguments, entry=entry)
                verification = check(value, vm)
            except Split as split:
                need(split.key not in choices, "a new undecided full expression")
                expressions[split.key] = split.expression
                for choice in (False, True):
                    expanded = dict(choices)
                    expanded[split.key] = choice
                    pending.append(expanded)
            else:
                leaves.append(dict(choices=[dict(expression=expressions[k], value=v)
                                            for k, v in sorted(choices.items())],
                                   returned=serial(value, guard), evidence=vm.evidence(),
                                   verification=serial(verification, guard)))
    finally:
        guard.compare = original
    need(not pending and leaves, "all split branches completed; no empty or partial PASS")
    return dict(schema="heptatorch.fe97-source-domains.complete-guard-partition.v1",
                guard_sha256=GUARD_SHA, attempts=attempts, leaf_count=len(leaves),
                split_expression_count=len(expressions), leaves=leaves,
                unfinished_branches=0, discarded_branches=0,
                entire_opaque_comparison_partition_checked=True,
                shared_guard_modified=False, tensor_computation_executed=False,
                original_numeric_predicates_still_required=True)
