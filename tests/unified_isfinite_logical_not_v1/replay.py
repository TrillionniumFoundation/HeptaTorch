#!/usr/bin/env python3
"""Replay every original731 predicate and raw Owner on the exact common2671 image."""
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_logical_not_v2/replay.py"
ORIGINAL_SHA256 = "cc1d5c79b0e05c79c61d9fd9d25a14e3b0a2dfff31331163f65d978d52d3bb2c"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def workspace(output, temporary):
    root = ROOT.parent.resolve(strict=True)
    output, temporary = Path(output).absolute(), Path(temporary).absolute()
    need(all(p.resolve().is_relative_to(root) and not p.resolve().is_relative_to(ROOT.resolve())
             for p in (output, temporary)), "explicit workspace-only pure output and temporary roots")
    temporary.mkdir(parents=True, exist_ok=True)
    existing = output
    while not existing.exists():
        existing = existing.parent
    need(not temporary.is_symlink() and temporary.stat().st_dev == existing.stat().st_dev == root.stat().st_dev,
         "both pure output and temporary roots share the workspace filesystem")
    os.environ["TMPDIR"] = str(temporary)


def derive():
    raw = ORIGINAL.read_bytes()
    need(sha(raw) == ORIGINAL_SHA256, "whole original independent60026 pure reader")
    old_lock_raw = ORIGINAL.with_name("replay-lock.json").read_bytes()
    old_lock = json.loads(old_lock_raw)
    new_lock_raw = (HERE / "replay-lock.json").read_bytes()
    new_lock = json.loads(new_lock_raw)
    restored = dict(new_lock)
    for name in ("workspace_reserve_bytes", "original_shared_tmp_profile_executed", "original_replay_lock_sha256"):
        restored.pop(name)
    restored["schema"] = old_lock["schema"]
    restored["tmp_reserve_bytes"] = old_lock["tmp_reserve_bytes"]
    need((json.dumps(restored, sort_keys=True, indent=2) + "\n").encode() == old_lock_raw
         and new_lock["original_replay_lock_sha256"] == sha(old_lock_raw), "every original replay lock byte restores")
    edits = [
        ("for name in ('native', 'reference', 'build-report', 'parent-source', 'output'):",
         "for name in ('native', 'reference', 'build-report', 'parent-source', 'output', 'donor-parent-source', 'temporary-root'):", 1),
        ('OUT = args.output.absolute()\n', 'OUT = args.output.absolute()\nWORKSPACE(OUT, args.temporary_root)\n', 1),
        ("PLAN = json.loads((PACKAGE / 'replay-lock.json').read_bytes())", "PLAN = json.loads((ADAPTER / 'replay-lock.json').read_bytes())", 1),
        ('PARENT = args.parent_source.absolute()\n', 'PARENT = args.parent_source.absolute()\nDONOR_PARENT = args.donor_parent_source.absolute()\n', 1),
        ("SOURCE = '4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d'", "SOURCE = '86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8'", 1),
        ("ELF = '378ed34c5a7496348e0397ce89033a33319ec0fc856ec3605d63f31677ce6bca'", "ELF = '94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8'", 1),
        ("space = os.statvfs('/tmp')", "space = os.statvfs(OUT)", 1),
        ("PLAN['tmp_reserve_bytes'], 'original fixed tmp reserve'", "PLAN['workspace_reserve_bytes'], 'explicit workspace-only384MiB reserve'", 1),
        ('return dict(tmp_free_bytes=available, output_bytes=written)',
         'return dict(workspace_free_bytes=available, output_bytes=written, temporary_root=os.environ["TMPDIR"], shared_tmp_profile_executed=False)', 1),
        ("gate = load(PACKAGE / 'run.py', 'logical_not2553_complete_original_gate')",
         "gate = load(ADAPTER / 'run.py', 'common2671_complete_original_gate')", 1),
        ("and binder.DERIVATION == binding_metadata['derivation']", "and binder.original.DERIVATION == binding_metadata['derivation']", 1),
        ("and binder.DERIVATION['complete_original_inverse'] is True,", "and binder.original.DERIVATION['complete_original_inverse'] is True,", 1),
        ("    bound = binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT)",
         "    need(sha((ADAPTER / 'binding.py').read_bytes()) == captured_inputs['sources']['tests/unified_isfinite_logical_not_v1/binding.py']\n"
         "         and binder.DERIVATION == captured_inputs['build']['binding_derivation']\n"
         "         and binder.DERIVATION['complete_original_source_inverse'] is True,\n"
         "         'complete actual common binding and original2553 binding inverse')\n"
         "    save('complete-common-replay-derivation.json', COMMON_REPLAY_DERIVATION)\n"
         "    bound = binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT, DONOR_PARENT)", 1),
        ("after = binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT)",
         "after = binder.bind(BUILD, BUILD.parent / 'heptatorch', SOURCE, PARENT, DONOR_PARENT)", 1),
        ("bound['functions'] == 2553 and bound['objects'] == 46", "bound['functions'] == 2671 and bound['objects'] == 51", 1),
        ("source_paths.update((Path(__file__), OUT / 'plan.json', PACKAGE / 'replay-lock.json', PACKAGE / 'replay-derivation.json', PACKAGE / 'original/replay60025.py'))",
         "source_paths.update((Path(__file__), OUT / 'plan.json', PACKAGE / 'replay-lock.json', PACKAGE / 'replay-derivation.json', PACKAGE / 'original/replay60025.py', ADAPTER / 'replay.py', ADAPTER / 'replay-lock.json'))", 1),
        ("schema='heptatorch.logical-not60026.complete-independent-pure-review.v2'",
         "schema='heptatorch.common2671.logical-not731.complete-independent-pure-review.v1'", 1),
    ]
    source = raw.decode()
    for before, after, count in edits:
        need(source.count(before) == count and after not in source, "one exact pure binding/transport-resource adaptation")
        source = source.replace(before, after)
    inverse = source
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "one complete pure reader inverse site")
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw and ORIGINAL.read_bytes() == raw, "entire original pure reader restores byte-for-byte")
    proof = dict(schema="heptatorch.common2671.complete-pure-reader-derivation.v1",
                 original_sha256=ORIGINAL_SHA256, derived_sha256=sha(source.encode()),
                 complete_original_reader_inverse=True, complete_original_lock_inverse=True,
                 all_original731_case_control_OOM_graph_and_owner_predicates_unchanged=True,
                 all_original_frame_raw_CAS_hash_CRC_and_EOF_predicates_unchanged=True,
                 original768MiB_address_space_and50MiB_output_limits_unchanged=True,
                 original_shared_tmp_profile_executed=False, new_workspace_reserve_bytes=384 * (1 << 20),
                 original_lock_sha256=sha(old_lock_raw), new_lock_sha256=sha(new_lock_raw),
                 edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
    return source, proof


def main():
    source, proof = derive()
    scope = dict(__name__="__main__", __file__=str(ORIGINAL), ADAPTER=HERE,
                 WORKSPACE=workspace, COMMON_REPLAY_DERIVATION=proof)
    exec(compile(source, str(HERE / "derived-complete-pure.py"), "exec"), scope)


if __name__ == "__main__":
    main()
