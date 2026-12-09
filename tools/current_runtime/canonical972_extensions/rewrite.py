#!/usr/bin/env python3
"""Whole-byte and complete definition inverse for explicit source-admission changes."""
import ast
import hashlib

sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def definitions(raw):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    functions = {}
    globals_ = {}
    for index, node in enumerate(tree.body):
        fragment = "".join(lines[node.lineno - 1:node.end_lineno]).encode()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            need(node.name not in functions, "one top-level named definition")
            functions[node.name] = fragment
        else:
            globals_[index] = (ast.dump(node, include_attributes=False), fragment)
    return functions, globals_


def derive(raw, replacements, changed_definitions, changed_global_sites=0):
    adapted = raw
    for before, after, count in replacements:
        before, after = before.encode(), after.encode()
        need(before and before != after and adapted.count(before) == count,
             "all explicit original source-admission sites required")
        adapted = adapted.replace(before, after)
    inverse = adapted
    for before, after, count in reversed(replacements):
        before, after = before.encode(), after.encode()
        need(inverse.count(after) == count, "unambiguous whole source-admission inverse")
        inverse = inverse.replace(after, before)
    need(inverse == raw, "complete source bytes must invert exactly")
    old, old_globals = definitions(raw)
    new, new_globals = definitions(adapted)
    need(old.keys() == new.keys(), "complete definition inventory preserved")
    changed = {name for name in old if old[name] != new[name]}
    need(changed == set(changed_definitions), "only declared source-admission definitions may change")
    need(old_globals.keys() == new_globals.keys(), "complete global statement inventory preserved")
    globals_changed = [index for index in old_globals if old_globals[index] != new_globals[index]]
    need(len(globals_changed) == changed_global_sites, "only declared metadata global sites may change")
    compile(adapted, "<explicit-source-admission-successor>", "exec", dont_inherit=True, optimize=0)
    return adapted, dict(original_sha256=sha(raw), adapted_sha256=sha(adapted),
        whole_file_inverse_verified=True, complete_definition_inventory_preserved=True,
        changed_definitions=sorted(changed), changed_global_statement_indices=globals_changed,
        unchanged_definition_sha256={name:sha(body) for name,body in old.items() if name not in changed},
        replacement_sites=sum(count for before,after,count in replacements),
        replacements=[dict(before=a,after=b,count=n) for a,b,n in replacements],
        numeric_predicates_changed=False, native_execution_performed=False)
