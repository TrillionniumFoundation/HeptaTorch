"""Bind complete F64/Half entry predicates with exact data-alias successors."""
import ast
import hashlib
import json
from pathlib import Path
import textwrap
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ALIAS_PATH = ROOT / "tests/original35_data_alias_successor_v1/successor.py"
INTEGRATION = "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py"
INTEGRATION_SHA = "14b81bb1c2221160d558d596b2e7f49944e23f8e0163f3c11779977d42d44c61"
LEDGER_SHA = "6a029b9f9653be3e50557c03edfcce2543f5591fc115d85183f027dde9dd22a1"
ALIAS_SHA = "2279ef353ff102daa75a4a8d8e8295931cae9aa77060f75f472e85eed0df2048"
SUBJECTS = {
    "f64": ("tools/current_runtime/original35_activation1247_exact_dtype_bound_c234e40d5ee5/f64_sqrt_successor.py",
            "tools/current_runtime/successor_dtype_observers/f64_sqrt_successor.py", "SqrtOverlay"),
    "half": ("tools/current_runtime/canonical927_integration/semantic_half47.py",
             "tools/current_runtime/canonical927_integration/semantic_half47.py", "Successor"),
}


def need(value, message):
    if not value:
        raise ValueError("data-alias whole-entry integration: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(path.is_file() and before.st_nlink == 1, "one complete ordinary source file")
    raw = path.read_bytes()
    after = path.stat()
    keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in keys), "stable entire source read")
    pin = identity(raw)
    need(expected is None or pin["sha256"] == expected, "exact complete source identity: " + str(path))
    return raw, pin


