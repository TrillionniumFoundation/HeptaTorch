#!/usr/bin/env python3
"""Offline SOURCE controls for exact same-run admission and reference-census repair."""
import argparse
import ast
import base64
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import types

HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "18b127ab3a2a17b8577886de5e7b3469241cc896b2426f1711efedd0eb90f06d":
    raise ValueError("complete activation controls common")
C = types.ModuleType("mse3991_activation_controls_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def clone(value):
    return C.decode(C.encode(value))


class Suite:
    def __init__(self):
        self.rows = []

    def check(self, label, condition, detail=None):
        C.need(condition, "NON_NATIVE_CONTROL_" + label)
        self.rows.append({"label": label, "passed": True, "detail": detail,
                          "scope": "EXPLICIT_NON_NATIVE_SOURCE_CONTROL"})

    def refuses(self, label, call):
        try:
            call()
        except (ValueError, TypeError, KeyError, AssertionError, OSError) as error:
            self.rows.append({"label": label, "passed": True,
                "scope": "EXPLICIT_NON_NATIVE_SOURCE_REFUSAL",
                "error_type": type(error).__name__, "complete_error": str(error)})
            return
        raise AssertionError("expected complete refusal: " + label)


def model_environment():
    run, artifact = "17001", "26001"
    return {
        "GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": C.E.REPOSITORY,
        "GITHUB_REF": C.E.REF, "GITHUB_SERVER_URL": "https://github.com",
        "GITHUB_API_URL": "https://api.github.com", "GITHUB_EVENT_NAME": "push",
        "GITHUB_SHA": "1" * 40, "GITHUB_RUN_ID": run, "GITHUB_RUN_ATTEMPT": "2",
        "GITHUB_WORKFLOW_REF": C.E.REPOSITORY + "/" + C.WORKFLOW + "@" + C.E.REF,
        "GITHUB_JOB": "source_admission", "HEPTA_SOURCE_ARTIFACT_ID": artifact,
        "HEPTA_SOURCE_ARTIFACT_DIGEST": "2" * 64,
        "HEPTA_SOURCE_ARTIFACT_URL": "https://github.com/" + C.E.REPOSITORY
            + "/actions/runs/" + run + "/artifacts/" + artifact,
        "HEPTA_SOURCE_JOB_RESULT": "success", "HEPTA_RECEIPT_JOB_RESULT": "success",
        "HEPTA_ADMISSION_JOB_RESULT": "success",
    }


def model_official(ctx, phase):
    run = {"id": ctx["run_id"], "run_attempt": ctx["run_attempt"],
        "head_sha": ctx["commit"], "head_branch": C.E.REF.removeprefix("refs/heads/"),
        "path": C.WORKFLOW, "event": "push", "status": "in_progress",
        "repository": {"full_name": C.E.REPOSITORY},
        "head_repository": {"full_name": C.E.REPOSITORY}}
    jobs = []
    for ordinal, name in enumerate(("source", C.RECEIPT_JOB, C.ADMISSION_JOB, "native")):
        done = ordinal < (3 if phase == "consume" else 2)
        names = C.SOURCE_STEPS if name == "source" else ["EXPLICIT_NON_NATIVE_MODEL_STEP"]
        jobs.append({"id": 31000 + ordinal, "name": name, "run_id": ctx["run_id"],
            "run_attempt": ctx["run_attempt"], "head_sha": ctx["commit"],
            "status": "completed" if done else ("in_progress" if ordinal ==
                (3 if phase == "consume" else 2) else "queued"),
            "conclusion": "success" if done else None, "started_at": "NON_NATIVE_START",
            "completed_at": "NON_NATIVE_END" if done else None,
            "steps": [{"number": i + 1, "name": item,
                "status": "completed" if done else "queued",
                "conclusion": "success" if done else None} for i, item in enumerate(names)]})
    artifact = {"id": ctx["artifact_id"], "name": ctx["artifact_name"], "expired": False,
        "digest": "sha256:" + ctx["artifact_digest"], "workflow_run": {
            "id": ctx["run_id"], "head_sha": ctx["commit"],
            "head_branch": C.E.REF.removeprefix("refs/heads/")}}
    return run, {"total_count": len(jobs), "jobs": jobs}, artifact


class MemoryGit(C.RunGit):
    def __init__(self, ctx, *, read_only=False, fail_post=False, fail_record=False):
        self.events, self.requests, self.objects = [], [], {}
        self.ctx, self.fail_post, self.fail_record = ctx, fail_post, fail_record
        super().__init__("NON_NATIVE_SECRET_SENTINEL", self.record_model, ctx, read_only=read_only)

    def record_model(self, row):
        if self.fail_record and row["phase"] == "throw":
            raise OSError("NON_NATIVE_SECONDARY_JOURNAL")
        self.events.append(clone(row))

    def _exchange(self, method, path, body):
        self.requests.append({"method": method, "path": path,
                              "body": None if body is None else C.decode(body)})
        if method == "POST":
            if self.fail_post:
                raise OSError("NON_NATIVE_UNKNOWN_POST")
            value = C.decode(body)
            C.need(set(value) == {"encoding", "content"} and value["encoding"] == "utf-8",
                   "NON_NATIVE_EXACT_BLOB_REQUEST")
            raw = value["content"].encode("utf-8")
            p = C.identity(raw)
            self.objects[p["blob_sha"]] = raw
            response = (201, C.encode({"sha": p["blob_sha"]}))
        elif "/git/blobs/" in path:
            sha = path.rsplit("/", 1)[1]
            raw = self.objects.get(sha)
            response = ((404, C.encode({"message": "NON_NATIVE_NOT_FOUND"})) if raw is None else
                (200, C.encode({"sha": sha, "size": len(raw), "encoding": "base64",
                               "content": base64.b64encode(raw).decode("ascii")})))
        else:
            run, jobs, artifact = model_official(self.ctx, "admit")
            value = artifact if "/actions/artifacts/" in path else jobs if "/jobs?" in path else run
            response = (200, C.encode(value))
        self.last_transport = {"status": response[0], "declared_bytes": len(response[1]),
            "complete_EOF": True, "whole_body_received": True,
            "complete_response_identity": C.identity(response[1])}
        self.last_complete_response = {"method": method, "path": path,
                                      "status": response[0], "raw": response[1]}
        return response


def blocked_network(*args, **kwargs):
    raise AssertionError("OFFLINE_CONTROLS_NETWORK_FORBIDDEN")


def context_controls(S, spec):
    environment = model_environment()
    ctx = C.context(environment, "admit")
    S.check("exact-current-run-model", ctx["run_attempt"] == 2
            and ctx["source_kind"] == "training3991msejoint")
    mutations = [
        ("GITHUB_REPOSITORY", "other/repo"), ("GITHUB_REF", "refs/heads/main"),
        ("GITHUB_SERVER_URL", "https://invalid.example"),
        ("GITHUB_API_URL", "https://invalid.example"), ("GITHUB_EVENT_NAME", "pull_request"),
        ("GITHUB_WORKFLOW_REF", environment["GITHUB_WORKFLOW_REF"].replace("native.yml", "other.yml")),
        ("GITHUB_SHA", "1" * 39), ("GITHUB_RUN_ID", "0"), ("GITHUB_RUN_ATTEMPT", "01"),
        ("HEPTA_SOURCE_ARTIFACT_ID", "-1"), ("HEPTA_SOURCE_ARTIFACT_DIGEST", "sha256:" + "2" * 64),
        ("HEPTA_SOURCE_ARTIFACT_URL", environment["HEPTA_SOURCE_ARTIFACT_URL"] + "/other"),
        ("HEPTA_SOURCE_JOB_RESULT", "failure"), ("HEPTA_RECEIPT_JOB_RESULT", "failure"),
        ("GITHUB_JOB", "native"),
    ]
    for key, value in mutations:
        altered = dict(environment, **{key: value})
        S.refuses("context-reject-" + key, lambda altered=altered: C.context(altered, "admit"))
    native_env = dict(environment, GITHUB_JOB="native")
    S.check("native-phase-model-context", C.context(native_env, "consume") == ctx)
    S.refuses("native-reject-unfinished-admission",
              lambda: C.context(dict(native_env, HEPTA_ADMISSION_JOB_RESULT="failure"), "consume"))
    for phase in ("admit", "consume"):
        run, jobs, artifact = model_official(ctx, phase)
        checked = C.validate_official(ctx, phase, run, jobs, artifact)
        S.check("official-model-" + phase, checked["native_qualification_granted"] is False)
    run, jobs, artifact = model_official(ctx, "admit")
    official_cases = [
        ("wrong-head", "run", "head_sha", "3" * 40),
        ("wrong-attempt", "run", "run_attempt", 1),
        ("wrong-workflow", "run", "path", ".github/workflows/native.yml"),
        ("wrong-branch", "run", "head_branch", "main"),
        ("incomplete-job-page", "jobs", "total_count", 99),
        ("wrong-artifact", "artifact", "id", ctx["artifact_id"] + 1),
        ("expired-artifact", "artifact", "expired", True),
        ("wrong-artifact-digest", "artifact", "digest", "sha256:" + "3" * 64),
    ]
    for label, target, field, value in official_cases:
        values = dict(run=clone(run), jobs=clone(jobs), artifact=clone(artifact))
        values[target][field] = value
        S.refuses(label, lambda values=values: C.validate_official(ctx, "admit", **values))
    for label, change in [
        ("source-step-skipped", lambda j: j["jobs"][0]["steps"][1].update(conclusion="skipped")),
        ("source-step-reordered", lambda j: j["jobs"][0]["steps"].reverse()),
        ("duplicate-job-name", lambda j: j["jobs"][1].update(name="source")),
        ("cross-attempt-job", lambda j: j["jobs"][1].update(run_attempt=1)),
        ("native-ran-before-admission", lambda j: j["jobs"][3].update(status="in_progress")),
        ("missing-source-job", lambda j: (j["jobs"].pop(0), j.update(total_count=3))),
    ]:
        bad = clone(jobs)
        change(bad)
        S.refuses(label, lambda bad=bad: C.validate_official(ctx, "admit", run, bad, artifact))
    p = C.identity(b"NON_NATIVE_REFERENCE_BYTES")
    qualified = C.qualification(ctx, spec, b"NON_NATIVE_HIA_REPORT", b"NON_NATIVE_PUBLIC_REPORT",
                                p, p, p)
    C.validate_qualification(qualified, ctx, spec)
    template = C.decode(C.source_file(spec["dependencies"]["native_template"]))
    active = C.active_contract(template, qualified)
    S.check("only-three-active-fields", set(active) == set(template)
        and {k:v for k,v in active.items() if k not in spec["activation_changes"]}
        == {k:v for k,v in template.items() if k not in spec["activation_changes"]})
    for field in ("native_qualification_granted", "Module_qualification_granted",
                  "Optimizer_qualification_granted", "refs_written"):
        bad = clone(qualified); bad[field] = True
        S.refuses("qualification-reject-" + field,
                  lambda bad=bad: C.validate_qualification(bad, ctx, spec))
    bad = clone(qualified); bad["context"]["run_attempt"] = 1
    S.refuses("qualification-cross-attempt", lambda: C.validate_qualification(bad, ctx, spec))
    bad_template = clone(template); bad_template["actual_native_image"] = {"NON_NATIVE": "old"}
    S.refuses("reject-old-image-transfer", lambda: C.active_contract(bad_template, qualified))
    S.check("model-qualification-not-emitted-as-actual",
            qualified["native_qualification_granted"] is False and qualified["image"] is None)
    return ctx


def io_controls(S, ctx, output):
    git = MemoryGit(ctx)
    raw = b"NON_NATIVE_immutable\n"
    p = git.ensure_blob(raw)
    S.check("one-create-whole-readback", C.read_blob(git, p) == raw
        and [r["method"] for r in git.requests].count("POST") == 1)
    count = len(git.requests)
    S.check("preexisting-whole-read-only", git.ensure_blob(raw) == p
        and len(git.requests) == count + 1 and git.requests[-1]["method"] == "GET")
    for method, path in [
        ("PATCH", C.API_BASE + "/git/refs/heads/main"),
        ("POST", C.API_BASE + "/actions/workflows/native.yml/dispatches"),
        ("GET", C.API_BASE + "/actions/runs/" + str(ctx["run_id"] + 1)),
        ("GET", C.API_BASE + "/actions/runs/" + str(ctx["run_id"]) + "/jobs?per_page=100"),
        ("GET", C.API_BASE + "/actions/artifacts/" + str(ctx["artifact_id"] + 1)),
    ]:
        before = len(git.requests)
        S.refuses("route-" + method + "-" + path.rsplit("/", 1)[1],
                  lambda method=method, path=path: git.request(method, path))
        S.check("route-no-dispatch-" + str(before) + "-" + path, len(git.requests) == before)
    readonly = MemoryGit(ctx, read_only=True)
    S.refuses("consume-POST-impossible", lambda: readonly.request("POST", C.API_BASE + "/git/blobs",
                                                        {"encoding": "utf-8", "content": "x"}))
    S.check("consume-rejection-before-HTTP", not readonly.requests)
    for secondary in (False, True):
        failed = MemoryGit(ctx, fail_post=True, fail_record=secondary)
        S.refuses("unknown-one-post-" + str(secondary), lambda: failed.ensure_blob(b"NON_NATIVE_UNKNOWN"))
        before = len(failed.requests)
        S.refuses("unknown-no-followup-" + str(secondary), lambda: failed.ensure_blob(b"NON_NATIVE_UNKNOWN"))
        S.check("unknown-primary-preserved-" + str(secondary),
            failed.halted and failed.primary_failure["outcome"] == "UNKNOWN"
            and len(failed.requests) == before
            and sum(r["method"] == "POST" for r in failed.requests) == 1
            and len(failed.secondary_failures) == int(secondary),
            {"primary": failed.primary_failure, "secondary": failed.secondary_failures})
    S.check("credential-never-in-records",
            "NON_NATIVE_SECRET_SENTINEL" not in C.encode(git.events).decode())
    root, exported = output / "synthetic-input", output / "synthetic-export"
    root.mkdir(); exported.mkdir()
    originals = {"empty": b"", "utf8": "SOURCE \u03bb \U0001f642\n".encode("utf-8"),
                 "binary": bytes(range(256)) * 1921}
    for name, value in originals.items():
        C.E.write_new(root / name, value)
    snap = C.E.snapshot(root, report_mode=True)
    exported_git = MemoryGit(ctx)
    result = C.E.export_snapshot(snap, ctx, exported_git, exported)
    index, manifest = C.read_receipt(exported_git, result["index"], ctx)
    C.compare_snapshot(snap, manifest)
    for name, value in originals.items():
        S.check("complete-roundtrip-" + name,
                C.restore_file(exported_git, manifest, name) == value)
    S.check("binary-cross-original-chunk", len(originals["binary"]) > C.E.CHUNK_BYTES
        and result["files"] == 3 and result["qualification_granted"] is False)
    S.refuses("whole-missing-required-blob", lambda: C.read_blob(exported_git, C.identity(b"MISSING")))
    bad = clone(manifest)
    bad["complete_files"][0]["complete_parts"][0]["stored_blob"]["sha256"] = "f" * 64
    S.refuses("whole-bad-source-part", lambda: C.restore_file(exported_git, bad,
                                                bad["complete_files"][0]["path"]))
    return {"complete_fake_IO": git.requests, "complete_fake_journal": git.events,
            "receipt_index": result["index"], "model_only": True}


def historical_reference_controls(S, spec, output):
    new = C.source_file(spec["dependencies"]["public_joint_runner"]).decode("utf-8")
    old = C.source_file(spec["dependencies"]["original_joint_runner"]).decode("utf-8")
    public = C.module(spec["dependencies"]["public_common"], "optimizer3924_original_custody_controls")
    interface = C.decode(C.source_file(spec["dependencies"]["interface_contract"]))
    original_interface = C.decode(C.source_file(spec["dependencies"]["original_interface_contract"]))
    C.need(len(interface["shared_scenarios"]) == 30 and len(original_interface["shared_scenarios"]) == 15
           and interface["shared_scenarios"][:15] == original_interface["shared_scenarios"],
           "EXACT_ORIGINAL15_AND_TYPED30_REFERENCE_POPULATIONS")
    root = output / "synthetic-reference"
    root.mkdir()
    reference = {"status": "PASS_COMPLETE_OPTIMIZER_TYPED3924_PUBLIC30_FIXED_REFERENCE",
                 "cases": [], "case_outputs": []}
    for ordinal, name in enumerate(interface["shared_scenarios"]):
        value = {"id": name, "EXPLICIT_NON_NATIVE_ORDINAL": ordinal,
                 "finite_values": [-0.0, 0.0, 1.0]}
        path = root / "cases" / (str(ordinal).zfill(2) + "-" + name + ".json")
        reference["cases"].append(value)
        reference["case_outputs"].append(public.write(path, value))

    def contains(node, message):
        return any(isinstance(item, ast.Constant) and item.value == message for item in ast.walk(node))

    def selected(source, message):
        tree = ast.parse(source)
        guards = [node for node in ast.walk(tree) if isinstance(node, ast.Expr)
                  and contains(node, message)]
        loops = [node for node in ast.walk(tree) if isinstance(node, ast.For)
                 and isinstance(node.iter, ast.Call) and isinstance(node.iter.func, ast.Name)
                 and node.iter.func.id in ("zip", "enumerate")
                 and contains(node, "entire fixed-reference per-case result")]
        C.need(len(guards) == len(loops) == 1, "ONE_ACTUAL_REFERENCE_GUARD_AND_CASE_LOOP")
        selected_ast = ast.fix_missing_locations(ast.Module(
            body=[copy.deepcopy(guards[0]), copy.deepcopy(loops[0])], type_ignores=[]))
        return compile(selected_ast, "actual-reference-selected-source", "exec",
                       dont_inherit=True, optimize=0), ast.dump(selected_ast, include_attributes=False)

    original, old_ast = selected(old, "all15 exact-reference training/state cases actually completed")
    repaired, new_ast = selected(new, "all30 exact-reference training/state cases actually completed")

    def invoke(code, value, selected_interface=interface):
        environment = {"C": public, "inputs": public.Inputs(), "reference_report": value,
                       "spec": selected_interface, "child": root}
        exec(code, environment, environment)
        environment["inputs"].recheck()
        return True

    truncated = clone(reference); truncated["case_outputs"] = []
    truncated["cases"] = truncated["cases"][:15]
    truncated["status"] = "PASS_COMPLETE_OPTIMIZER3924_PUBLIC15_FIXED_REFERENCE"
    S.check("original-empty-zip-reproducer", invoke(original, truncated, original_interface))
    S.check("repaired-all30-complete-original-facts", invoke(repaired, clone(reference)))
    cases = []
    value = clone(reference); value["case_outputs"] = []; cases.append(("empty-output", value))
    value = clone(reference); value["case_outputs"].pop(); cases.append(("missing-output", value))
    value = clone(reference); value["case_outputs"].append(clone(value["case_outputs"][0])); cases.append(("extra-output", value))
    value = clone(reference); value["case_outputs"].reverse(); cases.append(("reordered-output", value))
    value = clone(reference); value["cases"].reverse(); cases.append(("reordered-cases", value))
    value = clone(reference); value["cases"][1]["id"] = value["cases"][0]["id"]; cases.append(("duplicate-case-id", value))
    value = clone(reference); value["case_outputs"][0]["path"] += ".other"; cases.append(("wrong-path", value))
    value = clone(reference); value["case_outputs"][0]["physical"]["st_ino"] += 1; cases.append(("wrong-original-physical", value))
    value = clone(reference); value["case_outputs"][0]["identity"]["sha256"] = "f" * 64; cases.append(("wrong-content-pin", value))
    value = clone(reference); value["cases"][0]["EXPLICIT_NON_NATIVE_ORDINAL"] = 99; cases.append(("reported-case-content-differs", value))
    value = clone(reference); value["case_outputs"] = {}; cases.append(("wrong-population-type", value))
    for label, value in cases:
        S.refuses("reference-" + label, lambda value=value: invoke(repaired, value))
    return {"scope": "EXPLICIT_NON_NATIVE_ACTUAL_AST_PREDICATES_ONLY",
            "original_source": C.identity(old.encode()), "repaired_source": C.identity(new.encode()),
            "complete_selected_original_AST": old_ast, "complete_selected_repaired_AST": new_ast,
            "complete_synthetic_reference": reference,
            "actual_reference_process_started": False, "actual_native_process_started": False}


def reference_controls(S, spec, output):
    # The original fifteen-case zip failure and all original thirty-case controls
    # remain executable history; current family checks use the current whole reader.
    historical_spec = clone(spec)
    for name in ("public_joint_runner", "public_common", "interface_contract"):
        historical_spec["dependencies"][name] = spec["dependencies"]["historical_" + name]
    historical = historical_reference_controls(S, historical_spec, output)
    public = C.module(spec["dependencies"]["public_common"], "training_current_custody_controls")
    reader = C.module(spec["dependencies"]["public_reader"], "training_current_complete_reader")
    interface = C.decode(C.source_file(spec["dependencies"]["interface_contract"]))
    order = ("optimizer", "linear", "cumsum", "training")
    counts = {"optimizer": 30, "linear": 70, "cumsum": 30, "training": 5}
    S.check("all-four-original-and-new-source-owned-populations",
        interface["population_order"] == list(order)
        and {key: interface["populations"][key]["count"] for key in order} == counts)
    observer = types.SimpleNamespace(COUNTS=counts,
        names=lambda population, unused: list(interface["populations"][population]["names"]))
    outputs = {}
    for population in order:
        root = output / ("synthetic-family-" + population)
        root.mkdir()
        names = observer.names(population, None)
        value = {"cases": [], "case_outputs": [], "complete_population_progress": []}
        for ordinal, name in enumerate(names):
            row = {"id": name, "EXPLICIT_NON_NATIVE_ORDINAL": ordinal,
                   "finite_values": [-0.0, 0.0, 1.0]}
            path = root / "cases" / (str(ordinal).zfill(2) + "-" + name + ".json")
            fact = public.write(path, row)
            value["cases"].append(row)
            value["case_outputs"].append(fact)
            value["complete_population_progress"].append(dict(ordinal=ordinal, id=name,
                status="COMPLETE_CASE_SAVED", complete_result=row,
                complete_durable_case_receipt=fact))
        value["complete_population_observation"] = dict(population=population,
            cases=len(names), complete_original_cases=clone(value["complete_population_progress"]))
        def invoke(candidate):
            inputs = public.Inputs()
            found = reader.saved_cases(public, inputs, interface, root, candidate,
                                       population, observer, {})
            inputs.recheck()
            return found
        S.check(population + "-entire-count-order-and-physical-custody", invoke(clone(value)) == names)
        wrong = []
        item = clone(value); item["case_outputs"] = []; wrong.append(("empty-outputs", item))
        item = clone(value); item["case_outputs"].pop(); wrong.append(("missing-output", item))
        item = clone(value); item["cases"].reverse(); wrong.append(("reordered-cases", item))
        item = clone(value); item["complete_population_progress"][-1]["ordinal"] = -1; wrong.append(("wrong-progress", item))
        item = clone(value); item["case_outputs"][0]["physical"]["st_ino"] += 1; wrong.append(("wrong-physical-custody", item))
        item = clone(value); item["case_outputs"][0]["identity"]["sha256"] = "f" * 64; wrong.append(("wrong-whole-byte-pin", item))
        for label, candidate in wrong:
            S.refuses(population + "-" + label, lambda candidate=candidate: invoke(candidate))
        outputs[population] = {"complete_synthetic_report": value, "complete_names": names}
    return {"scope": "EXPLICIT_NON_NATIVE_ORIGINAL_AND_CURRENT_SAVED_SOURCE_PREDICATES",
            "complete_original_reference_controls": historical,
            "complete_current_family_controls": outputs, "family_counts": counts,
            "actual_reference_process_started": False, "actual_native_process_started": False}


def projection_controls(S, spec):
    R = C.module(spec["local_inputs"]["reports.py"], "mse3991_projection_controls")
    rows = {}
    prefix = "/NON_NATIVE_ORIGINAL_CHECKOUT"
    for role in ("interface_contract", "public_joint_runner"):
        p = spec["dependencies"][role]
        raw = C.source_file(p)
        physical = (C.ROOT / p["path"]).stat()
        name = prefix + "/" + p["path"]
        rows[name] = {"path": name, "identity": C.pair(C.identity(raw)),
                      "physical": {key: getattr(physical, key) for key in C.FIELDS}}
    prior = {
        "schema": "heptatorch.training-unified.public-source-interface.v1",
        "status": "PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY",
        "actual_Python_SOURCE": True, "candidate_source": C.SOURCE,
        "actual_native": False, "actual_Torch": False, "actual_compiler": False,
        "actual_Owner_started": False, "native_image": None, "full_Optimizer_qualified": False,
        "full_Module_qualified": False, "full_training_qualified": False,
        "family_process_isolation": True, "old_image_qualification_transferred": False,
        "source_contract": C.pair(spec["dependencies"]["interface_contract"]),
        "complete_inputs": rows, "complete_inputs_after": clone(rows),
        "complete_protocol_controls": {"complete_inputs": clone(rows),
            "complete_inputs_after": {next(iter(rows)): clone(next(iter(rows.values())))}},
        "NON_NATIVE_semantics": {"ordered": [1, 2, 3], "model": True},
    }
    fresh = clone(prior)
    def change(value):
        if type(value) is dict:
            for key in list(value):
                if key in ("complete_inputs", "complete_inputs_after"):
                    mapping = value[key]
                    replacement = {}
                    for name, item in mapping.items():
                        new_name = name.replace(prefix, "/NON_NATIVE_SECOND_CHECKOUT", 1)
                        item["path"] = new_name
                        item["physical"]["st_ino"] += 1
                        item["physical"]["st_mtime_ns"] = 9_007_199_254_740_993
                        replacement[new_name] = item
                    value[key] = replacement
                else:
                    change(value[key])
        elif type(value) is list:
            for item in value:
                change(item)
    change(fresh)
    result = R.compare_public(C.encode(prior), C.encode(fresh), spec)
    S.check("only-explicit-physical-and-prefix-projection",
            result["original_physical_fields_retained_in_both_whole_reports"] is True)
    bad = clone(fresh); bad["NON_NATIVE_semantics"]["ordered"].reverse()
    S.refuses("semantic-order-not-projected",
              lambda: R.compare_public(C.encode(prior), C.encode(bad), spec))
    physical = clone(next(iter(rows.values()))["physical"])
    C.validate_physical(physical, physical["st_size"])
    physical["st_mtime_ns"] = True
    S.refuses("physical-bool-not-integer",
              lambda: C.validate_physical(physical, physical["st_size"]))
    return {"whole_model_prior": C.identity(C.encode(prior)),
            "whole_model_current": C.identity(C.encode(fresh)), "complete_result": result}


def source_descriptor_controls(S, spec):
    R = C.module(spec["local_inputs"]["reports.py"], "mse3991_exact_source_descriptor_controls")
    original = C.decode(C.source_file(spec["dependencies"]["complete_SOURCE_input_sets"]))
    counts = spec["complete_SOURCE_input_counts"]
    maps = R.declared_input_sets(original, counts)
    S.check("complete-current-parent-consumer-checkout-source-descriptor",
            all(len(maps[role]) == counts[role] for role in counts))
    bad = clone(original); bad["current_source_report"]["files"].pop()
    S.refuses("missing-current-SOURCE-input", lambda: R.declared_input_sets(bad, counts))
    bad = clone(original); bad["current_source_report"]["files"][-1] = clone(bad["current_source_report"]["files"][0])
    S.refuses("duplicate-current-SOURCE-input", lambda: R.declared_input_sets(bad, counts))
    bad = clone(original); bad["current_source_report"]["files"][0]["sha256"] = "invalid"
    S.refuses("malformed-complete-SOURCE-pin", lambda: R.declared_input_sets(bad, counts))
    bad = clone(original)
    row = bad["parent3960_source_report"]["files"][0]
    row["sha256"] = ("0" if row["sha256"][0] != "0" else "1") + row["sha256"][1:]
    S.refuses("altered-parent-SOURCE-identity", lambda: R.declared_input_sets(bad, counts))
    bad = clone(original); bad["complete_checkout_closure"]["files"].pop()
    S.refuses("missing-checkout-SOURCE-input", lambda: R.declared_input_sets(bad, counts))
    bad = clone(original); bad["current_source_report"]["bytes"] += 1
    S.refuses("incorrect-complete-byte-census", lambda: R.declared_input_sets(bad, counts))
    bad = clone(original); bad["actual_native"] = True
    S.refuses("SOURCE-descriptor-cannot-grant-native-qualification", lambda: R.declared_input_sets(bad, counts))
    bad_counts = clone(counts); bad_counts["current_source_report"] = True
    S.refuses("SOURCE-count-rejects-bool", lambda: R.declared_input_sets(original, bad_counts))
    return {"classification": "EXPLICIT_NON_NATIVE_METADATA_CONTROLS",
            "cases": 9, "complete_fixed_descriptor": C.identity(C.encode(original)),
            "actual_native": False, "actual_Torch": False}


def report_reader_controls(S, ctx, output):
    """Exercise actual bounded receipt and restore APIs with explicit fake Git."""
    root, exported = output / "report-budget-input", output / "report-budget-export"
    root.mkdir(); exported.mkdir()
    path = root / "complete-report.bin"
    with path.open("wb") as stream:
        stream.truncate(C.E.MAX_FILE_BYTES + 1)
    snap = C.E.snapshot(root, report_mode=True)
    git = MemoryGit(ctx)
    result = C.E.export_snapshot(snap, ctx, git, exported)
    index, manifest = C.read_receipt(git, result["index"], ctx)
    C.compare_snapshot(snap, manifest)
    whole = C.restore_file(git, manifest, "complete-report.bin")
    S.check("whole-large-report-receipt-and-restore",
        len(whole) == C.E.MAX_FILE_BYTES + 1
        and whole == snap["data"]["complete-report.bin"]
        and manifest["limits"]["tree_bytes"] == 268435456
        and manifest["large_report_policy"] == C.E.REPORT_FILE_POLICY)
    S.refuses("ordinary-source-reader-still16MiB",
        lambda: C.E.read_regular(root, "complete-report.bin"))

    def rewritten_index(changed):
        raw = C.encode(changed); parts = []
        for ordinal, offset in enumerate(range(0, len(raw), C.E.MAX_BLOB_BYTES)):
            piece = raw[offset:offset + C.E.MAX_BLOB_BYTES]
            parts.append(dict(ordinal=ordinal, byte_offset=offset, byte_end=offset + len(piece),
                              **git.ensure_blob(piece)))
        current = dict(index, manifest=C.identity(raw),
                       manifest_storage="whole" if len(parts) == 1 else "bounded-ASCII-parts",
                       complete_manifest_parts=parts)
        return git.ensure_blob(C.encode(current))

    for label, mutate in (
        ("missing-explicit-large-report-policy", lambda value: value.pop("large_report_policy")),
        ("old16MiB-manifest-cannot-claim-large-report", lambda value: value["limits"].update(file_bytes=C.E.MAX_FILE_BYTES)),
        ("physical-blob-bound-unchanged", lambda value: value["limits"].update(physical_blob_bytes=C.E.MAX_BLOB_BYTES + 1)),
        ("tree-bound-cannot-increase", lambda value: value["limits"].update(tree_bytes=C.E.MAX_TREE_BYTES + 1)),
    ):
        bad = clone(manifest); mutate(bad)
        bad_index = rewritten_index(bad)
        S.refuses(label, lambda bad_index=bad_index: C.read_receipt(git, bad_index, ctx))
    bad = dict(index, source_bytes=C.E.MAX_TREE_BYTES + 1)
    bad_index = git.ensure_blob(C.encode(bad))
    S.refuses("aggregate-original-bytes-plus-one", lambda: C.read_receipt(git, bad_index, ctx))
    pin = C.pin(C.identity(whole), C.E.MAX_REPORT_BYTES)
    S.check("qualification-report-identity-uses-same-whole-bound",
        pin == C.identity(whole) and result["qualification_granted"] is False)
    C.E.recheck(snap)
    return {"classification": "EXPLICIT_NON_NATIVE_SOURCE_CONTROL",
            "complete_large_report": C.identity(whole), "receipt": result["index"],
            "fake_HTTP_calls": len(git.requests), "actual_HTTP_calls": 0,
            "actual_native": False, "qualification_granted": False}


def mse_census_controls(S, spec):
    """Evaluate real report-reader predicates on explicitly NON_NATIVE metadata."""
    source = C.decode(C.source_file(spec["dependencies"]["source_contract"]))
    native = C.decode(C.source_file(spec["dependencies"]["native_template"]))
    S.check("actual-SOURCE-pair-has-only-two-keys", set(C.SOURCE) == {"bytes", "sha256"})
    S.check("actual-pair-helper-equals-common-source", C.pair(C.SOURCE) == C.SOURCE)
    S.check("actual-producer-and-native-source-pairs-match",
            source["source"] == native["candidate_source"] == C.SOURCE)
    S.check("complete-logical-identity-is-bound-separately",
            C.pair(source["complete_source_identity"]) == C.SOURCE
            and set(source["complete_source_identity"]) == {"bytes", "sha256", "blob_sha"})
    S.check("original-three-key-common-counterexample-remains-rejected",
            source["complete_source_identity"] != C.SOURCE)
    row = spec["local_inputs"]["reports.py"]
    raw = C.source_file(row)
    module = ast.parse(raw.decode("utf-8"), filename=str(C.ROOT / row["path"]))
    wanted = ("EXACT_HIA_COUNTS_AND_ORIGINAL_OWNER", "ALL64_REPORTED_CENSUS_ASSOCIATIONS")
    expressions = {}
    for item in ast.walk(module):
        if (isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute)
                and isinstance(item.func.value, ast.Name) and item.func.value.id == "C"
                and item.func.attr == "need" and len(item.args) >= 2
                and isinstance(item.args[1], ast.Constant) and item.args[1].value in wanted):
            label = item.args[1].value
            C.need(label not in expressions, "UNIQUE_COMPLETE_SOURCE_CENSUS_EXPRESSION")
            expression = ast.Expression(body=item.args[0])
            ast.fix_missing_locations(expression)
            expressions[label] = compile(expression, str(C.ROOT / row["path"]),
                                         "eval", dont_inherit=True, optimize=0)
    S.check("all-real-current-census-expressions-found", set(expressions) == set(wanted))
    metrics = [dict(functions=62, all_calls=702, external_calls=498, imports=10)
               for unused in range(63)]
    metrics.append(dict(functions=113, all_calls=743, external_calls=939, imports=10))
    original = dict(all_calls=44969, external_calls=32313, native_definitions=4019,
                    original_functions_bound=35, whole_original_Owner_bound=True, imports=640)
    def evaluate(value, parts):
        namespace = {"value": value, "metrics": parts, "sum": sum, "type": type, "int": int}
        return {label: eval(code, {"__builtins__": {}}, namespace)
                for label, code in expressions.items()}
    complete = []
    def record(label, value, parts, expected):
        got = evaluate(value, parts)
        S.check(label, all(result is expected for result in got.values()), got)
        complete.append(dict(name=label, complete_input=value, complete_unit_metrics=parts,
                             complete_real_predicate_results=got,
                             classification="NON_NATIVE_REPORT_METADATA_ONLY"))
    record("integer-total-and-all64-contributions", original, metrics, True)
    changed = clone(original); changed["imports"] = ["explicit-original-shadow-model"] * 111
    record("shadowed-name-list-refused-by-real-predicates", changed, metrics, False)
    changed = clone(original); changed["imports"] = True
    record("boolean-is-not-import-count", changed, metrics, False)
    changed = clone(original); changed["imports"] += 1
    got = evaluate(changed, metrics)
    S.check("incorrect-total-refused-by-real-sum-expression",
            got["ALL64_REPORTED_CENSUS_ASSOCIATIONS"] is False, got)
    wrong = clone(metrics); wrong[-1]["imports"] += 1
    got = evaluate(original, wrong)
    S.check("per-unit-change-refused-by-real-sum-expression",
            got["ALL64_REPORTED_CENSUS_ASSOCIATIONS"] is False, got)
    old = clone(original); old["native_definitions"] = 3991
    S.check("old-native-population-refused",
            evaluate(old, metrics)["EXACT_HIA_COUNTS_AND_ORIGINAL_OWNER"] is False)
    C.need(C.source_file(row) == raw, "WHOLE_CENSUS_READER_SOURCE_STILL_EXACT")
    return dict(classification="EXPLICIT_NON_NATIVE_REAL_SOURCE_EXPRESSION_CONTROL",
                complete_reader_source=C.identity(raw), complete_cases=complete,
                actual_declared_source_pair=C.SOURCE,
                complete_logical_source_identity=source["complete_source_identity"],
                isolated_predicates=list(wanted), complete_SOURCE_gate_executed=False,
                actual_HIA=False, actual_native=False, qualification_granted=False)


