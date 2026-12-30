"""Explicit source/data adapters around the complete original test functions.

The numerical comparison, 84-word Owner decoder, population census, and wire
transport bodies are retained.  Added enum-to-width/name entries are confined
to a separately instantiated noAD observer and producer namespace.
"""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
from types import SimpleNamespace


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def identity(st):
    return tuple(getattr(st, field) for field in (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns", "st_uid", "st_gid"))


def read(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "physical input without symlink components")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular input link")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        need(identity(os.fstat(fd)) == identity(before), "opened exact input")
        parts = []
        while True:
            part = os.read(fd, 1 << 20)
            if not part:
                break
            parts.append(part)
        raw = b"".join(parts)
        need(identity(os.fstat(fd)) == identity(before), "unchanged input during complete read")
    finally:
        os.close(fd)
    need(identity(path.lstat()) == identity(before) and len(raw) == before.st_size, "complete stable input EOF")
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "full input pin: " + str(path))
    return raw


def source_inputs(repository, manifest):
    repository = Path(repository).resolve(strict=True)
    rows = {}
    for name, wanted in sorted(manifest.items()):
        path = PurePosixPath(name)
        need(not path.is_absolute() and ".." not in path.parts and str(path) == name,
             "fixed relative source input")
        raw = read(repository / name, wanted)
        rows[name] = pin(raw)
    return rows


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def edit(raw, before, after):
    old, new = before.encode(), after.encode()
    need(raw.count(old) == 1, "unique whole-source adaptation site")
    at = raw.index(old)
    result = raw[:at] + new + raw[at + len(old):]
    need(result[:at] + old + result[at + len(new):] == raw, "whole-source inverse")
    return result, {"offset": at, "before_utf8": before, "after_utf8": after,
                    "whole_before": pin(raw), "whole_after": pin(result)}


def bodies(raw):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    return {n.name: "".join(lines[n.lineno - 1:n.end_lineno])
            for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def prepare(repository, cases, source_manifest):
    repository = Path(repository).resolve(strict=True)
    before_inputs = source_inputs(repository, source_manifest)
    typed = repository / "tests/rankn_typed_classify_v1"
    original_native = module(typed / "native.py", "smallint_frozen_full_native")
    original_reference = module(typed / "reference.py", "smallint_frozen_full_reference")
    original_run = module(typed / "run.py", "smallint_frozen_full_run")
    original_gradient = module(typed / "gradient.py", "smallint_frozen_full_gradient")
    original_controls = module(typed / "controls.py", "smallint_frozen_full_controls")
    relations = []

    noad_path = repository / "tests/rankn_views/observer.py"
    noad_before = read(noad_path, source_manifest[str(noad_path.relative_to(repository))])
    noad_after, noad_edit = edit(noad_before,
        "need, WIDTH = base.need, base.WIDTH\n",
        "need, WIDTH = base.need, {**base.WIDTH, 9: 1, 10: 1, 11: 2, 12: 4}\n")
    need(bodies(noad_before) == bodies(noad_after), "every original noAD decoder and full census body unchanged")
    noad_scope = {"__name__": "smallint_complete_noad_owner", "__file__": str(noad_path)}
    exec(compile(noad_after, str(noad_path), "exec"), noad_scope)
    noad = SimpleNamespace(**noad_scope)
    relations.append({"name": "four_explicit_noad_widths", "before_utf8": noad_before.decode(),
                      "after_utf8": noad_after.decode(), "edits": [noad_edit], "all_function_and_class_bodies_equal": True})

    mixed_path = repository / "tests/rankn_mixed_compare_v1/observer.py"
    mixed_before = read(mixed_path, source_manifest[str(mixed_path.relative_to(repository))])
    mixed_after, mixed_edit = edit(mixed_before,
        '_noad = _load("rankn_views/observer.py", "mixed_compare_frozen_noad_owner")\n',
        '_noad = SMALL_INTEGER_NOAD_OBSERVER\n')
    need(bodies(mixed_before) == bodies(mixed_after), "every mixed graph/noAD decoder and census body unchanged")
    mixed_scope = {"__name__": "smallint_complete_mixed_owner", "__file__": str(mixed_path),
                   "SMALL_INTEGER_NOAD_OBSERVER": noad}
    exec(compile(mixed_after, str(mixed_path), "exec"), mixed_scope)
    observer = SimpleNamespace(**mixed_scope)
    relations.append({"name": "explicit_noad_observer_binding", "before_utf8": mixed_before.decode(),
                      "after_utf8": mixed_after.decode(), "edits": [mixed_edit], "all_function_and_class_bodies_equal": True})

    support_path = repository / "tests/rankn_index_views/support.py"
    support_before = read(support_path, source_manifest[str(support_path.relative_to(repository))])
    support_after, support_edit = edit(support_before,
        '         "torch.float64": 4, "torch.float16": 5, "torch.bfloat16": 6}\n',
        '         "torch.float64": 4, "torch.float16": 5, "torch.bfloat16": 6,\n'
        '         "torch.uint8": 9, "torch.int8": 10, "torch.int16": 11, "torch.int32": 12}\n')
    need(bodies(support_before) == bodies(support_after), "all full native/Owner comparison and transport functions unchanged")
    support_scope = {"__name__": "smallint_complete_support", "__file__": str(support_path)}
    exec(compile(support_after, str(support_path), "exec"), support_scope)
    support = SimpleNamespace(**support_scope)
    support.pin_helpers()
    relations.append({"name": "four_explicit_reference_dtype_names", "before_utf8": support_before.decode(),
                      "after_utf8": support_after.decode(), "edits": [support_edit], "all_function_and_class_bodies_equal": True})

    native_before = original_native.scope["source"].encode()
    need(pin(native_before)["sha256"] == "e8967b2f6d1d037e4e2d402385765d7d76b4be330175f567b7fad8ff63ccec80",
         "entire original derived classification native source")
    native_after, native_first = edit(native_before,
        's = module(HERE.parent / "rankn_index_views/support.py", "minmax_native_support")\n',
        's = CURRENT_COMPLETE_SUPPORT\n')
    native_after, native_second = edit(native_after,
        'cases = module(HERE / "cases.py", "minmax_native_cases")\n',
        'cases = CURRENT_COMPLETE_CASES\n')
    need(bodies(native_before) == bodies(native_after), "entire original operation and execute function bodies unchanged")
    native_scope = {"__name__": "smallint_complete_native", "__file__": str(typed / "native.py"),
                    "CURRENT_COMPLETE_SUPPORT": support, "CURRENT_COMPLETE_CASES": cases}
    exec(compile(native_after, str(typed / "native.py"), "exec"), native_scope)
    native = SimpleNamespace(**native_scope)
    relations.append({"name": "native_two_explicit_namespace_bindings", "before_utf8": native_before.decode(),
                      "after_utf8": native_after.decode(), "edits": [native_first, native_second],
                      "all_function_and_class_bodies_equal": True})

    need(source_inputs(repository, source_manifest) == before_inputs, "every original test input unchanged")
    return SimpleNamespace(native=native, original_native=original_native,
        original_reference=original_reference, original_run=original_run,
        original_gradient=original_gradient, original_controls=original_controls,
        observer=observer, noad_observer=noad, support=support, relations=relations,
        before_inputs=before_inputs)
