"""Exact whole-source 28 MiB successor after the retained actual 24 MiB refusal."""
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "rankn_inplace_not_v1"
spec = importlib.util.spec_from_file_location("inplace_pressure_v2_common", SOURCE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
CONTROLS_SHA = "b2e386ce6b17f70387dd09ed5d1bfd26c67c7f000bb2f3073d34c63cb775f49d"
RUN_SHA = "96a071b360d08a12bf557ba3e23b09efba522d00ea8a92c902dc03b5c8fc78b3"
REPLAY_SHA = "6fea1180270671c55c24bd28236ab12fc99d6b5bd228e0c90de346312878de37"
NAMES = ("adapter.py", "run.py", "capture.py", "replay.py", "capture_replay.py", "resource.py", "pressure-profile.json")


def source_paths():
    return {HERE / name for name in NAMES}


def apply(raw, edits, label):
    text = raw.decode()
    for before, after, count in edits:
        c.need(text.count(before) == count and after not in text, (label, "exact forward occurrence", before))
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        c.need(inverse.count(after) == count, (label, "exact inverse occurrence", after))
        inverse = inverse.replace(after, before)
    c.need(inverse.encode() == raw, (label, "every original source byte restored"))
    return text, dict(original_bytes=len(raw), original_sha256=c.sha(raw),
        effective_bytes=len(text.encode()), effective_sha256=c.sha(text.encode()),
        complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def controls():
    original = SOURCE / "controls.py"
    raw = original.read_bytes()
    c.need(c.sha(raw) == CONTROLS_SHA, "complete unchanged original controls")
    profile = c.read(HERE / "pressure-profile.json")
    c.need(profile["pressure_bytes"] == 28 << 20 and profile["original_pressure_bytes"] == 24 << 20
           and profile["unchanged_headroom_bytes"] == 4 << 20
           and profile["valid_later_output_bytes"] == 32 << 20
           and profile["preserved_attempt"]["actual_vm_size_bytes"] + (4 << 20) < 28 << 20 < 32 << 20,
           "explicit measured-headroom profile with a strictly larger later allocation")
    edits = (
        ("limited = 24 << 20", "limited = 28 << 20", 1),
        ("24 MiB", "28 MiB", 4),
        ("8 > 24 << 20", "8 > 28 << 20", 1),
    )
    text, inverse = apply(raw, edits, "pressure controls")
    c.need(original.read_bytes() == raw, "original controls remain untouched")
    module = types.ModuleType("inplace_pressure28_complete_original_controls")
    module.__file__ = str(original)
    exec(compile(text, str(original) + ":explicit-28MiB-profile", "exec", dont_inherit=True, optimize=0), module.__dict__)
    proof = dict(profile=profile, complete_profile_source=dict(path=str(HERE / "pressure-profile.json"), **c.identity(HERE / "pressure-profile.json")),
        whole_original_controls_inverse=inverse, original_controls_path=str(original),
        original_24MiB_profile_passed=False, original_24MiB_failure_retained=True,
        original_all_numeric_Owner_rollback_Version_resource_observation_and_EOF_predicates_unchanged=True,
        outer_resource_limits_unchanged=True, actual_status3_and_same_pressure_positive_control_still_required=True)
    return module, proof


def derive_native(capture=False):
    original = SOURCE / "run.py"
    raw = original.read_bytes()
    c.need(c.sha(raw) == RUN_SHA, "whole original full native coordinator")
    context = {}
    if capture:
        captured = c.load(SOURCE / "capture.py", "inplace_pressure_v2_original_unqualified_capture")
        base, base_proof = captured.derive()
        base_text, reproduced = apply(raw, [(e["before"], e["after"], e["occurrences"]) for e in base_proof["edits"]],
                                      "whole original unqualified native adapter")
        c.need(c.sha(base_text.encode()) == base_proof["effective_sha256"], "complete previously reviewed capture effective source")
        context = {name: value for name, value in base.__dict__.items() if name.startswith("_DIAGNOSTIC_")}
        raw = base_text.encode()
    else:
        base_proof = dict(original_sha256=RUN_SHA, original_path=str(original), qualified_reference_reader_unchanged=True)
    edits = (
        ("set(c.source_paths())", "set(c.source_paths()) | set(_PRESSURE_SOURCE_PATHS)", 1),
        ('controls = c.load(HERE / "controls.py", "inplace_run_complete_controls")', "controls = _PRESSURE_CONTROLS", 1),
        ("all_original_inputs_unchanged=True, actual_Torch_executed_this_run=False,",
         "all_original_inputs_unchanged=True, actual_Torch_executed_this_run=False, pressure_profile=_PRESSURE_PROOF,", 1),
    )
    text, inverse = apply(raw, edits, "whole pressure native coordinator")
    control, control_proof = controls()
    proof = dict(original_native_route=base_proof, whole_native_pressure_inverse=inverse,
                 controls=control_proof, literal_unqualified_capture=bool(capture),
                 original_24MiB_profile_passed=False)
    module = types.ModuleType("inplace_pressure_v2_complete_native")
    module.__file__ = str(original)
    module.__dict__.update(context, _PRESSURE_SOURCE_PATHS=source_paths(), _PRESSURE_CONTROLS=control, _PRESSURE_PROOF=proof)
    exec(compile(text, str(original) + ":pressure-v2", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, proof


def derive_replay(capture=False):
    original = SOURCE / "replay.py"
    raw = original.read_bytes()
    c.need(c.sha(raw) == REPLAY_SHA, "whole original complete raw and Owner replay")
    _, native_proof = derive_native(capture)
    edits = [
        ("    args.execution = args.execution.absolute()\n",
         '    args.execution = args.execution.absolute()\n    pressure_reader_sources = c.capture(_PRESSURE_SOURCE_PATHS, args.output.absolute().parent / "reader-producer")\n', 1),
        ('and report["pure_owner_replay_completed"] is False',
         'and report["pure_owner_replay_completed"] is False and report["pressure_profile"] == _PRESSURE_NATIVE_PROOF', 1),
        ('controls = c.load(HERE / "controls.py", "inplace_pure_identical_controls")',
         "controls = _PRESSURE_CONTROLS", 1),
    ]
    extra = ""
    context = {}
    if capture:
        original_capture = c.load(SOURCE / "capture.py", "inplace_pressure_v2_pure_original_capture")
        _, capture_proof = original_capture.derive()
        reader = c.load(SOURCE / "capture_reference.py", "inplace_pressure_v2_pure_literal_reference")
        context.update(_DIAGNOSTIC_REFERENCE=reader, _CAPTURE_NATIVE_DERIVATION=capture_proof)
        edits.extend([
            ('report["status"] == "PASS_ALL289_ACTUAL_RECIPES_INPLACE_ALIASES_AND_COMPLETE_OWNER_CONTROLS"',
             'report["status"] == "CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"\n           and report["runtime_qualified"] is False\n           and report["qualified_reference_admission"] == "BLOCKED"\n           and report["qualified_native_gate_executed"] is False\n           and report["complete_qualified_run_source_inverse"] == _CAPTURE_NATIVE_DERIVATION', 1),
            ('reference = c.load(HERE / "reference.py", "inplace_pure_complete_reference")',
             "reference = _DIAGNOSTIC_REFERENCE", 1),
            ('status="PASS_ALL1260_LITERAL_CALLS_EVERY_OWNER_FIELD_AND_ALL_ORIGINAL_CONTROLS"',
             'status="CAPTURE_REPLAY_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"', 1),
        ])
        extra = '\n    result.update(runtime_qualified=False, physical_reference_admission="BLOCKED",\n        full_qualified_reference_reader_executed=False, qualified_pure_gate_executed=False,\n        complete_literal_copy_readback=ref)'
    edits.append(("    c.save(args.output, result)\n",
        '    c.recheck(pressure_reader_sources, args.output.absolute().parent / "reader-producer")\n'
        '    result.update(pressure_profile=_PRESSURE_NATIVE_PROOF, complete_pressure_replay_inverse=_PRESSURE_REPLAY_PROOF,\n'
        '        pressure_reader_source_files=pressure_reader_sources, original_24MiB_profile_passed=False)'
        + extra + "\n    c.save(args.output, result)\n", 1))
    text, inverse = apply(raw, edits, "whole pressure pure coordinator")
    control, control_proof = controls()
    proof = dict(whole_original_replay_inverse=inverse, controls=control_proof, literal_unqualified_capture=bool(capture),
        complete_original_numeric_84_word_8_table_CAS_resource_rollback_frame_EOF_and_input_census_predicates_unchanged=True)
    module = types.ModuleType("inplace_pressure_v2_complete_pure")
    module.__file__ = str(original)
    module.__dict__.update(context, _PRESSURE_SOURCE_PATHS=source_paths(),
        _PRESSURE_CONTROLS=control, _PRESSURE_NATIVE_PROOF=native_proof, _PRESSURE_REPLAY_PROOF=proof)
    exec(compile(text, str(original) + ":pressure-v2", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, proof
