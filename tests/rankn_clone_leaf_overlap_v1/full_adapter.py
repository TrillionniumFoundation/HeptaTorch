"""Extend the entire diagnostic drivers to the complete frozen300 population."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINALS = {
    "run": ("probe_successor.py", "d8027427d993e99987da83b07969cef96c9a5a9a234375d5c45cf5d6ad2b9754"),
    "replay": ("probe_replay.py", "5d8df2875b52601c1a6ad41e5955e611d4312b346e2be86a2a391311f5c2c75f"),
}
INSTALLATION_READER = ROOT / "tests/rankn_typed_classify_v1/installation_readback.py"
INSTALLATION_READER_SHA = "b52522bffb5aa6b80fd320b00ea0ff0cd32c7411100630fd7c754308e0f8558b"
RUN_EDITS = (
    ('cases = load(HERE / "probe_inputs.py", "overlap_exact_eight_probe_cases")',
     'cases = load(HERE / "cases.py", "overlap_exact_complete300_cases")'),
    ('reference = load(HERE / "probe_reference.py", "overlap_whole_actual_probe_capture")',
     'reference = load(HERE / "reference.py", "overlap_whole_actual_complete_capture")'),
    ('("probe_successor.py", "probe_inputs.py", "probe_reference.py")',
     '("run.py", "full_adapter.py", "probe_successor.py", "probe_replay.py", "cases.py", "inputs-lock.json",\n'
     '         "reference.py", "probe_reference.py")'),
    ('         *[ROOT / name for name in base.reference.inventory()]]))',
     '         ROOT / "tests/rankn_typed_classify_v1/installation.py",\n'
     '         ROOT / "tests/rankn_typed_classify_v1/installation_readback.py",\n'
     '         ROOT / "tests/pinned_reference_custody.py", ROOT / "compatibility/pytorch-official-wheel-members.json",\n'
     '         *[ROOT / name for name in base.reference.inventory()]]))'),
    ('total <= 24*(1 << 20)', 'total <= 128*(1 << 20)'),
    ('eight-case native diagnostic24MiB actual allocation cap', 'complete300 native128MiB actual allocation cap'),
    ('PASS_ACTUAL_PINNED_TORCH_PREIMPLEMENTATION_PROBE', 'PASS_COMPLETE300_ACTUAL_PINNED_TORCH_REFERENCE'),
    ('FAIL_NEW_NATIVE_EIGHT_CASE_ATTEMPT_PRESERVED', 'FAIL_COMPLETE300_NATIVE_ATTEMPT_PRESERVED'),
    ('PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS', 'PASS_COMPLETE300_OVERLAP_CLONE_DIFFERENTIALS'),
    ('== 8', '== 300'),
    ('== 40', '== 1500'),
    ('== 32', '== 1200'),
    ('cases=8,', 'cases=300,'),
    ('clone_calls=8, backward_calls=32, gradient_clears=8,',
     'clone_calls=300, backward_calls=1200, gradient_clears=300,'),
    ('retained_overlap_refusals=8,', 'retained_overlap_refusals=300,'),
    ('identity(HERE / "probe_reference.py")', 'identity(HERE / "reference.py")'),
    ('str(HERE / "probe_reference.py")', 'str(HERE / "reference.py")'),
    ('    need(process["argv"][1:] == ["-I", "-B", str(HERE / "reference.py"), "--child", "--output", str(directory)]\n',
     '    installation_path = ROOT / "tests/rankn_typed_classify_v1/installation_readback.py"\n'
     '    need(identity(installation_path)["sha256"] == "' + INSTALLATION_READER_SHA + '",\n'
     '         "whole original immutable-installation reader")\n'
     '    installation = load(installation_path, "clone_overlap_complete_original_installation_readback")\n'
     '    physical = installation.read(directory, report)\n'
     '    need(report["complete_original_probe_collector_inverse"] == reference.DERIVATION,\n'
     '         "every original actual observer and collector inverse unchanged")\n'
     '    need(process["argv"][1:] == ["-I", "-B", str(HERE / "reference.py"), "--child", "--output", str(directory)]\n'
     '         + physical["actual_arguments"]\n'),
)
REPLAY_EDITS = (
    ('gate = load(HERE / "probe_successor.py",', 'gate = load(HERE / "run.py",'),
    ('PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS', 'PASS_COMPLETE300_OVERLAP_CLONE_DIFFERENTIALS'),
    ('FAIL_OVERLAP_EIGHT_RAW_REPLAY_PRESERVED', 'FAIL_COMPLETE300_OVERLAP_RAW_REPLAY_PRESERVED'),
    ('PASS_COMPLETE_EIGHT_OVERLAP_RAW_REPLAY', 'PASS_COMPLETE300_OVERLAP_RAW_REPLAY'),
    ('== 8', '== 300'),
    ('== 32', '== 1200'),
    ('== 16', '== 600'),
)


def derive(kind):
    name, wanted = ORIGINALS[kind]
    original = HERE / name
    raw = original.read_bytes()
    if hashlib.sha256(raw).hexdigest() != wanted:
        raise ValueError("whole frozen diagnostic driver " + name)
    if hashlib.sha256(INSTALLATION_READER.read_bytes()).hexdigest() != INSTALLATION_READER_SHA:
        raise ValueError("whole original immutable-installation reader")
    source, records = raw.decode(), []
    edits = list(RUN_EDITS if kind == "run" else REPLAY_EDITS)
    for before, after in edits:
        count = source.count(before)
        if count == 0 or after in source:
            raise ValueError(("exact complete full-population specialization", before, count))
        source = source.replace(before, after)
        records.append(dict(before=before, after=after, occurrences=count))
    inverse = source
    for row in reversed(records):
        if inverse.count(row["after"]) != row["occurrences"]:
            raise ValueError("exact whole full-population inverse site")
        inverse = inverse.replace(row["after"], row["before"])
    if inverse.encode() != raw or original.read_bytes() != raw:
        raise ValueError("entire original diagnostic driver must restore")
    return source, dict(schema="heptatorch.clone-overlap.complete300-driver-inverse.v1",
        original_path=str(original.relative_to(ROOT)), original_bytes=len(raw), original_sha256=wanted,
        derived_bytes=len(source.encode()), derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
        edits=records, complete_original_driver_inverse=True,
        entire_original_clone_backward_Owner_numeric_Version_and_rollback_predicates_unchanged=True,
        original_actual_reference_observer_unchanged=True, cases=300, clone_calls=300,
        backward_calls=1200, retained_overlap_refusals=300)


def activate(kind, path):
    source, proof = derive(kind)
    scope = dict(__name__="overlap_complete300_" + kind, __file__=str(path), DERIVATION=proof)
    exec(compile(source, str(HERE / ("derived-complete-" + kind + ".py")), "exec"), scope)
    scope["DERIVATION"] = proof
    return scope
