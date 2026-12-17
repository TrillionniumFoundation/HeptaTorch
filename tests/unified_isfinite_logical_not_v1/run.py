#!/usr/bin/env python3
"""Run the unchanged logical_not731 predicates on common2671 with explicit workspace storage."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_logical_not_v2/run_bounded.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


lock = json.loads((HERE / "adapter-lock.json").read_bytes())
profile = json.loads((HERE / "resource-profile.json").read_bytes())
pin = lock["fixed_producers"][str(ORIGINAL.relative_to(ROOT))]
need(sha(ORIGINAL.read_bytes()) == pin["sha256"], "whole original bounded731 gate")
spec = importlib.util.spec_from_file_location("common2671_original_complete731", ORIGINAL)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
need(profile["output_limit_bytes"] == original.budget["output_limit_bytes"] == 80 * (1 << 20)
     and profile["runtime_workspace_reserve_bytes"] == 384 * (1 << 20)
     and profile["initial_workspace_required_bytes"] == 464 * (1 << 20),
     "explicit workspace reserve and unchanged80MiB output cap")

resource_original = original.resource_body
resource_edits = [
    ('os.statvfs("/tmp")', 'os.statvfs(TEMPORARY_ROOT)'),
    ('tmp_free_bytes=', 'workspace_temporary_free_bytes='),
    ('observed["tmp_free_bytes"]', 'observed["workspace_temporary_free_bytes"]'),
    ('(780*(1<<20) if initial else 700*(1<<20))', '(464*(1<<20) if initial else 384*(1<<20))'),
    ('mem_available_bytes=available, output_allocated_bytes=allocated)',
     'mem_available_bytes=available, output_allocated_bytes=allocated, temporary_root=str(TEMPORARY_ROOT), storage_profile="explicit-workspace-only")'),
]
resource_body = resource_original
for before, after in resource_edits:
    need(resource_body.count(before) == 1 and after not in resource_body, "one explicit resource-location substitution")
    resource_body = resource_body.replace(before, after)
resource_inverse = resource_body
for before, after in reversed(resource_edits):
    need(resource_inverse.count(after) == 1, "one complete resource inverse site")
    resource_inverse = resource_inverse.replace(after, before)
need(resource_inverse == resource_original, "entire bounded original resource function restores")
resource_scope = dict(original.resource_scope)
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


complete = original.derived
need(sha(complete.encode()) == "90f899a19cb6d15fa1d5a369dbb0f6b731709bf4aa00b3b426998279e214b8f3",
     "entire original effective731 bounded gate")
edits = [
    ('binder = module(HERE / "binding.py", "logical_not_full_binding")',
     'binder = module(ADAPTER / "binding.py", "logical_not_full_binding")', 1),
    ('for name in ("binary", "build-report", "parent-source", "reference", "output"):',
     'for name in ("binary", "build-report", "parent-source", "reference", "output", "donor-parent-source", "temporary-root"):', 1),
    ('    args = parser.parse_args()\n',
     '    args = parser.parse_args()\n    configure_workspace(args.temporary_root, args.output)\n', 1),
    ('binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source)',
     'binder.bind(args.build_report, args.binary, args.expected_source_sha256, args.parent_source, args.donor_parent_source)', 2),
]
derived = complete
for before, after, count in edits:
    need(derived.count(before) == count and after not in derived, "one binding/path-only whole gate substitution")
    derived = derived.replace(before, after)
inverse = derived
for before, after, count in reversed(edits):
    need(inverse.count(after) == count, "one complete native gate inverse site")
    inverse = inverse.replace(after, before)
need(inverse == complete, "every original731 numerical, graph, Owner, protocol, OOM and lifetime predicate restores")
DERIVATION = dict(schema="heptatorch.common2671.logical-not731-gate-derivation.v1",
                  original_wrapper=pin, original_effective_sha256=sha(complete.encode()), derived_effective_sha256=sha(derived.encode()),
                  complete_original_gate_inverse=True, complete_original_resource_function_inverse=True,
                  original_numerical_population_and_all_predicates_unchanged=True,
                  original_owner_decoder_bodies_unchanged=True, original_memory_and_actual_OOM_limits_unchanged=True,
                  original_shared_tmp_startup_profile_executed=False,
                  original_resource_sha256=sha(resource_original.encode()), derived_resource_sha256=sha(resource_body.encode()),
                  resource_edits=[dict(before=a, after=b) for a, b in resource_edits],
                  gate_edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits], inherited=original.DERIVATION)
scope = dict(__name__="common2671_complete731", __file__=str(ORIGINAL), ADAPTER=HERE,
             configure_workspace=configure_workspace, DERIVATION=DERIVATION,
             resource_snapshot=resource_scope["resource_snapshot"], RESOURCE_BUDGET_PROFILE=profile)
exec(compile(derived, str(HERE / "derived-complete731.py"), "exec"), scope)
read_reference, main = scope["read_reference"], scope["main"]

if __name__ == "__main__":
    main()
