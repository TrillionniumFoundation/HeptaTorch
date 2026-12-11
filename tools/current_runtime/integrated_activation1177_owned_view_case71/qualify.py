#!/usr/bin/env python3
"""Strict actual mixed1052 graphs, gradient aliases, release and transactional refusals."""
import argparse
from collections import Counter
import fcntl
import gc
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861"
FUNCTIONS = 1177
CANDIDATE_PROJECT = "6c7bd9641810c2bc647323897928267073343c654f2fedc1b553297160d3022b"
CANDIDATE_CONTRACT = "5608f4b4a4d3aab5bea28203759783910a09ea68abccc91128281c5a7753fd4a"
CASES = "6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
ORACLE_CONTRACT = "09edaa790a89ba130c22751ffef0e1ffab836f1396780ede1e77f99171c8257d"
STRICT = "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539"
HELPERS = "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
PROFILE = "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
COMPARATOR = "2ab928a2d86725875e046728fb0c6b9313854cae3c8c74d147ce1733dffab892"
COMPARATOR_CONTRACT = "fa9b743b4eaafdc8e42cec4d67008644c3b305c5819132c99913820f62f7ca67"
BATCH = 8
FAMILIES = dict(matrix=732, mutation=264, release=72, rollback=24)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load(path, name, expected=None):
    path = Path(path)
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "complete pinned module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def dump(path, value):
    with path.open("w") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def new_counters():
    return dict(words=0, finite=0, NaN_classification=0, infinity=0, zero_sign=0,
                max_absolute_error=0.0, max_relative_error=0.0)


