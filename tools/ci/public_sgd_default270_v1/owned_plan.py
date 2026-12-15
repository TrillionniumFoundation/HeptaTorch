"""Retain the exact logical SGD client plan beside real native frames.

This module supplies no arithmetic and never creates a native response. A pure
reader can reconstruct the same client commands without importing Torch.
"""
import hashlib
import json
from pathlib import Path
import struct
import types

from common import IMAGE, need, pin, read, write
from public_sgd_default_consumer import execute as execute_actual

CASES = (
    "optim-SGD-0.0-False",
    "optim-SGD-0.20000000298023224-False",
    "optim-SGD-0.0-True",
)
CONFIG_WORDS = (
    (0x3cf5c28f, 0x3f666666, 0, 0x3d23d70a, False),
    (0x3cf5c28f, 0x3f666666, 0x3e4ccccd, 0x3d23d70a, False),
    (0x3cf5c28f, 0x3f666666, 0, 0x3d23d70a, True),
)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def word(value):
    need(type(value) is float, "original finite F32 configuration")
    return struct.unpack("<I", struct.pack("<f", value))[0]


def freeze(program, case):
    need(case in CASES, "one of the three original named consumers")
    value = dict(
        schema="heptatorch.public-state.default-sgd-client-plan.v1",
        case=case, commands=program.commands,
        tensor_blobs={str(k): v.hex() for k, v in program.blobs.items()},
        outputs={str(k): v for k, v in program.outputs.items()},
        state_steps={str(k): v for k, v in program.state_steps.items()},
        previous_state=program.previous_state, parameter=program.parameter,
        last_step=program.last_step, extra=program.extra, configs=program.configs,
    )
    # JSON's object-key representation is explicit; command words, raw payloads,
    # configuration numbers and actual returned-state dependencies are unchanged.
    frozen = json.loads(encode(value))
    restored = restore(frozen)
    need(len(restored.commands) == len(program.commands), "whole client plan")
    return frozen


def integer_map(value, rule):
    need(type(value) is dict, rule + " dictionary")
    result = {}
    for name, item in value.items():
        need(type(name) is str and name.isdecimal() and str(int(name)) == name,
             rule + " canonical integer key")
        key = int(name)
        need(key not in result, rule + " no key collision")
        result[key] = item
    return result


def restore(value):
    need(type(value) is dict and set(value) == {
        "schema", "case", "commands", "tensor_blobs", "outputs", "state_steps",
        "previous_state", "parameter", "last_step", "extra", "configs",
    }, "complete independently recorded client-plan schema")
    need(value["schema"] == "heptatorch.public-state.default-sgd-client-plan.v1"
         and value["case"] in CASES and value["last_step"] == 6
         and value["parameter"] == 1 and not value["extra"] and not value["configs"],
         "exact original six-step consumer domain")
    commands = value["commands"]
    need(type(commands) is list and len(commands) == 45, "all original 45 client operations")
    need(all(type(row) is list and len(row) == 8
             and all(type(v) is int and 0 <= v < 1 << 64 for v in row)
             for row in commands), "complete eight-word original commands")
    need([r[0] for r in commands] ==
         [1, 1] + [8, 1, 2, 4, 7, 72, 10] * 6 + [10],
         "all original constructors, gradient operations, steps and seven queries")
    encoded_blobs = integer_map(value["tensor_blobs"], "original tensor payload")
    need(set(encoded_blobs) == {i for i, row in enumerate(commands) if row[0] == 1},
         "all and only original complete tensor payloads")
    blobs = {}
    for index, text in encoded_blobs.items():
        need(type(text) is str and len(text) % 2 == 0, "raw original tensor hex")
        raw = bytes.fromhex(text)
        need(raw.hex() == text and len(raw) == 12, "canonical three-F32 original payload")
        blobs[index] = raw
    outputs = integer_map(value["outputs"], "logical successful return")
    steps = integer_map(value["state_steps"], "owned step")
    need(len(outputs) == len(set(outputs.values()))
         and set(outputs.values()) == {i for i, row in enumerate(commands)
                                      if row[0] in (1, 2, 4, 72)},
         "every client constructor is recorded exactly once")
    need(len(steps) == 6 and set(steps) == {i for i, row in enumerate(commands) if row[0] == 72},
         "six real owned-state expansions")
    previous = 2
    for step, (index, item) in enumerate(sorted(steps.items()), 1):
        need(set(item) == {"parameter", "prior_state", "step", "returned_state", "config"},
             "complete public returned-state dependency")
        config = item["config"]
        need(set(config) == {"lr", "momentum", "dampening", "weight_decay", "nesterov", "maximize"},
             "complete original optimizer configuration")
        need(type(config["nesterov"]) is bool and config["maximize"] is False,
             "unchanged original SGD flags")
        observed = tuple(word(config[name]) for name in
                         ("lr", "momentum", "dampening", "weight_decay")) + (config["nesterov"],)
        need(observed == CONFIG_WORDS[CASES.index(value["case"])],
             "all original F32 configuration words")
        need(item["parameter"] == 1 and item["prior_state"] == previous and item["step"] == step
             and commands[index][1:4] == [1, previous, step]
             and item["returned_state"] in outputs
             and outputs[item["returned_state"]] == index,
             "real new-state return consumed by the next mathematical step")
        previous = item["returned_state"]
    need(previous == value["previous_state"] and commands[-1][1] == previous,
         "final original momentum query uses the actual newly returned state")
    return types.SimpleNamespace(
        commands=commands, blobs=blobs, outputs=outputs, state_steps=steps,
        previous_state=previous, parameter=1, last_step=6,
        extra=value["extra"], configs=value["configs"],
    )