def run(args):
    C.need("GH_RECEIPT_TOKEN" not in C.os.environ and "GH_ACTIVATION_TOKEN" not in C.os.environ,
           "OFFLINE_CONTROLS_HAVE_NO_CREDENTIAL")
    spec = C.contract(args.contract_sha256)
    output = args.output.absolute()
    C.need(output.parent.resolve(strict=True) == output.parent and not output.exists(),
           "FRESH_CONTROL_OUTPUT")
    output.mkdir()
    original_connection = C.E.http.client.HTTPSConnection
    C.E.http.client.HTTPSConnection = blocked_network
    S = Suite()
    try:
        ctx = context_controls(S, spec)
        io_result = io_controls(S, ctx, output)
        report_budget = report_reader_controls(S, ctx, output)
        reference = reference_controls(S, spec, output)
        projection = projection_controls(S, spec)
        descriptor = source_descriptor_controls(S, spec)
        census = mse_census_controls(S, spec)
        result = {"schema": "heptatorch.training-unified.offline-activation-controls.v1",
            "status": "PASS_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS",
            "complete_controls": S.rows, "checks": len(S.rows),
            "complete_fake_IO": io_result, "report_budget_controls": report_budget, "reference_census_controls": reference,
            "projection_controls": projection, "SOURCE_descriptor_controls": descriptor,
            "current_MSE_census_controls": census, "actual_HTTP_requests": 0,
            "actual_CPython_SOURCE_controls": True, "actual_compiler": False,
            "actual_native": False, "actual_Torch": False, "actual_Owner_started": False,
            "qualification_granted": False, "refs_written": False}
        C.E.write_new(output / "controls.json", C.encode(result))
        print("PASS_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS", len(S.rows))
        return result
    finally:
        C.E.http.client.HTTPSConnection = original_connection


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except BaseException as error:
        if args.output.is_dir():
            failure = {"status": "FAIL_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS",
                "error_type": type(error).__name__, "complete_error": str(error),
                "actual_native": False, "actual_HTTP_requests": 0, "qualification_granted": False}
            C.E.write_new(args.output / "controls-failure.json", C.encode(failure))
        raise


if __name__ == "__main__":
    main()
