#!/usr/bin/env python3
"""Admit the exact scoped223/main2778 source constructor without executing native code."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NAMESPACE = "tools/current_runtime/scoped_common2778_union_v1/"
PEER = "reports/scoped_common2778_union_v1/root-conditional-gradient-source-review.json"
PINS = {
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/scoped_complete2487_v1/compose.py": {
        "bytes": 34058,
        "sha256": "da10159e9583b0c8bd7af2801552592d1b897f103a0d4964f6dd2f56f1d87e29"
    },
    "tools/current_runtime/scoped_complete2487_v1/source-edits.json": {
        "bytes": 2014486,
        "sha256": "eb4b66b512b110e6bedef3e377d890d3df40ce662bad2ce5827c1e90dd4eece5"
    },
    "reports/scoped_common2778_source_recovery_v1/actual50006093153/root-complete-source-readback.json": {
        "bytes": 717710,
        "sha256": "bca4657367ae75fdda67f6ad0665cff53304a5f3a4a34713f83a033acb827f08"
    },
    "tools/current_runtime/scoped_common2778_union_v1/patches.hepta": {
        "bytes": 122617,
        "sha256": "c39c70a63ba7550e2dffe0ddc1296a47e4f4773c69a5acbc543c69629f7f1930"
    },
    "tools/current_runtime/scoped_common2778_union_v1/source-edits.json": {
        "bytes": 1339928,
        "sha256": "27e1ba18b75dbc3c5dd13ada8d5b3b293751acc962f1c9455b7bbc28a1a30b89"
    },
    "tools/current_runtime/scoped_common2778_union_v1/compose.py": {
        "bytes": 39301,
        "sha256": "59d8699463187dabf707f623a8f3fc62b627d7eb55eaed511e84c2320f4dac9d"
    },
    "tools/current_runtime/scoped_common2778_union_v1/constructor-edits.json": {
        "bytes": 70961,
        "sha256": "8e7734791b51614bdce17bac732646f82a2d83180e6e44a6d5627f6299b8697e"
    },
    "tools/current_runtime/scoped_common2778_union_v1/model.py": {
        "bytes": 13691,
        "sha256": "a5dcf4c0dcd593fb7fdf7f67c8aca64547befc3c3d327e0376f7c9c2d87b5fbd"
    },
    "tools/current_runtime/scoped_common2778_union_v1/contract.json": {
        "bytes": 7745,
        "sha256": "9d84e34f20d2067fc9f1c8d5e4ced1e60b3bbec33cbe82acb13ffe23c38207a6"
    },
    "tools/current_runtime/scoped_common2778_union_v1/README.md": {
        "bytes": 6239,
        "sha256": "a6dabeac19d73a762779b1900cc265ffcdfcca4736d79ed91a41dc70fd500529"
    },
    "reports/scoped_common2778_union_v1/root-conditional-gradient-source-review.json": {
        "bytes": 252815,
        "sha256": "6e735bba00b483b6a86343068484b475c85aeaba9bc2952ff4ce3a3245e47907"
    }
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    need(type(raw) is bytes, "complete ordinary bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(raw, pin):
    need(identity(raw) == {key:pin[key] for key in ("bytes", "sha256")},
         "complete exact source bytes and digest")


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular physical source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, "whole stable physical source")
    return raw


def load(path, raw, name):
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete loaded module source remains fixed")
    return module


def code_value(code):
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_code", "co_names", "co_varnames",
              "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_linetable",
              "co_exceptiontable", "co_freevars", "co_cellvars")
    return (tuple(getattr(code, name) for name in fields),
            tuple(code_value(value) if isinstance(value, types.CodeType) else value
                  for value in code.co_consts))


def actual_code(module, path, raw):
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {}
    def collect(code):
        if code.co_name != "<module>":
            key = (code.co_qualname, code.co_firstlineno, code.co_name)
            expected.setdefault(key, []).append(code_value(code))
        for value in code.co_consts:
            if isinstance(value, types.CodeType):
                collect(value)
    collect(compiled)
    observed = {}
    for name, value in vars(module).items():
        if isinstance(value, types.FunctionType) and value.__module__ == module.__name__:
            observed[name] = value.__code__
        elif isinstance(value, type) and value.__module__ == module.__name__:
            for method_name, method in vars(value).items():
                if isinstance(method, (staticmethod, classmethod)):
                    method = method.__func__
                if isinstance(method, types.FunctionType):
                    observed[name+"."+method_name] = method.__code__
    tree = ast.parse(raw, filename=str(path))
    declared = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            declared.append(node.name)
        elif isinstance(node, ast.ClassDef):
            declared.extend(node.name+"."+method.name for method in node.body
                            if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)))
    need(set(observed) == set(declared), "every actual complete module/class function is accounted")
    for code in observed.values():
        key = (code.co_qualname, code.co_firstlineno, code.co_name)
        need(code_value(code) in expected.get(key, []),
             "entire actual CodeType including every nested code object equals complete physical source")
    return dict(path=str(path), source=identity(raw), actual_functions=sorted(observed),
                every_complete_actual_code_object_equal=True)


def python_source(raw, path):
    tree = ast.parse(raw, filename=str(path))
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name) and node.func.id == "need"]
    need(all(len(node.args) == 2 and not node.keywords for node in calls),
         "every actual source need call has both arguments")
    return dict(path=str(path), source=identity(raw), need_calls=len(calls),
                all_need_calls_have_two_arguments=True,
                complete_top_level_definitions=[node.name for node in tree.body
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))])


def constructor_inverse(producer, snapshots):
    path = NAMESPACE+"constructor-edits.json"
    row = json.loads(snapshots[path])
    need(row["schema"] == "heptatorch.scoped-common2778-union.constructor-edits.v1"
         and row["original_path"] == "tools/current_runtime/scoped_complete2487_v1/compose.py"
         and row["current_path"] == NAMESPACE+"compose.py"
         and len(row["edits"]) == 6, "the whole exact six-edit original constructor derivation")
    original, current = snapshots[row["original_path"]], snapshots[row["current_path"]]
    same(original, row["original"])
    same(current, row["current"])
    need(producer.rewrite(original, row) == current,
         "complete original constructor forward/position/global inverse")
    protected = row["preserved_complete_definitions"]
    need(set(protected) == {"need", "identity", "same", "positions", "rewrite", "load", "typed_scope"},
         "all seven whole original helpers remain protected")
    prior_tree, current_tree = ast.parse(original), ast.parse(current)
    for name, item in protected.items():
        body = item["body"].encode("ascii")
        same(body, item)
        need(original.count(body) == current.count(body) == 1,
             "complete helper including original newline extent unchanged")
        prior = [node for node in prior_tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
        actual = [node for node in current_tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
        need(len(prior) == len(actual) == 1
             and ast.get_source_segment(original.decode("ascii"), prior[0]).encode("ascii") == body.rstrip(b"\n")
             and ast.get_source_segment(current.decode("ascii"), actual[0]).encode("ascii") == body.rstrip(b"\n"),
             "protected whole helper equals its real AST definition")
    return dict(original=identity(original), current=identity(current),
        edits=6, protected_complete_definitions={name:{key:item[key] for key in ("bytes", "sha256")}
                                                for name,item in protected.items()},
        complete_forward=True, whole_position_inverse=True, whole_global_inverse=True)


def conditional_gradient(current, original, graph, raw):
    peer = json.loads(raw)
    need(peer["schema"] == "heptatorch.scoped-common2778.root-gradient-pointer-review.v1"
         and peer["status"] == "PASS_SOURCE_CONDITIONAL_POINTER_AND_SHAPE_PROOFS"
         and peer["parent_source"] == identity(original)
         and peer["limitations"]["source_only"] is True
         and peer["limitations"]["native_executed"] is False
         and peer["limitations"]["Torch_executed"] is False
         and peer["limitations"]["case12_fixed"] is False,
         "complete fixed conditional source proof remains explicitly bounded")
    rows = peer["complete_function_reads"]
    need(len(rows) == len({row["name"] for row in rows}) == 56,
         "all56 complete reviewed source bodies")
    for row in rows:
        same(current[row["name"]], row)
        need(row["complete_original_confirmed"] is True, "every reviewed body has complete original source")
    operations_allowed = {"bit.and", "bit.or", "bool.and", "bool.or", "buffer.load", "call",
        "compare.eq", "compare.ge", "compare.gt", "compare.le", "compare.lt", "compare.ne", "const",
        "int.add.wrap", "int.cast", "int.div.checked", "int.mul.wrap", "int.rem.checked",
        "int.shl.checked", "int.shr.checked", "int.sub.wrap", "select"}
    closures = peer["complete_read_only_closures"]
    need([row["root"] for row in closures] == ["typed_autograd217_gradient_valid",
         "tb220_grad_valid", "rankn_previous_private_tensor", "private_tensor"]
         and [row["functions"] for row in closures] == [22, 24, 15, 89],
         "all four complete stable-state read-only dependency closures")
    for row in closures:
        reached, todo = set(), [row["root"]]
        while todo:
            name = todo.pop()
            if name in reached:
                continue
            need(name in current and name != "terror", "only existing non-error read-only dependencies")
            reached.add(name)
            todo.extend(graph["all_ordered_named_calls"][name])
        identities = {item["name"]:item for item in row["complete_function_identities"]}
        need(len(identities) == len(row["complete_function_identities"]) == row["functions"]
             and reached == set(identities) and not row["missing"],
             "every full recursive dependency remains uniquely enumerated")
        operations, edges = set(), []
        for name in reached:
            same(current[name], identities[name])
            operations.update(value.decode("ascii") for value in re.findall(rb" = ([a-zA-Z0-9_.]+)\(", current[name]))
            edges.extend([name, target] for target in graph["all_ordered_named_calls"][name])
        need(operations == set(row["operations"]) and operations <= operations_allowed,
             "complete preserved closures perform only scalar operations and ordinary buffer reads")
        need(sorted(edges) == sorted(row["edges"]), "all complete named call occurrences in reviewed closures")
    for row in peer["whole_gradient_alias_comparisons"]:
        name = row["name"]
        before, after = current["ua2019_"+name], current["ua2071_"+name]
        same(before, row["old"])
        same(after, row["new"])
        mapped = before.replace(("fn ua2019_"+name+"(").encode(), ("fn ua2071_"+name+"(").encode(), 1)
        need(mapped.count(b'{"function":"private_tensor"}') == 1,
             "one actual private pointer callee in each complete gradient alias")
        mapped = mapped.replace(b'{"function":"private_tensor"}', b'{"function":"tb220_private_gradient"}', 1)
        need(mapped == after, "entire gradient pair differs only in definition name and proven pointer lookup")
    truth = []
    for common in (False, True):
        for zero in (False, True):
            for less_equal in (False, True):
                valid0, valid1 = common and zero, common and (zero or less_equal)
                truth.append(dict(common=common, iszero=zero, le=less_equal,
                    scratch0_gate=valid0, scratch1_gate=valid1, implication=not valid0 or valid1))
    need(truth == peer["scratch_monotonicity"]["exhaustive_boolean_implication"]
         and all(row["implication"] for row in truth),
         "every Boolean factor row preserves scratch0-implies-scratch1")
    need(peer["shape_equivalence"]["complete_reachable_loop_subgraphs_alpha_equal"] is True
         and peer["shape_equivalence"]["blocks"] == 6
         and peer["shape_equivalence"]["noncanonical_or_non223_routes_original_complete_function"] is True,
         "fixed complete six-block conditional shape proof")
    return dict(proof=identity(raw), bound_complete_functions=56,
        complete_read_only_closure_sizes=[22,24,15,89],
        complete_gradient_alias_pairs=3, scratch_boolean_rows=truth,
        exact_proof_preconditions_rebound=True, no_general_pointer_alias_added=True,
        arbitrary_descriptor_equivalence_claimed=False, case12_fixed=False,
        mode225_qualified=False, native_executed=False)


def check(main_source, donor_source):
    snapshots = {}
    for relative, pin in PINS.items():
        raw = read(ROOT/relative)
        same(raw, pin)
        snapshots[relative] = raw
    own_path = Path(__file__).resolve()
    own_raw = read(own_path)
    python_rows = [python_source(raw, ROOT/relative) for relative,raw in snapshots.items()
                   if relative.startswith(NAMESPACE) and relative.endswith(".py")]
    python_rows.append(python_source(own_raw, own_path))
    producer_path = ROOT/NAMESPACE/"compose.py"
    producer = load(producer_path, snapshots[NAMESPACE+"compose.py"], "scoped_common2778_source_gate_producer")
    need(producer.SUPPORT == {key:PINS[key] for key in producer.SUPPORT}
         and set(producer.SUPPORT) == set(PINS)-{NAMESPACE+name for name in (
             "patches.hepta","source-edits.json","compose.py","constructor-edits.json","model.py","contract.json","README.md")}-{PEER},
         "all complete producer input identities are the same source-gate dependencies")
    inverse = constructor_inverse(producer, snapshots)
    candidate, source = producer.compose(main_source, donor_source)
    need(source["status"] == "PASS_COMPLETE_MAIN2778_SCOPED223_SOURCE_INVERSES_ONLY"
         and source["functions"] == 2809 and source["main_functions"] == 2778
         and source["source_only"] is True and source["native_executed"] is False
         and source["observed_case12_legacy_coexistence_fixed"] is False,
         "exact complete candidate source-only admission")
    loaded_inputs = {}
    legacy = producer.load("tools/current_runtime/legacy_autograd_session_v1/compose.py",
                           "scoped_common2778_source_gate_legacy", loaded_inputs)
    original = legacy.units(main_source, producer.HEADER, 2778)
    current = legacy.units(candidate, producer.HEADER, 2809)
    model_path = ROOT/NAMESPACE/"model.py"
    model = load(model_path, snapshots[NAMESPACE+"model.py"], "scoped_common2778_source_gate_model")
    model_proof = model.check(original, current)
    ledger = json.loads(snapshots[NAMESPACE+"source-edits.json"])
    for key in ("frameCases", "oldFrameDifferentialCases", "headerCases", "admissionCases",
                "releaseCases", "shapeCases", "metadataCases", "unactivated_case12_still_refused"):
        need(model_proof[key] == ledger["routing_model"][key], "whole independent routing model census: "+key)
    need(model_proof["separate225_not_admitted"] is True and model_proof["native_executed"] is False,
         "source model does not promote a later mode or native qualification")
    pointer = conditional_gradient(current, main_source, source["complete_current_call_graph"], snapshots[PEER])
    contract = json.loads(snapshots[NAMESPACE+"contract.json"])
    need(contract["schema"] == "heptatorch.scoped-common2778-union.contract.v1"
         and contract["original_main"] == identity(main_source)
         and contract["immutable_scoped_donor"] == identity(donor_source)
         and contract["candidate"] == identity(candidate)
         and contract["changed_functions"] == ledger["changed_names"]
         and contract["added_functions"] == ledger["added_names"]
         and contract["functions"] == source["functions"]
         and contract["mode"]["explicit225_compatible_lineage_included"] is False,
         "complete published source contract equals the actual derived aggregate")
    actual_objects = [
        actual_code(producer, producer_path, snapshots[NAMESPACE+"compose.py"]),
        actual_code(model, model_path, snapshots[NAMESPACE+"model.py"]),
        actual_code(legacy, ROOT/"tools/current_runtime/legacy_autograd_session_v1/compose.py",
                    snapshots["tools/current_runtime/legacy_autograd_session_v1/compose.py"])]
    for relative, raw in snapshots.items():
        need(read(ROOT/relative) == raw, "all complete source-gate inputs remain unchanged")
    need(read(own_path) == own_raw, "complete running source-gate source remains unchanged")
    return dict(schema="heptatorch.scoped-common2778-union.source-check.v1",
        status="PASS_COMPLETE_SCOPED223_MAIN2778_SOURCE_GATE_ONLY",
        original_source=identity(main_source), donor_source=identity(donor_source), source=identity(candidate),
        functions=2809, complete_source_admission=source,
        complete_constructor_inverse=inverse, complete_Python_source_checks=python_rows,
        complete_actual_module_code=actual_objects, complete_routing_source_model=model_proof,
        complete_conditional_gradient_source=pointer,
        source_only=True, native_executed=False, compiler_executed=False,
        public_qualification="HOLD", case12_fixed=False, mode225_qualified=False,
        complete_inputs={str(ROOT/relative):identity(raw) for relative,raw in snapshots.items()},
        actual_checker=dict(path=str(own_path), source=identity(own_raw)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--donor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    main_path, donor_path = args.main.resolve(strict=True), args.donor.resolve(strict=True)
    main_raw, donor_raw = read(main_path), read(donor_path)
    proof = check(main_raw, donor_raw)
    need(read(main_path) == main_raw and read(donor_path) == donor_raw,
         "both entire aggregate inputs remain exact throughout the complete gate")
    proof["input_paths"] = dict(main=str(main_path), donor=str(donor_path))
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2)+"\n")
    print(json.dumps({key:proof[key] for key in (
        "status", "functions", "original_source", "donor_source", "source",
        "source_only", "case12_fixed", "mode225_qualified", "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
