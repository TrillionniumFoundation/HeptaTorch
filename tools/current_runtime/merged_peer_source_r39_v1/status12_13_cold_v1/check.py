#!/usr/bin/env python3
"""Rebuild the pinned merged HIA runtime and qualify the status-12/13 frontend."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

BASE_REL = "tools/current_runtime/merged_peer_source_r39_v1"
HOME_REL = BASE_REL + "/status12_13_cold_v1"
TARGET_REL = BASE_REL + "/status12_13_qualification_v1"
FIXED = json.loads("{\"tools/current_runtime/merged_peer_source_r39_v1/check.py\":{\"bytes\":45280,\"sha256\":\"5d0ab3076c6b266de102b24dbaed352a12462fbe5b559b3618da4e3a0e7bf2c2\"},\"tools/current_runtime/merged_peer_source_r39_v1/CHECK_INPUTS.json\":{\"bytes\":26093,\"sha256\":\"b0c0d3c7f669ecc1f78ce12f5a38d53e1606417b9bebdb68738d41bcdb264afd\"},\"tools/current_runtime/merged_peer_source_r39_v1/status12_13_qualification_v1/_tensor.py\":{\"bytes\":73375,\"sha256\":\"bc480d9d33569df06dd7e748de18d72f34e0fb4ca78eff40d46c34ab9bcda338\"},\"tools/current_runtime/merged_peer_source_r39_v1/status12_13_qualification_v1/frontend-contract.json\":{\"bytes\":2048,\"sha256\":\"b872f5583bea763a8494e2208049d9d53723bd79f421dc12784775282dc32668\"},\"tools/current_runtime/merged_peer_source_r39_v1/status12_13_qualification_v1/tensor-literal-edits.json\":{\"bytes\":1124,\"sha256\":\"9cddd0c988252cf24de674d3ace647a1edbd1bc7409548eba9e90e557c5ed1a0\"},\"tools/current_runtime/merged_peer_source_r39_v1/status12_13_qualification_v1/tensor-source-contract.json\":{\"bytes\":3034,\"sha256\":\"2c2170ee642c29a19c3a181d9e8e28f4a55ff2bca7ba10f822e46d486bd2bb4e\"}}")
CHECKER_EDIT = json.loads("{\"new\":\"require(modules[\\\"_tensor.py\\\"] == {\\\"bytes\\\": 73375,\\n        \\\"sha256\\\": \\\"bc480d9d33569df06dd7e748de18d72f34e0fb4ca78eff40d46c34ab9bcda338\\\"},\\n        \\\"fixed callback-safe frontend with status 12/13 mapping required\\\")\",\"old\":\"require(modules[\\\"_tensor.py\\\"] == {\\\"bytes\\\": 72753,\\n        \\\"sha256\\\": \\\"44b9f69360ef960868a2233beb43fc1ea4f0125f3b67dc5ca4504dcbfdbf3aa4\\\"},\\n        \\\"qualified callback-safe frontend required\\\")\"}")
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")
INNER_STATUS = "PASS_MERGED_PEER_SOURCE_COLD_AND_ORIGINAL_FINITE_QUALIFICATION"
STATUS = "PASS_STATUS12_13_FRESH_HIA_AND_ORIGINAL_FINITE_QUALIFICATION"


def require(value, message):
    if not value:
        raise ValueError(message)


def bootstrap(path, expected):
    path = Path(os.path.abspath(path))
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink input")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as handle:
        first = os.fstat(handle.fileno())
        require(stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
                "single-link regular input required")
        physical = {name: str(getattr(first, name)) for name in PHYSICAL}
        data = handle.read()
        require(physical == {name: str(getattr(os.fstat(handle.fileno()), name))
                             for name in PHYSICAL}, "input changed while reading")
    require(not any(p.is_symlink() for p in (path, *path.parents)), "input path changed")
    require(physical == {name: str(getattr(path.lstat(), name)) for name in PHYSICAL},
            "input replaced while reading")
    identity = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                "physical": physical}
    require({name: identity[name] for name in ("bytes", "sha256")} == expected,
            "pinned bootstrap source differs")
    return data, identity


def literal_forward_inverse(raw, edits):
    current = raw
    applied = []
    for edit in edits:
        old, new = edit["old"].encode(), edit["new"].encode()
        require(old and old != new and current.count(old) == 1,
                "literal must identify exactly one original span")
        current = current.replace(old, new, 1)
        applied.append((old, new))
    inverse = current
    for old, new in reversed(applied):
        require(inverse.count(new) == 1, "inverse literal is ambiguous")
        inverse = inverse.replace(new, old, 1)
    require(inverse == raw, "whole-file inverse differs")
    return current


def function_bodies(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            result[node.name] = "".join(lines[start - 1:node.end_lineno]).encode()
    return result


def main():
    require(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
            and sys.flags.dont_write_bytecode, "use unoptimized Python with -I -S -B")
    home = Path(os.path.abspath(__file__)).parent
    repo = home.parents[3]
    require(home == repo / HOME_REL, "entry must remain at its repository path")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    transport = parser.add_mutually_exclusive_group()
    transport.add_argument("--archive", type=Path)
    transport.add_argument("--packet", type=Path)
    parser.add_argument("--timeout", type=int, default=600,
                        help="per-phase timeout passed to the original fresh checker")
    parser.add_argument("--qualification-timeout", type=int, default=1200,
                        help="bounded time for the complete original checker process")
    args = parser.parse_args()
    require(args.timeout > 0 and args.qualification_timeout > 0
            and args.output.is_absolute(), "positive timeouts and absolute output required")
    output = Path(os.path.abspath(args.output))
    require(output != repo and repo not in output.parents and output not in repo.parents,
            "output must be separate from the source repository")
    base_path = repo / BASE_REL / "check.py"
    base_raw, base_state = bootstrap(base_path, FIXED[BASE_REL + "/check.py"])
    base = types.ModuleType("fixed_merged35_fresh_checker")
    base.__file__ = str(base_path)
    exec(compile(base_raw, str(base_path), "exec"), base.__dict__)
    base.no_links(output)
    require(not output.exists() and output.parent.is_dir(),
            "output must be absent with an existing parent")
    index_raw, index_state = base.read(home / "INPUTS.json")
    index = base.parse(index_raw)
    require(index["schema"] == "heptatorch.status12-13-cold-inputs.r39.v1",
            "wrong wrapper input schema")
    rows = index["files"]
    required = set(FIXED) | {HOME_REL + "/check.py", HOME_REL + "/README.md"}
    require(len(rows) == len(required) and {row["path"] for row in rows} == required,
            "complete wrapper input population differs")
    original = {str(home / "INPUTS.json"): index_state, str(base_path): base_state}
    extras = {}
    for row in rows:
        rel = str(base.canonical_relative(row["path"]))
        raw, state = base.read(repo / rel, row)
        if rel in FIXED:
            require(base.pin(state) == FIXED[rel], "fixed wrapper input differs")
        if str(repo / rel) in original:
            require(original[str(repo / rel)] == state, "input identity changed")
        original[str(repo / rel)] = state
        extras[rel] = raw
    helper, supervisor, builder, original_base, bodies, assets, old_modules, expected = \
        base.indexed_inputs(repo, repo / BASE_REL)
    for path, state in original_base.items():
        if path in original:
            require(original[path] == state, "base input identity changed")
        original[path] = state
    require(len(bodies) == 123, "original fresh checker closure differs")
    source_index = base.parse(extras[BASE_REL + "/CHECK_INPUTS.json"])
    tensor_rel = BASE_REL + "/companion/heptatorch/_tensor.py"
    contract_rel = BASE_REL + "/frontend-contract.json"
    checker_rel = BASE_REL + "/check.py"
    target_tensor = extras[TARGET_REL + "/_tensor.py"]
    target_contract_raw = extras[TARGET_REL + "/frontend-contract.json"]
    target_contract = base.parse(target_contract_raw)
    tensor_edits = base.parse(extras[TARGET_REL + "/tensor-literal-edits.json"])
    source_contract = base.parse(extras[TARGET_REL + "/tensor-source-contract.json"])
    require(len(tensor_edits) == 2 and source_contract["literal_edits"] == 2,
            "the two published Tensor edits are required")
    require(source_contract["basis"] == old_modules["_tensor.py"]
            and source_contract["candidate"] == FIXED[TARGET_REL + "/_tensor.py"],
            "Tensor source endpoints differ")
    require(literal_forward_inverse(bodies[tensor_rel], tensor_edits) == target_tensor,
            "complete published Tensor candidate differs")
    expected_contract = base.parse(bodies[contract_rel])
    expected_contract["modules"]["_tensor.py"] = source_contract["candidate"]
    expected_contract["source_contract"] = FIXED[TARGET_REL + "/tensor-source-contract.json"]
    helper.exact(expected_contract, target_contract, "frontend.contract")
    helper.exact(source_contract["modules"], target_contract["modules"], "frontend.modules")
    candidate_checker = literal_forward_inverse(base_raw, [CHECKER_EDIT])
    before_functions, after_functions = function_bodies(base_raw), function_bodies(candidate_checker)
    require(set(before_functions) == set(after_functions), "checker functions changed")
    changed_functions = [name for name in before_functions
                         if before_functions[name] != after_functions[name]]
    require(changed_functions == ["indexed_inputs"], "only the Tensor pin may change")
    modified = {tensor_rel: target_tensor, contract_rel: target_contract_raw,
                checker_rel: candidate_checker}
    candidate_bodies = dict(bodies)
    candidate_bodies.update(modified)
    candidate_index = base.parse(base.encode(source_index))
    changed_rows = []
    for row in candidate_index["files"]:
        rel = row["path"]
        if rel in modified:
            new = {"bytes": len(modified[rel]),
                   "sha256": hashlib.sha256(modified[rel]).hexdigest()}
            changed_rows.append({"path": rel, "before": base.pin(row), "after": new})
            row.update(new)
    require(len(changed_rows) == 3, "only the three frontend/checker index rows may change")
    inverse_index = base.parse(base.encode(candidate_index))
    by_path = {row["path"]: row for row in source_index["files"]}
    for row in inverse_index["files"]:
        if row["path"] in modified:
            row.update(base.pin(by_path[row["path"]]))
    helper.exact(source_index, inverse_index, "input-index.full-inverse")
    extra = []
    if args.archive is not None:
        archive = Path(os.path.abspath(args.archive))
        require(archive != output and output not in archive.parents,
                "archive cannot be inside output")
        _, state = base.read(archive, builder.ARCHIVE)
        original[str(archive)] = state
        extra = ["--archive", str(archive)]
    elif args.packet is not None:
        packet = Path(os.path.abspath(args.packet))
        base.no_links(packet)
        require(packet.is_dir() and packet != output and output not in packet.parents
                and packet not in output.parents, "invalid source packet location")
        extra = ["--packet", str(packet)]
    output.mkdir(mode=0o700)
    started = time.monotonic()
    report = {"schema": "heptatorch.status12-13-cold-qualification.r39.v1",
              "status": "RUNNING", "all17_global_gates": "HOLD",
              "full_pytorch_rewrite_complete": False, "production_oracle_qualified": False,
              "default_runtime_changed": False, "default_frontend_changed": False,
              "original_fresh_entry_modified": False, "qualification_transferred": False,
              "expected_regenerated": False, "torch_executed": False,
              "automatic_retry": False, "frontend_tensor": source_contract["candidate"]}
    base.save(output / "inputs-before.json", original)
    base.save(output / "report.json", report)
    try:
        staged_repo = output / "repository"
        for rel, raw in sorted(candidate_bodies.items()):
            base.put(staged_repo / rel, raw)
        staged_index_path = staged_repo / BASE_REL / "CHECK_INPUTS.json"
        base.put(staged_index_path, base.encode(candidate_index))
        staged_names = sorted([*candidate_bodies, BASE_REL + "/CHECK_INPUTS.json"])
        require([str(p.relative_to(staged_repo)) for p in base.tree_files(staged_repo)]
                == staged_names, "staged repository membership differs")
        staged_states = {}
        for path in base.tree_files(staged_repo):
            staged_states[str(path)] = base.read(path)[1]
        base.save(output / "staged-inputs-before.json", staged_states)
        source_proof = {
            "schema": "heptatorch.status12-13-staged-cold-source.r39.v1",
            "status": "PASS_COMPLETE_STAGED_SOURCE",
            "original_index": FIXED[BASE_REL + "/CHECK_INPUTS.json"],
            "base_checker": FIXED[BASE_REL + "/check.py"],
            "candidate_checker": base.pin(staged_states[str(staged_repo / checker_rel)]),
            "checker_exact_literal": CHECKER_EDIT,
            "checker_full_file_inverse": True, "checker_changed_functions": changed_functions,
            "checker_unchanged_function_bodies": len(before_functions) - 1,
            "tensor_exact_literals": tensor_edits, "tensor_full_file_inverse": True,
            "all_other_twelve_frontend_modules_unchanged": True,
            "changed_index_rows": changed_rows, "index_full_semantic_inverse": True,
            "original_public_files": len(bodies), "staged_repository_files": len(staged_names),
            "unchanged_indexed_file_bytes": len(bodies) - len(modified),
            "original_fixture_observer_comparer_replay_bytes_unchanged": True,
            "native_compilation_executed": False, "numerical_qualification": False}
        base.save(output / "source-proof.json", source_proof)
        argv = [sys.executable, "-I", "-S", "-B", str(staged_repo / checker_rel),
                "--output", str(output / "qualification"), "--timeout", str(args.timeout), *extra]
        terminal = helper.run_phase(output, "fresh", argv, args.qualification_timeout,
                                    supervisor.supervise)
        watched = {}
        for name in ("fresh-request.json", "fresh-terminal.json", "fresh.stdout", "fresh.stderr",
                     "source-proof.json", "staged-inputs-before.json", "inputs-before.json"):
            base.checked_read(output / name, watched)
        inner_path = output / "qualification/report.json"
        inner_raw, inner_state = base.checked_read(inner_path, watched)
        inner = base.parse(inner_raw)
        require(inner["status"] == INNER_STATUS and inner["fresh_compiler_and_linker_processes"] == 36
                and inner["separately_completed_build_reused"] is False,
                "an actual fresh HIA build and full original qualification are required")
        required_totals = {"original_numerical_cases": 2130, "declared_protocol_cases": 14,
            "native_sessions": 2134, "native_frames": 145518, "native_commands": 204865,
            "numerical_fields": 358756, "complete_saved_frame_replay_for_cases": 2114,
            "indexed_public_files": 123, "accepted_result_trees": 24, "accepted_result_files": 12869,
            "accepted_source_trees": 3, "accepted_source_files": 82,
            "complete_carrier_forward_source_files": 39, "complete_carrier_inverse_source_files": 38}
        for key, value in required_totals.items():
            helper.exact(value, inner[key], "qualification." + key)
        for key in ("all_input_product_bytes_and_nine_fields_unchanged",
                    "accepted_result_bytes_nine_fields_and_membership_unchanged",
                    "accepted_phase_requests_terminals_and_streams_unchanged",
                    "accepted_source_bytes_nine_fields_and_membership_unchanged"):
            require(inner[key] is True, "complete qualification evidence required: " + key)
        for key in ("default_frontend_changed", "default_runtime_changed", "torch_executed",
                    "expected_regenerated", "production_oracle_qualified",
                    "full_pytorch_rewrite_complete", "original_expected_fields_dropped",
                    "original_expected_values_regenerated", "automatic_retry"):
            require(inner[key] is False, "unexpected qualification scope: " + key)
        require(inner["all17_global_gates"] == "HOLD", "whole rewrite gate scope changed")
        ledger_raw, ledger_state = base.checked_read(output / "qualification/all-products-after.json", watched)
        completed_states = base.parse(ledger_raw)
        base.unchanged(completed_states)
        for filename in ("accepted-source-trees.json", "accepted-result-trees.json"):
            raw, _ = base.checked_read(output / "qualification" / filename, watched)
            base.unchanged_trees(base.parse(raw))
        base.unchanged(original)
        base.unchanged(staged_states)
        base.unchanged(watched)
        require([str(p.relative_to(staged_repo)) for p in base.tree_files(staged_repo)]
                == staged_names, "staged repository membership changed")
        base.save(output / "inputs-after.json", {p: base.read(Path(p))[1] for p in original})
        base.save(output / "staged-inputs-after.json", {p: base.read(Path(p))[1] for p in staged_states})
        base.save(output / "accepted-wrapper-products.json", watched)
        report.update(required_totals)
        report.update(status=STATUS, fresh_compiler_and_linker_processes=36,
            separately_completed_build_reused=False, frontend_modules=target_contract["modules"],
            native_products=inner["native_products"], inner_report=dict(path=str(inner_path), **inner_state),
            inner_product_ledger=dict(path=str(output / "qualification/all-products-after.json"), **ledger_state),
            inner_product_identities_rechecked=len(completed_states),
            source_proof=base.pin(base.read(output / "source-proof.json")[1]),
            original_inputs=len(original), staged_repository_files=len(staged_names),
            all_original_bytes_and_nine_physical_fields_unchanged=True,
            all_staged_bytes_nine_fields_and_membership_unchanged=True,
            all_completed_inner_products_and_tree_memberships_rechecked=True,
            supervisor_status=terminal["supervision"]["status"],
            elapsed_seconds=time.monotonic() - started)
    except BaseException as error:
        report.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)},
                      traceback=traceback.format_exc(), elapsed_seconds=time.monotonic() - started)
        base.save(output / "report.json", report, replace=True)
        raise
    base.save(output / "report.json", report, replace=True)
    print(json.dumps({key: report[key] for key in ("status", "frontend_tensor",
        "fresh_compiler_and_linker_processes", "original_numerical_cases", "declared_protocol_cases",
        "numerical_fields", "staged_repository_files", "inner_product_identities_rechecked",
        "elapsed_seconds", "all17_global_gates")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    try:
        main()
    except BaseException as error:
        print(json.dumps({"status": "FAIL", "type": type(error).__name__, "message": str(error)}),
              file=sys.stderr, flush=True)
        raise SystemExit(1)
