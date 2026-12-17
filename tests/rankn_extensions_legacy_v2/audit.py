#!/usr/bin/env python3
"""Inventory all35 original baseline groups without running any of their code."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/qualify_current_runtime.py"
ORIGINAL_SHA = "ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(condition, message):
    if not condition:
        raise ValueError(message)


def build_audit():
    raw = ORIGINAL.read_bytes()
    need(identity(raw)["sha256"] == ORIGINAL_SHA, "the complete unchanged original35-group coordinator")
    tree, lines = ast.parse(raw), raw.splitlines(keepends=True)
    functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    assignments = {target.id: node.value for node in tree.body if isinstance(node, ast.Assign)
                   for target in node.targets if isinstance(target, ast.Name)}
    groups = ast.literal_eval(assignments["GROUPS"])
    timeouts = ast.literal_eval(assignments["SUITE_TIMEOUT_SECONDS"])
    forward = ast.literal_eval(assignments["FORWARD_PROOFS"])
    main = functions["main"]
    candidates = [value for node in ast.walk(main) if isinstance(node, ast.Dict)
                  for key, value in zip(node.keys, node.values)
                  if isinstance(key, ast.Constant) and key.value == "required_cases"]
    need(len(candidates) == 1, "one original complete numerical denominator")
    counts = ast.literal_eval(candidates[0])
    need(len(groups) == len(counts) == 35 and set(groups) == set(counts)
         and sum(counts.values()) == 16365, "all35 original groups and16,365 cases")
    fixture_class = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Fixtures")
    methods = {node.name: node for node in fixture_class.body if isinstance(node, ast.FunctionDef)}

    def span(nodes):
        return b"".join(lines[nodes[0].lineno - 1:nodes[-1].end_lineno])

    def evaluate(test, name):
        need({node.id for node in ast.walk(test) if isinstance(node, ast.Name)} <= {"name", "FORWARD_PROOFS"},
             "only original literal group selection is inspected")
        return bool(eval(compile(ast.Expression(test), str(ORIGINAL), "eval"),
                         {"__builtins__": {}}, dict(name=name, FORWARD_PROOFS=forward)))

    def branch(node, name):
        while isinstance(node, ast.If):
            if evaluate(node.test, name):
                return node.body
            if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
                node = node.orelse[0]
            else:
                return node.orelse
        raise ValueError("missing complete original group branch")

    def specialized(nodes, name):
        result = []
        for node in nodes:
            if isinstance(node, ast.If) and {n.id for n in ast.walk(node.test) if isinstance(n, ast.Name)} <= {"name"}:
                result.extend(specialized(node.body if evaluate(node.test, name) else node.orelse, name))
            else:
                result.append(node)
        return result

    runner = next(node for node in functions["runner_command"].body if isinstance(node, ast.If))
    qualifiers = [node for node in ast.walk(main) if isinstance(node, ast.If)
                  and any(isinstance(child, ast.Assign) and isinstance(child.value, ast.Call)
                          and isinstance(child.value.func, ast.Name) and child.value.func.id == "qualify_historical"
                          for child in node.body)]
    need(len(qualifiers) == 1, "one complete original final-qualification dispatch")
    source_files = {str(ORIGINAL.relative_to(ROOT)): identity(raw)}
    rows, used_methods = [], set()
    for name in groups:
        body = branch(runner, name)
        selected = specialized(body, name)
        selected_tree = ast.Module(body=selected, type_ignores=[])
        calls = [node for node in ast.walk(selected_tree) if isinstance(node, ast.Call)]
        fixtures = {call.func.attr for call in calls if isinstance(call.func, ast.Attribute)
                    and isinstance(call.func.value, ast.Name) and call.func.value.id == "fixtures"}
        if any(isinstance(call.func, ast.Call) and isinstance(call.func.func, ast.Name)
               and call.func.func.id == "getattr" and ast.unparse(call.func) == "getattr(fixtures, name)"
               for call in calls):
            fixtures.add(name)
        closure = set(fixtures)
        pending = list(fixtures)
        while pending:
            method = pending.pop()
            need(method in methods, "complete original fixture method: " + method)
            for call in ast.walk(methods[method]):
                if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                        and isinstance(call.func.value, ast.Name) and call.func.value.id == "self"
                        and call.func.attr in methods and call.func.attr not in closure):
                    closure.add(call.func.attr)
                    pending.append(call.func.attr)
        used_methods.update(closure)
        script = next(node.value for node in selected if isinstance(node, ast.Assign)
                      and any(isinstance(target, ast.Name) and target.id == "script" for target in node.targets))
        script_names = {node.id for node in ast.walk(script) if isinstance(node, ast.Name)}
        if script_names <= {"ROOT", "name"}:
            path = eval(compile(ast.Expression(script), str(ORIGINAL), "eval"),
                        {"__builtins__": {}}, dict(ROOT=ROOT, name=name))
            relative = str(path.relative_to(ROOT))
            source_files[relative] = identity(path.read_bytes())
        else:
            need(name == "generator131", "only generator uses an archive-restored entrypoint")
            relative = "<Fixtures.generator()['package']>/run.py"
        final = branch(qualifiers[0], name)
        final_tree = ast.Module(body=final, type_ignores=[])
        qualifier_names = sorted({node.id for node in ast.walk(final_tree)
                                  if isinstance(node, ast.Name) and node.id.startswith("qualify_")}
                                 | {node.attr for node in ast.walk(final_tree)
                                    if isinstance(node, ast.Attribute) and node.attr.startswith("qualify_")})
        if name in forward:
            qualifier_names = ["qualify_" + name]
        used_torch = any(isinstance(node, ast.Name) and node.id == "torch_python"
                         for node in ast.walk(selected_tree))
        used_torch = used_torch or any(any(isinstance(node, ast.Name) and node.id == "execute_process"
                                          for node in ast.walk(methods[item])) for item in closure)
        rows.append(dict(group=name, original_cases=counts[name], timeout_seconds=timeouts[name],
                         original_entrypoint=relative, original_entrypoint_expression=ast.unparse(script),
                         original_runner_branch=dict(**identity(span(body)), source=span(body).decode()),
                         direct_fixture_methods=sorted(fixtures), transitive_fixture_methods=sorted(closure),
                         top_level_route_requires_actual_Torch=used_torch,
                         original_final_qualifiers=qualifier_names,
                         original_final_qualification_branch=dict(**identity(span(final)), source=span(final).decode()),
                         selected_for_this_successor=name == "sum_f32_17",
                         exact2537_runtime_qualification_transferred=False,
                         status="EXECUTABLE_FULL_GROUP_ADAPTER; NATIVE_EXECUTION_NOT_ESTABLISHED_BY_THIS_AUDIT"
                         if name == "sum_f32_17" else "NO_EXACT2537_RUNTIME_QUALIFICATION_ESTABLISHED_BY_THIS_AUDIT"))
    previous = {
        "bool27": "tests/rankn_extensions_legacy_v1/qualification-v1.json",
        "integral24": "tests/rankn_extensions_legacy_v1/qualification-v1.json",
        "current35": "tests/rankn_extensions_current35_v3/result-v1.json",
    }
    for path in set(previous.values()):
        source_files[path] = identity((ROOT / path).read_bytes())
    need(sum(counts[name] for name in previous) == 86, "three prior2506 groups and86 cases")
    return dict(schema="heptatorch.extensions2537.legacy-baseline-audit.v2",
                original_groups=35, original_cases=16365, groups=rows,
                previous2506_group_receipts=previous, prior_results_transferred=False,
                remaining_after_separate2506_receipts=dict(groups=32, cases=16279),
                selected_group=dict(group="sum_f32_17", cases=17, sessions=33, frames=8194,
                                    entrypoint="tests/rankn_extensions_legacy_v2/run.py",
                                    complete_original_owner_replay_required=True),
                fixture_methods={name: dict(**identity(span([methods[name]])), source=span([methods[name]]).decode())
                                 for name in sorted(used_methods)},
                source_files=source_files,
                fixture_execution_performed=False, native_executed=False, Torch_executed=False,
                top_level_dependency_inventory_not_a_runtime_result=True,
                candidate_build_and_runtime_qualification_transferred=False,
                all35_groups_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = build_audit()
    with args.output.open("xb") as stream:
        stream.write((json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    print(json.dumps({key: report[key] for key in ("original_groups", "original_cases", "remaining_after_separate2506_receipts")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
