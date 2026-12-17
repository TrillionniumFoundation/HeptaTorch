#!/usr/bin/env python3
"""Run the complete frozen2193 classification predicates on the common image."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_typed_classify_v1/run.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


lock = json.loads((HERE / "adapter-lock.json").read_bytes())
profile = json.loads((HERE / "resource-profile.json").read_bytes())
for relative, pin in lock["fixed_producers"].items():
    raw = (ROOT / relative).read_bytes()
    need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "whole fixed classification gate producer: " + relative)
spec = importlib.util.spec_from_file_location("common2678_complete_original2193", ORIGINAL)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
need(profile["initial_workspace_required_bytes"] == 584*(1<<20)
     and profile["runtime_workspace_reserve_bytes"] == 384*(1<<20)
     and profile["output_limit_bytes"] == 200*(1<<20), "explicit complete200MiB workspace profile")
resource_node = next(node for node in ast.parse(original.source).body
                     if isinstance(node, ast.FunctionDef) and node.name == "resource_snapshot")
resource_original = "".join(original.source.splitlines(keepends=True)[resource_node.lineno-1:resource_node.end_lineno])
resource_edits = (
    ('os.statvfs("/tmp")', 'os.statvfs(TEMPORARY_ROOT)'),
    ('tmp_free_bytes=', 'workspace_temporary_free_bytes='),
    ('observed["tmp_free_bytes"]', 'observed["workspace_temporary_free_bytes"]'),
    ('(1100000000 if initial else 700*(1<<20))', '(584*(1<<20) if initial else 384*(1<<20))'),
    ('mem_available_bytes=available, output_allocated_bytes=allocated)',
     'mem_available_bytes=available, output_allocated_bytes=allocated, temporary_root=str(TEMPORARY_ROOT), storage_profile="explicit-workspace-only")'),
)
resource_body = resource_original
for before, after in resource_edits:
    need(resource_body.count(before) == 1 and after not in resource_body, "exact resource-location substitution")
    resource_body = resource_body.replace(before, after)
resource_inverse = resource_body
for before, after in reversed(resource_edits):
    need(resource_inverse.count(after) == 1, "complete resource inverse site")
    resource_inverse = resource_inverse.replace(after, before)
need(resource_inverse == resource_original, "entire original resource function restores")
resource_scope = dict(original.resource_snapshot.__globals__)
exec(compile(resource_body, str(HERE / "derived-workspace-resource.py"), "exec"), resource_scope)


def configure_workspace(temporary, output):
    workspace = ROOT.parent.resolve(strict=True)
    temporary, output = Path(temporary).absolute(), Path(output).absolute()
    for path in (temporary, output):
        need(path.resolve().is_relative_to(workspace) and not path.resolve().is_relative_to(ROOT.resolve()),
             "explicit non-repository workspace output and temporary roots")
    temporary.mkdir(parents=True, exist_ok=True)
    need(not temporary.is_symlink() and temporary.is_dir(), "ordinary workspace temporary directory")
    existing = output
    while not existing.exists():
        existing = existing.parent
    need(temporary.stat().st_dev == existing.stat().st_dev == workspace.stat().st_dev,
         "all execution storage uses the same explicit workspace filesystem")
    os.environ["TMPDIR"] = str(temporary)
    resource_scope["TEMPORARY_ROOT"] = temporary


complete = original.scope["source"]
edits = (
    ('binder = module(HERE / "binding.py", "typed_classify_full_binding")',
     'binder = module(ADAPTER / "binding.py", "typed_classify_full_binding")', 1),
    ('for name in ("binary", "build-report", "parent-source", "reference", "output"):',
     'for name in ("binary", "build-report", "parent-source", "reference", "output", "donor-parent-source", "base-build-report", "temporary-root"):', 1),
    ('    args = parser.parse_args()\n',
     '    args = parser.parse_args()\n    configure_workspace(args.temporary_root, args.output)\n', 1),
    ('binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source)',
     'binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source, args.donor_parent_source, args.base_build_report)', 2),
)
derived = complete
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "binding/path-only whole gate substitution")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "whole native gate inverse site")
    inverse = inverse.replace(after, before)
need(inverse == complete, "all original2193 numerical, graph, Owner, protocol, OOM and lifetime predicates restore")
DERIVATION = dict(schema="heptatorch.common2678.complete2193-gate-derivation.v1",
    original_wrapper=lock["fixed_producers"][str(ORIGINAL.relative_to(ROOT))],
    original_effective_sha256=sha(complete.encode()), derived_effective_sha256=sha(derived.encode()),
    complete_original_gate_inverse=True, complete_original_resource_function_inverse=True,
    original_731_cases_and_2193_calls_and_all_predicates_unchanged=True,
    original_owner_decoder_bodies_unchanged=True, original_memory_and_actual_OOM_limits_unchanged=True,
    original_shared_tmp_startup_profile_executed=False, original_resource_sha256=sha(resource_original.encode()),
    derived_resource_sha256=sha(resource_body.encode()), resource_profile=profile,
    resource_edits=[dict(before=a, after=b) for a,b in resource_edits],
    gate_edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits], inherited=original.DERIVATION)
scope = dict(__name__="common2678_complete2193", __file__=str(ORIGINAL), ADAPTER=HERE,
    configure_workspace=configure_workspace, DERIVATION=DERIVATION,
    resource_snapshot=resource_scope["resource_snapshot"])
exec(compile(derived, str(HERE / "derived-complete2193.py"), "exec"), scope)
read_reference, main = scope["read_reference"], scope["main"]


if __name__ == "__main__":
    main()
