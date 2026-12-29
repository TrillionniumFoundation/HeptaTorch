"""Prepare an exact-byte SOURCE transport revision; retain all original model gates."""
import argparse
import ast
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import zlib

ORIGINAL_MANIFEST = {"bytes": 12583, "sha256": "7195d3eaae56a899aeb091ead1531fc9f54e00e54827eb7fa0115772ce5acc94"}
OLD_UNIT = "heptatorch-r47-c188-f32-view-c6d8-source-v3-followupv2.service"
STAGE_NAME = "source-transport-39d4e389-v4-r2"
NEW_UNIT = "heptatorch-r47-c188-" + STAGE_NAME + "-followupv2.service"
EXPECTED = {
    "SOURCE.py": {"bytes": 36524, "sha256": "ccbc6cc189fb48fb0419f43b1b5d29f13748d56ac2ce6ccd79b60a5fb3058c77"},
    "PHYSICAL_GATE_CHILD.py": {"bytes": 12522, "sha256": "ba26bf41b432cc5d0fe937087fe16c3a5df999e357cd8d9a81f92c88af9a3d9f"},
    "FULL_SEMANTIC_CORE.py": {"bytes": 51673, "sha256": "dc4bb5a6100f44421e60f3d05e7a4f591b048b228ca6fa031ce167017e9248e8"},
    "QUERY_GROUP_TASK.py": {"bytes": 12997, "sha256": "3348ed957927e309c8c224e5d02c4f1186438e955e9b19817a86b3bffc777681"},
    "GRAPH_GROUP_CHILD.py": {"bytes": 4702, "sha256": "b11afbbcf052adfe9f593c9898dc7437f71b093ff8eb84bb5a45206695859d9c"},
    "RECORDED_BINDING_PRELUDE.py": {"bytes": 10451, "sha256": "a9d7937bcf600d7f0c83bf4a4f2812e69e8941e6e8b785ec6ed4dd7e5c30f8a4"},
    "RUN_SOURCE.py": {"bytes": 20020, "sha256": "a17c07a37fc184dd829a6a3a428c02c41258b38f2601ab1d71401adbc84f0f0e"},
    "RUN_SOURCE_INPUTS.json": {"bytes": 2294, "sha256": "f49b049a305d6806323f5589bc970ff127c45d9695ed17a35d418dc749c8253c"},
}
ENCODER = '''def enc(v):
 with io.StringIO()as stream:
  stream.writelines(json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(v))
  stream.write("\\n")
  return stream.getvalue().encode()
'''
CANONICAL = ENCODER.replace("def enc(v):", "def canonical(v):")
PHYSICAL_EXPRESSION = 'packed(out/"PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib",dict(physical=shape,original_SSA=physical_context["ssa"],full_declarations=physical_context["declarations"],full_CFG=physical_context["cfg"]))'


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def rewrite(before, output):
    after = dict(before)
    edits = []

    def replace(name, old, new, count=1):
        text = after[name].decode()
        assert text.count(old) == count, (name, old[:100], text.count(old), count)
        positions = []
        cursor = 0
        for _ in range(count):
            at = text.index(old, cursor)
            positions.append(at)
            cursor = at + len(old)
        changed = text.replace(old, new)
        # Reversal uses exact offsets, so repeated new text cannot make it ambiguous.
        back = changed
        shift = len(new) - len(old)
        for index, at in reversed(list(enumerate(positions))):
            location = at + index * shift
            assert back[location:location + len(new)] == new
            back = back[:location] + old + back[location + len(new):]
        assert back == text
        edits.append({"file": name, "before": pin(text.encode()), "after": pin(changed.encode()),
                      "positions": positions, "old_utf8": old, "new_utf8": new})
        after[name] = changed.encode()

    def assignment(name, constant, value):
        text = after[name].decode()
        matches = re.findall(r"^" + constant + r"=.*$", text, re.M)
        assert len(matches) == 1
        replace(name, matches[0], constant + "=" + json.dumps(value, separators=(",", ":")))

    for name, count in (("PHYSICAL_GATE_CHILD.py", 1), ("QUERY_GROUP_TASK.py", 1),
                        ("FULL_SEMANTIC_CORE.py", 2), ("GRAPH_GROUP_CHILD.py", 1),
                        ("RECORDED_BINDING_PRELUDE.py", 1)):
        replace(name, OLD_UNIT, NEW_UNIT, count)
    assignment("FULL_SEMANTIC_CORE.py", "GRAPH_CHILD", pin(after["GRAPH_GROUP_CHILD.py"]))

    # Both canonical identity assertions remain complete parse/encode comparisons.
    replace("PHYSICAL_GATE_CHILD.py", "def groups(g):", CANONICAL + "def groups(g):")
    replace("PHYSICAL_GATE_CHILD.py", '(json.dumps(payload,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()', "canonical(payload)", 2)
    replace("PHYSICAL_GATE_CHILD.py", '(json.dumps(self.parse(encoded),sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()', "canonical(self.parse(encoded))")
    replace("PHYSICAL_GATE_CHILD.py",
            '   A["result"]=self.put(self.root/"RESULT.json",encoded);A["complete_result_serialization_roundtrip_exact"]=True\n',
            '   A["result"]=self.put(self.root/"RESULT.json",encoded);A["complete_result_serialization_roundtrip_exact"]=True\n'
            '   # The existing query callable never consumes this child-only gate context again.\n'
            '   # Its complete return and all consumed fields are already durably published.\n'
            '   for name in MUTATED:\n'
            '    if name in before:context[name]=before[name]\n'
            '    else:context.pop(name,None)\n'
            '   need(set(context)==set(before)and all(context[name]is before[name]for name in before),"child-only gate working context restored after complete durable result")\n'
            '   A["gate_working_context_restored_before_query"]=True\n')

    replace("SOURCE.py", "import argparse,ast,concurrent.futures,hashlib,json,", "import argparse,ast,concurrent.futures,hashlib,io,json,")
    replace("SOURCE.py", 'def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()\n', ENCODER)
    replace("SOURCE.py", '  mark("all64_original14_SSA_CFG")\n',
            '  mark("all64_original14_SSA_CFG")\n'
            '  # Preserve the exact original complete proof before semantic-model forks.\n'
            '  physical_gate_proof=' + PHYSICAL_EXPRESSION + '\n'
            '  for name in ("ssa","declarations","cfg"):del physical_context[name]\n'
            '  need(not any(name in physical_context for name in ("ssa","declarations","cfg"))and physical_context["counts"]==VC.COUNTS,"complete physical proof durable before releasing unused parent working fields")\n')
    replace("SOURCE.py", '   "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib":' + PHYSICAL_EXPRESSION + ',',
            '   "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib":physical_gate_proof,')
    for constant, name in (("FULL_CORE", "FULL_SEMANTIC_CORE.py"), ("QUERY_TASK", "QUERY_GROUP_TASK.py"),
                           ("RECORDED_PRELUDE", "RECORDED_BINDING_PRELUDE.py"), ("PHYSICAL_GATE_CHILD", "PHYSICAL_GATE_CHILD.py")):
        assignment("SOURCE.py", constant, pin(after[name]))

    inputs = json.loads(after["RUN_SOURCE_INPUTS.json"])
    old_output = inputs["proposal_output"]
    old_script = inputs["stage"]["command"][4]
    inputs["actual_output"] = str(output / "actual")
    inputs["proposal_output"] = str(output / "proposal")
    inputs["stage"]["name"] = STAGE_NAME
    inputs["stage"]["unit"] = NEW_UNIT
    command = inputs["stage"]["command"]
    assert command.count(old_output) == command.count(old_script) == 1
    inputs["stage"]["command"] = [str(output / "controls/SOURCE.py") if arg == old_script else
                                    str(output / "proposal") if arg == old_output else arg for arg in command]
    assert inputs["stage"]["timeout_seconds"] == 180 and inputs["stage"]["memory_max_bytes"] == 2147483648
    assert inputs["stage"]["unit"] == "heptatorch-r47-c188-" + inputs["stage"]["name"] + "-followupv2.service"
    replace("RUN_SOURCE_INPUTS.json", after["RUN_SOURCE_INPUTS.json"].decode(), encode(inputs).decode())
    return after, edits


