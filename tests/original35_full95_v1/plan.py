"""Reuse every original full-matrix plan and census statement without editing it.

The original complete F64/Half physical qualifiers remain frozen. This module
extracts their complete contiguous plan, census, identity and final-count
statement blocks into named pure helpers. Only a function wrapper, indentation
and an explicit return are added; AST equality proves every original statement.
Current native admission and physical replay use the separately admitted
entry326 interfaces. No old full-qualifier PASS is transferred.
"""
import ast
import hashlib
import json
from pathlib import Path
import textwrap
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUBJECTS = {
    "f64": dict(path="tests/current_runtime_f64_readback.py",
        sha256="09473544f15e48e93c9dfcce5af0fb1edc3280dc868ad826b3c4a295ab5533e5",
        function="qualify_f64_48", census_begin="all original48 census, recipe, comparison and unclosed-scope statements",
        census_end="all original numeric input values",
        final_count="all48 distinct actual children and complete actual frame denominator",
        children=48, counts=[33, 12, 1, 2], input_values=1798174),
    "half": dict(path="tests/current_runtime_half_readback.py",
        sha256="c5ce33f1f5a6a4673cf82db86579ec067224631917db3bc63b83fe39c889c80b",
        function="qualify_half47", census_begin="historical reference producer kept distinct from actual736",
        census_end="original26+16+1+4 denominator",
        final_count="all47 distinct actual children and exact actual frame denominator",
        children=47, counts=[26, 16, 1, 4], input_values=908216),
}


def need(value, message):
    if not value:
        raise ValueError("complete original95 source plan: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def message(node):
    if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name) and node.value.func.id == "require"
            and len(node.value.args) == 2 and isinstance(node.value.args[1], ast.Constant)
            and isinstance(node.value.args[1].value, str)):
        return node.value.args[1].value
    return None


def assignment(node, name):
    return isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id == name


def one(nodes, predicate, label):
    found = [index for index, node in enumerate(nodes) if predicate(node)]
    need(len(found) == 1, "one complete original " + label)
    return found[0]


def wrapped(raw, nodes, name, arguments, return_expression):
    need(nodes and all(nodes[index].end_lineno < nodes[index + 1].lineno
                       for index in range(len(nodes) - 1)), "ordered complete statement block")
    lines = raw.decode().splitlines(keepends=True)
    fragment = "".join(lines[nodes[0].lineno - 1:nodes[-1].end_lineno])
    body = textwrap.dedent(fragment)
    source = "def " + name + "(" + arguments + "):\n" + textwrap.indent(body, "    ")
    if not source.endswith("\n"):
        source += "\n"
    source += "    return " + return_expression + "\n"
    function = ast.parse(source).body[0]
    expected = ast.dump(ast.Module(body=nodes, type_ignores=[]), include_attributes=False)
    observed = ast.dump(ast.Module(body=function.body[:-1], type_ignores=[]), include_attributes=False)
    need(observed == expected and isinstance(function.body[-1], ast.Return),
         "every original statement and assertion is unchanged")
    return source.encode(), dict(original_start_line=nodes[0].lineno,
        original_end_line=nodes[-1].end_lineno, original_fragment_bytes=len(fragment.encode()),
        original_fragment_sha256=sha(fragment.encode()), wrapped_bytes=len(source.encode()),
        wrapped_sha256=sha(source.encode()), added_return=return_expression,
        only_function_wrapper_indentation_and_return_added=True,
        complete_original_statement_AST_equal=True, original_predicates_changed=False)


