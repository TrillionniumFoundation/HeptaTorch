"""Check the specific ordering and lifetime changes without executing models."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import textwrap


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def same(left, right):
    return ast.dump(left, include_attributes=False) == ast.dump(right, include_attributes=False)


def function(tree, name):
    rows = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name]
    assert len(rows) == 1, name
    return rows[0]


def call_name(node):
    return ast.unparse(node.func) if isinstance(node, ast.Call) else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("original", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    names = ("SOURCE.py", "PHYSICAL_GATE_CHILD.py", "FULL_SEMANTIC_CORE.py", "RUN_SOURCE.py", "RUN_SOURCE_INPUTS.json")
    before = {name: (args.original / name).read_bytes() for name in names}
    after = {name: (args.candidate / name).read_bytes() for name in names}
    source_old, source_new = ast.parse(before["SOURCE.py"]), ast.parse(after["SOURCE.py"])
    query_old = function(source_old, "query_with_recorded_bindings")
    query_new = function(source_new, "query_with_recorded_bindings")
    assert same(query_old, query_new)
    uses = [node for node in ast.walk(query_new) if isinstance(node, ast.Name) and node.id == "physical_context"]
    assert len(uses) == 1
    assert call_name(query_new.body[0].value) == "gate_channel.child_gate"
    assert query_new.body[0].lineno <= uses[0].lineno <= query_new.body[0].end_lineno
    child = function(ast.parse(after["PHYSICAL_GATE_CHILD.py"]), "child_gate")
    original_calls = [node for node in ast.walk(child) if call_name(node) == "PG.physical_gate"]
    publications = [node for node in ast.walk(child) if call_name(node) == "self.put"
                    and "RESULT.json" in ast.unparse(node.args[0])]
    restores = [node for node in ast.walk(child) if isinstance(node, ast.For)
                and isinstance(node.iter, ast.Name) and node.iter.id == "MUTATED"]
    assert len(original_calls) == len(publications) == len(restores) == 1
    expected_restore = ast.parse(textwrap.dedent('''
        for name in MUTATED:
            if name in before:context[name]=before[name]
            else:context.pop(name,None)
    ''')).body[0]
    assert same(restores[0], expected_restore)
    assert original_calls[0].lineno < publications[0].lineno < restores[0].lineno
    roundtrips = [node for node in ast.walk(child) if call_name(node) == "canonical"
                  and node.args and call_name(node.args[0]) == "self.parse"]
    assert len(roundtrips) == 1 and roundtrips[0].lineno < publications[0].lineno
    old_physical = [node for node in ast.walk(source_old) if call_name(node) == "packed"
                    and "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib" in ast.unparse(node.args[0])]
    new_physical = [node for node in ast.walk(source_new) if call_name(node) == "packed"
                    and "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib" in ast.unparse(node.args[0])]
    assert len(old_physical) == len(new_physical) == 1 and same(old_physical[0], new_physical[0])
    deletes = [node for node in ast.walk(source_new) if isinstance(node, ast.For)
               and isinstance(node.iter, ast.Tuple)
               and [item.value for item in node.iter.elts if isinstance(item, ast.Constant)] == ["ssa", "declarations", "cfg"]]
    assert len(deletes) == 1
    expected_delete = ast.parse('for name in ("ssa","declarations","cfg"):del physical_context[name]').body[0]
    assert same(deletes[0], expected_delete)
    semantic = [node for node in ast.walk(source_new) if call_name(node) == "Core.verify"]
    assert len(semantic) == 1 and new_physical[0].lineno < deletes[0].lineno < semantic[0].lineno
    late = [node for node in ast.walk(source_new) if isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name) and node.value.id == "physical_context"
            and isinstance(node.slice, ast.Constant) and node.slice.value in ("ssa", "declarations", "cfg")
            and node.lineno > deletes[0].end_lineno]
    assert not late
    references = [node for node in ast.walk(source_new) if isinstance(node, ast.Name) and node.id == "physical_gate_proof"]
    assert len(references) == 2 and sum(isinstance(node.ctx, ast.Store) for node in references) == 1
    for name in ("three_original_groups", "verify", "_verify"):
        assert same(function(ast.parse(before["FULL_SEMANTIC_CORE.py"]), name),
                    function(ast.parse(after["FULL_SEMANTIC_CORE.py"]), name))
    assert before["RUN_SOURCE.py"] == after["RUN_SOURCE.py"]
    inputs = json.loads(after["RUN_SOURCE_INPUTS.json"])
    stage = inputs["stage"]
    assert stage["timeout_seconds"] == 180 and stage["memory_max_bytes"] == 2147483648
    assert stage["unit"] == "heptatorch-r47-c188-" + stage["name"] + "-followupv2.service"
    result = {"status": "PASS_SOURCE_TRANSPORT_DEPENDENCY_REVIEW_ONLY",
              "before": {name: identity(raw) for name, raw in before.items()},
              "after": {name: identity(raw) for name, raw in after.items()},
              "child_context_consumed_only_by_original_gate": True,
              "child_restore_exact_original_top_level_identity_after_roundtrip_and_durable_result": True,
              "original_complete_proof_expression_unchanged_and_executed_once": True,
              "parent_release_after_complete_durable_proof_before_five_models": True,
              "no_later_consumer_of_released_parent_fields": True,
              "original_semantic_and_query_callables_unchanged": True,
              "original_postcheck_runner_unchanged": True,
              "original_180_seconds_2_GiB_retained": True,
              "full_SOURCE_admission": None, "original_models_executed": False}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
