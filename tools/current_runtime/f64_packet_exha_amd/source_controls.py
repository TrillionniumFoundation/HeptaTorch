#!/usr/bin/env python3
"""Reject changed packet bodies and broadened host-profile admissions without executing them."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import builder

def module(path, name):
    obj = types.ModuleType(name)
    obj.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), obj.__dict__)
    return obj

def altered_constant(body):
    hit = re.search(rb'const\(\) \{"value":([0-9]+)\}', body)
    builder.need(hit is not None, "adversarial input includes an actual integer constant")
    return body[:hit.start(1)] + str(int(hit[1]) + 1).encode() + body[hit.end(1):]

def controls(canonical, consumer, output):
    output.mkdir(parents=True, exist_ok=False)
    old, _ = builder.original_helpers()
    project = builder.module(HERE / "project.py", builder.PROJECT, "packet_control_project")
    actual, original_proof = project.project(canonical)
    builder.need(project.verify(actual, canonical) == original_proof,
                 "complete unchanged positive packet projection")
    bodies = project.functions(actual)
    mutants = {
        "restore_old_sqrt_selection": actual.replace(project.NEW_CALL, project.OLD_CALL, 1),
        "change_original_add64_arithmetic": actual.replace(bodies["add64"], altered_constant(bodies["add64"]), 1),
        "change_new_exha_arithmetic": actual.replace(bodies["exha_amd_f64_sqrt_word"],
                                                     altered_constant(bodies["exha_amd_f64_sqrt_word"]), 1),
        "remove_seed_bucket_function": actual.replace(bodies["exha_amd_seed_group_0"], b"", 1),
        "duplicate_profile_function": actual + bodies["exha_amd_rare_seed"],
        "change_original_packet_writer": actual.replace(bodies["putw"], altered_constant(bodies["putw"]), 1),
    }
    outcomes = []
    for name, candidate in mutants.items():
        builder.need(candidate != actual, "real changed packet control input")
        try:
            project.verify(candidate, canonical)
        except (ValueError, AssertionError) as error:
            outcomes.append(dict(name=name, kind="complete_packet_projection", status="REJECTED",
                input_sha256=builder.sha(candidate), exception=type(error).__name__, error=str(error)))
        else:
            raise ValueError("changed numerical source admitted: " + name)
    positive = module(HERE / "profile_admission.py", "packet_control_profile").admit()
    donor = HERE.parent / "f64_sqrt_exha_amd"
    original_files = {name: (donor / name).read_bytes()
                      for name in ("source-contract.json", "profile_guard.py")}
    current_files = {name: (HERE / name).read_bytes()
                     for name in ("measured-profile-contract.json", "profile_guard.py", "profile_admission.py")}
    changes = [
        ("wildcard_cpu_model", "selected", "measured-profile-contract.json",
         b"AMD RYZEN AI MAX+ 395 w/ Radeon 8060S", b"*"),
        ("different_mkl_dispatch", "selected", "measured-profile-contract.json",
         b'"dispatch_cpu_value": 0', b'"dispatch_cpu_value": 1'),
        ("different_library", "selected", "measured-profile-contract.json",
         b"afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170", b"0" * 64),
        ("different_primitive", "selected", "measured-profile-contract.json",
         b"bfe0c1a13d19d64e9d49e98acffd3a7ba93f89e6a578f81a9f003c6e174955e7", b"1" * 64),
        ("different_numeric_kernel", "selected", "measured-profile-contract.json",
         b"388c3bc8679b04d5da3000eb69a64b7904a1613cca91be20e00c83dbd33e61a6", b"2" * 64),
        ("remove_cpu_check", "selected", "profile_guard.py",
         b'    need(cpu.get("model name") == expected["model_name"], "CPU model differs")',
         b'    pass  # mutated admission control'),
        ("remove_table_equality", "selected", "profile_guard.py",
         b'    need(table[index] == selected, "VM table function differs")',
         b'    pass  # mutated table control'),
        ("remove_scalar_primitive_equality", "selected", "profile_guard.py",
         b'    need(observed.stdout == (HERE / "rsqrt-seeds.bin").read_bytes(), "hardware RSQRT seed profile differs")',
         b'    pass  # mutated primitive control'),
        ("change_original_contract", "original", "source-contract.json",
         b"AMD EPYC 9V74 80-Core Processor", b"unmeasured-original-model"),
        ("change_original_guard", "original", "profile_guard.py",
         b'    need(torch.get_num_threads() == 1, "Torch thread count differs")',
         b'    pass  # mutated original guard'),
    ]
    for name, role, filename, before, after in changes:
        root = output / "isolated-source-controls" / name
        original_dir, selected_dir = root / "f64_sqrt_exha_amd", root / "selected"
        for target, files in ((original_dir, original_files), (selected_dir, current_files)):
            target.mkdir(parents=True, exist_ok=False)
            for key, raw in files.items():
                (target / key).write_bytes(raw)
        helper = module(selected_dir / "profile_admission.py", "control_" + name)
        builder.need(helper.admit() == positive, "isolated complete positive profile admission")
        path = (selected_dir if role == "selected" else original_dir) / filename
        raw = path.read_bytes()
        builder.need(raw.count(before) == 1, "unique adversarial profile edit: " + name)
        changed = raw.replace(before, after, 1)
        path.write_bytes(changed)
        try:
            helper.admit()
        except (ValueError, AssertionError) as error:
            outcomes.append(dict(name=name, kind="explicit_host_profile_admission", status="REJECTED",
                changed_role=role, changed_file=filename, input_sha256=builder.sha(changed),
                exception=type(error).__name__, error=str(error)))
        else:
            raise ValueError("broadened numerical profile admitted: " + name)
    built = builder.read_build(consumer)
    builder.need(project.verify(actual, canonical) == original_proof
                 and module(HERE / "profile_admission.py", "packet_control_profile_after").admit() == positive
                 and all((donor / key).read_bytes() == raw for key, raw in original_files.items())
                 and all((HERE / key).read_bytes() == raw for key, raw in current_files.items()),
                 "complete live source inputs unchanged after isolated controls")
    result = dict(schema="heptatorch.f64-packet-exha-source-controls.v1", status="PASS_SOURCE_CONTROLS_ONLY",
        rejected_controls=len(outcomes), packet_projection_controls=len(mutants),
        host_profile_controls=len(changes), rows=outcomes, projection=original_proof,
        explicit_profile_admission=positive, native_build_report_sha256=old.sha((consumer / "build.json").read_bytes()),
        native_sha256=built["native_sha256"], linked_objects=built["linked_objects"],
        original_profile_sources_unchanged=True, native_or_reference_execution_performed=False,
        strict55_qualified=False, full_pytorch_rewrite_complete=False)
    old.dump(output / "report.json", result)
    return result

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-canonical", type=Path, required=True)
    parser.add_argument("--consumer-build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    builder.need(__debug__, "original assertions required")
    result = controls(args.historical_canonical.resolve(strict=True),
                      args.consumer_build.resolve(strict=True), args.output.resolve())
    print(json.dumps({key: result[key] for key in
        ("status", "rejected_controls", "packet_projection_controls", "host_profile_controls",
         "native_sha256", "linked_objects")}, sort_keys=True))
