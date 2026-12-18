"""One exact collection-expression change per complete fixed parser source."""
import ast
import hashlib
import importlib.util
import sys
from pathlib import Path

BASES = {
    "join3470": dict(bytes=20757, sha256="40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3",
                     filename="join3470.py", function="functions"),
    "guard_relations": dict(bytes=14660, sha256="e8c6a97435f1e6734dff346c0256850081eca34c87a9957b22d4baccf5ab73bf",
                            filename="guard_relations.py", function="funcs"),
}
EDITS = {
    "join3470": (
        b"    matches = list(FUNCTION.finditer(raw))\n",
        b"    matches = _explicit_full_bytes_parse_cache.matches(\n"
        b"        \"join3470.functions:40e7b532da0be47b7bf9cb9c6f675b6e7e82c3cde37a69a389e02341701539b3\", raw,\n"
        b"        lambda: ((match[0], match[1]) for match in FUNCTION.finditer(raw)))\n"),
    "guard_relations": (
        b"    rows=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\\([^\\n]*\\n.*?^end\\n',raw,re.M|re.S))\n",
        b"    rows=_explicit_full_bytes_parse_cache.matches(\n"
        b"        \"guard_relations.funcs:e8c6a97435f1e6734dff346c0256850081eca34c87a9957b22d4baccf5ab73bf\", raw,\n"
        b"        lambda: ((m[0], m[1]) for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\\([^\\n]*\\n.*?^end\\n',raw,re.M|re.S)))\n"),
}

def need(value, message):
    if not value:
        raise AssertionError("fixed parser source derivation: " + message)

def pin(raw):
    need(type(raw) is bytes, "whole exact immutable source bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def functions(raw):
    lines = raw.splitlines(keepends=True)
    rows = [node for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
    need(len(rows) == len({node.name for node in rows}), "unique complete top-level definitions")
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno]) for node in rows}

def derive(raw, role):
    need(type(role) is str and role in BASES, "explicit fixed parser role")
    basis = BASES[role]
    need(pin(raw) == {name: basis[name] for name in ("bytes", "sha256")},
         "entire original fixed parser source")
    need(b"_explicit_full_bytes_parse_cache" not in raw, "new explicit capability name")
    before, after = EDITS[role]
    need(raw.count(before) == 1, "unique complete collection-expression anchor")
    offset = raw.index(before)
    candidate = raw[:offset] + after + raw[offset + len(before):]
    restored = candidate[:offset] + before + candidate[offset + len(after):]
    need(restored == raw, "entire original byte inverse")
    old, new = functions(raw), functions(candidate)
    need(list(old) == list(new), "every original definition and order")
    changed = [name for name in old if old[name] != new[name]]
    need(changed == [basis["function"]], "only fixed parser collection expression changes")
    old_node = next(node for node in ast.parse(raw).body
                    if isinstance(node, ast.FunctionDef) and node.name == basis["function"])
    new_node = next(node for node in ast.parse(candidate).body
                    if isinstance(node, ast.FunctionDef) and node.name == basis["function"])
    need(ast.dump(old_node.args) == ast.dump(new_node.args), "complete original callable signature")
    need(len(old_node.body) == len(new_node.body)
         and all(ast.dump(a) == ast.dump(b) for a, b in zip(old_node.body[1:], new_node.body[1:])),
         "all original dict construction, population/count guards and return remain active")
    compile(candidate, "explicit-whole-bytes-parser-cache:" + role, "exec",
            dont_inherit=True, optimize=0)
    proof = dict(
        schema="heptatorch.noalias3485.pure-parser-cache-source-derivation.v1",
        status="PASS_EXPLICIT_PURE_MATCH_CACHE_SOURCE_INVERSE_ONLY",
        role=role, basis=pin(raw), candidate=pin(candidate),
        edit=dict(offset=offset, before=before.decode(), after=after.decode()),
        complete_original_source_inverse=pin(restored),
        changed_complete_functions=changed,
        unchanged_complete_functions={name: pin(body) for name, body in old.items()
                                      if name != basis["function"]},
        original_signature_unchanged=True,
        original_dict_construction_and_all_guards_run_on_every_call=True,
        original_return_order_and_full_body_bytes_retained=True,
        cached_value="immutable whole-match/name byte pairs; complete parser tag and entire input bytes",
        fresh_match_list_each_call=True, fresh_original_dict_each_call=True,
        original_raw_and_gaps_remain_separate=True,
        external_helper_capability="_explicit_full_bytes_parse_cache",
        domain="fixed single-threaded call sites, unchanged regex globals, normal bytes/content observations; not bytes object identity",
        filesystem_reads_skipped=False, full_reader_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        performance_qualified=False, runtime_qualified=False)
    return candidate, proof

def inverse(candidate, original, role):
    expected, proof = derive(original, role)
    need(type(candidate) is bytes and candidate == expected, "entire exact derived parser source")
    row = proof["edit"]
    n, before, after = row["offset"], row["before"].encode(), row["after"].encode()
    need(candidate[n:n + len(after)] == after, "whole current inverse span")
    restored = candidate[:n] + before + candidate[n + len(after):]
    need(restored == original, "whole fixed original source restored")
    return restored, proof

def load_derived(raw, logical_path, role, cache, name):
    """Caller must retain its original complete reads, hashes and custody checks."""
    logical_path = Path(logical_path)
    need(logical_path.is_absolute(), "explicit original logical module path")
    candidate, proof = derive(raw, role)
    spec = importlib.util.spec_from_file_location(name, logical_path)
    need(spec is not None and spec.loader is not None, "ordinary Python module specification")
    module = importlib.util.module_from_spec(spec)
    module.__dict__["_explicit_full_bytes_parse_cache"] = cache
    sys.modules[name] = module
    filename = str(logical_path) + ":explicit-pure-match-cache-v1"
    exec(compile(candidate, filename, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, proof