def admit(args):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and Path.cwd().resolve() == ROOT and "torch" not in sys.modules,
         "fresh isolated unoptimized actual CPython3.12 reference process")
    args.output.mkdir(parents=True, exist_ok=False)
    cache = args.output / "NO_BYTECODE_CACHE"
    need(not cache.exists(), "fresh absent bytecode cache")
    sys.pycache_prefix = str(cache)
    source_contract_raw = (HERE / "source-contract.json").read_bytes()
    need(sha(source_contract_raw) == args.expected_source_contract_sha256,
         "independent expected mixed source-contract identity")
    own = json.loads(source_contract_raw)
    need(own["candidate_source_sha256"] == SOURCE and own["candidate_functions"] == FUNCTIONS
         and own["candidate_project_sha256"] == CANDIDATE_PROJECT
         and own["candidate_contract_sha256"] == CANDIDATE_CONTRACT,
         "declared fixed actual1052 candidate")
    need(own["inputs"]["qualify.py"] == args.expected_qualifier_sha256
         and own["inputs"]["cases.py"] == CASES
         and own["inputs"]["oracle-contract.json"] == ORACLE_CONTRACT,
         "unchanged frozen1092 inputs and exact actual producer")
    strict = load(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                  "mixed1052_original_strict_custody", STRICT)
    q = load(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
             "mixed1052_original_capture_and_owners", HELPERS)
    ctx = q.helpers()
    custody = load(ROOT / "tests/pinned_reference_custody.py", "mixed1052_original_wheel_custody", CUSTODY)
    candidate_path = HERE.parent / "integrated_activation1177_owned_view"
    need(sha((candidate_path / "source-contract.json").read_bytes()) == CANDIDATE_CONTRACT,
         "exact fixed candidate source contract")
    project = load(candidate_path / "project.py", "mixed1052_actual_whole_source", CANDIDATE_PROJECT)
    cases_module = load(HERE / "cases.py", "mixed1052_frozen_cases", CASES)
    gate = load(HERE / "gate.py", "mixed1052_frozen_native_and_reference_gate", own["inputs"]["gate.py"])
    comparator_root = HERE.parent / "tanhshrink_f32"
    need(sha((comparator_root / "source-contract.json").read_bytes()) == COMPARATOR_CONTRACT,
         "complete actual comparator module import inputs")
    comparator = load(comparator_root / "qualify_main.py", "mixed1052_unchanged_F32_comparator", COMPARATOR)
    snapshots = args.output / "source-inputs"
    snapshots.mkdir()
    sources = {}

    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = strict.read(path, expected)
        digest = sha(raw)
        row = dict(bytes=len(raw), sha256=digest, mode=path.stat().st_mode & 0o777,
                   snapshot="source-inputs/" + digest + ".bin")
        need(str(path) not in sources or sources[str(path)] == row,
             "one exact source byte/mode identity across admission")
        output = args.output / row["snapshot"]
        if output.exists():
            need(output.read_bytes() == raw, "exact duplicate source snapshot")
        else:
            with output.open("xb") as stream:
                stream.write(raw)
            output.chmod(0o400)
        sources[str(path)] = row
        return raw

    bind(HERE / "source-contract.json", args.expected_source_contract_sha256)
    for name, digest in own["inputs"].items():
        bind(HERE / name, digest)
    bind(comparator_root / "source-contract.json", COMPARATOR_CONTRACT)
    for path, raw in project.verify_inputs().items():
        need(bind(path, sha(raw)) == raw, "complete fixed candidate source dependency closure")
    profile_module = load(ROOT / "tools/current_runtime/successor_admission/profile.py",
                          "mixed1052_original_two_cold_admission", PROFILE)
    profile, physical = profile_module.admit_pair(args.build, args.second_build, project.verify_source,
        expected_build_sha256=(args.expected_first_build_sha256, args.expected_second_build_sha256),
        bind=bind)
    need(profile["functions"] == FUNCTIONS and profile["source_sha256"] == SOURCE
         and physical["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True,
         "complete actual1052 source inverse and both physical cold builds")
    oracle_contract = json.loads(bind(HERE / "oracle-contract.json", ORACLE_CONTRACT))
    need(oracle_contract["families"] == FAMILIES and oracle_contract["frozen_cases"] == 1092
         and oracle_contract["expected_total_backward_attempts"] == 2002
         and oracle_contract["expected_total_backward_successes"] == 1848
         and oracle_contract["expected_saved_version_refusals"] == 154,
         "all frozen mixed graph, lifecycle and refusal counts")
    comparison = oracle_contract["comparison"]
    need(comparison["finite_relative_tolerance"] == 2e-6
         and comparison["finite_absolute_tolerance"] == 2e-7
         and all(comparison[key] is True for key in ("nan_class_exact", "infinity_sign_exact",
            "zero_classification_both_directions_exact", "zero_sign_exact", "metadata_exact",
            "full_Owner_rollback_on_native_wire_error")),
         "unchanged premeasurement finite, special-value, metadata and rollback predicates")
    rows = cases_module.cases()
    raw_cases = (json.dumps(rows, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(sha(raw_cases) == oracle_contract["generated_cases_sha256"]
         and len(rows) == 1092 and dict(Counter(row["family"] for row in rows)) == FAMILIES,
         "all exact premeasurement case bytes and ordered family counts")
    for path, raw in q.witness.source_inventory(
            [project, strict, q, custody, cases_module, gate, comparator, profile_module,
             *ctx["modules"], *list(sys.modules.values())]).items():
        need(bind(path, sha(raw)) == raw, "every actually executed repository helper source")
    bind(HERE / "qualify.py", args.expected_qualifier_sha256)
    bind(ROOT / "tests/pytorch_oracle.py", strict.ORACLE)
    bind(ROOT / "compatibility/pytorch-oracle-lock.json", strict.LOCK)
    dump(args.output / "profile.json", profile)
    dump(args.output / "two-cold-admission.json", physical)
    dump(args.output / "source-input-manifest.json", sources)
    (args.output / "cases-input.json").write_bytes(raw_cases)
    state = dict(project=project, strict=strict, q=q, ctx=ctx, custody=custody, cache=cache,
                 sources=sources, profile=profile, physical=physical, cases=rows,
                 cases_module=cases_module, gate=gate, compare=comparator.compare,
                 check_result=comparator.check_result, own=own)
    gc.collect()
    strict.progress(args.output, "complete-mixed-source-and-two-cold-admission",
                    cases=1092, functions=FUNCTIONS)
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "second-build", "output", "oracle-lock"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    for name in ("expected-first-build-sha256", "expected-second-build-sha256",
                 "expected-qualifier-sha256", "expected-source-contract-sha256"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    state = None
    native = None
    processes = []
    completed = []
    oracle_finished = False
    current_index = None
    try:
        state = admit(args)
        strict, q, ctx = state["strict"], state["q"], state["ctx"]
        counters = new_counters()
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            torch = strict.start_oracle(state, args.output)
            owners = q.Owners(args.output)
            Capture = q.capture_session_class(ctx["wire"])
            with (args.output / "reference.jsonl").open("x") as reference_stream, \
                 (args.output / "actual.jsonl").open("x") as actual_stream:
                for index, spec in enumerate(state["cases"]):
                    current_index = index
                    if native is None:
                        native = Capture(args.build / "heptatorch",
                            args.output / ("native-%03d" % (index // BATCH)), owners)
                        ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
                    expected = state["gate"].observe(torch, state, spec)
                    reference_stream.write(json.dumps(dict(spec=spec, expected=expected),
                                                      sort_keys=True, allow_nan=False) + "\n")
                    reference_stream.flush()
                    result = state["gate"].execute(state, native, spec, expected, counters)
                    actual_stream.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
                    actual_stream.flush()
                    successes = len(result["rounds"])
                    refusals = int(result["backward_refused"])
                    if result["backward_refused"]:
                        successes += len(result["recovery"]["rounds"])
                    completed.append(dict(index=index, family=spec["family"],
                                          successes=successes, saved_refusals=refusals))
                    if (index + 1) % BATCH == 0 or index + 1 == len(state["cases"]):
                        first = index // BATCH * BATCH
                        strict.finish_session(native, ctx, args.output, processes,
                                              "mixed1052", first, index - first + 1)
                        native = None
                        strict.progress(args.output, "actual-mixed-native-progress",
                                        completed=index + 1, total=len(state["cases"]))
            custody_result = strict.finish_oracle(state, args.output)
            oracle_finished = True
            need(len(completed) == 1092 and len(processes) == math.ceil(1092 / BATCH),
                 "every frozen mixed case and exact native process population")
            need(dict(Counter(row["family"] for row in completed)) == FAMILIES
                 and sum(row["successes"] for row in completed) == 1848
                 and sum(row["saved_refusals"] for row in completed) == 154,
                 "all real mixed backward successes and saved-version refusals")
            report = dict(schema="heptatorch.integrated1052-mixed.strict.v1",
                status="PASS_STRICT_MIXED_GRAPHS_ALIASES_RELEASE_AND_ROLLBACK",
                source_sha256=SOURCE, native_sha256=state["profile"]["native_sha256"],
                functions=FUNCTIONS, cases=1092, families=FAMILIES, batch=BATCH,
                backward_attempts=2002, backward_successes=1848, saved_version_refusals=154,
                native_processes=len(processes), numerical_checks=counters,
                reference_custody=custody_result,
                source_input_manifest_sha256=sha((args.output / "source-input-manifest.json").read_bytes()),
                reference_rows_sha256=sha((args.output / "reference.jsonl").read_bytes()),
                actual_rows_sha256=sha((args.output / "actual.jsonl").read_bytes()),
                native_processes_sha256=sha((args.output / "native-processes.json").read_bytes()),
                owner_files=owners.records, native_executed=True, Torch_executed=True,
                two_complete_cold_builds_checked=True, frozen_cases_unchanged=True,
                all_first_gradient_alias_relationships_matched_reference=True,
                actual_native_forward_bits_storage_and_versions_unchanged_across_backward=True,
                all_wire_refusals_leave_complete_owner_unchanged=True,
                all_saved_refusals_followed_by_successful_fresh_graph=True,
                NaN_payload_identity_claimed=False, higher_order_AD_claimed=False,
                independent_readback_completed=False, full_pytorch_rewrite_complete=False)
            dump(args.output / "report.json", report)
            print(json.dumps({key: report[key] for key in ("status", "source_sha256", "native_sha256",
                  "cases", "backward_attempts", "backward_successes", "saved_version_refusals",
                  "native_processes")}, sort_keys=True), flush=True)
    except BaseException:
        original = traceback.format_exc()
        cleanup = []
        if native is not None and state is not None:
            try:
                first = (current_index or 0) // BATCH * BATCH
                state["strict"].finish_session(native, state["ctx"], args.output, processes,
                    "failed-mixed1052", first, max(0, len(completed) - first))
            except BaseException:
                cleanup.append(traceback.format_exc())
        if state is not None and "wheel" in state and not oracle_finished:
            try:
                state["strict"].finish_oracle(state, args.output)
            except BaseException:
                cleanup.append(traceback.format_exc())
        if args.output.is_dir():
            dump(args.output / "failure.json", dict(status="FAIL", index=current_index,
                completed_cases=len(completed), traceback=original, cleanup_errors=cleanup,
                native_processes=processes, numerical_qualification_transferred=False,
                full_pytorch_rewrite_complete=False))
        raise


if __name__ == "__main__":
    main()
