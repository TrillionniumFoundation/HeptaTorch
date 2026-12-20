#!/usr/bin/env python3
"""Run only the real warning observer/reader functions against explicit non-Torch fixtures."""
import argparse
import ast
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types
import warnings

HERE = Path(__file__).resolve().parent
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise ValueError("local-gradient-warning-control: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), "regular source")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    final = path.stat()
    need(len(raw) == before.st_size and all(
        getattr(before, field) == getattr(opened, field) == getattr(after, field) == getattr(final, field)
        for field in FIELDS), "complete source physical custody")
    need(expected is None or identity(raw) == expected, "complete source identity")
    return raw, dict(path=str(path), identity=identity(raw),
        physical={field: getattr(final, field) for field in FIELDS})


def selected(raw, path, functions):
    tree = ast.parse(raw, filename=str(path))
    compile(tree, str(path), "exec", dont_inherit=True, optimize=0)
    constants = {"GRADIENT_ACCESS_SCHEMA", "GRADIENT_WARNING_MESSAGE", "GRADIENT_WARNING_POLICY"}
    nodes = [node for node in tree.body if
        isinstance(node, ast.Assign) and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name) and node.targets[0].id in constants
        or isinstance(node, ast.FunctionDef) and node.name in functions]
    found = {node.targets[0].id if isinstance(node, ast.Assign) else node.name for node in nodes}
    need(found == constants | functions and len(nodes) == len(found), "whole unique production functions")
    namespace = dict(__file__=str(path), C=types.SimpleNamespace(need=need), sys=sys, warnings=warnings)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec",
                 dont_inherit=True, optimize=0), namespace)
    return namespace, tree


class FixtureTensor:
    def __init__(self, state, value, events=(), failure=None):
        self.is_leaf, self.requires_grad, self.retains_grad = state
        self._cdata = 17
        self.value, self.events, self.failure = value, events, failure
        self.actual_property_reads = 0

    @property
    def grad(self):
        self.actual_property_reads += 1
        for message, category, wrong_site in self.events:
            if wrong_site:
                warnings.warn_explicit(message, category, "unrelated-observer.py", 1)
            else:
                warnings.warn(message, category, stacklevel=2)
        if self.failure is not None:
            raise self.failure
        return self.value


