#!/usr/bin/env python3
"""Pure original7 outer verification plus complete marker-domain Owner readback."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("resource7 pure readback: " + message)


def load(path, name, raw):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def census(root):
    rows = set()
    for path in root.rglob("*"):
        need(not path.is_symlink(), "no evidence symlinks")
        if path.is_file():
            rows.add(path.relative_to(root).as_posix())
        else:
            need(path.is_dir(), "no special evidence file")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--expected-preparation-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__ and "torch" not in sys.modules,
         "pure isolated unoptimized -I -S -B reader")
    directory = args.directory.resolve(strict=True)
    output = args.output.absolute()
    need(not output.exists() and not output.is_relative_to(directory), "fresh separate readback output")
    output.mkdir(parents=True)
    common_path = ROOT / "tools/current_runtime/successor_admission/profile.py"
    raw = common_path.read_bytes()
    need(sha(raw) == PROFILE, "unchanged original physical input reader")
    common = load(common_path, "resource7_readback_inputs", raw)
    inputs = common.Inputs()
    inputs.bind(Path(__file__).resolve())
    contract = json.loads(inputs.bind(HERE / "source-contract.json"))
    for name, expected in contract["inputs"].items():
        inputs.bind(HERE / name, expected)
    marker_path = HERE / "marker_proof.py"
    marker = load(marker_path, "resource7_readback_marker", inputs.bind(marker_path))
    prepared = args.prepared.resolve(strict=True)
    preparation = json.loads(inputs.bind(prepared / "resource-preparation.json",
                                        args.expected_preparation_sha256))
    need(preparation["all206_complete_source_inverses_verified"] is True
         and preparation["native_hia_or_elf_changed"] is False
         and preparation["source_sha256"] == marker.SOURCE
         and preparation["native_sha256"] == marker.IMAGE,
         "the complete declared actual-source preparation")
    repository = prepared / "candidate"
    runtime_path = repository / "tools/current_runtime/successor_admission/runtime.py"
    runtime = load(runtime_path, "resource7_readback_runtime", inputs.bind(runtime_path))
    profile = runtime.profile(inputs.bind)
    runtime.bind_actual_build(Path(profile["build_directory"]), inputs)
    report = json.loads(inputs.bind(directory / "report.json", args.expected_report_sha256))
    outer_path = repository / "tests/qualify_current_runtime.py"
    outer_raw = inputs.bind(outer_path)
    _, outer_inverse = runtime.restore_observer("tests/qualify_current_runtime.py", outer_raw, inputs.bind)
    sys.path.insert(0, str(repository / "tests"))
    outer = load(outer_path, "resource7_frozen_original_outer_reader", outer_raw)
    metrics = outer.qualify_resource7(report, profile["build_sha256"], directory, inputs)
    need(metrics["cases"] == metrics["native_sessions"] == 7 and metrics["allocation_controls"] == 3,
         "all seven original cases and all three actual allocation refusals/recoveries")
    owners = {}
    checks = []
    for suite in ("r4", "backward", "r3"):
        adaptation = directory / suite / "adaptation"
        bindings = json.loads(inputs.bind(adaptation / "source-bindings.json"))
        proof = bindings["resource_marker_allocation_source_proof"]
        need(proof["actual_source_sha256"] == marker.SOURCE
             and proof["actual_native_sha256"] == marker.IMAGE
             and proof["native_execution_source_is_complete_actual1009"] is True
             and proof["historical_specialization_is_source_proof_only"] is True
             and proof["allocation_budgets_or_resource_assertions_changed"] is False,
             "actual native source and proof-only specialization are distinct")
        records = proof["actual_domain_checks"]
        minimum = 3 if suite == "backward" else (1 if suite == "r3" else 0)
        need(proof["actual_domain_check_count"] == len(records) and len(records) >= minimum,
             "every originally required live allocation domain was actually observed")
        if not records:
            continue
        derivations = [row for row in bindings["edits"] if row["derived_path"] == "owner_state.py"]
        need(len(derivations) == 1, "one recorded complete raw State decoder derivation")
        derivation = derivations[0]
        state_path = adaptation / "owner_state.py"
        state_raw = inputs.bind(state_path, derivation["derived_sha256"])
        restored = state_raw
        for edit in reversed(derivation["edits"]):
            before, after = bytes.fromhex(edit["before_hex"]), bytes.fromhex(edit["after_hex"])
            need(restored.count(after) == edit["count"], "exact original State inverse anchor")
            restored = restored.replace(after, before, edit["count"])
        original = inputs.bind(Path(derivation["original_path"]), derivation["original_sha256"])
        need(restored == original and derivation["changed_definitions"] == ["State"],
             "only the original State format-tag bindings were derived")
        decoder = load(state_path, "resource7_replayed_raw_state_" + suite, state_raw)
        for ordinal, record in enumerate(records, 1):
            need(record["role"] == suite and record["graph66_absent"] is True
                 and record["no_native_command_added"] is True,
                 "the exact originally requested live graph domain")
            row = record["owner"]
            path = Path(row["path"]).resolve(strict=True)
            need(path.is_relative_to(adaptation.resolve()), "recorded owner remains inside its actual adapter output")
            packed = inputs.bind(path, row["compressed_sha256"])
            need(len(packed) == row["compressed_bytes"] and 0 < row["bytes"] <= 1 << 28,
                 "bounded complete owner archive")
            decoder_xz = lzma.LZMADecompressor()
            owner = decoder_xz.decompress(packed, max_length=row["bytes"] + 1)
            need(decoder_xz.eof and not decoder_xz.unused_data
                 and len(owner) == row["bytes"] and sha(owner) == row["sha256"],
                 "one complete actual Owner stream, exact bytes and digest")
            state = decoder.State(owner)
            need(state.next == record["state_next"], "actual physical descriptor census")
            reachable = record["actual_reachable_nodes"]
            facts = []
            for node in range(1, state.next):
                words = state.node(node)
                if words[38]:
                    facts.append(dict(node=node, op=words[5], dtype=words[72], epoch=words[21],
                        numel=words[1], reachable=node in set(reachable), raw84Q=list(words)))
            need(facts == record["actual_live_descriptors"], "all complete 84Q descriptors are reread from actual bytes")
            checked = marker.validate_domain(facts, suite, reachable if suite == "r3" else None)
            need(all(record[key] == value for key, value in checked.items()),
                 "all original live-domain predicates reexecute on complete raw owner state")
            owners[row["sha256"]] = row
            checks.append(dict(suite=suite, ordinal=ordinal, owner_sha256=row["sha256"],
                               live_descriptors=len(facts), observed_graph_ops=checked["observed_graph_ops"]))
    original_files = census(directory)
    manifest = {}
    for name in sorted(original_files):
        raw = inputs.bind(directory / name)
        manifest[name] = dict(bytes=len(raw), sha256=sha(raw))
    need(not any(x == "torch" or x.startswith("torch.") for x in sys.modules),
         "reader never imported Torch")
    inputs.recheck()
    need(census(directory) == original_files, "complete original evidence directory unchanged")
    (output / "evidence-files.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (output / "read-files.json").write_text(json.dumps(inputs.records, indent=2, sort_keys=True) + "\n")
    result = dict(schema="heptatorch.successor.resource7-readback.v1",
        status="PASS_ORIGINAL7_OUTER_AND_COMPLETE_MARKER_DOMAIN_READBACK",
        source_sha256=marker.SOURCE, native_sha256=marker.IMAGE,
        native_report_sha256=args.expected_report_sha256, source_preparation_sha256=args.expected_preparation_sha256,
        original_outer_observer_sha256=sha(outer_raw), complete_original_outer_source_inverse=outer_inverse,
        original_outer_resource_predicates_reexecuted=True, original_resource_census=metrics,
        marker_domain_checks=len(checks), marker_owner_files=len(owners),
        marker_owner_bytes=sum(row["bytes"] for row in owners.values()), actual_domain_checks=checks,
        complete_original_execution_directory_files=len(manifest),
        original_all_owner_rollback_predicates_reexecuted_here=False,
        original_all_owner_rollback_predicates_executed_by_native_producer=True,
        complete_marker_owner_bytes_consumed=True, all_bound_inputs_unchanged=True,
        evidence_manifest_sha256=sha((output / "evidence-files.json").read_bytes()),
        read_manifest_sha256=sha((output / "read-files.json").read_bytes()),
        native_executed=False, Torch_executed=False, historical_PASS_transferred=False,
        full_pytorch_rewrite_complete=False)
    (output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k:result[k] for k in ("status", "marker_domain_checks", "marker_owner_files",
                                          "complete_original_execution_directory_files")}), flush=True)


if __name__ == "__main__":
    main()
