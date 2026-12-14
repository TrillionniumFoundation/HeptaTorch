#!/usr/bin/env python3
"""Execute the unchanged 2559 default-layout cases with explicit 1421 admission.

The original controller requires exactly 1383 functions. This adapter changes
that one population assertion and substitutes the complete pinned 1421 native
build binder. It preserves all fixture, operation, assertion, observer,
lifecycle, transaction and resource-test code.
"""
import hashlib
from pathlib import Path
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tests/rankn_i64_default_binary/qualify.py"
ORIGINAL_SHA = "d4d4f5505326e5f2aaaa95e87a44f77b4988e23ea5a899c52e931c9e8e61ee51"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    raw = ORIGINAL.read_bytes()
    if sys.flags.optimize or sha(raw) != ORIGINAL_SHA:
        raise RuntimeError("requires exact original default-layout controller and unoptimized Python")
    before = b'need(build_binding["functions"] == 1383, "complete 1383-function candidate")'
    after = b'need(build_binding["functions"] == 1421, "complete 1421-function candidate")'
    if raw.count(before) != 1:
        raise RuntimeError("one exact old population assertion required")
    derived = raw.replace(before, after, 1)
    if derived.replace(after, before, 1) != raw:
        raise RuntimeError("complete controller inverse")
    scope = dict(__file__=str(ORIGINAL), __name__="default_layout1421_inherited_controller")
    exec(compile(derived, str(ORIGINAL) + "[explicit1421-admission]", "exec"), scope)
    original_loader = scope["module"]
    binder_path = HERE.parents[2] / "tests/rankn_i64_compare/build_binding.py"
    binder = original_loader(binder_path, "fixed1421_complete_build_binder")

    def admit(report_path, binary):
        result = binder.bind_build(report_path, binary)
        result["explicit_inherited_adapter"] = dict(
            adapter_sha256=sha(Path(__file__).read_bytes()), original_controller_sha256=sha(raw),
            derived_controller_sha256=sha(derived), binding_sha256=sha(binder_path.read_bytes()),
            complete_controller_inverse=True,
            alteration="only 1383-to-1421 exact population assertion and complete fixed build admission; test bodies unchanged")
        return result

    def load(path, name):
        if path.resolve() == ORIGINAL.with_name("build_binding.py").resolve():
            return SimpleNamespace(bind_build=admit)
        return original_loader(path, name)

    scope["module"] = load
    scope["main"]()


if __name__ == "__main__":
    main()