def run(report):
    raw, contract_fact = whole(HERE / "source-contract.json")
    contract = json.loads(raw)
    root = HERE.parents[1]
    sources = {}
    for name in ("reference.py", "read.py", "warning_controls.py"):
        path = HERE / name
        relative = path.relative_to(root).as_posix()
        source, fact = whole(path, contract["complete_reference_files"][relative])
        sources[name] = source
        report["complete_source_inputs"].append(fact)
    report["complete_source_inputs"].insert(0, contract_fact)
    observe, observer_tree = selected(sources["reference.py"], HERE / "reference.py",
        {"verify_gradient_access", "observed_gradient"})
    reader, reader_tree = selected(sources["read.py"], HERE / "read.py",
        {"verify_gradient_access", "read_gradient_access"})
    need(observe["GRADIENT_WARNING_POLICY"] == reader["GRADIENT_WARNING_POLICY"] ==
         contract["local_gradient_warning_observation"], "complete contract and both literal policies")
    before = next(node for node in observer_tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "verify_gradient_access")
    after = next(node for node in reader_tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == "verify_gradient_access")
    need(ast.get_source_segment(sources["reference.py"].decode("utf-8"), before) ==
         ast.get_source_segment(sources["read.py"].decode("utf-8"), after),
         "same whole strict validator in observer and independent reader")
    lines = [index + 1 for index, line in enumerate(sources["reference.py"].splitlines())
             if line == b"            gradient = tensor.grad"]
    need(len(lines) == 1, "unique real compiled property-read line")
    filename, lineno = str(HERE / "reference.py"), lines[0]
    message = observe["GRADIENT_WARNING_MESSAGE"]
    exact = (message, UserWarning, False)
    value = object()
    failures = []
    accepted = []
    cases = [
        ("leaf-absent", (True, True, False), None, True, (), True),
        ("leaf-real-object", (True, True, False), value, False, (), True),
        ("deliberate-nonleaf-absent", (False, True, False), None, True, (exact,), True),
        ("retained-nonleaf-cleared", (False, True, True), None, True, (), True),
        ("retained-nonleaf-real-object", (False, True, True), value, False, (), True),
        ("untracked-leaf-absent", (True, False, False), None, True, (), True),
        ("missing-warning", (False, True, False), None, True, (), False),
        ("warning-on-leaf", (True, True, False), None, True, (exact,), False),
        ("wrong-warning-text", (False, True, False), None, True, ((message + " changed", UserWarning, False),), False),
        ("wrong-warning-category", (False, True, False), None, True, ((message, RuntimeWarning, False),), False),
        ("duplicate-warning", (False, True, False), None, True, (exact, exact), False),
        ("wrong-callsite", (False, True, False), None, True, ((message, UserWarning, True),), False),
        ("unexpected-real-return", (False, True, False), value, True, (exact,), False),
        ("unexpected-warning-for-present-gradient", (False, True, False), value, False, (exact,), False),
    ]
    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
        for name, state, result, absent, events, allowed in cases:
            target = FixtureTensor(state, result, events)
            event = {}
            action = dict(op="grad", target="target", expected=None if absent else {})
            prior_filters = warnings.filters
            prior_values = list(prior_filters)
            prior_showwarning = warnings.showwarning
            error = None
            actual = None
            try:
                actual = observe["observed_gradient"](target, event, action)
            except ValueError as exception:
                error = dict(type=type(exception).__name__, message=str(exception))
            need(target.actual_property_reads == 1, "the exact production helper reads the property once")
            need(warnings.filters is prior_filters and warnings.filters == prior_values
                 and warnings.showwarning is prior_showwarning, "restoration after acceptance or refusal")
            need((error is None) is allowed and bool(event.get("gradient_access")), "expected finite boundary")
            if allowed:
                need(actual is result, "the actual returned object is unchanged")
                parent = dict(operation="create", complete_fixture_action=dict(id="target"),
                    capture=dict(complete_tensor=dict(tensor_identity="17",
                        is_leaf=state[0], requires_grad=state[1])))
                previous = [parent]
                if state[2]:
                    previous.append(dict(operation="retain_grad",
                        complete_fixture_action=dict(target="target"), retain_grad_returned_None=True))
                checked = reader["read_gradient_access"](types.SimpleNamespace(need=need),
                    event, action, previous, filename, lineno)
                need(checked == event["gradient_access"], "independent reader retains the whole captured event")
                accepted.append(dict(name=name, event=copy.deepcopy(event), action=action, previous=previous))
            else:
                failures.append(name)
                need(event["gradient_access"]["policy_admitted"] is False,
                     "a refused warning cannot be marked admitted")
            report["controls"].append(dict(name=name, expected_acceptance=allowed,
                accepted=error is None, complete_event=event, failure=error,
                actual_property_reads=target.actual_property_reads, synthetic_non_Torch=True))
        deliberate = next(row for row in accepted if row["name"] == "deliberate-nonleaf-absent")
        repeated = []
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for unused in range(3):
                target = FixtureTensor((False, True, False), None, (exact,))
                event = {}
                observe["observed_gradient"](target, event, deliberate["action"])
                repeated.append(event)
        need(all(len(event["gradient_access"]["complete_warnings"]) == 1 for event in repeated),
             "local always records every new read even under an outer ignore filter")
        report["controls"].append(dict(name="three-explicit-new-reads", events=repeated,
            old_default_observed_count_not_reclassified=True, synthetic_non_Torch=True))
        for name, mutate in (
            ("reader-target-identity", lambda access: access.update(target_identity="18")),
            ("reader-target-state", lambda access: access["public_state"].update(is_leaf=True)),
            ("reader-policy-admitted", lambda access: access.update(policy_admitted=False)),
            ("reader-callsite", lambda access: access["callsite"].update(lineno=lineno + 1))):
            event = copy.deepcopy(deliberate["event"])
            mutate(event["gradient_access"])
            error = None
            try:
                reader["read_gradient_access"](types.SimpleNamespace(need=need), event,
                    deliberate["action"], deliberate["previous"], filename, lineno)
            except ValueError as exception:
                error = dict(type=type(exception).__name__, message=str(exception))
            need(error is not None, "pure reader refuses altered complete evidence")
            report["controls"].append(dict(name=name, complete_mutated_event=event,
                expected_acceptance=False, failure=error, synthetic_non_Torch=True))
        original = RuntimeError("explicit synthetic property exception")
        target = FixtureTensor((False, True, False), None, (exact,), original)
        event = {}
        caught = None
        prior_filters = warnings.filters
        try:
            observe["observed_gradient"](target, event, dict(expected=None))
        except RuntimeError as exception:
            caught = exception
        need(caught is original and target.actual_property_reads == 1
             and warnings.filters is prior_filters
             and event["gradient_access"]["read_returned"] is False
             and event["gradient_access"]["policy_admitted"] is False
             and len(event["gradient_access"]["complete_warnings"]) == 1,
             "preserve the actual primary property exception and its complete warning record")
        report["controls"].append(dict(name="original-property-exception", complete_event=event,
            original_exception_identity_preserved=True, synthetic_non_Torch=True))
    need(stderr.getvalue() == "", "local recording and refusal controls emit no warning stderr")
    for before in report["complete_source_inputs"]:
        unused, after = whole(before["path"], before["identity"])
        need(after == before, "all control sources remain physically unchanged")
    report["complete_source_after"] = copy.deepcopy(report["complete_source_inputs"])
    report["accepted_observer_boundaries"] = len(accepted)
    report["refused_observer_boundaries"] = len(failures)
    report["pure_reader_refusals"] = 4
    report["complete_controls"] = len(report["controls"])
    report["status"] = "PASS_LOCAL_GRADIENT_WARNING_SOURCE_CONTROLS_ONLY"


def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "isolated CPython3.12 -I -S -B source controls")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh complete control result")
    report = dict(schema="heptatorch.public.reference-local-gradient-warning-controls.v1",
        status="FAIL_INCOMPLETE_LOCAL_GRADIENT_WARNING_SOURCE_CONTROLS",
        native_executed=False, Torch_imported=False, Torch_executed=False,
        actual_reference_qualified=False, complete_source_inputs=[], controls=[])
    try:
        run(report)
    except BaseException as error:
        report["failure"] = dict(type=type(error).__name__, message=str(error),
            traceback=traceback.format_exc())
        raise
    finally:
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need(whole(args.output, identity(raw))[0] == raw, "whole complete control report readback")
    print(report["status"])


if __name__ == "__main__":
    main()
