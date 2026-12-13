#!/usr/bin/env python3
"""Counterexamples over complete actual copy/transition records, never fake files."""
import copy
import hashlib
import json


def need(value, message):
    if not value:
        raise ValueError("historical input controls: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def run(history, master, failed, copy_report, admission, posts, old_root, current_root,
        project, after, derivation, rewrite, old_builder, actual_builder):
    original = (master, failed, copy_report, admission, posts)
    before_identity = hashlib.sha256(encoded(original)).hexdigest()
    positive = history.plan(*original, old_root, current_root, project.PATCHED)
    recovered = history.recover_nine(after, project, derivation, rewrite, old_builder,
                                     actual_builder, old_root, current_root, positive["historical"])
    need(len(recovered) == 9, "actual whole nine-file positive inverse")
    cur = str(current_root)
    old = str(old_root)
    current_d = cur + "/candidate/tools/current_runtime/successor_admission/derivations.json"
    root_d = cur + "/derivations.json"
    old_d = old + "/derivations.json"
    names = [
        "master-denominator", "failed-denominator", "shared-identity", "copy-missing-member",
        "copy-added-member", "copy-mode", "copy-byte-count", "copy-old-endpoint",
        "copy-new-endpoint", "copy-extra-change", "copy-wrong-job", "copy-numerical-transfer",
        "snapshot-prefix", "snapshot-content-address", "phase-missing-transition",
        "phase-added-transition", "phase-before-identity", "phase-after-identity",
        "phase-order", "duplicate-root-transition", "copy-preparation-identity",
        "old-source-projection-root", "historical-original-mode", "post-stage-native-transfer",
    ]
    results = []
    for label in names:
        m, f, r, a, ps = copy.deepcopy(original)
        old_arg = old_root
        first_old = next(p for p in m["inputs"] if p.startswith(old + "/"))
        first_copy = next(iter(a["prepared_inputs_before_declared_transitions"]))
        unchanged = next(n for n in positive["historical"] if n not in project.PATCHED)
        if label == "master-denominator":
            del m["inputs"][first_old]
        elif label == "failed-denominator":
            del f["inputs"][next(iter(f["inputs"]))]
        elif label == "shared-identity":
            path = next(iter(m["inputs"].keys() & f["inputs"].keys()))
            f["inputs"][path]["sha256"] = "0" * 64
        elif label == "copy-missing-member":
            del a["prepared_inputs_before_declared_transitions"][first_copy]
        elif label == "copy-added-member":
            a["prepared_inputs_before_declared_transitions"][cur + "/unrecorded"] = dict(a["prepared_inputs_before_declared_transitions"][first_copy])
        elif label == "copy-mode":
            a["prepared_inputs_before_declared_transitions"][cur + "/" + unchanged]["mode"] ^= 0o100
        elif label == "copy-byte-count":
            r["copied_bytes"] += 1
        elif label == "copy-old-endpoint":
            r["changed_files"]["derivations.json"]["before_sha256"] = "0" * 64
        elif label == "copy-new-endpoint":
            r["changed_files"]["derivations.json"]["after_sha256"] = "0" * 64
        elif label == "copy-extra-change":
            r["changed_files"][unchanged] = dict(r["changed_files"]["derivations.json"])
        elif label == "copy-wrong-job":
            a["actual_source_job"] = "different-job"
        elif label == "copy-numerical-transfer":
            r["numerical_qualification_transferred"] = True
        elif label == "snapshot-prefix":
            ps[0]["declared_source_transitions"][current_d]["snapshot"] = "../" + ps[0]["declared_source_transitions"][current_d]["snapshot"]
        elif label == "snapshot-content-address":
            ps[0]["declared_source_transitions"][current_d]["snapshot"] = "resource-predecessor-inputs/" + "0" * 64 + ".bin"
        elif label == "phase-missing-transition":
            del ps[0]["declared_source_transitions"][root_d]
        elif label == "phase-added-transition":
            ps[0]["declared_source_transitions"][cur + "/extra"] = dict(ps[0]["declared_source_transitions"][root_d])
        elif label == "phase-before-identity":
            ps[1]["predecessor_inputs"][current_d]["sha256"] = "0" * 64
        elif label == "phase-after-identity":
            ps[1]["final_inputs"][current_d]["sha256"] = "0" * 64
        elif label == "phase-order":
            ps[0], ps[1] = ps[1], ps[0]
        elif label == "duplicate-root-transition":
            ps[0]["declared_source_transitions"][root_d]["replacement_sha256"] = "0" * 64
        elif label == "copy-preparation-identity":
            a["current_preparation_sha256"] = "0" * 64
        elif label == "old-source-projection-root":
            old_arg = str(old_root) + "-unrelated"
        elif label == "historical-original-mode":
            m["inputs"][old_d]["mode"] ^= 0o100
        elif label == "post-stage-native-transfer":
            ps[2]["native_executed"] = True
        try:
            history.plan(m, f, r, a, ps, old_arg, current_root, project.PATCHED)
        except ValueError as error:
            results.append(dict(name=label,exception=type(error).__name__,message=str(error),rejected=True))
        else:
            raise AssertionError("surviving complete-record mutation: " + label)
    # Each genuine afterimage must be whole-byte bound before any reverse projection.
    for name in sorted(project.PATCHED):
        damaged = dict(after)
        damaged[name] = damaged[name] + b" "
        try:
            history.recover_nine(damaged, project, derivation, rewrite, old_builder,
                                 actual_builder, old_root, current_root, positive["historical"])
        except ValueError as error:
            results.append(dict(name="entire-afterimage:" + name,exception=type(error).__name__,
                                message=str(error),rejected=True))
        else:
            raise AssertionError("surviving complete afterimage byte change: " + name)
    need(len(results) == 33 and len({r["name"] for r in results}) == 33
         and all(r["rejected"] and r["exception"] == "ValueError" for r in results),
         "all24 metadata and9 whole-byte refusals")
    need(hashlib.sha256(encoded(original)).hexdigest() == before_identity,
         "all actual original report objects remain unchanged")
    return dict(status="PASS_HISTORICAL_INPUT_PROJECTION_SOURCE_CONTROLS_ONLY",positive=positive["summary"],
                complete_nine_file_positive_inverse=True,refusal_count=33,results=results,
                actual_original_report_objects_unchanged=True,new_H_job_submitted=False,native_executed=False,Torch_executed=False)
