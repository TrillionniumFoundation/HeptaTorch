#!/usr/bin/env python3
"""Retain complete legacy Half matrices and execute ten exact refusal successors."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("view_legacy_projection", HERE / "project.py")
projection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)

RANK_CASES = {
    "rank3": ((2, 2, 2), 8),
    "empty-row": ((0, 3), 0),
    "empty-column": ((3, 0), 0),
    "over-cap": ((3, 10923), 32769),
}
VIEW_CASES = {
    "direct-half-transpose": ((3, 2), (1, 3)),
    "rounding-direct-half-identity": ((2,), (1,)),
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def canonical_request(wire, command):
    """Erase only the runtime-assigned handle; retain every original wire byte."""
    command = list(command)
    if command[0] == 3:
        need(len(command) == 3 and command[1] == 26, "only the original abs request is admitted")
        command[2] = 0
    else:
        need(command[0] == 111 and len(command) == 4 and command[3] == 80,
             "only the original eighty-byte view request is admitted")
        command[1] = 0
    return wire.packet([tuple(command)])


def refusal(wire, session, command, dtype, label, shape, raw):
    need(dtype in (5, 6), "legacy control requires an original Half dtype")
    if label in RANK_CASES:
        expected_shape, count = RANK_CASES[label]
        need(tuple(shape) == expected_shape and raw == struct.pack("<" + "H" * count, *([0x8000] * count)),
             "original rank-control shape or input bytes changed")
    else:
        need(label in VIEW_CASES and tuple(shape) == VIEW_CASES[label][0], "unknown original view control")
    before = session.owner()
    frame = session.frames + 1
    request = wire.packet([command])
    session.error([command], 7)
    need(session.owner() == before, "original refusal changed ownership")
    return {
        "dtype": dtype, "case": label, "shape": list(shape), "prior_status": 7,
        "prior_request_frame": frame, "prior_request_sha256": projection.sha(request),
        "canonical_request_sha256": projection.sha(canonical_request(wire, command)),
        "input_sha256": projection.sha(raw), "prior_owner_unchanged": True,
    }


def retained_refusal(prior, current):
    need(prior["case"] == current["case"] == "over-cap" and
         all(prior[key] == current[key] for key in ("dtype", "shape", "input_sha256", "canonical_request_sha256")),
         "retained over-cap request changed")
    return {**prior, "candidate_status": 7,
            "candidate_request_frame": current["prior_request_frame"],
            "candidate_request_sha256": current["prior_request_sha256"],
            "candidate_owner_unchanged": True, "same_original_request": True}


def oracle_artifacts(directory, dtype, label, raw, expected):
    directory = directory / "legacy-oracle"
    directory.mkdir(exist_ok=True)
    records = {}
    for kind, data in (("input", raw), ("expected", expected)):
        path = directory / (str(dtype) + "-" + label + "-" + kind + ".bin")
        with path.open("xb") as stream:
            stream.write(data)
        records[kind + "_artifact"] = {"path": "legacy-oracle/" + path.name,
                                       "bytes": len(data), "sha256": projection.sha(data)}
    return records


def check_prior(prior, wire, command, dtype, label, shape, raw):
    need(prior is not None and prior["prior_status"] == 7 and prior["prior_owner_unchanged"] and
         prior["dtype"] == dtype and prior["case"] == label and prior["shape"] == list(shape) and
         prior["input_sha256"] == projection.sha(raw) and
         prior["canonical_request_sha256"] == projection.sha(canonical_request(wire, command)),
         "candidate did not execute the original independently refused request")


def inspect_fresh(wire, prod, Memory, session, token, expected, dtype, parent):
    metadata = prod.meta(wire, session, token)
    raw, node = prod.physical(session, Memory, token, metadata)
    want = bytes(expected.untyped_storage())
    need((metadata["rank"], metadata["numel"]) == (expected.ndim, expected.numel()) and
         tuple(metadata["shape"][:expected.ndim]) == tuple(expected.shape) and
         tuple(metadata["strides"][:expected.ndim]) == expected.stride(), "abs successor geometry differs")
    need(node[72] == dtype and node[51] == node[5] == 0 and
         metadata["requires_grad"] == metadata["storage_offset"] == metadata["version"] == 0,
         "abs successor dtype or graph state differs")
    need(metadata["storage_id"] != parent["storage_id"] and metadata["version_id"] != parent["version_id"],
         "abs successor must own independent storage and version")
    need(raw == want and metadata["storage_bytes"] == len(want), "abs successor physical bytes differ")
    read = session.run([(98, token, 0, expected.numel())])[0]
    logical = bytes(expected.contiguous().untyped_storage())
    need(read["value"] == expected.numel() and read["payload"] == logical,
         "abs successor logical bytes differ")
    return metadata, raw


def abs_successor(wire, prod, Memory, torch, session, token, dtype, label, shape, raw, prior, directory):
    need(label in RANK_CASES and label != "over-cap", "only three originally refused abs layouts may succeed")
    command = (3, 26, token)
    check_prior(prior, wire, command, dtype, label, shape, raw)
    start = session.frames
    before = prod.meta(wire, session, token)
    need(prod.physical(session, Memory, token, before)[0] == raw, "abs successor input bytes changed")
    ty = torch.float16 if dtype == 5 else torch.bfloat16
    reference = torch.frombuffer(bytearray(raw), dtype=ty).reshape(shape) if raw else torch.empty(shape, dtype=ty)
    expected = torch.abs(reference)
    artifacts = oracle_artifacts(directory, dtype, label, raw, bytes(expected.untyped_storage()))
    request_frame = session.frames + 1
    request = wire.packet([command])
    result = session.run([command])[0]["value"]
    _, output = inspect_fresh(wire, prod, Memory, session, result, expected, dtype, before)
    need(prod.meta(wire, session, token) == before and
         prod.physical(session, Memory, token, before)[0] == raw, "abs successor changed its input")
    rollback_before = session.owner()
    session.error([command, (3, 26, 0)], 1)
    need(session.owner() == rollback_before and prod.meta(wire, session, token) == before and
         prod.physical(session, Memory, token, before)[0] == raw, "abs successor failed-prefix rollback differs")
    session.run([(41, token)])
    inspect_fresh(wire, prod, Memory, session, result, expected, dtype, before)
    session.run([(41, result)])
    session.error([(3, 26, result)], 1)
    observed = session.frames - start
    return {**prior, **artifacts, "candidate_status": 0, "request": [3, 26],
            "candidate_request_frame": request_frame, "candidate_request_sha256": projection.sha(request),
            "output_sha256": projection.sha(output), "output_strides": list(expected.stride()),
            "fresh_storage_version": True, "input_unchanged": True,
            "output_survives_input_release": True, "transaction_rollback": True, "stale_output_refused": True,
            "same_original_request": True, "original_control_frames": 2,
            "observed_control_frames": observed, "added_control_frames": observed - 2}


def inspect_alias(wire, prod, Memory, session, token, reference, dtype, parent, raw):
    metadata = prod.meta(wire, session, token)
    physical, node = prod.physical(session, Memory, token, metadata)
    need(metadata["rank"] == reference.ndim and metadata["numel"] == reference.numel() and
         tuple(metadata["shape"][:reference.ndim]) == tuple(reference.shape) and
         tuple(metadata["strides"][:reference.ndim]) == reference.stride(), "view successor geometry differs")
    need(node[72] == dtype and metadata["requires_grad"] == 0 and
         metadata["storage_id"] == parent["storage_id"] and metadata["version_id"] == parent["version_id"] and
         metadata["version"] == parent["version"] == reference._version and metadata["storage_offset"] == 0,
         "view successor must preserve actual shared storage and version")
    need(physical == raw == bytes(reference.untyped_storage()) and metadata["storage_bytes"] == len(raw),
         "view successor backing bytes differ")
    expected = bytes(reference.clone(memory_format=__import__("torch").contiguous_format).untyped_storage())
    read = session.run([(98, token, 0, reference.numel())])[0]
    need(read["value"] == reference.numel() and read["payload"] == expected,
         "view successor logical bytes differ")
    return metadata, expected


def view_successor(wire, prod, Memory, torch, session, token, dtype, label, config, raw, prior, directory):
    need(label in VIEW_CASES, "unknown view successor")
    shape, strides = VIEW_CASES[label]
    expected_config = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                                  *strides, *([0] * (4 - len(strides))), 0)
    need(config == expected_config, "the original eighty-byte view payload changed")
    command = (111, token, wire.Payload(config), 80)
    check_prior(prior, wire, command, dtype, label, shape, raw)
    start = session.frames
    before = prod.meta(wire, session, token)
    need(prod.physical(session, Memory, token, before)[0] == raw, "view successor original input differs")
    ty = torch.float16 if dtype == 5 else torch.bfloat16
    original = torch.frombuffer(bytearray(raw), dtype=ty)
    reference = torch.as_strided(original, shape, strides, 0)
    expected = bytes(reference.clone(memory_format=torch.contiguous_format).untyped_storage())
    artifacts = oracle_artifacts(directory, dtype, label, raw, expected)
    request_frame = session.frames + 1
    request = wire.packet([command])
    result = session.run([command])[0]["value"]
    need(result != token, "a new view must have an independent Tensor handle")
    inspect_alias(wire, prod, Memory, session, result, reference, dtype, before, raw)
    need(prod.meta(wire, session, token) == before and
         prod.physical(session, Memory, token, before)[0] == raw, "view successor changed input bytes")
    rollback_before = session.owner()
    session.error([command, (111, 0, wire.Payload(config), 80)], 1)
    need(session.owner() == rollback_before and prod.meta(wire, session, token) == before and
         prod.physical(session, Memory, token, before)[0] == raw, "view successor failed-prefix rollback differs")
    session.run([(41, token)])
    inspect_alias(wire, prod, Memory, session, result, reference, dtype, before, raw)
    session.run([(41, result)])
    session.error([(111, result, wire.Payload(config), 80)], 1)
    observed = session.frames - start
    return {**prior, **artifacts, "candidate_status": 0, "request": [111],
            "candidate_request_frame": request_frame, "candidate_request_sha256": projection.sha(request),
            "payload_sha256": projection.sha(config), "output_sha256": projection.sha(expected),
            "output_strides": list(strides), "shared_storage_version": True, "distinct_tensor_handle": True,
            "input_unchanged": True, "output_survives_input_release": True,
            "transaction_rollback": True, "stale_output_refused": True, "same_original_request": True,
            "original_control_frames": 2, "observed_control_frames": observed, "added_control_frames": observed - 2}


RANK_OLD = '''        for label, shape, size in (("rank3", (2, 2, 2), 8), ("empty-row", (0, 3), 0),
                                   ("empty-column", (3, 0), 0), ("over-cap", (3, 10923), 32769)):
            for sess in (b, s):
                x = prod.create(w, sess, tag, shape, pack([0x8000] * size))
                sess.error([(3, 26, x)], 7)
                sess.run([(41, x)])
            refusals.append([tag, label, shape])
'''
RANK_NEW = '''        for label, shape, size in (("rank3", (2, 2, 2), 8), ("empty-row", (0, 3), 0),
                                   ("empty-column", (3, 0), 0), ("over-cap", (3, 10923), 32769)):
            legacy_raw = pack([0x8000] * size)
            prior_control = None
            for sess in (b, s):
                x = prod.create(w, sess, tag, shape, legacy_raw)
                if sess is b or label == "over-cap":
                    control = strict_legacy.refusal(w, sess, (3, 26, x), tag, label, shape, legacy_raw)
                    sess.run([(41, x)])
                    if sess is b:
                        prior_control = control
                    else:
                        legacy_controls.append(strict_legacy.retained_refusal(prior_control, control))
                        refusals.append([tag, label, shape])
                else:
                    control = strict_legacy.abs_successor(w, prod, Memory, torch, sess, x, tag,
                        label, shape, legacy_raw, prior_control, a.output)
                    legacy_successors.append(control)
                    legacy_controls.append(control)
'''
DIRECT_OLD = '''            x = prod.create(w, sess, tag, (6,), pack(sentinel[:6]))
            sess.error([(111, x, w.Payload(transpose), 80)], 7)
            sess.run([(41, x)])
'''
DIRECT_NEW = '''            legacy_raw = pack(sentinel[:6])
            x = prod.create(w, sess, tag, (6,), legacy_raw)
            if sess is b:
                prior_view_control = strict_legacy.refusal(w, sess, (111, x, w.Payload(transpose), 80),
                    tag, "direct-half-transpose", (3, 2), legacy_raw)
                sess.run([(41, x)])
            else:
                control = strict_legacy.view_successor(w, prod, Memory, torch, sess, x, tag,
                    "direct-half-transpose", transpose, legacy_raw, prior_view_control, a.output)
                legacy_successors.append(control)
                legacy_controls.append(control)
'''
ROUND_OLD = '''            # Existing Half as_strided constructors remain unsupported; only
            # actually created, dtype-preserving tensors reach our new route.
            for current in (s,p):
                x=prod.create(w,current,code,(2,),pack([0,0]))
                cfg=struct.pack("<10Q",1,2,0,0,0,1,0,0,0,0)
                current.error([(111,x,w.Payload(cfg),80)],7)
                current.run([(41,x)])
'''
ROUND_NEW = '''            # Keep the original payload and actual old refusal; inspect the new shared alias.
            prior_view_control = None
            for current in (p,s):
                x=prod.create(w,current,code,(2,),pack([0,0]))
                cfg=struct.pack("<10Q",1,2,0,0,0,1,0,0,0,0)
                if current is p:
                    prior_view_control = strict_legacy.refusal(w, current, (111,x,w.Payload(cfg),80),
                        code, "rounding-direct-half-identity", (2,), pack([0,0]))
                    current.run([(41,x)])
                else:
                    control = strict_legacy.view_successor(w, prod, Memory, torch, current, x, code,
                        "rounding-direct-half-identity", cfg, pack([0,0]), prior_view_control, a.output)
                    legacy_successors.append(control)
                    legacy_controls.append(control)
'''


def adapt(name):
    if name == "half-rank2":
        relative = "opt_in_half_abs_rank2/qualify.py"
        prior = projection.load("native_integration/half_replay.py")
        transpose = prior.RANK2_NEW.replace(
            '        # The direct Half-view constructor remains refused in both images.\n'
            '        refusals.append([tag, "direct-half-transpose", (3, 2)])\n',
            '        # The direct constructor has its separately verified original-request successor.\n')
        need(transpose != prior.RANK2_NEW, "previous transpose successor boundary changed")
        replacements = [
            ("    data = projection.project(a.parent_source.read_bytes())\n",
             "    data = legacy_source_from_half_scalar(a.parent_source.read_bytes())\n"),
            ("    assert len(first) == 16 and first == second\n",
             "    assert len(first) == 17 and first == second\n"),
            ("    positives, retained, refusals, frames = [], [], [], {}\n",
             "    positives, retained, refusals, frames = [], [], [], {}\n"
             "    successors, legacy_successors, legacy_controls = [], [], []\n"),
            (RANK_OLD, RANK_NEW), (DIRECT_OLD, DIRECT_NEW), (prior.RANK2_OLD, transpose),
            ('            "refusals": refusals, "frames": frames, "canonical_credit": False,',
             '            "refusals": refusals, "refusal_successors": successors,\n'
             '            "legacy_refusal_successors": legacy_successors, "legacy_refusal_controls": legacy_controls,\n'
             '            "frames": frames, "canonical_credit": False,'),
        ]
    elif name == "half-rounding":
        relative = "opt_in_half_rounding/qualify.py"
        replacements = [
            ("    rows, controls, terminals = [], [], {}\n",
             "    rows, controls, terminals = [], [], {}\n    legacy_successors, legacy_controls = [], []\n"),
            (ROUND_OLD, ROUND_NEW),
            ('            "resource_controls":controls,"terminal_counts":terminals,"unchanged_routes":regressions,',
             '            "resource_controls":controls,"terminal_counts":terminals,"unchanged_routes":regressions,\n'
             '            "legacy_refusal_successors":legacy_successors,"legacy_refusal_controls":legacy_controls,'),
            ("    r=qualify(p.parse_args())\n",
             "    r=qualify(p.parse_args(), source_admission=legacy_source_admission)\n"),
        ]
    else:
        raise ValueError("unknown legacy refusal observer: " + name)
    original = projection.pinned(relative)
    adapted = original
    encoded = [(old.encode(), new.encode()) for old, new in replacements]
    for old, new in encoded:
        need(adapted.count(old) == 1, "original legacy observer site differs: " + name)
        adapted = adapted.replace(old, new, 1)
    inverse = adapted
    for old, new in reversed(encoded):
        need(inverse.count(new) == 1, "ambiguous complete legacy observer inverse: " + name)
        inverse = inverse.replace(new, old, 1)
    need(inverse == original, "complete legacy observer inverse failed")
    return relative, adapted, {
        "schema": "heptatorch.native-view-integration-legacy-successor.v1", "suite": name,
        "original_observer": relative, "original_sha256": projection.sha(original),
        "adapted_sha256": projection.sha(adapted), "replacement_sites": len(encoded),
        "whole_observer_inverse_verified": True, "original_numeric_matrix_unchanged": True,
        "original_numerical_matrix_unchanged": True, "original_predecessor_refusals_retained": True,
        "original_ownership_and_resource_controls_unchanged": True,
        "same_original_control_requests_preserved": True, "only_source_admission_callback_added": False,
        "new_refusal_successors": 8 if name == "half-rank2" else 2,
        "original_guarded_control_count": 10 if name == "half-rank2" else 2,
        "remaining_refusal_count": 2 if name == "half-rank2" else 0,
        "artifact_admission_sites": 1 if name == "half-rank2" else 0,
        "original_object_count": 16, "candidate_object_count": 17,
        "complete_object_comparison_preserved": True,
    }


def validate_report(name, report):
    need(report["status"] == "SCOPED_PASS", "complete original observer did not pass")
    controls = report["legacy_refusal_controls"]
    successors = report["legacy_refusal_successors"]
    labels = set(RANK_CASES) | {"direct-half-transpose"} if name == "half-rank2" else {"rounding-direct-half-identity"}
    expected = {(dtype, label) for dtype in (5, 6) for label in labels}
    need(len(controls) == len(expected) and {(row["dtype"], row["case"]) for row in controls} == expected,
         "an original refusal control is missing or duplicated")
    wanted = expected - {(5, "over-cap"), (6, "over-cap")}
    need(len(successors) == len(wanted) and {(row["dtype"], row["case"]) for row in successors} == wanted,
         "an exact original-request successor is missing or duplicated")
    indexed = {(row["dtype"], row["case"]): row for row in controls}
    for row in controls:
        need(row["prior_status"] == 7 and row["prior_owner_unchanged"] and row["same_original_request"] and
             row["candidate_status"] == (7 if row["case"] == "over-cap" else 0),
             "legacy refusal/successor observation differs")
    for row in successors:
        need(row == indexed[(row["dtype"], row["case"])] and all(row[key] is True for key in
             ("input_unchanged", "output_survives_input_release", "transaction_rollback", "stale_output_refused")),
             "successor ownership or lifetime observation is incomplete")
        need(row["original_control_frames"] == 2 and row["added_control_frames"] > 0 and
             row["observed_control_frames"] - 2 == row["added_control_frames"], "successor frame accounting differs")
        field = "shared_storage_version" if row["request"] == [111] else "fresh_storage_version"
        need(row[field] is True, "wrong successor alias ownership")
    if name == "half-rank2":
        need(len(report["cases"]) == 394 and sum(__import__("math").prod(row[1]) for row in report["cases"]) == 412138 and
             len(report["retained"]) == 10 and len(report["objects"]) == 17, "original rank-two numerical corpus changed")
        need(report["refusals"] == [[5, "over-cap", [3, 10923]], [6, "over-cap", [3, 10923]]],
             "actual over-cap refusals must remain explicit")
        previous = report["refusal_successors"]
        need(len(previous) == 2 and {row["dtype"] for row in previous} == {5, 6} and
             all(row["request"] == [3, 26] and row["shape"] == [3, 2] and
                 row["prior_status"] == 7 and row["candidate_status"] == 0 for row in previous),
             "the previous transpose abs successors must still execute")
    else:
        need(report["cases"] == 1524 and report["words"] == 836896 and len(report["resource_controls"]) == 8 and
             len(report["unchanged_routes"]) == 48 and len(report["object_sha256"]) == 17,
             "original rounding cases, objects, routes or resource controls changed")
    return {"original_guarded_controls": len(controls), "actual_new_successors": len(successors),
            "retained_refusals": len(controls) - len(successors)}


def main():
    need(not sys.flags.optimize and len(sys.argv) >= 2, "an explicit legacy observer and unoptimized Python are required")
    name = sys.argv.pop(1)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--fixed-parent-source", type=Path, required=True)
    fixed, remaining = parser.parse_known_args()
    sys.argv = [sys.argv[0], *remaining]
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    args, _ = parser.parse_known_args()
    parent = fixed.fixed_parent_source.read_bytes()
    need(projection.sha(parent) == projection.PARENT, "exact fixed858 source required")
    helper = Path(__file__).read_bytes()
    relative, adapted, metadata = adapt(name)
    metadata.update(helper_sha256=projection.sha(helper), fixed_parent_source_sha256=projection.sha(parent))

    def source_from_half_scalar(source):
        previous = projection.load("native_integration/project.py")
        _, stages = previous.compose(parent)
        need(source == stages["half-scalar"], "original rank-two parent source changed")
        return projection.project(parent)

    def source_admission(old, candidate):
        need(old == parent, "original rounding source argument changed")
        return projection.verify(parent, candidate)

    context = {"__name__": "__main__", "__file__": str(projection.RUNTIME / relative),
               "strict_legacy": sys.modules[__name__], "legacy_source_from_half_scalar": source_from_half_scalar,
               "legacy_source_admission": source_admission}
    try:
        exec(compile(adapted, str(projection.RUNTIME / relative), "exec"), context)
        need(Path(__file__).read_bytes() == helper, "legacy adapter changed during execution")
        report_path = args.output / ("result.json" if name == "half-rank2" else "report.json")
        metadata["observed_legacy_controls"] = validate_report(name, json.loads(report_path.read_bytes()))
        (args.output / "executed-legacy-observer.py").write_bytes(adapted)
        (args.output / "executed-legacy-replay.py").write_bytes(helper)
        (args.output / "observer-adapter.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
    except BaseException:
        if args.output.is_dir():
            failure = {"status": "FAIL", "adapter": metadata, "traceback": traceback.format_exc()}
            (args.output / "legacy-adapter-failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
