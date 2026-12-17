"""Whole-source specializations; every original byte must be recoverable."""
import ast
import hashlib


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def apply(raw, changes, label):
    original = raw.decode("utf-8")
    text = original
    for before, after, count in changes:
        if count <= 0 or text.count(before) != count or after in text:
            raise ValueError((label, "whole replacement cardinality", before, count))
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(changes):
        if inverse.count(after) != count:
            raise ValueError((label, "whole inverse cardinality", after, count))
        inverse = inverse.replace(after, before)
    if inverse.encode() != raw:
        raise ValueError((label, "complete original source inverse"))
    compile(text, label, "exec")
    return text, dict(label=label, original=pin(raw), effective=pin(text.encode()),
        complete_source_inverse=True,
        changes=[dict(before=a, after=b, occurrences=n) for a, b, n in changes])


def unchanged_definitions(original, effective, changed):
    def bodies(text):
        return {n.name: ast.dump(n, include_attributes=False)
                for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    before, after = bodies(original), bodies(effective)
    if set(before) != set(after) or any(before[k] != after[k] for k in before if k not in changed):
        raise ValueError("all untouched complete function/class ASTs")
    return sorted(set(before) - set(changed))
