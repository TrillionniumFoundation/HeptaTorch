"""Replay the complete separately captured 72-case actual signed-SymInt boundary probe."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "tools/current_runtime/rankn_roll_actual_v1/reports"
RAW_SHA = "ea3b10f9cbd576360a86751c24519e02e525046adfd9dbf085cc5fa6caba36e6"


def execute(run, s, cases, command):
    raw = (REPORTS / "symint-probe-stdout.jsonl").read_bytes()
    terminal = json.loads((REPORTS / "symint-probe-terminal.json").read_text())
    s.need(s.sha(raw) == RAW_SHA and len(raw) == 38173, "complete original boundary probe stdout")
    s.need(terminal["state"] == "succeeded" and terminal["exit_code"] == 0
        and terminal["output_complete"] and terminal["output_durable"] and terminal["terminal_publication_confirmed"]
        and terminal["job_id"] == "1a2794f13f5-10ced-1d250"
        and terminal["log_bytes"] == dict(stdout=dict(seen=len(raw), stored=len(raw)), stderr=dict(seen=0, stored=0))
        and not any(terminal["log_truncated"].values()), "authoritative successful complete boundary process")
    header, *observations = [json.loads(line) for line in raw.splitlines()]
    s.need(header["process"]["torch_version"] == "2.15.0+cpu"
        and header["process"]["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        and header["process"]["cpu_capability"] == "AVX2" and len(observations) == 72,
        "whole separately executed fixed-version boundary population")
    seen, successes, errors = set(), 0, 0
    for index, row in enumerate(observations):
        dtype, shape, outcome = row["dtype"], row["shape"], row["outcome"]
        key = (dtype, row["mode"], row["delta"])
        s.need(key not in seen and dtype in cases.DTYPES and row["delta"] in (-1, 0, 1), "unique bounded probe input")
        seen.add(key)
        strides, step = [0] * len(shape), 1
        for axis in reversed(range(len(shape))):
            strides[axis] = step
            step *= max(shape[axis], 1)
        count = math.prod(shape)
        source_row = dict(dtype=dtype, shape=shape, strides=strides, offset=0,
                          storage_elements=count, physical_hex=row["input_hex"])
        label = f"symint-boundary:{index:02d}"
        source = run.call([s.create(source_row)], label + ":create")[0]["value"]
        before = run.memory(label + ":before")
        before.population([source], [source])
        original = s.observer.source_witness(before, source)
        operation = command(source, row["shifts"], row["dims"])
        if outcome["status"] == "error":
            s.need(row["delta"] == -1 and outcome["exception_type"] == "RuntimeError"
                and "heap-allocated concrete SymInt" in outcome["message"], "literal lower-bound wrapper refusal")
            run.call([operation], label + ":actual-error", status=7)
            after = run.memory(label + ":refused")
            after.population([source], [source])
            s.need(s.observer.source_witness(after, source) == original, "boundary refusal preserves whole source")
            run.call([(147, 1, 5, source)], label + ":release-source")
            errors += 1
        else:
            s.need(row["delta"] in (0, 1) and outcome["status"] == "success"
                and outcome["base_none"] and not outcome["is_view"] and outcome["version"] == 0,
                "literal inclusive lower-bound independent-root success")
            replies = run.call([operation, (147, 1, 2, s.wire.reference(1)),
                                (147, 1, 3, s.wire.reference(1))], label + ":actual-success")
            output = replies[0]["value"]
            memory = run.memory(label + ":output")
            memory.population([source, output], [source, output])
            result = memory.tensor(output)
            s.need(result["dtype"] == dtype and not result["base_handle"] and not result["requires_grad"]
                and all(result[k] == outcome[k] for k in ("shape", "strides", "offset", "version", "is_view",
                                                          "storage_bytes", "physical_hex", "logical_hex"))
                and replies[2]["payload"].hex() == outcome["logical_hex"], "every actual boundary result bit and layout")
            s.need(s.observer.source_witness(memory, source) == original, "successful boundary copy preserves source")
            s.need(result["storage"] != original["node"][27] and result["version_handle"] != original["node"][28],
                "boundary copy owns independent Storage and Version")
            output_before = s.observer.source_witness(memory, output)
            run.call([(147, 1, 5, source)], label + ":release-source")
            survived = run.memory(label + ":survived")
            survived.population([output], [output])
            s.need(s.observer.source_witness(survived, output) == output_before, "boundary output survives source release")
            run.call([(204, 1, 2, output, 2, 9, 0, 0)], label + ":mutate-output")
            changed = run.memory(label + ":mutated")
            changed.population([output], [output])
            value = changed.tensor(output)
            s.need(value["version"] == 1 and value["physical_hex"] == value["logical_hex"]
                == (s.fixed.scalar9(dtype) * count).hex(), "complete boundary result mutation and Version")
            run.call([(147, 1, 5, output)], label + ":release-output")
            successes += 1
        run.memory(label + ":reclaimed").population([], [])
    s.need(len(seen) == 72 and successes == 48 and errors == 24, "whole inclusive signed-SymInt boundary census")
    return dict(actual_comparisons=72, successes=successes, argument_refusals=errors,
        actual_stdout_sha256=RAW_SHA, full_output_bits_and_layout_checked=True,
        temporary_root_reclaimed=True, whole_owner_rollback_checked=True,
        original_4602_population_extended=False, whole_wheel_custody_repeated_for_probe=False)
