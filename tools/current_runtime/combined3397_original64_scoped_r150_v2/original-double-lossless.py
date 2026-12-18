"""Execute the unchanged original Python14-field/graph/Owner block on3397.

The entire original comparison block and its complete original helper functions
are extracted as AST without edits. Physical paths are supplied by an external
binding. JSON integers keep Python's exact integer semantics. No native binary
or Torch reference is executed by this diagnostic.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
EXPECTED_ORIGINAL = dict(bytes=12445, sha256="97c578fd6dbc41e3017735a897d898b3ca091cd7372b24721ddb3559bafdb7e0")
IDENTITY = dict(source=dict(bytes=11126583, sha256="dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a"),
                native=dict(bytes=12533760, sha256="e60c66ed129c5d8b5ed6956af5c8ea4343a1461491ca8591158f1bf06e043d98"))

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def need(value, text):
    if not value:
        raise ValueError(text)

def save(name, value):
    (HERE / name).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

result = dict(schema="heptatorch.combined3397.original14-lossless-comparison.r149.v1",
              status="RUNNING", identity=IDENTITY, native_executed=False, Torch_executed=False)
try:
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete original comparison")
    package_raw = (HERE / "package.json").read_bytes()
    package = json.loads(package_raw)
    bound = {}
    def get(path):
        path = Path(path)
        rel = str(path.relative_to(HERE))
        need(rel in package["inputs"], "declared complete input " + rel)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
             "ordinary independent input " + rel)
        raw = path.read_bytes()
        after = path.lstat()
        need(all(getattr(before, name) == getattr(after, name) for name in
                 ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
             "unchanged physical read " + rel)
        need(pin(raw) == package["inputs"][rel], "whole input identity " + rel)
        bound[rel] = pin(raw)
        return raw
    def obj(path):
        return json.loads(get(path))
    for rel in package["inputs"]:
        get(HERE / rel)
    original = get(HERE / "original14-compare.py")
    need(pin(original) == EXPECTED_ORIGINAL, "whole frozen original Python comparator")
    tree = ast.parse(original, filename="original14-compare.py")
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    def assigned(node, name):
        return isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets)
    start = next(i for i, node in enumerate(main.body) if assigned(node, "plan"))
    stop = next(i for i, node in enumerate(main.body) if isinstance(node, ast.For)
                and isinstance(node.target, ast.Tuple)
                and [getattr(x, "id", None) for x in node.target.elts] == ["filename", "wanted"])
    need(start < stop, "one complete original numerical and graph/Owner region")
    nodes = main.body[start:stop]
    need(isinstance(nodes[0], ast.Assign) and isinstance(nodes[-1], ast.Expr)
         and len([n for n in nodes if isinstance(n, ast.For)]) == 1
         and len([n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == "compare"]) == 1,
         "whole original block boundaries")
    block = ast.Module(body=nodes, type_ignores=[])
    original_dump = ast.dump(block, include_attributes=False)
    helpers = [node for node in tree.body if isinstance(node, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == "FIELDS" for t in node.targets)]
    helpers += [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in ("need", "read", "pin")]
    need(len(helpers) == 4, "all whole original comparison helper definitions")
    helper_ast = ast.Module(body=helpers, type_ignores=[])
    source_lines = original.decode("utf-8").splitlines(True)
    block_source = "".join(source_lines[nodes[0].lineno - 1:nodes[-1].end_lineno])
    save("unchanged-original-block.json", dict(
        whole_original=EXPECTED_ORIGINAL,
        complete_original_block_utf8=block_source,
        complete_original_block=pin(block_source.encode()),
        complete_original_AST_sha256=hashlib.sha256(original_dump.encode()).hexdigest(),
        complete_original_helpers_AST_sha256=hashlib.sha256(ast.dump(helper_ast, include_attributes=False).encode()).hexdigest(),
        all_original_ast_nodes_unmodified=True, integer_lossless_Python_json=True))
    obs_raw = get(HERE / "native/native-f32-double16/actual/report.json")
    obs = json.loads(obs_raw)
    reference_raw = get(HERE / "reference.json")
    reference = json.loads(reference_raw)
    plan_raw = get(HERE / "cases.json")
    binding = obj(HERE / "current-binding.json")
    summary = obj(HERE / "current-outer.json")
    terminal = obj(HERE / "terminal.json")
    need(obs["source"] == IDENTITY["source"] and obs["native"] == IDENTITY["native"],
         "whole actual3397 image binding")
    need(binding["status"] == "PASS_COMPLETE_OBSERVATION_ONLY",
         "complete actual original16 outer process")
    need(binding["actual_report"] == pin(obs_raw) == summary["rows"]["double"]["native_report"],
         "unchanged actual aggregate binding")
    need(summary["identity"] == IDENTITY and summary["status"] == "PASS_ORIGINAL_FROZEN64_OBSERVATION_ONLY",
         "entire original64 actual subject")
    need(pin(reference_raw) == dict(bytes=523727, sha256="b66dd998db307f80f15f3734759de0f0419bb525c82c2f75258a1b22d2934d1d"),
         "whole actual fixed double16 reference")
    need(reference["status"] == "PASS" and not reference["failed"] and not obs["observation_failed"]
         and not obs["functionality_incomplete"] and obs["native_executed"] and not obs["Torch_executed"],
         "complete original native and fixed reference16 populations")
    need(pin(plan_raw) == reference["case_source"] == obs["plan"], "whole original literal cases")
    need(terminal["exit_code"] == 0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
         and terminal["stderr_bytes"] == 0 and not terminal.get("timed_out", False)
         and not terminal["running_descendants_after_cleanup"], "original observer completed normally")
    for channel in ("stdout", "stderr"):
        need(pin(get(HERE / ("runner." + channel))) ==
             dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
             "complete original process stream")
    environment = dict(obs=obs, reference=reference, plan_raw=plan_raw, json=json, Path=Path,
                       stat=stat, hashlib=hashlib, sys=sys, N=HERE / "native", obj=obj)
    exec(compile(helper_ast, "original14-compare.py", "exec", dont_inherit=True, optimize=0), environment)
    exec(compile(block, "original14-compare.py", "exec", dont_inherit=True, optimize=0), environment)
    need(ast.dump(block, include_attributes=False) == original_dump, "original comparison AST stayed unchanged")
    rows, comparisons, differences = (environment[name] for name in ("rows", "comparisons", "differences"))
    need(len(rows) == 16 and all(row["forward_and_backward_completed"] and row["differing_fields"] == 0 for row in rows),
         "every original double16 operation and both backward rounds completed")
    need(not differences and len(comparisons) == 260 and all(row["tensor"] and row["fields"] == 14 and row["equal"] for row in comparisons),
         "all260 original14-field tensor comparisons")
    unsafe = 0
    def census(value):
        global unsafe
        if type(value) is int and abs(value) > (1 << 53) - 1:
            unsafe += 1
        elif isinstance(value, dict):
            for v in value.values():
                census(v)
        elif isinstance(value, list):
            for v in value:
                census(v)
    census(obs)
    for rel, wanted in list(bound.items()):
        need(pin(get(HERE / rel)) == wanted, "all original complete inputs remained unchanged")
    need((HERE / "package.json").read_bytes() == package_raw, "frozen package unchanged")
    result.update(status="PASS_ORIGINAL14_LOSSLESS_FIELDS_AND_LIFECYCLE",
        cases=16, tensor_snapshots=len(comparisons), field_comparisons=sum(row["fields"] for row in comparisons),
        differences=differences, rows=rows, comparisons=comparisons,
        actual_original_individual_rows_independently_read=16,
        original_AST_and_all_helper_definitions_unchanged=True,
        original_after_free_and_transactional_Owner_predicates_preserved=True,
        complete_json_integer_tokens_above_Javascript_safe_range=unsafe,
        all_inputs_unchanged=True, inputs=bound, original_fixed_reference_not_reexecuted=True,
        full_cold_and_custody_join_completed=False, full_pytorch_rewrite_complete=False)
except BaseException:
    result.update(status="FAIL_LOSSLESS_COMPARISON_RETAINED", traceback=traceback.format_exc())
    save("report.json", result)
    print(json.dumps({k:result[k] for k in ("status", "traceback")}, sort_keys=True), flush=True)
    raise
save("report.json", result)
print(json.dumps({k:result[k] for k in ("status", "cases", "tensor_snapshots", "field_comparisons",
      "actual_original_individual_rows_independently_read", "complete_json_integer_tokens_above_Javascript_safe_range")}, sort_keys=True), flush=True)
