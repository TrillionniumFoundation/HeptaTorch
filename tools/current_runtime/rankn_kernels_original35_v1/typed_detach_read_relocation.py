"""Exact correction of a successful-read address assertion; no native execution."""
import ast
import hashlib

ORIGINAL_SHA = "c01590c17cc50b259182379e4394b6d354e959ca8df6f3bd19b313c3cbee570e"
OWNERS_SHA = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
WRAPPER_FUNCTIONS = {
    "make_trial": "ef9304b5e6f8909aa9a9f38bb86db4a001bdac39630cc3c601b75fae501b0643",
    "step_impl": "1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171",
    "tensor_step": "b49b1976bcef58e247e3c65673fcc224ff082c24a0e01336ab5680bb98a2dc4f",
}
BEFORE = b'''        need(before_raw == after_raw and before["pointer"] == after["pointer"],
             "actual public metadata/raw reads leave every Owner byte unchanged")
'''
AFTER = b'''        need(before_raw == after_raw,
             "actual public metadata/raw reads leave every Owner byte unchanged")
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, rule):
    if not condition:
        raise ValueError(rule)


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(nodes, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                name = prefix + node.name
                result[name] = b"".join(lines[node.lineno - 1:node.end_lineno])
                visit(node.body, name + ".")
    visit(ast.parse(raw).body)
    return result


def derive(original, owners):
    need(sha(original) == ORIGINAL_SHA, "complete original failed helper identity")
    need(sha(owners) == OWNERS_SHA, "complete compiled portable Owner wrapper identity")
    for name, expected in WRAPPER_FUNCTIONS.items():
        anchor = ("fn " + name + "(").encode()
        need(owners.count(anchor) == 1, "unique complete wrapper function")
        start = owners.index(anchor)
        end = owners.index(b"\nend\n", start) + 5
        need(sha(owners[start:end]) == expected, "complete success-commit and refusal source")
    need(original.count(BEFORE) == 1, "one entire successful-read assertion anchor")
    changed = original.replace(BEFORE, AFTER, 1)
    need(changed.count(AFTER) == 1 and changed.replace(AFTER, BEFORE, 1) == original,
         "whole helper inverse restores every original byte")
    old, new = definitions(original), definitions(changed)
    need(set(old) == set(new), "no helper definition added or removed")
    allowed = {"Successor", "Successor.observe"}
    need({name for name in old if old[name] != new[name]} == allowed,
         "only the successful-query address conjunct changed")
    need(old["Successor.frame"] == new["Successor.frame"],
         "all refusal pointer and complete-byte rollback assertions remain exact")
    return changed, {
        "schema": "heptatorch.typed-detach.successful-read-relocation-source.v1",
        "original_sha256": ORIGINAL_SHA, "derived_sha256": sha(changed),
        "original_bytes": len(original), "derived_bytes": len(changed),
        "whole_file_inverse_exact": True,
        "replacements": [{"before": BEFORE.decode(), "after": AFTER.decode(), "count": 1}],
        "unchanged_definitions": {name: sha(old[name]) for name in sorted(old) if name not in allowed},
        "owners_sha256": OWNERS_SHA, "wrapper_function_sha256": WRAPPER_FUNCTIONS,
        "successful_query_full_owner_bytes_equal_required": True,
        "successful_commit_may_relocate_owner": True,
        "refusal_address_and_full_bytes_requirements_unchanged": True,
        "reference_values_changed": False, "native_execution_performed": False,
        "historical_failed_report_relabelled": False,
    }
