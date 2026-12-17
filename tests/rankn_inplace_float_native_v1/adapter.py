"""Whole-source extension of the complete unqualified pressure-v2 native and pure gates."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_inplace_not_v1"
PRESSURE = HERE.parent / "rankn_inplace_not_pressure_v2"
spec = importlib.util.spec_from_file_location("inplace_float_adapter_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
NAMES = ("adapter.py", "binding.py", "build-profiles.json", "native.py", "controls.py",
    "reference.py", "literal_reference.py", "literal-inputs.json", "original-inputs.json",
    "capture.py", "replay.py", "resource.py", "observe_build.py", "check.py")


def source_paths():
    reference = c.load(HERE / "reference.py", "float_adapter_complete_reference_source_paths")
    pressure = c.load(PRESSURE / "adapter.py", "float_adapter_complete_pressure_source_paths")
    return {HERE / name for name in NAMES} | set(reference.source_paths()) | set(pressure.source_paths())


def modules():
    binding = c.load(HERE / "binding.py", "float_adapter_complete_cold_admission")
    pressure = c.load(PRESSURE / "adapter.py", "float_adapter_whole_original_pressure")
    locks = c.read(HERE / "original-inputs.json")
    for relative, pin in locks["files"].items():
        c.need(c.identity(c.ROOT / relative) == pin, (relative, "whole frozen original source"))
    numeric, numeric_proof = c.load(HERE / "native.py", "float_adapter_complete_numeric").derive()
    controls, control_proof = c.load(HERE / "controls.py", "float_adapter_complete_controls").derive(
        binding.profiles()["noad"]["source_sha256"])
    reference = c.load(HERE / "reference.py", "float_adapter_complete_literal_union")
    return binding, pressure, numeric, numeric_proof, controls, control_proof, reference


def edits(proof):
    return [(row["before"], row["after"], row["occurrences"]) for row in proof["edits"]]


def subset_census(results, sessions):
    c.need(len(results) == 836 and len(sessions) == 839, "whole new population, all old controls and no partial completion")
    original, floating = results[:630], results[630:]
    old_calls = [event for row in original for event in row["events"]]
    new_calls = [event for row in floating for event in row["events"]]
    c.need(len(original) == 630 and len(old_calls) == 1260
           and sum(event["expected_status"] == 0 for event in old_calls) == 1228
           and sum(event["expected_status"] == 7 for event in old_calls) == 32,
           "entire original630/1260/1228/32 final qualifier still executed independently")
    c.need(len(floating) == 206 and len(new_calls) == 412
           and sum(event["expected_status"] == 0 for event in new_calls) == 372
           and sum(event["expected_status"] == 7 for event in new_calls) == 40,
           "every new206/412/372/40 actual noAD record and refusal")


def derive_native():
    binding, pressure, numeric, numeric_proof, controls, control_proof, reference = modules()
    base, previous = pressure.derive_native(capture=True)
    original = OLD / "run.py"
    raw = original.read_bytes()
    text, unused = binding.apply(raw, edits(previous["original_native_route"]), "whole original diagnostic capture")
    text, reproduced = binding.apply(text.encode(), edits(previous["whole_native_pressure_inverse"]), "whole original pressure-v2 capture")
    c.need(reproduced["effective_sha256"] == previous["whole_native_pressure_inverse"]["effective_sha256"],
           "complete previously frozen native adapter reproduced")
    new = [
        ('    binding = c.load(HERE / "binding.py", "inplace_cli_complete_binding")', '    binding = _FLOAT_BINDING', 1),
        ('    parser.add_argument("--output", type=Path, required=True)',
         '    parser.add_argument("--output", type=Path, required=True)\n    parser.add_argument("--float-reference", type=Path, required=True)', 1),
        ('        binding.configure(args)\n',
         '        float_context = binding.configure(args)\n        _FLOAT_REFERENCE.configure(args, float_context.current.root)\n', 1),
        ('set(c.source_paths())', 'set(c.source_paths()) | set(_FLOAT_SOURCE_PATHS)', 1),
        ('reference = _DIAGNOSTIC_REFERENCE', 'reference = _FLOAT_REFERENCE', 1),
        ('(("reference-original", args.reference), ("reference-control-original", args.reference_control))',
         '(("reference-original", args.reference), ("reference-control-original", args.reference_control), ("float-reference-original", args.float_reference))', 1),
        ('("reference-original", "reference-control-original")',
         '("reference-original", "reference-control-original", "float-reference-original")', 1),
        ('native = c.load(HERE / "native.py", "inplace_run_native_predicates")', 'native = _FLOAT_NUMERIC', 1),
        ('controls = _PRESSURE_CONTROLS', 'controls = _FLOAT_CONTROLS', 1),
        ('        c.need(len(results) == 630 and len(sessions) == 633 and calls == 1260 and successes == 1228 and failures == 32,',
         '        _POPULATION_RESULT_CENSUS(results, sessions)\n        c.need(len(results) == 836 and len(sessions) == 839 and calls == 1672 and successes == 1600 and failures == 72,', 1),
        ('schema="heptatorch.inplace-not.full-native.v1"', 'schema="heptatorch.inplace-float.full-native-literal-capture.v1"', 1),
        ('status="CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"',
         'status="FLOAT_NOAD_CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"', 1),
        ('native_cases=630, main_root_cases=578, added_real_view_cases=52,',
         'native_cases=836, main_root_cases=784, added_real_view_cases=52,\n            complete_original630_cases_preserved=True, floating_noad_recipes=194, floating_noad_rows=206, floating_noad_calls=412,', 1),
        ('expected_zero_stride_refusals=failures,',
         'expected_zero_stride_refusals=48, expected_float_bitwise_dtype_refusals=24, total_expected_refusals=failures,', 1),
        ('all_original_inputs_unchanged=True, actual_Torch_executed_this_run=False, pressure_profile=_PRESSURE_PROOF,',
         'all_original_inputs_unchanged=True, actual_Torch_executed_this_run=False, pressure_profile=_PRESSURE_PROOF,\n            complete_floating_successor=_FLOAT_NATIVE_PROOF,', 1),
    ]
    text, inverse = binding.apply(text.encode(), new, "whole native floating noAD successor")
    proof = dict(complete_original_pressure_route=previous, whole_floating_source_inverse=inverse,
        complete_numeric_derivation=numeric_proof, complete_protocol_successor=control_proof,
        physical_reference_admission="BLOCKED", runtime_qualified=False,
        all_original630_cases_and1260_calls_and_full_Owner_predicates_preserved=True)
    module = types.ModuleType("float_noad_complete_unqualified_native_gate")
    module.__file__ = str(original)
    context = {key: value for key, value in base.__dict__.items()
               if key.startswith("_DIAGNOSTIC_") or key.startswith("_PRESSURE_")}
    module.__dict__.update(context, _FLOAT_BINDING=binding, _FLOAT_REFERENCE=reference,
        _FLOAT_NUMERIC=numeric, _FLOAT_CONTROLS=controls, _FLOAT_SOURCE_PATHS=source_paths(),
        _FLOAT_NATIVE_PROOF=proof, _POPULATION_RESULT_CENSUS=subset_census)
    exec(compile(text, str(original) + ":complete-float-noad-literal-capture", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, proof


def derive_replay():
    binding, pressure, numeric, numeric_proof, controls, control_proof, reference = modules()
    unused, native_proof = derive_native()
    base, previous = pressure.derive_replay(capture=True)
    original = OLD / "replay.py"
    raw = original.read_bytes()
    text, reproduced = binding.apply(raw, edits(previous["whole_original_replay_inverse"]), "whole original pressure-v2 pure reader")
    c.need(reproduced["effective_sha256"] == previous["whole_original_replay_inverse"]["effective_sha256"],
           "complete previously frozen pure adapter reproduced")
    new = [
        ('c.capture(_PRESSURE_SOURCE_PATHS,', 'c.capture(set(_PRESSURE_SOURCE_PATHS) | set(_FLOAT_SOURCE_PATHS),', 1),
        ('report["schema"] == "heptatorch.inplace-not.full-native.v1"',
         'report["schema"] == "heptatorch.inplace-float.full-native-literal-capture.v1"', 1),
        ('report["status"] == "CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"',
         'report["status"] == "FLOAT_NOAD_CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"\n           and report["complete_floating_successor"] == _FLOAT_NATIVE_PROOF', 1),
        ('("reference-original", "reference-control-original")',
         '("reference-original", "reference-control-original", "float-reference-original")', 1),
        ('    binding.configure(args)\n',
         '    float_context = binding.configure(args)\n    _FLOAT_REFERENCE.configure(args, float_context.current.root)\n', 1),
        ('reference = _DIAGNOSTIC_REFERENCE', 'reference = _FLOAT_REFERENCE', 1),
        ('native = c.load(HERE / "native.py", "inplace_pure_identical_numeric_owner_predicates")', 'native = _FLOAT_NUMERIC', 1),
        ('controls = _PRESSURE_CONTROLS', 'controls = _FLOAT_CONTROLS', 1),
        ('len(original_results) == len(planned) == 630', 'len(original_results) == len(planned) == 836', 1),
        ('len(sessions) == 633 and len({s["name"] for s in sessions}) == 633',
         'len(sessions) == 839 and len({s["name"] for s in sessions}) == 839', 1),
        ('    by_name = {row["name"]: row for row in sessions}\n',
         '    _POPULATION_RESULT_CENSUS(original_results, sessions)\n    by_name = {row["name"]: row for row in sessions}\n', 1),
        ('counts["actual_matching_calls"] == 1260', 'counts["actual_matching_calls"] == 1672', 1),
        ('schema="heptatorch.inplace-not.complete-pure-replay.v1"',
         'schema="heptatorch.inplace-float.complete-pure-literal-replay.v1"', 1),
        ('status="CAPTURE_REPLAY_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"',
         'status="FLOAT_NOAD_REPLAY_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"', 1),
        ('    c.save(args.output, result)\n',
         '    result.update(complete_floating_native_derivation=_FLOAT_NATIVE_PROOF, complete_floating_replay_derivation=_FLOAT_REPLAY_PROOF)\n    c.save(args.output, result)\n', 1),
        ('    parser.add_argument("--output", type=Path, required=True)',
         '    parser.add_argument("--output", type=Path, required=True)\n    parser.add_argument("--float-reference", type=Path, required=True)', 1),
        ('    binding = c.load(HERE / "binding.py", "inplace_pure_complete_binding")', '    binding = _FLOAT_BINDING', 1),
    ]
    text, inverse = binding.apply(text.encode(), new, "whole pure floating noAD successor")
    proof = dict(complete_original_pressure_replay=previous, whole_floating_source_inverse=inverse,
        complete_numeric_derivation=numeric_proof, complete_protocol_successor=control_proof,
        every_raw_frame_Owner_CAS_byte_limits_EOF_and_original_numeric_predicate_preserved=True,
        physical_reference_admission="BLOCKED", runtime_qualified=False)
    module = types.ModuleType("float_noad_complete_unqualified_pure_gate")
    module.__file__ = str(original)
    context = {key: value for key, value in base.__dict__.items()
               if key.startswith("_DIAGNOSTIC_") or key.startswith("_PRESSURE_") or key.startswith("_CAPTURE_")}
    module.__dict__.update(context, _FLOAT_BINDING=binding, _FLOAT_REFERENCE=reference,
        _FLOAT_NUMERIC=numeric, _FLOAT_CONTROLS=controls, _FLOAT_SOURCE_PATHS=source_paths(),
        _FLOAT_NATIVE_PROOF=native_proof, _FLOAT_REPLAY_PROOF=proof, _POPULATION_RESULT_CENSUS=subset_census)
    exec(compile(text, str(original) + ":complete-float-noad-pure", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, proof