class Normalize(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, str):
            node.value = node.value.replace(NEW_UNIT, OLD_UNIT)
        return node

    def visit_Call(self, node):
        node = self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == "canonical":
            assert len(node.args) == 1 and not node.keywords
            template = ast.parse('(json.dumps(VALUE,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()', mode="eval").body
            for child in ast.walk(template):
                if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute) and child.func.attr == "dumps":
                    child.args = node.args
            return template
        return node


def assertions(raw):
    tree = Normalize().visit(ast.parse(raw))
    return collections.Counter(ast.dump(node, include_attributes=False) for node in ast.walk(tree)
                               if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need")


def verify(before, after, edits):
    for name in EXPECTED:
        assert pin(before[name]) == EXPECTED[name]
    back = dict(after)
    for edit in reversed(edits):
        name = edit["file"]
        assert pin(back[name]) == edit["after"]
        text = back[name].decode()
        old, new = edit["old_utf8"], edit["new_utf8"]
        shift = len(new) - len(old)
        for index, at in reversed(list(enumerate(edit["positions"]))):
            location = at + index * shift
            assert text[location:location + len(new)] == new
            text = text[:location] + old + text[location + len(new):]
        back[name] = text.encode()
        assert pin(back[name]) == edit["before"]
    assert back == before
    preserved = {}
    for name in ("SOURCE.py", "PHYSICAL_GATE_CHILD.py", "FULL_SEMANTIC_CORE.py", "QUERY_GROUP_TASK.py",
                 "GRAPH_GROUP_CHILD.py", "RECORDED_BINDING_PRELUDE.py", "RUN_SOURCE.py"):
        old, new = assertions(before[name]), assertions(after[name])
        assert not (old - new), (name, list((old - new).elements())[:2])
        preserved[name] = {"original_assertion_occurrences": sum(old.values()), "retained_assertion_occurrences": sum(new.values())}
    core_before, core_after = ast.parse(before["FULL_SEMANTIC_CORE.py"]), ast.parse(after["FULL_SEMANTIC_CORE.py"])
    for name in ("three_original_groups", "verify", "_verify"):
        old = next(node for node in core_before.body if isinstance(node, ast.FunctionDef) and node.name == name)
        new = next(node for node in core_after.body if isinstance(node, ast.FunctionDef) and node.name == name)
        assert ast.dump(old, include_attributes=False) == ast.dump(new, include_attributes=False)
    source_before, source_after = ast.parse(before["SOURCE.py"]), ast.parse(after["SOURCE.py"])
    old_query = next(node for node in ast.walk(source_before) if isinstance(node, ast.FunctionDef) and node.name == "query_with_recorded_bindings")
    new_query = next(node for node in ast.walk(source_after) if isinstance(node, ast.FunctionDef) and node.name == "query_with_recorded_bindings")
    assert ast.dump(old_query, include_attributes=False) == ast.dump(new_query, include_attributes=False)
    assert before["RUN_SOURCE.py"] == after["RUN_SOURCE.py"]
    return preserved


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest_raw = (args.original / "CONTROL_MANIFEST.json").read_bytes()
    assert pin(manifest_raw) == ORIGINAL_MANIFEST
    manifest = json.loads(manifest_raw)
    assert {p.relative_to(args.original).as_posix() for p in args.original.rglob("*") if p.is_file()} == set(manifest["files"]) | {"CONTROL_MANIFEST.json"}
    before = {name: (args.original / name).read_bytes() for name in manifest["files"]}
    assert all(pin(raw) == manifest["files"][name] for name, raw in before.items())
    assert all(not path.is_symlink() for path in args.original.rglob("*"))
    after, edits = rewrite(before, args.output)
    preserved = verify(before, after, edits)
    for name, raw in after.items():
        if name.endswith(".py"):
            ast.parse(raw)
    changed = {name: {"before": pin(before[name]), "after": pin(raw)} for name, raw in after.items() if raw != before[name]}
    relation = {"schema": "r47.source-transport.complete-control-inverse.v4", "original_manifest": ORIGINAL_MANIFEST,
                "changes": changed, "sequential_exact_edits": edits, "complete_inverse_equal": True,
                "original_assertions_retained": preserved, "full_original_semantic_callables_unchanged": True,
                "complete_query_callable_unchanged": True, "original_postcheck_runner_unchanged": True}
    relation_raw = encode(relation)
    after["CONTROL_TRANSPORT_INVERSE_V4.json.zlib"] = zlib.compress(relation_raw, 9)
    after["PARENT_CONTROL_MANIFEST_V3.json"] = manifest_raw
    schedule = {"schema": "r47.source-transport.schedule.v4", "original_manifest": ORIGINAL_MANIFEST,
                "source_budget": {"timeout_seconds": 180, "memory_max_bytes": 2147483648},
                "all_original_assertions_retained": True, "all_original_models_and_populations_unchanged": True,
                "complete_original_gate_return_preserved": True, "canonical_json_bytes_unchanged": True,
                "query_child_gate_context_restored_after_complete_durable_result": True,
                "parent_complete_physical_proof_saved_before_semantic_model_forks": True,
                "parent_ssa_declarations_cfg_released_only_after_complete_durable_proof": True,
                "new_processes": 0, "model_result_cache": False, "HIA_source_changes": False,
                "full_SOURCE_admission": None, "source_execution_required": True,
                "complete_inverse": {"compressed": pin(after["CONTROL_TRANSPORT_INVERSE_V4.json.zlib"]), "decoded": pin(relation_raw)}}
    after["CONTROL_TRANSPORT_SCHEDULE_V4.json"] = encode(schedule)
    args.output.mkdir(parents=True, exist_ok=False)
    controls = args.output / "controls"
    controls.mkdir()
    for name, raw in after.items():
        path = controls / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        assert path.read_bytes() == raw
    new_manifest = dict(manifest)
    new_manifest["files"] = {name: pin(raw) for name, raw in sorted(after.items())}
    (controls / "CONTROL_MANIFEST.json").write_bytes(encode(new_manifest))
    assert all((args.original / name).read_bytes() == raw for name, raw in before.items())
    assert (args.original / "CONTROL_MANIFEST.json").read_bytes() == manifest_raw
    report = {"status": "PASS_SOURCE_TRANSPORT_CONTROL_PREPARATION_ONLY", "original": str(args.original),
              "controls": str(controls), "changes": changed, "original_assertions_retained": preserved,
              "complete_inverse_equal": True, "all_original_inputs_unchanged": True,
              "manifest": pin((controls / "CONTROL_MANIFEST.json").read_bytes()),
              "source_budget": schedule["source_budget"], "full_SOURCE_admission": None}
    (args.output / "PREPARE_RESULT.json").write_bytes(encode(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
