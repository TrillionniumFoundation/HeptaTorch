#!/usr/bin/env python3
"""Exact, declared source derivations; no observer or native execution."""
import ast
import hashlib


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    result = {}

    def visit(nodes, parents=()):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                base = ".".join((*parents, node.name))
                name, occurrence = base, 1
                while name in result:
                    occurrence += 1
                    name = base + "#" + str(occurrence)
                start = min([node.lineno, *[x.lineno for x in node.decorator_list]])
                result[name] = b"".join(lines[start - 1:node.end_lineno])
                visit(node.body, (*parents, name.rsplit(".", 1)[-1]))

    visit(ast.parse(raw).body)
    return result


def derive(original, replacements, changed_definitions):
    """Only unique, recorded anchors may change; restore every original byte."""
    need(isinstance(original, bytes), "original source bytes are required")
    changed = original
    history = []
    for row in replacements:
        before, after = row["before"].encode(), row["after"].encode()
        need(before and before != after and row.get("count", 1) == 1,
             "one explicit nontrivial source transition is required")
        need(changed.count(before) == 1, "nonunique original transition: " + row["label"])
        need(after not in changed, "inverse transition already occurs: " + row["label"])
        changed = changed.replace(before, after, 1)
        history.append(dict(row, count=1))
    inverse = changed
    for row in reversed(history):
        before, after = row["before"].encode(), row["after"].encode()
        need(inverse.count(after) == 1, "nonunique inverse transition: " + row["label"])
        inverse = inverse.replace(after, before, 1)
    need(inverse == original, "whole original source inverse differs")
    old, new = definitions(original), definitions(changed)
    need(old.keys() == new.keys(), "a declaration was added or removed")
    actual = {name for name in old if old[name] != new[name]}
    need(actual == set(changed_definitions),
         "undeclared definition changes: " + repr(sorted(actual ^ set(changed_definitions))))
    compile(changed, "<explicit-admission-derivation>", "exec", dont_inherit=True, optimize=0)
    return changed, {
        "schema": "heptatorch.canonical-current-source-derivation.v1",
        "original_sha256": sha(original), "derived_sha256": sha(changed),
        "whole_file_inverse_exact": True, "replacements": history,
        "changed_definitions": sorted(actual),
        "unchanged_definition_sha256": {name: sha(raw) for name, raw in old.items() if name not in actual},
        "native_execution_performed": False,
        "original_case_or_expected_values_modified": False,
    }


def module_identity_derivation(original, source, image, canonical_source, canonical_image):
    """Change only top-level current SOURCE/IMAGE identities, never reference data."""
    lines = original.decode().splitlines(keepends=True)
    replacements = []
    targets = {"SOURCE", "IMAGE", "CURRENT_SOURCE", "CURRENT_IMAGE"}
    expected = {canonical_source: source, canonical_image: image}
    for node in ast.parse(original).body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        if not isinstance(node.targets[0], ast.Name) or node.targets[0].id not in targets:
            continue
        if not isinstance(node.value, ast.Constant) or node.value.value not in expected:
            continue
        before = "".join(lines[node.lineno - 1:node.end_lineno])
        old = node.value.value
        need(before.count(old) == 1, "one current identity literal in the complete assignment")
        replacements.append({
            "label": "explicit current identity " + node.targets[0].id,
            "before": before, "after": before.replace(old, expected[old]), "count": 1,
        })
    return derive(original, replacements, [])


def injection(original, relative, alias="current_admission"):
    """One explicit module-level loader; the loaded runtime binds itself on use."""
    need(alias not in definitions(original), "admission alias shadows a definition")
    lines = original.decode().splitlines(keepends=True)
    imports = [node for node in ast.parse(original).body
               if isinstance(node, ast.ImportFrom) and node.module == "pathlib"
               and any(item.name == "Path" and item.asname is None for item in node.names)]
    need(len(imports) == 1, "one module-level Path import is required")
    node = imports[0]
    before = "".join(lines[node.lineno - 1:node.end_lineno])
    depth = len(relative.split("/")) - 1
    block = (
        "import importlib.util as _successor_importlib\n"
        "_successor_path = Path(__file__).resolve().parents[" + str(depth) + "] / "
        "\"tools/current_runtime/canonical933_admission/runtime.py\"\n"
        "_successor_spec = _successor_importlib.spec_from_file_location("
        "\"canonical_current_admission\", _successor_path)\n"
        + alias + " = _successor_importlib.module_from_spec(_successor_spec)\n"
        "_successor_spec.loader.exec_module(" + alias + ")\n"
    )
    return {"label": "explicit current-source admission module", "before": before,
            "after": before + block, "count": 1}
