#!/usr/bin/env python3
"""Archive complete recovered sign/frac builds and actual execution evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    return sha(path.read_bytes())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "parent", "build", "second-build", "qualification",
                 "retained", "mixed", "recovery", "independent-review", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--failure", type=Path, action="append", default=[])
    p.add_argument("--seed-layouts", type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    first = json.loads((a.build / "native/build.json").read_bytes())
    second = json.loads((a.second_build / "native/build.json").read_bytes())
    report = json.loads((a.qualification / "qualification.json").read_bytes())
    retained = json.loads((a.retained / "qualification.json").read_bytes())
    mixed = json.loads((a.mixed / "qualification.json").read_bytes())
    seed_layouts = json.loads((a.seed_layouts / "qualification.json").read_bytes())
    independent = json.loads(a.independent_review.read_bytes())
    assert first["status"] == second["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert report["status"] == retained["status"] == mixed["status"] == seed_layouts["status"] == "SCOPED_PASS"
    assert all(all(item["oracle_checks"].values()) for item in (report, retained, mixed, seed_layouts))
    assert first["source_sha256"] == second["source_sha256"] == report["source_sha256"] == retained["source"]["source_sha256"] == mixed["source_sha256"]
    assert first["native_sha256"] == second["native_sha256"] == report["native_sha256"] == retained["native_sha256"] == mixed["native_sha256"]
    assert [u["object_sha256"] for u in first["units"]] == [u["object_sha256"] for u in second["units"]]
    assert first["functions"] == second["functions"] == 860 and len(first["units"]) == 16
    assert report["autograd_cases"] == 518 and report["no_grad_cases"] == 154
    assert report["seeded_backward_rounds"] == 2072 and len(report["graph_compositions"]) == 50
    assert report["autograd_native_sessions"] == 2 and report["maximum_autograd_cases_per_session"] == 259
    resources = report["actual_resource_controls"]
    assert len(resources) == 9 and retained["cases"] == 4
    assert [x["operation"] for x in resources] == ["sign", "frac", "bool_sign_rank_one", "i64_abs", "i64_square", "bool_square",
                                                   "i64_trunc", "i64_floor", "i64_ceil"]
    assert resources[2]["result_bytes"] == 8192
    assert resources[2]["same_request_recovered"] and resources[2]["full_owner_rollback"]
    assert resources[3]["result_bytes"] == 65536
    assert resources[3]["same_request_recovered"] and resources[3]["full_owner_rollback"]
    abs_rows, = [row for row in report["controls"] if row["operation"] == "i64_abs"]
    assert len(abs_rows["rows"]) == abs_rows["parent_refusals"] == 79 and abs_rows["minimum_signed_wrap"]
    assert resources[4]["result_bytes"] == 65536
    assert resources[4]["same_request_recovered"] and resources[4]["full_owner_rollback"]
    square_rows, = [row for row in report["controls"] if row["operation"] == "i64_square"]
    assert len(square_rows["rows"]) == square_rows["parent_refusals"] == 85
    assert square_rows["independent_integer_modulo_crosscheck"]
    assert resources[5]["result_bytes"] == 65536
    assert resources[5]["same_request_recovered"] and resources[5]["full_owner_rollback"]
    bool_square, = [row for row in report["controls"] if row["operation"] == "bool_square"]
    assert len(bool_square["rows"]) == bool_square["parent_refusals"] == 94
    assert bool_square["bool_promoted_to_int64"] and bool_square["independent_integer_modulo_crosscheck"]
    round_names = {"i64_trunc", "i64_floor", "i64_ceil"}
    round_controls = {row["operation"]: row for row in report["controls"] if row["operation"] in round_names}
    assert set(round_controls) == round_names
    for name, control in round_controls.items():
        assert len(control["rows"]) == control["parent_refusals"] == 94 and control["integer_identity"]
    for row in resources[6:]:
        assert row["result_bytes"] == 65536 and row["same_request_recovered"] and row["full_owner_rollback"]
    assert retained["seeded_backward_rounds"] == 12
    assert mixed["ordered_operation_pairs"] == 24 and mixed["mixed_cases"] == 912
    assert mixed["chain_cases"] == mixed["fanout_cases"] == 456
    assert mixed["retained_cases"] == 48 and mixed["retained_backward_rounds"] == 144
    assert seed_layouts["cases"] == 32 and seed_layouts["seeded_backward_rounds"] == 96
    assert seed_layouts["source_sha256"] == first["source_sha256"] and seed_layouts["native_sha256"] == first["native_sha256"]
    assert independent["status"] == "PASS_SOURCE_REVIEW" and independent["source_sha256"] == first["source_sha256"]
    memory_path = a.qualification / "memory-observations.jsonl"
    assert digest(memory_path) == report["memory_observations_sha256"]
    memory = [json.loads(line) for line in memory_path.read_text().splitlines()]
    native_memory = [row for row in memory if "native" in row]
    assert all(any(row["stage"] == name + "-session-final" for row in native_memory) for name in ("sign", "frac"))
    memory_summary = {
        "python_maxrss_kib": max(row["python_maxrss_kib"] for row in memory),
        "native_max_sampled_rss_kib": max(int(row["native"]["VmRSS"].split()[0]) for row in native_memory),
        "native_max_hwm_kib": max(int(row["native"]["VmHWM"].split()[0]) for row in native_memory),
        "maximum_owner_bytes": max(row["owner"]["bytes"] for row in native_memory),
        "maximum_owner_pool_bytes": max(row["owner"]["pool_bytes"] for row in native_memory),
        "maximum_descriptor_highwater": max(row["owner"]["descriptor_highwater"] for row in native_memory),
        "samples": len(memory), "full_unbroken_native_sessions": 2,
        "cases_per_session": 259,
    }
    files = {"independent-source-review.json": a.independent_review}
    roots = {"parent858": a.parent, "build1": a.build, "build2": a.second_build,
             "qualification": a.qualification, "retained": a.retained, "mixed": a.mixed,
             "recovery": a.recovery, "seed-layouts": a.seed_layouts}
    failures = []
    for number, root in enumerate(a.failure):
        failure = json.loads((root / "failure.json").read_bytes())
        assert failure["status"] == "FAIL"
        roots["recovered-execution-failure-" + str(number + 1)] = root
        failures.append({"error": failure["error"], "receipt_sha256": digest(root / "failure.json")})
    for prefix, root in roots.items():
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("unexpected evidence symlink: " + str(path))
            if path.is_file():
                files[prefix + "/" + path.relative_to(root).as_posix()] = path
    paths = set()
    for item in (report, retained, mixed, seed_layouts):
        for value, pin in item["input_pins"].items():
            assert digest(Path(value)) == pin, "executed observer changed: " + value
            paths.add(value)
    paths.update(str(path) for path in (a.repository / "tools/current_runtime/opt_in_sign_frac_autograd").glob("*.*"))
    paths.update(str(a.repository / name) for name in (
        "tools/current_runtime/build.py", "tools/current_runtime/partition.py", "tools/stack_budget/inspect_stack.py",
        "tests/integer_tensor_review/wire/protocol.py", "tests/integer_tensor_review/wire/owner_client.py",
        "tests/half_logical/native.py", "tests/pytorch_oracle.py", "compatibility/pytorch-oracle-lock.json",
        "compatibility/upstream-lock.json"))
    for value in sorted(paths):
        path = Path(value)
        if path.is_relative_to(a.repository):
            files["inputs/" + path.relative_to(a.repository).as_posix()] = path
        else:
            files["inputs/external/" + digest(path) + "/" + path.name] = path
    members = []
    archive = a.output / "evidence.tar.xz"
    # A source can appear under both parent858/ and inputs/external/.
    # Write a regular member at each name so every member has its own readback.
    with tarfile.open(archive, "w:xz", preset=6, dereference=True) as target:
        for name, path in sorted(files.items()):
            if path.is_symlink() or not path.is_file():
                raise ValueError("expected regular archive input: " + str(path))
            info = target.gettarinfo(str(path), name)
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with path.open("rb") as stream:
                target.addfile(info, stream)
            members.append({"path": name, "bytes": path.stat().st_size, "sha256": digest(path)})
    expected = {row["path"]: row for row in members}
    readback = []
    with tarfile.open(archive, "r:xz") as source:
        for member in source:
            assert member.isfile() and member.name in expected
            raw = source.extractfile(member).read()
            row = expected[member.name]
            assert len(raw) == member.size == row["bytes"] and sha(raw) == row["sha256"]
            readback.append(member.name)
    assert len(readback) == len(expected) and set(readback) == set(expected)
    summary = {
        "schema": "heptatorch.sign-frac-autograd-archive.v1",
        "status": "RETAINED_ACTUAL_RECOVERED_EXECUTION",
        "source_sha256": report["source_sha256"], "native_sha256": report["native_sha256"],
        "parent_source_sha256": report["source_admission"]["parent_sha256"],
        "native_units": len(first["units"]), "two_cold_build_objects_match": True,
        "autograd_cases": 518, "no_grad_cases": 154, "seeded_backward_rounds": 2072,
        "graph_compositions": 50, "resource_controls": len(resources),
        "i64_square_cases": len(square_rows["rows"]),
        "i64_square_words": sum(row["words"] for row in square_rows["rows"]),
        "bool_square_cases": len(bool_square["rows"]),
        "bool_square_words": sum(row["words"] for row in bool_square["rows"]),
        "i64_new_rounding_cases": sum(len(control["rows"]) for control in round_controls.values()),
        "i64_new_rounding_words": sum(row["words"] for control in round_controls.values() for row in control["rows"]),
        "retained_cases": 4, "retained_backward_rounds": 12,
        "mixed_ordered_operation_pairs": 24, "mixed_cases": 912,
        "mixed_chain_cases": 456, "mixed_fanout_cases": 456,
        "mixed_retained_cases": 48, "mixed_retained_backward_rounds": 144,
        "seed_layout_cases": 32, "seed_layout_backward_rounds": 96,
        "frames": sum(item["frames"] for item in (report, retained, mixed, seed_layouts)),
        "memory": memory_summary, "recovered_execution_failures_preserved": failures,
        "prior_transient_raw_artifacts_available": False,
        "prior_transient_results_counted_as_current_qualification": False,
        "independent_source_review_sha256": digest(a.independent_review),
        "all_original_oracle_checks_passed": True,
        "archive_sha256": digest(archive), "archive_bytes": archive.stat().st_size,
        "members": members, "member_count": len(members),
        "complete_archive_readback_passed": True, "canonical_credit": False,
        "full_pytorch_rewrite_complete": False,
    }
    (a.output / "archive.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    (a.output / "summary.json").write_text(json.dumps({k: v for k, v in summary.items() if k != "members"}, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "members"}, sort_keys=True))


if __name__ == "__main__":
    main()