def definition(raw, name, class_name=None):
    tree = ast.parse(raw)
    body = tree.body
    if class_name is not None:
        classes = [n for n in body if isinstance(n, ast.ClassDef) and n.name == class_name]
        need(len(classes) == 1, "one complete original class")
        body = classes[0].body
    nodes = [n for n in body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "one complete original predicate")
    node = nodes[0]
    need(not node.decorator_list, "undecorated exact predicate")
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def derive(original, row):
    need(identity(original) == dict(bytes=row["parent_bytes"], sha256=row["parent_sha256"]),
         "complete frozen parent function")
    raw = original
    for edit in row["edits"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and raw.count(old) == 1 and new not in raw, "one declared forward edit")
        raw = raw.replace(old, new, 1)
    restored = raw
    for edit in reversed(row["edits"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(restored.count(new) == 1, "one exact inverse edit")
        restored = restored.replace(new, old, 1)
    need(restored == original, "whole original predicate restored byte for byte")
    result = textwrap.dedent(raw.decode()).encode() if row["dedent"] else raw
    need(identity(result) == dict(bytes=row["derived_bytes"], sha256=row["derived_sha256"]),
         "entire emitted predicate identity")
    ast.parse(result)
    return result


def exact_callable(function, raw, path):
    actual = function.__func__ if isinstance(function, types.MethodType) else function
    need(isinstance(actual, types.FunctionType), "actual Python predicate")
    filename = str(Path(path).resolve(strict=True))
    need(actual.__code__.co_filename == filename, "actual original source filename")
    root = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    found = []

    def visit(code):
        for value in code.co_consts:
            if isinstance(value, types.CodeType):
                if value.co_qualname == actual.__code__.co_qualname:
                    found.append(value)
                visit(value)

    visit(root)
    need(len(found) == 1 and found[0] == actual.__code__,
         "actual callable equals the complete freshly compiled source")
    return actual


def verify_sources(repository=ROOT):
    repository = Path(repository).resolve(strict=True)
    inputs = {}

    def bound(path, pin=None):
        raw, observed = read(path, pin)
        inputs[str(Path(path).resolve(strict=True))] = observed
        return raw

    bound(Path(__file__).resolve())
    ledger_raw = bound(HERE / "entry_edits.json", LEDGER_SHA)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.original35.data-alias-entry-source.v1"
         and set(ledger["functions"]) == {"f64", "half", "half_terminal"}, "exact three predicate derivations")
    original_raw = bound(repository / INTEGRATION, INTEGRATION_SHA)
    original = types.ModuleType("alias_entry_original_typed_detach")
    original.__file__ = str(repository / INTEGRATION)
    exec(compile(original_raw, original.__file__, "exec", dont_inherit=True, optimize=0), original.__dict__)
    parents, derived, proofs = {}, {}, {}
    for kind, (logical, physical, class_name) in SUBJECTS.items():
        base = bound(repository / physical, original.BASE_PINS[logical])
        current, proof = original.derive(logical, base)
        previous, inverse = original.restore(logical, current)
        need(previous == base and inverse == proof and identity(current)["sha256"] == ledger["parents"][kind],
             "complete retained typed-detach predecessor and its whole-file inverse")
        parents[kind] = current
        fragment = definition(current, "wrap_entry", class_name)
        expected = derive(fragment, ledger["functions"][kind])
        actual = bound(HERE / ledger["functions"][kind]["file"], ledger["functions"][kind]["derived_sha256"])
        need(actual == expected, "complete emitted wrapper matches its declared source inverse")
        derived[kind] = actual
        proofs[kind] = dict(parent_file=identity(current), parent_function=identity(fragment),
                            derived_function=identity(actual), typed_detach_predecessor=proof,
                            whole_function_inverse=True, original_request_denominator=87 if kind == "f64" else 239)
    terminal = definition(original_raw, "half_terminal")
    actual = bound(HERE / "half_terminal.py", ledger["functions"]["half_terminal"]["derived_sha256"])
    need(actual == derive(terminal, ledger["functions"]["half_terminal"]), "complete independent Half terminal")
    derived["half_terminal"] = actual
    proofs["half_terminal"] = dict(parent_function=identity(terminal), derived_function=identity(actual),
                                   whole_function_inverse=True)
    bound(ALIAS_PATH, ALIAS_SHA)
    for path, pin in inputs.items():
        need(identity(Path(path).read_bytes()) == pin, "all complete source inputs unchanged")
    report = dict(schema="heptatorch.original35.data-alias-entry-admission.v1",
        status="PASS_COMPLETE_ENTRY_SOURCE_INVERSES_ONLY", functions=proofs, inputs=inputs,
        f64=dict(requests=87, prior_refusals=59, prior_successes=28, refusals=58, successes=29, aliases=1),
        half=dict(requests=239, prior_refusals=143, prior_successes=96, refusals=141, successes=98, aliases=2),
        original_numeric_view_detach_and_retained_error_predicates_preserved=True,
        original_recipe_code_modified=False, native_executed=False, Torch_executed=False,
        complete_original47_48_entrances_executed=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)
    return report, parents, derived


def prepare_entry(kind, original_method, original_entry, alias):
    """Return an executable whole entry, after the caller's actual source/build admission."""
    need(kind in SUBJECTS and isinstance(original_method, types.MethodType), "one actual bound original wrapper")
    report, parents, derived = verify_sources(alias.current.repository)
    original_path = Path(original_method.__func__.__code__.co_filename).resolve(strict=True)
    actual_raw, pin = read(original_path, report["functions"][kind]["parent_file"]["sha256"])
    need(actual_raw == parents[kind], "entire actual wrapper file is the retained typed-detach predecessor")
    original = exact_callable(original_method, actual_raw, original_path)
    alias_raw, _ = read(ALIAS_PATH, ALIAS_SHA)
    for name in ("prepare_entry", "request", "success", "frame", "observe"):
        exact_callable(getattr(alias, name), alias_raw, ALIAS_PATH)
    exact_callable(alias.current.recheck, alias_raw, ALIAS_PATH)
    need(alias.proof["completed"] == [] and "entry_source_integration" not in alias.proof,
         "new independently admitted alias successor for this complete entry")
    alias.current.recheck()
    filename = HERE / ("f64_entry.py" if kind == "f64" else "half_entry.py")
    namespace = dict(original.__globals__)
    namespace["__file__"] = str(filename.resolve(strict=True))
    if kind == "half":
        terminal_namespace = dict(original.__globals__)
        terminal_namespace["require"] = original.__globals__["need"]
        terminal_namespace["__file__"] = str((HERE / "half_terminal.py").resolve(strict=True))
        exec(compile(derived["half_terminal"], terminal_namespace["__file__"], "exec",
                     dont_inherit=True, optimize=0), terminal_namespace)
        namespace["_alias_half_terminal"] = terminal_namespace["half_terminal"]
    exec(compile(derived[kind], namespace["__file__"], "exec", dont_inherit=True, optimize=0), namespace)
    alias.proof["entry_source_integration"] = dict(report, actual_parent_file=dict(path=str(original_path), **pin))
    execute = namespace["wrap_entry"](original_method.__self__, original_entry, alias)

    def checked(driver):
        result = execute(driver)
        expected = report[kind]
        need(result["original_entry_requests"] == len(driver.operations) == expected["requests"]
             and result["actual_refusals"] == expected["refusals"]
             and result["actual_successful_data_aliases"] == expected["aliases"]
             and len(alias.proof["completed"]) == expected["aliases"], "complete original entry and exact alias census")
        alias.current.recheck()
        need(verify_sources(alias.current.repository)[0] == report
             and read(original_path)[0] == actual_raw, "all executed source inputs remain unchanged")
        return result

    return checked
