"""Complete old readers and the real H source relocation, without a reference projection."""
import ast
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_inplace_not_v1"
FLOAT = ROOT / "tests/rankn_inplace_logical_float_discovery_v1"
spec = importlib.util.spec_from_file_location("fresh_inplace_reference_original_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
OWN = ("source.py", "reference.py", "freeze.py", "source-lock.json")


def lock():
    value = c.read(HERE / "source-lock.json")
    c.need(value["schema"] == "heptatorch.inplace-fresh-reference.complete-sources.v1", "explicit complete fresh reader input lock")
    for name, pin in value["original_sources"].items():
        c.need(c.identity(ROOT / name) == pin, (name, "whole immutable original reader/collector/resource source"))
    return value


def source_paths():
    value = lock()
    return {HERE / name for name in OWN} | {ROOT / name for name in value["original_sources"]}


def apply(raw, edits, label):
    text = raw.decode()
    for before, after, count in edits:
        c.need(count > 0 and text.count(before) == count and after not in text,
               (label, "whole forward replacement cardinality", before))
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        c.need(inverse.count(after) == count, (label, "whole inverse cardinality", after))
        inverse = inverse.replace(after, before)
    c.need(inverse.encode() == raw, (label, "every original byte restored"))
    return text, dict(original_bytes=len(raw), original_sha256=c.sha(raw),
        effective_bytes=len(text.encode()), effective_sha256=c.sha(text.encode()),
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def original_resource_profile():
    """Evaluate only the complete pinned literal profile expression, not its process main."""
    path = FLOAT / "resource.py"
    lock()
    tree = ast.parse(path.read_bytes())
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    assignments = [node for node in main.body if isinstance(node, ast.Assign)
                   and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                   and node.targets[0].id == "limits"]
    c.need(len(assignments) == 1, "one complete original resource-profile assignment")
    expression = assignments[0].value
    c.need(isinstance(expression, ast.Call) and isinstance(expression.func, ast.Name)
           and expression.func.id == "dict" and not expression.args, "original explicit keyword profile")
    for node in ast.walk(expression):
        c.need(isinstance(node, (ast.Call, ast.Name, ast.Load, ast.keyword, ast.Constant,
            ast.BinOp, ast.LShift, ast.Attribute)), "finite literal original resource expression")
        if isinstance(node, ast.Attribute):
            c.need(isinstance(node.value, ast.Name) and node.value.id == "args" and node.attr == "kind",
                   "only the explicit original discovery kind is external to literal limits")
    return eval(compile(ast.Expression(expression), str(path) + ":complete-original-profile", "eval"),
                {"__builtins__": {}, "dict": dict, "args": types.SimpleNamespace(kind="reference-discovery")})


def complete_fresh_sources(config):
    """Read all real producer paths and reproduce every recorded path-only edit."""
    pins = lock()["fixed_actual_H_reports"]
    root = Path(config["source_root"]).absolute()
    preparation = Path(config["source_preflight"]).absolute()
    derivation_path = root / "derivation.json"
    for label, path in (("source_preflight", preparation), ("source_derivation", derivation_path)):
        c.need(c.identity(path) == pins[label], (label, "complete fixed actual H source report"))
    preflight, derivation = c.read(preparation), c.read(derivation_path)
    c.need(preflight["status"] == "PASS_FULL_ORIGINAL_SOURCE_INVERSES_AND_ALL_POPULATIONS_SOURCE_ONLY"
           and preflight["changes"] == derivation and derivation["actual_root"] == str(root)
           and derivation["all_original_numeric_function_bodies_unchanged"] is True
           and derivation["all_original_resource_predicates_unchanged"] is True
           and derivation["qualification_transferred"] is False,
           "entire real preparation proof and explicit path-only scope")
    inputs = preflight["source_inputs"]
    c.need({path: c.identity(path) for path in inputs} == inputs,
           "every real pre-execution input exists at its original absolute path")
    changes = {}
    for relative, row in derivation["changes"].items():
        source = root.parent / "originals" / relative
        destination = root / relative
        c.need(c.identity(source) == row["original"] and c.identity(destination) == row["effective"],
               (relative, "full original and actual path-only source bytes"))
        raw = source.read_bytes()
        text, proof = apply(raw, [(a, b, 1) for a, b in row["edits"]], relative)
        c.need(text.encode() == destination.read_bytes(), "entire actual effective file reproduced")
        originals = [ast.dump(node, include_attributes=False) for node in ast.parse(raw).body
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        effective = [ast.dump(node, include_attributes=False) for node in ast.parse(text).body
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        c.need(originals == effective and row["all_function_class_bodies_unchanged"] is True,
               "all complete original numerical, alias and lifetime function bodies unchanged")
        changes[relative] = proof
    for original_path, row in derivation["all_nine_original_captured_inputs_preserved"].items():
        c.need(c.identity(row["actual"]) == row["effective"],
               (original_path, "every original captured dependency has an explicit complete actual file"))
    return dict(complete_preflight=preflight, complete_derivation=derivation,
        all_actual_source_inputs=inputs, whole_file_inverses=changes,
        preflight_file=dict(path=str(preparation), **c.identity(preparation)),
        derivation_file=dict(path=str(derivation_path), **c.identity(derivation_path)))


def float_model(config, source_proof):
    """Whole old 238-row model with only actual source paths and read-only I/O changed."""
    path = FLOAT / "read_model.py"
    lock()
    raw = path.read_bytes()
    changes = [
        ("SOURCE = Path('/tmp/HeptaTorch-inplace-float-not-discovery-source-v2')", "SOURCE = _ACTUAL_FLOAT_SOURCE", 1),
        ("ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')", "ROOT = _ACTUAL_SOURCE_ROOT", 1),
        ("    a = p.parse_args()\n", "    a = _READ_ARGUMENTS\n", 1),
        ("    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not a.output.exists(), 'fresh isolated complete reader')\n    a.output.mkdir(parents=True, exist_ok=False)\n",
         "    need(sys.flags.isolated and sys.flags.dont_write_bytecode, 'isolated complete fresh-reference reader')\n", 1),
        ("    freeze = json.loads((SOURCE / 'source-preflight.json').read_bytes())",
         "    freeze = _COMPLETE_FRESH_SOURCE_BINDING", 1),
        ("    categories, checked, seen, patterns = {}, [], set(), set()\n",
         "    categories, checked, seen, patterns = {}, [], set(), set()\n    complete_actual_rows = []\n", 1),
        ("            checked.append({'id': row['id'], 'operator': operation, 'row_sha256': hashlib.sha256(line.encode()).hexdigest(),",
         "            complete_actual_rows.append(row)\n            checked.append({'id': row['id'], 'operator': operation, 'row_sha256': hashlib.sha256(line.encode()).hexdigest(),", 1),
        ("'producer_freeze': ident(SOURCE / 'source-preflight.json')", "'producer_freeze': ident(_ACTUAL_SOURCE_PREFLIGHT)", 1),
        ("    (a.output / 'report.json').write_text(json.dumps(out, sort_keys=True, indent=2) + '\\n')\n    print(json.dumps({'status': out['status'], 'cases': 226, 'rows': 238, 'totals': dict(totals), 'report': ident(a.output / 'report.json')}, sort_keys=True))\n",
         "    return complete_actual_rows, out\n", 1),
    ]
    text, inverse = apply(raw, changes, "entire original actual238/476/model/physical reader")
    actual_root = Path(config["source_root"]).absolute()
    # Reader inputs from the whole real preparation proof, not a rewritten
    # historical source report. Every original model check executes.
    bridge = dict(complete_original_H_source_preflight=source_proof["complete_preflight"],
        complete_original_H_source_derivation=source_proof["complete_derivation"],
        sources=[dict(path=path, **pin) for path, pin in source_proof["all_actual_source_inputs"].items()],
        all_original_resource_limits=original_resource_profile())
    module = types.ModuleType("fresh_inplace_complete_original_float_model")
    module.__file__ = str(path)
    module.__dict__.update(_ACTUAL_FLOAT_SOURCE=actual_root / "tests/rankn_inplace_logical_float_discovery_v1",
        _ACTUAL_SOURCE_ROOT=ROOT, _ACTUAL_SOURCE_PREFLIGHT=Path(config["source_preflight"]),
        _COMPLETE_FRESH_SOURCE_BINDING=bridge,
        _READ_ARGUMENTS=types.SimpleNamespace(reference=Path(config["float_reference"]),
                                             control=Path(config["float_control"])))
    exec(compile(text, str(path) + ":actual-H-source-and-readonly-I/O", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, inverse