def derive(kind, raw):
    subject = SUBJECTS[kind]
    need(sha(raw) == subject["sha256"], "entire unchanged original physical qualifier")
    tree = ast.parse(raw)
    index = one(tree.body, lambda node: isinstance(node, ast.FunctionDef) and node.name == subject["function"],
                "full physical qualifier")
    original_function = tree.body[index]
    statements = original_function.body
    context_index = one(statements, lambda node: isinstance(node, ast.With), "original package context")
    context = statements[context_index].body
    census_first = one(context, lambda node: message(node) == subject["census_begin"], "first census assertion")
    census_last = one(context, lambda node: message(node) == subject["census_end"], "last census assertion")
    need(census_last >= census_first, "complete ordered census")
    jobs_first = one(context, lambda node: assignment(node, "jobs"), "full job population")
    child_loop = one(context, lambda node: isinstance(node, ast.For) and isinstance(node.target, ast.Tuple)
                     and [item.id if isinstance(item, ast.Name) else None for item in node.target.elts]
                     == ["category", "name", "row", "spec", "wanted"], "full original child loop")
    need(jobs_first < child_loop and len(context[jobs_first:child_loop]) == 5,
         "original jobs assignment, three loops and one entry append")
    original_child = context[child_loop].body[:3]
    need(message(original_child[0]) in ("original native child creation recorded", "original child creation recorded")
         and assignment(original_child[1], "expected_name")
         and message(original_child[2]) == "exact original child recipe identity",
         "entire original actual-child identity block")
    final_index = one(context, lambda node: message(node) == subject["final_count"], "complete final child/frame census")
    chunks, proof = [], {}
    specs = [
        ("original_census", context[census_first:census_last + 1], "report, old_run, plan, bridge", "True"),
        ("original_jobs", context[jobs_first:child_loop], "plan, reference, old_run, report", "jobs"),
        ("original_name", [original_child[1]], "category, spec", "expected_name"),
        ("original_child_identity", original_child, "category, spec, row", "expected_name"),
        ("original_final_census", [context[final_index]], "report, results", "True"),
    ]
    child_body = context[child_loop].body
    replay_index = one(child_body, lambda node: message(node) in (
        "complete original cases, numerical loops, owner relations and assertions replay exactly",
        "complete original cases, numerical loops, owner relations and checks replay exactly"),
        "complete original replay comparison")
    specs.append(("original_replay_comparison", [child_body[replay_index]],
                  "details, cleanup, driver, row", "True"))
    nested = list(ast.walk(context[child_loop]))
    resource_index = one(nested, lambda node: message(node) in (
        "original resource failure and actual identical-request recovery sequence",
        "original resource failure and actual recovery sequence"),
        "complete original resource failure/recovery predicate")
    specs.append(("original_resource_recovery", [nested[resource_index]], "saved, details", "True"))
    if kind == "f64":
        progress_index = one(nested, lambda node: message(node) == "all original numeric batch progress writes compared",
                             "complete original numeric progress predicate")
        specs.append(("original_numeric_output", [nested[progress_index]], "case, details", "True"))
        output_index = one(child_body, lambda node: isinstance(node, ast.If)
                           and any(message(item) == "no additional original numeric output route"
                                   for item in node.body), "complete original nonnumeric output route")
        specs.append(("original_nonnumeric_output", [child_body[output_index]], "category, case", "True"))
        terminal_index = one(context, lambda node: message(node) == "every original non-NaN and NaN predicate passed",
                             "complete original numeric terminal")
        need(terminal_index > 0 and assignment(context[terminal_index - 1], "numeric"),
             "whole original numeric selection and result predicate")
        specs.append(("original_numeric_terminal", context[terminal_index - 1:terminal_index + 1],
                      "results", "True"))
    for name, nodes, arguments, returned in specs:
        chunk, row = wrapped(raw, nodes, name, arguments, returned)
        chunks.append(chunk)
        proof[name] = row
    source = b"\n\n".join(chunks)
    compile(source, "original_full95_" + kind + "_plan.py", "exec", dont_inherit=True, optimize=0)
    lines = raw.splitlines(keepends=True)
    full = b"".join(lines[original_function.lineno - 1:original_function.end_lineno])
    return source, dict(schema="heptatorch.original95.complete-plan-source-extraction.v1",
        kind=kind, original_path=subject["path"], original_file_sha256=sha(raw),
        original_full_qualifier_bytes=len(full), original_full_qualifier_sha256=sha(full),
        derived_bytes=len(source), derived_sha256=sha(source), helpers=proof,
        complete_original_request_plan_statements=True, complete_original_census_predicates=True,
        complete_original_child_identity_and_final_frame_predicates=True,
        complete_original_numeric_terminal=(kind == "f64"),
        entire_old_qualifier_reexecution_claimed=False, native_executed=False,
        old_native_PASS_transferred=False)


def bind(kind, output, current, inputs):
    subject = SUBJECTS[kind]
    original = current.module(ROOT / subject["path"], inputs, subject["sha256"],
                              "original_full95_" + kind + "_physical_source")
    raw = inputs.bind(ROOT / subject["path"], subject["sha256"])
    source, proof = derive(kind, raw)
    path = current.emit(Path(output) / (kind + "_original_plan.py"), source, inputs)
    current.emit(Path(output) / (kind + "_original_plan_derivation.json"), encoded(proof), inputs)
    result = types.ModuleType("original_full95_" + kind + "_pure_plan")
    result.__dict__.update(original.__dict__)
    result.__dict__["__file__"] = str(path)
    exec(compile(source, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    for name in proof["helpers"]:
        need(getattr(result, name).__code__.co_filename == str(path), "actual complete derived helper source")
    return result, proof