def execute_recorded(program, binary, output, case):
    frozen = freeze(program, case)
    output = Path(output).absolute()
    result = None
    try:
        result = execute_actual(program, binary, output, case)
        return result
    finally:
        if output.is_dir():
            write(output / "client-plan.json", frozen)


def record_entry(case, directory):
    directory = Path(directory).absolute()
    need(directory.parent.resolve(strict=True) == directory.parent
         and directory.name == hashlib.sha256(case.encode()).hexdigest()[:16],
         "the exact independent actual consumer record directory")
    raw = read(directory / "consumer-report.json")
    report = json.loads(raw)
    plan_raw = read(directory / "client-plan.json")
    plan = json.loads(plan_raw)
    restore(plan)
    need(report["case"] == plan["case"] == case
         and report["status"] == "PASS_DEFAULT_SGD_STRUCTURE_VERSION_LIFETIME_NUMERIC_PENDING"
         and report["original_steps"] == len(report["public_state_returns"]) == 6
         and report["Version_exceptions_allowed"] == 0
         and report["legacy_wire25_executed"] is False
         and report["legacy_wire33_executed"] is False
         and report["optimizer_arithmetic_in_client"] is False
         and report["actual_numeric_predicate_executed"] is False
         and report["reclamation"]["complete_eight_tables_reclaimed"] is True,
         "actual Version, real native API and complete state/alias/Saved lifecycle")
    need(read(directory / "native/case-report.json") == raw,
         "the consumer summary is the complete original native case report")
    native = json.loads(read(directory / "native/transport/transport.json"))
    need(native["executable_sha256"] == IMAGE and native["exit_code"] == 0
         and native["responses_before_stdin_eof"] is True
         and native["frames"] == report["frames"],
         "one same-image child with original live responses and complete EOF")
    return dict(case=case, directory=str(directory), native_sha256=IMAGE,
                report=pin(raw), plan=pin(plan_raw), actual_pid=native["pid"],
                frames=report["frames"], whole_Owner=report["full_owner_captures"],
                original_steps=6, Version_exceptions_allowed=0,
                all_eight_tables_reclaimed=True, legacy25_or33_executed=False)


def replay_case(case, directory, binary, output):
    from stream_inputs import StreamInputs
    from stream_replay_record import ReplaySession
    directory = Path(directory).resolve(strict=True)
    original = record_entry(case, directory)
    inputs = StreamInputs([directory / "native/observations.json"])
    frozen = inputs.json(directory / "client-plan.json", original["plan"]["sha256"])
    program = restore(frozen)
    inputs.bind(directory / "consumer-report.json", original["report"]["sha256"])
    session = ReplaySession(directory / "native", inputs)
    records, report = execute_actual(program, binary, output, case,
        replay_session=session, original_directory=directory / "native")
    need(report == session.original_case and len(records) == 45,
         "the whole dynamic consumer report and every actual response reconstructed")
    proof = json.loads(read(Path(output) / "pure-complete.json"))
    need(proof["complete_case_report_equal"] is True
         and proof["complete_original_transport_and_event_bytes_consumed"] is True
         and proof["native_or_Torch_executed"] is False
         and proof["frames"] == original["frames"]
         and proof["full_Owner_captures"] == original["whole_Owner"],
         "original full frames, all eight Owner tables, CAS and rollback replay")
    need(inputs.recheck() == [], "all complete original physical inputs unchanged")
    result = dict(original=original, proof=proof, input_records=inputs.records,
                  changed_inputs=[], native_or_Torch_executed=False)
    write(Path(output) / "complete-replay-binding.json", result)
    return result
