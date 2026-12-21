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
if hashlib.sha256(_common).hexdigest() != "7e20c4d71f17f10ec1291854db4c805a1dd4db2cfb7c7dd680761b6c42f2f9b4":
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


def traceback_projection_controls(S, spec):
    """The real reader and two saved failures; all reports here are NON_NATIVE models."""
    R = C.module(spec["local_inputs"]["reports.py"], "mse3991_bound_traceback_controls")
    public_spec = C.decode(C.source_file(spec["dependencies"]["interface_contract"]))
    boundary_path = "tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py"
    boundary_pin = dict(public_spec["production_files"][boundary_path], path=boundary_path)
    boundary_raw = C.source_file(boundary_pin)
    S.check("actual-boundary-producer-retained",
        C.identity(boundary_raw) == C.pin(boundary_pin, C.E.MAX_FILE_BYTES))
    seeds = json.loads("[{\"complete_calls\":[[60081,\"float64\"],[60080,\"float32\"],[60081,\"float32\"],[60080,\"float64\"]],\"complete_policy\":{\"before\":\"float64\",\"configured\":\"float32\",\"native_windows\":{\"configure\":{\"first\":2,\"last\":3,\"owner_root\":\"fake-owner\"},\"observe\":{\"first\":1,\"last\":1,\"owner_root\":\"fake-owner\"},\"restore\":{\"first\":4,\"last\":4,\"owner_root\":\"fake-owner\"}},\"required\":\"float32\",\"restoration_failure\":{\"args\":\"('explicit default restoration failure',)\",\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<actual-per-case-default-source>\\\", line 202, in scenario\\n  File \\\"<actual-per-case-default-source>\\\", line 179, in default_call\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py\\\", line 146, in scalar_default\\n    raise LookupError(\\\"explicit default restoration failure\\\")\\nLookupError: explicit default restoration failure\\n\",\"message\":\"explicit default restoration failure\",\"notes\":[],\"type\":\"LookupError\"},\"restored\":null},\"current\":\"float64\",\"error\":{\"message\":\"explicit default restoration failure\",\"notes\":[],\"type\":\"LookupError\"},\"label\":\"float64-restore-fails\",\"status\":\"PASS_EXPLICIT_NON_NATIVE_MODEL\"},{\"complete_calls\":[[60081,\"float64\"],[60080,\"float32\"],[60081,\"float32\"],[60080,\"float64\"]],\"complete_policy\":{\"before\":\"float64\",\"configured\":\"float32\",\"native_windows\":{\"configure\":{\"first\":2,\"last\":3,\"owner_root\":\"fake-owner\"},\"observe\":{\"first\":1,\"last\":1,\"owner_root\":\"fake-owner\"},\"restore\":{\"first\":4,\"last\":4,\"owner_root\":\"fake-owner\"}},\"required\":\"float32\",\"restoration_failure\":{\"args\":\"('explicit default restoration failure',)\",\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<actual-per-case-default-source>\\\", line 191, in scenario\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py\\\", line 157, in body\\n    raise B.primary\\nValueError: explicit original case failure\\n\\nDuring handling of the above exception, another exception occurred:\\n\\nTraceback (most recent call last):\\n  File \\\"<actual-per-case-default-source>\\\", line 202, in scenario\\n  File \\\"<actual-per-case-default-source>\\\", line 179, in default_call\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py\\\", line 146, in scalar_default\\n    raise LookupError(\\\"explicit default restoration failure\\\")\\nLookupError: explicit default restoration failure\\n\",\"message\":\"explicit default restoration failure\",\"notes\":[],\"type\":\"LookupError\"},\"restored\":null},\"current\":\"float64\",\"error\":{\"message\":\"explicit original case failure\",\"notes\":[\"scalar default restoration also failed: LookupError('explicit default restoration failure')\"],\"type\":\"ValueError\"},\"label\":\"float64-both-fail\",\"status\":\"PASS_EXPLICIT_NON_NATIVE_MODEL\"}]")
    original_root = "/home/runner/work/HeptaTorch/HeptaTorch"
    current_root = original_root + "/.optimizer"
    def model(root):
        rows = {}
        for pin in (spec["dependencies"]["interface_contract"],
                    spec["dependencies"]["public_joint_runner"], boundary_pin):
            raw = C.source_file(pin)
            physical = (C.ROOT / pin["path"]).stat()
            name = root + "/" + pin["path"]
            rows[name] = dict(path=name, identity=C.pair(C.identity(raw)),
                physical={key: getattr(physical, key) for key in C.FIELDS})
        cases = clone(seeds)
        for case in cases:
            failure = case["complete_policy"]["restoration_failure"]
            failure["complete_traceback"] = failure["complete_traceback"].replace(
                '  File "' + original_root + '/', '  File "' + root + '/')
        return dict(schema="heptatorch.training-unified.public-source-interface.v1",
            status="PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY",
            actual_Python_SOURCE=True, candidate_source=C.SOURCE,
            actual_native=False, actual_Torch=False, actual_compiler=False,
            actual_Owner_started=False, native_image=None, full_Optimizer_qualified=False,
            full_Module_qualified=False, full_training_qualified=False,
            family_process_isolation=True, old_image_qualification_transferred=False,
            source_contract=C.pair(spec["dependencies"]["interface_contract"]),
            complete_inputs=rows, complete_inputs_after=clone(rows),
            complete_boundary_controls=dict(complete_cases=cases),
            other_source_text="Preserve ordinary content: " + original_root)
    prior, fresh = model(original_root), model(current_root)
    prior_raw, fresh_raw = C.encode(prior), C.encode(fresh)
    result = R.compare_public(prior_raw, fresh_raw, spec)
    S.check("two-actual-boundary-traces-only-change-bound-frame-prefix",
        result["whole_prior_report"] == C.identity(prior_raw)
        and result["whole_current_report"] == C.identity(fresh_raw)
        and prior_raw == C.encode(prior) and fresh_raw == C.encode(fresh))
    projected, bound = R.public_projection(prior, spec)
    expected_cases = clone(seeds)
    for case in expected_cases:
        failure = case["complete_policy"]["restoration_failure"]
        failure["complete_traceback"] = failure["complete_traceback"].replace(
            '  File "' + original_root + '/', '  File "<repository>/')
    S.check("all-line-function-code-exceptions-notes-and-order-preserved",
        projected["complete_boundary_controls"]["complete_cases"] == expected_cases
        and projected["other_source_text"] == prior["other_source_text"] and boundary_path in bound)
    def trace(value, index=0):
        return value["complete_boundary_controls"]["complete_cases"][index][
            "complete_policy"]["restoration_failure"]
    changes = [
        ("changed-line", 0, "line 146", "line 147"),
        ("changed-function", 0, "in scalar_default", "in other_function"),
        ("changed-source-line", 0, "    raise LookupError", "    raise ValueError"),
        ("changed-exception-message", 0, "LookupError: explicit default restoration failure", "LookupError: different failure"),
        ("changed-cause-separator", 1, "During handling of the above exception, another exception occurred:",
            "The above exception was the direct cause of the following exception:"),
        ("changed-virtual-file", 0, "<actual-per-case-default-source>", "<different-virtual-source>"),
        ("different-bound-source", 0, boundary_path, spec["dependencies"]["public_joint_runner"]["path"]),
        ("unbound-source", 0, boundary_path, "unbound/source.py"),
        ("foreign-root", 0, current_root + "/", "/FOREIGN_CHECKOUT/"),
        ("prefix-lookalike", 0, current_root + "/", current_root + "-other/"),
        ("already-projected-file", 0, current_root + "/", "<repository>/"),
        ("relative-file", 0, current_root + "/", "")]
    for label, index, before, after in changes:
        altered = clone(fresh)
        failure = trace(altered, index)
        C.need(before in failure["complete_traceback"], "CONTROL_HAS_EXACT_BEFORE_TOKEN")
        failure["complete_traceback"] = failure["complete_traceback"].replace(before, after, 1)
        S.refuses("traceback-" + label,
            lambda altered=altered: R.compare_public(prior_raw, C.encode(altered), spec))
    mutations = [
        ("changed-exception-type", lambda v: trace(v).update(type="ValueError")),
        ("non-string-traceback", lambda v: trace(v).update(complete_traceback={})),
        ("ordinary-text-is-not-projected", lambda v: v.update(other_source_text=v["other_source_text"].replace(original_root, current_root))),
        ("changed-secondary-notes", lambda v: v["complete_boundary_controls"]["complete_cases"][1]["error"]["notes"].append("DIFFERENT NOTE")),
        ("reordered-cases", lambda v: v["complete_boundary_controls"]["complete_cases"].reverse()),
        ("missing-bound-source", lambda v: (v["complete_inputs"].pop(current_root + "/" + boundary_path),
            v["complete_inputs_after"].pop(current_root + "/" + boundary_path)))]
    for label, mutate in mutations:
        altered = clone(fresh); mutate(altered)
        S.refuses("traceback-" + label,
            lambda altered=altered: R.compare_public(prior_raw, C.encode(altered), spec))
    for label, suffix in (
            ("message-file-lookalike", '\n  File "{root}/' + boundary_path + '", line 999, in exception_message_not_a_frame\n'),
            ("message-traceback-lookalike", '\nTraceback (most recent call last):\n  File "{root}/' + boundary_path + '", line 999, in exception_message_not_a_frame\n'),
            ("message-chain-lookalike", '\nDuring handling of the above exception, another exception occurred:\n\nTraceback (most recent call last):\n  File "{root}/' + boundary_path + '", line 999, in exception_message_not_a_frame\n')):
        left, right = clone(prior), clone(fresh)
        trace(left)["complete_traceback"] += suffix.replace("{root}", original_root)
        trace(right)["complete_traceback"] += suffix.replace("{root}", current_root)
        S.refuses("traceback-" + label,
            lambda left=left, right=right: R.compare_public(C.encode(left), C.encode(right), spec))
        trace(right)["complete_traceback"] = trace(right)["complete_traceback"].replace(
            suffix.replace("{root}", current_root), suffix.replace("{root}", original_root))
        S.check("opaque-tail-preserved-" + label,
            R.compare_public(C.encode(left), C.encode(right), spec)["original_physical_fields_retained_in_both_whole_reports"])
    changed = clone(fresh)
    trace(changed)["complete_traceback"] = trace(changed)["complete_traceback"].replace("line 146", "line 147", 1)
    try:
        R.compare_public(prior_raw, C.encode(changed), spec)
    except ValueError as error:
        detail = C.decode(str(error).split(
            "ALL_PUBLIC_SOURCE_FIELDS_EXCEPT_SEPARATE_PHYSICAL_SNAPSHOTS: ", 1)[1].encode("utf-8"))
        S.check("failure-exact-field-and-both-whole-report-identities",
            detail["difference"]["path"] == ["complete_boundary_controls", "complete_cases", 0,
                "complete_policy", "restoration_failure", "complete_traceback"]
            and detail["whole_prior_report"] == C.identity(prior_raw)
            and detail["whole_current_report"] == C.identity(C.encode(changed)))
    else:
        raise AssertionError("changed traceback line must fail")
    return dict(classification="EXPLICIT_NON_NATIVE_SAVED_TRACEBACK_MODELS",
        whole_prior_model=C.identity(prior_raw), whole_current_model=C.identity(fresh_raw),
        original_actual_traceback_cases=seeds, complete_projected_cases=expected_cases,
        complete_comparison=result, actual_fresh_report_received=False,
        actual_native=False, actual_Torch=False)


def archive_overlap_controls(S, spec, output):
    """The unchanged packer and the actual workflow list; only synthetic local files."""
    import textwrap
    workflow_raw, unused = C.E.read_regular(C.ROOT, C.WORKFLOW)
    workflow = workflow_raw.decode("utf-8")
    marker = "      - name: Archive all complete unified3991 MSE sources products and actual process streams\n"
    C.need(workflow.count(marker) == 1, "ONE_COMPLETE_CURRENT_ARCHIVE_STEP")
    step = workflow.split(marker, 1)[1].split("\n      - name:", 1)[0]
    body = textwrap.dedent(step.split("<<'PY'\n", 1)[1].split("\n          PY", 1)[0])
    nodes = [node for node in ast.parse(body).body if isinstance(node, ast.Assign)
        and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id == "source_paths"]
    C.need(len(nodes) == 1, "ONE_ACTUAL_ARCHIVE_SOURCE_PATH_POPULATION")
    names = ast.literal_eval(nodes[0].value)
    parents = (".optimizer/tools/public_tensor_training_f64_cumsum_main3908_v1",
               ".optimizer/tools/public_tensor_training_f64_mse_main3908_v1")
    S.check("actual-workflow-retains-parent-without-redundant-children",
        all(parent in names and parent + "/activation" not in names
            and parent + "/receipts" not in names for parent in parents)
        and len(names) == len(set(names)) == 27)
    S.check("actual-archive-selections-pairwise-disjoint",
        all(not (a.startswith(b + "/") or b.startswith(a + "/"))
            for i, a in enumerate(names) for b in names[i + 1:]))
    helper = C.module(spec["dependencies"]["original_archive_helper"], "original_archive_overlap_controls")
    workspace = output / "archive-overlap-model"
    workspace.mkdir()
    original = {parent + suffix: raw for parent in parents for suffix, raw in (
        ("/activation/preserved.bin", b"EXPLICIT_NON_NATIVE_ACTIVATION\n"),
        ("/receipts/preserved.bin", b"EXPLICIT_NON_NATIVE_RECEIPTS\n"),
        ("/top.bin", b"EXPLICIT_NON_NATIVE_PARENT\n"))}
    for name, raw in original.items():
        (workspace / name).parent.mkdir(parents=True, exist_ok=True)
        C.E.write_new(workspace / name, raw)
    packed = helper.pack(output / "archive-overlap-positive", {"workspace": workspace},
                         ["workspace/" + parent for parent in parents])
    files = {row["path"]: row for row in packed["members"] if row["kind"] == "file"}
    S.check("unchanged-packer-keeps-all-parent-and-descendant-bytes",
        not packed["missing_inputs"] and set(files) == {"workspace/" + name for name in original}
        and all(files["workspace/" + name]["sha256"] == hashlib.sha256(raw).hexdigest()
                and files["workspace/" + name]["size"] == len(raw) for name, raw in original.items()))
    for ordinal, selections in enumerate([selection for parent in parents for selection in (
        [parent, parent + "/activation"], [parent + "/receipts", parent], [parent, parent])]):
        S.refuses("original-archive-overlap-refusal-" + str(ordinal),
            lambda ordinal=ordinal, selections=selections: helper.pack(
                output / ("archive-overlap-refusal-" + str(ordinal)),
                {"workspace": workspace}, ["workspace/" + name for name in selections]))
    return dict(classification="EXPLICIT_NON_NATIVE_ACTUAL_ARCHIVE_HELPER_CONTROLS",
        actual_workflow=C.identity(workflow_raw), complete_selected_source_paths=names,
        complete_fixture_manifest=packed, original_helper_unchanged=True,
        actual_native=False, actual_Torch=False, refs_written=False)


def comparison_diagnostic_controls(S, spec):
    """Execute the actual consume try/except AST with distinct bound module classes."""
    import traceback
    raw = C.source_file(spec["local_inputs"]["activate.py"])
    parsed = ast.parse(raw)
    selected = []
    for node in ast.walk(parsed):
        if not isinstance(node, ast.Try) or len(node.body) != 1 or not isinstance(node.body[0], ast.Assign):
            continue
        call = node.body[0].value
        if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                and isinstance(call.func.value, ast.Name) and call.func.value.id == "R"
                and call.func.attr == "compare_public"):
            selected.append(node)
    C.need(len(selected) == 1, "ONE_ACTUAL_PUBLIC_COMPARE_AND_DIAGNOSTIC_BOUNDARY")
    code = compile(ast.fix_missing_locations(ast.Module(
        body=[copy.deepcopy(selected[0])], type_ignores=[])),
        "<actual-bound-public-comparison-boundary>", "exec", dont_inherit=True, optimize=0)
    class ReportError(ValueError):
        pass
    class EntryError(ValueError):
        pass
    before, current = b"EXPLICIT_NON_NATIVE_PRIOR_REPORT\n", b"EXPLICIT_NON_NATIVE_CURRENT_REPORT\n"
    detail = dict(schema="heptatorch.bound-public-source-comparison-difference.v1",
        difference=dict(path=["complete_boundary_controls", "complete_cases", 17,
            "complete_policy", "restoration_failure", "complete_traceback"], kind="content"),
        whole_prior_report=C.identity(before), whole_current_report=C.identity(current))
    captures = []
    for label in ("bound-error", "write-secondary", "readback-secondary",
                  "foreign-class-same-name", "unrelated-error", "missing-tag", "wrong-tag", "wrong-whole-report"):
        calls, objects, progress = [], {}, {}
        error = (EntryError("PRIVATE_SENTINEL") if label == "foreign-class-same-name"
                 else ValueError("PRIVATE_SENTINEL") if label == "unrelated-error"
                 else ReportError("PRIVATE_SENTINEL"))
        if label == "foreign-class-same-name":
            error = type("ReportError", (ValueError,), {})("PRIVATE_SENTINEL")
        tagged = clone(detail)
        if label == "wrong-tag":
            tagged["schema"] += "-wrong"
        if label == "wrong-whole-report":
            tagged["whole_current_report"] = C.identity(b"DIFFERENT")
        if label != "missing-tag":
            error.complete_public_source_difference = tagged
        def compare(*unused):
            raise error
        def write(path, body):
            calls.append(dict(operation="write", path=str(path), identity=C.identity(body)))
            if label == "write-secondary" and path.name == "public-source-prior.json":
                raise OSError("PRIVATE_SECONDARY_SENTINEL")
            objects[path.name] = body
        def read(root, name, **budgets):
            calls.append(dict(operation="read", path=name, budgets=budgets))
            if label == "readback-secondary" and name == "public-source-prior.json":
                return b"DIFFERENT_READBACK", {}
            return objects[name], {}
        environment = dict(R=types.SimpleNamespace(
                C=types.SimpleNamespace(ReceiptError=ReportError), compare_public=compare),
            C=types.SimpleNamespace(ReceiptError=EntryError, identity=C.identity, encode=C.encode,
                E=types.SimpleNamespace(write_new=write, read_regular=read,
                    MAX_REPORT_BYTES=C.E.MAX_REPORT_BYTES, MAX_TREE_BYTES=C.E.MAX_TREE_BYTES)),
            traceback=traceback, prior_public=before, current_public=current, spec={},
            output=Path("/EXPLICIT_NON_NATIVE_OUTPUT"), progress=progress)
        caught = None
        try:
            exec(code, environment, environment)
        except BaseException as failure:
            caught = failure
        S.check("diagnostic-primary-object-retained-" + label,
            caught is error and not isinstance(error, EntryError))
        valid = label in ("bound-error", "write-secondary", "readback-secondary")
        if valid:
            saved = progress["public_source_comparison_failure"]
            S.check("bound-structured-diagnostic-only-" + label,
                saved["complete_diagnostic"] == detail and saved["original_message_exported"] is False
                and len(saved["complete_outputs"]) == 3
                and "PRIVATE_SENTINEL" not in C.encode(saved).decode("ascii")
                and "PRIVATE_SECONDARY_SENTINEL" not in C.encode(saved).decode("ascii")
                and len(saved["secondary_errors"]) == int(label != "bound-error"))
            S.check("both-whole-reports-and-detail-attempted-once-" + label,
                [row["path"].rsplit("/", 1)[-1] for row in calls if row["operation"] == "write"] ==
                    ["public-source-prior.json", "public-source-current.json", "public-source-difference.json"])
        else:
            S.check("untrusted-diagnostic-never-exported-" + label, not progress and not calls)
        captures.append(dict(label=label, complete_calls=calls, complete_progress=progress,
            primary_object_identity_retained=True, actual_filesystem_IO=False))
    return dict(classification="EXPLICIT_NON_NATIVE_ACTUAL_EXCEPTION_BOUNDARY_AST",
        actual_source=C.identity(raw), complete_selected_AST=ast.dump(selected[0], include_attributes=False),
        complete_cases=captures, actual_native=False, actual_Torch=False)


def mse_profile_projection_controls(S, spec):
    """Only explicit NON_NATIVE models of the three complete source-bound profile cases."""
    R = C.module(spec["local_inputs"]["reports.py"], "mse3991_profile_projection_controls")
    public_spec = C.decode(C.source_file(spec["dependencies"]["interface_contract"]))
    paths = ("tests/public_tensor_training_f64_mse_main3908_v1/reference_profile.py",
             "tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py")
    pins = [dict(public_spec["production_files"][path], path=path) for path in paths]
    for pin in pins:
        S.check("profile-projection-whole-producer-" + Path(pin["path"]).name,
                C.identity(C.source_file(pin)) == C.pin(pin, C.E.MAX_FILE_BYTES))
    seed = json.loads("{\"schema\":\"heptatorch.f64-mse.profile-controls.v1\",\"classification\":\"NON_NATIVE_EXACT_WRAPPER_WITH_FAKE_TORCH\",\"actual_Torch\":false,\"actual_native\":false,\"model_cases\":14,\"all_passed\":true,\"complete_results\":[{\"name\":\"old-wrapper-rejects-original-custody-avx2\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"new-wrapper-accepts-exact-original-custody-avx2\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"missing-original-environment\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"other-capability-override\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"original-provenance-failed\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"missing-one-original-check\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"integer-check-not-bool\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"public-capability-changed\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"private-capability-changed\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"wrong-fixed-git\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"name\":\"whole-incomplete-observer-return-retained\",\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"scope\":\"EXPLICIT_NON_NATIVE_UNAFFECTED_CASE_PLACEHOLDER\"},{\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"complete_changes\":[[\"threads\",1],[\"dtype\",true],[\"dtype\",false],[\"threads\",7]],\"complete_exception\":{\"message\":\"reference profile restoration failed; complete retained result is required\",\"type\":\"RuntimeError\"},\"complete_retained\":{\"complete_observer_return\":{\"complete\":true,\"complete_observations\":[{\"ordinal\":0},{\"ordinal\":1},{\"ordinal\":2},{\"ordinal\":3},{\"ordinal\":4},{\"ordinal\":5},{\"ordinal\":6},{\"ordinal\":7},{\"ordinal\":8},{\"ordinal\":9},{\"ordinal\":10},{\"ordinal\":11},{\"ordinal\":12},{\"ordinal\":13},{\"ordinal\":14},{\"ordinal\":15},{\"ordinal\":16},{\"ordinal\":17},{\"ordinal\":18},{\"ordinal\":19},{\"ordinal\":20}],\"complete_parent_environment_provenance\":{\"checks\":{\"direct_url_archive_sha256_matches\":true,\"direct_url_matches\":true,\"distribution_version_matches\":true,\"git_matches_oracle_build_pin\":true,\"pip_report_archive_sha256_matches\":true,\"pip_report_requested\":true,\"pip_report_url_matches\":true,\"pip_report_version_matches\":true,\"platform_matches\":true,\"python_matches\":true,\"version_backend_matches\":true},\"status\":\"PASS\"},\"complete_population\":{\"NON_NATIVE_POPULATION\":true},\"num_threads\":1,\"torch_git_version\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\"},\"complete_primary\":{\"complete_traceback\":\"RuntimeError: reference profile restoration failed; complete retained result is required\\n\",\"message\":\"reference profile restoration failed; complete retained result is required\",\"type\":\"RuntimeError\"},\"defaults_restored\":false,\"primary_present\":true,\"profile\":{\"actual_wheel_admission_owned_by_parent\":true,\"complete_Torch_configuration\":\"NON_NATIVE_DECLARED_FAKE_TORCH\",\"complete_original_provenance_requirements\":11,\"effective_sum_lanes\":4,\"fixed_source_git\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"num_threads\":1,\"ordinary_REGISTER_DISPATCH_AVX512_null_falls_back_to_AVX2\":true,\"original_custody_ATEN_CPU_CAPABILITY\":\"avx2\",\"profile_id\":\"x86-avx2-f64-sum-ilp4-serial-v1\",\"reported_CPU_capability\":\"AVX2\",\"scalar_step_default\":\"torch.float32\"},\"secondary\":[{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 71, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 41, in set_default_dtype\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_DTYPE_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_DTYPE_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"default-dtype\"},{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 73, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 47, in set_num_threads\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_THREAD_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_THREAD_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"threads\"}],\"status\":\"FAILED_REFERENCE_PROFILE_RESTORATION\"},\"complete_return\":null,\"expected\":\"REFUSE\",\"name\":\"successful-observation-restoration-failure\",\"original_throw_identity_preserved\":false,\"passed\":true},{\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"complete_changes\":[[\"threads\",1],[\"dtype\",true],[\"dtype\",false],[\"threads\",7]],\"complete_exception\":{\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"complete_retained\":{\"complete_observer_return\":null,\"complete_primary\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 56, in collect_profiled_reference\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 68, in observe\\n    raise sentinel\\nRuntimeError: NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\\n\",\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"defaults_restored\":true,\"primary_present\":true,\"profile\":{\"actual_wheel_admission_owned_by_parent\":true,\"complete_Torch_configuration\":\"NON_NATIVE_DECLARED_FAKE_TORCH\",\"complete_original_provenance_requirements\":11,\"effective_sum_lanes\":4,\"fixed_source_git\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"num_threads\":1,\"ordinary_REGISTER_DISPATCH_AVX512_null_falls_back_to_AVX2\":true,\"original_custody_ATEN_CPU_CAPABILITY\":\"avx2\",\"profile_id\":\"x86-avx2-f64-sum-ilp4-serial-v1\",\"reported_CPU_capability\":\"AVX2\",\"scalar_step_default\":\"torch.float32\"},\"secondary\":[],\"status\":\"FAILED_REFERENCE_PROFILE\"},\"complete_return\":null,\"expected\":\"ORIGINAL_THROW\",\"name\":\"original-observer-throw-restores-defaults\",\"original_throw_identity_preserved\":true,\"passed\":true},{\"classification\":\"NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH\",\"complete_changes\":[[\"threads\",1],[\"dtype\",true],[\"dtype\",false],[\"threads\",7]],\"complete_exception\":{\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"complete_retained\":{\"complete_observer_return\":null,\"complete_primary\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 56, in collect_profiled_reference\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 68, in observe\\n    raise sentinel\\nRuntimeError: NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\\nreference restoration also failed: {'stage': 'default-dtype', 'complete_error': {'type': 'RuntimeError', 'message': 'NON_NATIVE_RESTORE_DTYPE_FAILURE', 'complete_traceback': 'Traceback (most recent call last):\\\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\\\n  File \\\"<exact-profile-source>\\\", line 71, in <lambda>\\\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 41, in set_default_dtype\\\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_DTYPE_FAILURE\\\")\\\\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\\\\n'}}\\nreference restoration also failed: {'stage': 'threads', 'complete_error': {'type': 'RuntimeError', 'message': 'NON_NATIVE_RESTORE_THREAD_FAILURE', 'complete_traceback': 'Traceback (most recent call last):\\\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\\\n  File \\\"<exact-profile-source>\\\", line 73, in <lambda>\\\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 47, in set_num_threads\\\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_THREAD_FAILURE\\\")\\\\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\\\\n'}}\\n\",\"message\":\"NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW\",\"type\":\"RuntimeError\"},\"defaults_restored\":false,\"primary_present\":true,\"profile\":{\"actual_wheel_admission_owned_by_parent\":true,\"complete_Torch_configuration\":\"NON_NATIVE_DECLARED_FAKE_TORCH\",\"complete_original_provenance_requirements\":11,\"effective_sum_lanes\":4,\"fixed_source_git\":\"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e\",\"num_threads\":1,\"ordinary_REGISTER_DISPATCH_AVX512_null_falls_back_to_AVX2\":true,\"original_custody_ATEN_CPU_CAPABILITY\":\"avx2\",\"profile_id\":\"x86-avx2-f64-sum-ilp4-serial-v1\",\"reported_CPU_capability\":\"AVX2\",\"scalar_step_default\":\"torch.float32\"},\"secondary\":[{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 71, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 41, in set_default_dtype\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_DTYPE_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_DTYPE_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"default-dtype\"},{\"complete_error\":{\"complete_traceback\":\"Traceback (most recent call last):\\n  File \\\"<exact-profile-source>\\\", line 76, in collect_profiled_reference\\n  File \\\"<exact-profile-source>\\\", line 73, in <lambda>\\n  File \\\"/home/runner/work/HeptaTorch/HeptaTorch/tests/public_tensor_training_f64_mse_main3908_v1/reference_profile_controls.py\\\", line 47, in set_num_threads\\n    raise RuntimeError(\\\"NON_NATIVE_RESTORE_THREAD_FAILURE\\\")\\nRuntimeError: NON_NATIVE_RESTORE_THREAD_FAILURE\\n\",\"message\":\"NON_NATIVE_RESTORE_THREAD_FAILURE\",\"type\":\"RuntimeError\"},\"stage\":\"threads\"}],\"status\":\"FAILED_REFERENCE_PROFILE_RESTORATION\"},\"complete_return\":null,\"expected\":\"ORIGINAL_THROW\",\"name\":\"original-throw-before-two-restoration-failures\",\"original_throw_identity_preserved\":true,\"passed\":true}]}")
    original_root = "/home/runner/work/HeptaTorch/HeptaTorch"
    current_root = original_root + "/.optimizer"
    def fixed_notes(secondary):
        # Original profile.py insertion order; JSON sort_keys order is not repr order.
        return "".join("reference restoration also failed: " + repr(dict(
            stage=row["stage"], complete_error=dict(type=row["complete_error"]["type"],
                message=row["complete_error"]["message"],
                complete_traceback=row["complete_error"]["complete_traceback"]))) + "\n"
            for row in secondary)
    def record(value, index):
        return value["complete_MSE_SOURCE_controls"]["complete_reference_profile_controls"][
            "complete_results"][index]["complete_retained"]
    def trace(value, index=13, secondary=None):
        retained = record(value, index)
        return retained["complete_primary"] if secondary is None else retained["secondary"][secondary]["complete_error"]
    def repair_notes(value):
        retained = record(value, 13)
        body = retained["complete_primary"]["complete_traceback"].split(
            "reference restoration also failed: ", 1)[0]
        retained["complete_primary"]["complete_traceback"] = body + fixed_notes(retained["secondary"])
    def model(root):
        rows = {}
        for pin in [spec["dependencies"]["interface_contract"],
                    spec["dependencies"]["public_joint_runner"]] + pins:
            raw = C.source_file(pin)
            physical = (C.ROOT / pin["path"]).stat()
            name = root + "/" + pin["path"]
            rows[name] = dict(path=name, identity=C.pair(C.identity(raw)),
                physical={key: getattr(physical, key) for key in C.FIELDS})
        profile = clone(seed)
        for index in (11, 12, 13):
            retained = profile["complete_results"][index]["complete_retained"]
            primary_body = retained["complete_primary"]["complete_traceback"]
            if index == 13:
                tail = fixed_notes(retained["secondary"])
                C.need(primary_body.endswith(tail), "FIXTURE_ORIGINAL_COMPLETE_NOTE_ASSOCIATION")
                primary_body = primary_body[:-len(tail)]
            for row in retained["secondary"]:
                error = row["complete_error"]
                error["complete_traceback"] = error["complete_traceback"].replace(
                    '  File "' + original_root + '/', '  File "' + root + '/')
            if index in (12, 13):
                primary_body = primary_body.replace(
                    '  File "' + original_root + '/', '  File "' + root + '/')
                retained["complete_primary"]["complete_traceback"] = primary_body + (
                    fixed_notes(retained["secondary"]) if index == 13 else "")
        return dict(schema="heptatorch.training-unified.public-source-interface.v1",
            status="PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY",
            actual_Python_SOURCE=True, candidate_source=C.SOURCE,
            actual_native=False, actual_Torch=False, actual_compiler=False,
            actual_Owner_started=False, native_image=None, full_Optimizer_qualified=False,
            full_Module_qualified=False, full_training_qualified=False,
            family_process_isolation=True, old_image_qualification_transferred=False,
            source_contract=C.pair(spec["dependencies"]["interface_contract"]),
            complete_inputs=rows, complete_inputs_after=clone(rows),
            complete_MSE_SOURCE_controls=dict(complete_reference_profile_controls=profile),
            other_source_text="opaque unchanged text: " + original_root)
    prior, fresh = model(original_root), model(current_root)
    prior_raw, fresh_raw = C.encode(prior), C.encode(fresh)
    result = R.compare_public(prior_raw, fresh_raw, spec)
    projected, bound = R.public_projection(prior, spec)
    expected = model("<repository>")
    expected_profile = expected["complete_MSE_SOURCE_controls"]
    S.check("all-three-profile-cases-include-exact-two-ordered-notes",
        projected["complete_MSE_SOURCE_controls"] == expected_profile
        and projected["other_source_text"] == prior["other_source_text"]
        and C.encode(prior) == prior_raw and C.encode(fresh) == fresh_raw)
    S.check("original-case13-note-suffix-recreated-before-projection",
        trace(prior)["complete_traceback"].endswith(fixed_notes(record(prior, 13)["secondary"]))
        and trace(projected)["complete_traceback"].endswith(
            fixed_notes(record(projected, 13)["secondary"])))
    mutations = [
        ("secondary-stage-order", lambda v: record(v, 13)["secondary"].reverse()),
        ("missing-secondary", lambda v: record(v, 13)["secondary"].pop()),
        ("secondary-message-with-original-note", lambda v: trace(v, secondary=0).update(message="CHANGED")),
        ("missing-primary-note", lambda v: trace(v).update(
            complete_traceback=trace(v)["complete_traceback"].split("reference restoration also failed: ", 1)[0])),
        ("changed-note-order", lambda v: trace(v).update(
            complete_traceback=trace(v)["complete_traceback"].split("reference restoration also failed: ", 1)[0]
                + fixed_notes(list(reversed(record(v, 13)["secondary"]))))),
        ("changed-note-repr-key-order", lambda v: trace(v).update(
            complete_traceback=trace(v)["complete_traceback"].replace(
                "{'stage': 'default-dtype', 'complete_error': {",
                "{'complete_error': 'default-dtype', 'stage': {", 1))),
        ("wrong-fixed-case-name", lambda v: v["complete_MSE_SOURCE_controls"][
            "complete_reference_profile_controls"]["complete_results"][13].update(name="OTHER")),
        ("wrong-fixed-model-count", lambda v: v["complete_MSE_SOURCE_controls"][
            "complete_reference_profile_controls"].update(model_cases=13)),
        ("ordinary-text-unchanged", lambda v: v.update(other_source_text="opaque unchanged text: " + current_root)),
        ("missing-producer", lambda v: (v["complete_inputs"].pop(current_root + "/" + paths[0]),
            v["complete_inputs_after"].pop(current_root + "/" + paths[0])))]
    for label, mutate in mutations:
        altered = clone(fresh); mutate(altered)
        S.refuses("mse-profile-" + label,
                  lambda altered=altered: R.compare_public(prior_raw, C.encode(altered), spec))
    changes = [
        ("line", "line 41", "line 42"),
        ("function", "in set_default_dtype", "in different_function"),
        ("source-code", '    raise RuntimeError("NON_NATIVE_RESTORE_DTYPE_FAILURE")',
                        '    raise ValueError("NON_NATIVE_RESTORE_DTYPE_FAILURE")'),
        ("source-file", paths[1], "other/source.py"),
        ("foreign-prefix", current_root + "/", "/FOREIGN/"),
        ("prefix-lookalike", current_root + "/", current_root + "-other/"),
        ("already-projected", current_root + "/", "<repository>/"),
        ("exception-message", "RuntimeError: NON_NATIVE_RESTORE_DTYPE_FAILURE", "RuntimeError: changed")]
    for label, before, after in changes:
        altered = clone(fresh)
        error = trace(altered, secondary=0)
        C.need(before in error["complete_traceback"], "MODEL_HAS_EXACT_TRACEBACK_TOKEN")
        error["complete_traceback"] = error["complete_traceback"].replace(before, after, 1)
        repair_notes(altered)
        S.refuses("mse-profile-trace-" + label,
                  lambda altered=altered: R.compare_public(prior_raw, C.encode(altered), spec))
    for label, suffix in (
            ("file", '\n  File "{root}/' + paths[1] + '", line 999, in message_not_a_frame\n'),
            ("traceback", '\nTraceback (most recent call last):\n  File "{root}/'
                + paths[1] + '", line 999, in message_not_a_frame\n')):
        left, right = clone(prior), clone(fresh)
        trace(left, secondary=0)["complete_traceback"] += suffix.replace("{root}", original_root)
        trace(right, secondary=0)["complete_traceback"] += suffix.replace("{root}", current_root)
        repair_notes(left); repair_notes(right)
        S.refuses("mse-profile-note-message-lookalike-" + label,
                  lambda left=left, right=right: R.compare_public(C.encode(left), C.encode(right), spec))
        trace(right, secondary=0)["complete_traceback"] = trace(right, secondary=0)["complete_traceback"].replace(
            suffix.replace("{root}", current_root), suffix.replace("{root}", original_root))
        repair_notes(right)
        S.check("mse-profile-note-opaque-tail-preserved-" + label,
            R.compare_public(C.encode(left), C.encode(right), spec)[
                "original_physical_fields_retained_in_both_whole_reports"])
    wrong_bound = dict(bound)
    wrong_bound[paths[0]] = dict(bound[paths[0]], sha256="0" * 64)
    S.refuses("mse-profile-exact-producer-identity",
        lambda: R.mse_profile_traceback(trace(prior, 12)["complete_traceback"],
                                        original_root, wrong_bound, "original"))
    return dict(classification="EXPLICIT_NON_NATIVE_COMPLETE_PROFILE_TRACE_MODELS",
        whole_prior_model=C.identity(prior_raw), whole_current_model=C.identity(fresh_raw),
        complete_actual_affected_case_seeds=seed["complete_results"][11:],
        complete_projection=projected["complete_MSE_SOURCE_controls"],
        complete_comparison=result, actual_fresh_report_received=False,
        actual_native=False, actual_Torch=False)


def preparation_return_controls(S, spec):
    """Execute the exact return expression and both real unpacking targets, not validator stubs."""
    reports_raw = C.source_file(spec["local_inputs"]["reports.py"])
    activate_raw = C.source_file(spec["local_inputs"]["activate.py"])
    report_tree, entry_tree = ast.parse(reports_raw), ast.parse(activate_raw)
    functions = [node for node in report_tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "preparation_report"]
    C.need(len(functions) == 1, "ONE_ACTUAL_PREPARATION_REPORT_FUNCTION")
    returns = [node for node in ast.walk(functions[0]) if isinstance(node, ast.Return)]
    C.need(len(returns) == 1, "ONE_ACTUAL_PREPARATION_RETURN_EXPRESSION")
    callers = []
    for role, tree, name in (("admit", report_tree, "apply_original_native_gate"),
                             ("consume", entry_tree, "consume")):
        enclosing = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
        C.need(len(enclosing) == 1, "ONE_ACTUAL_PREPARATION_CALLER_" + role)
        selected = []
        for node in ast.walk(enclosing[0]):
            if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Call):
                continue
            function = node.value.func
            called = (function.id if isinstance(function, ast.Name)
                      else function.attr if isinstance(function, ast.Attribute) else None)
            if called == "preparation_report":
                selected.append(node)
        C.need(len(selected) == 1 and len(selected[0].targets) == 1
               and isinstance(selected[0].targets[0], ast.Tuple)
               and len(selected[0].targets[0].elts) == 2, "EXACT_TWO_VALUE_PREPARATION_CALLER_" + role)
        callers.append((role, selected[0]))
    body = ast.parse("def extracted_return(value, normalized):\n    pass\n").body[0]
    body.body = [copy.deepcopy(returns[0])]
    def execute(selected_return, assignment, value, normalized):
        derived = copy.deepcopy(body)
        derived.body = [copy.deepcopy(selected_return)]
        call = copy.deepcopy(assignment)
        # Preserve the complete actual target; arguments are explicit model objects.
        call.value = ast.Call(func=ast.Name(id="extracted_return", ctx=ast.Load()),
            args=[ast.Name(id="value", ctx=ast.Load()), ast.Name(id="normalized", ctx=ast.Load())],
            keywords=[])
        tree = ast.fix_missing_locations(ast.Module(body=[derived, call], type_ignores=[]))
        scope = dict(value=value, normalized=normalized)
        exec(compile(tree, "<actual-preparation-return-and-unpacking>", "exec",
                     dont_inherit=True, optimize=0), scope, scope)
        return [scope[node.id] for node in assignment.targets[0].elts]
    names = ["actual_Torch","actual_compiler","actual_linker","actual_native","all_three_source_inverse_layers_completed","complete_Owner_probe_inverse","complete_current_source_reconstruction","complete_immediate_component_inverse","complete_inputs","complete_inputs_after","complete_original_source_summary","complete_parent3963_source_report","complete_qualification_facts","complete_source_facts","native_image","old_image_qualification_transferred","original_Owner_unchanged","original_compiler_bounds_preserved","original_source_check","packing_strategy","qualification_calls","schema","source","source_calls","status"]
    C.need(len(names) == 25 and len(set(names)) == 25, "ACTUAL_FAILURE_REPORT_HAS_TWENTY_FIVE_KEYS")
    value = {key: "EXPLICIT_NON_NATIVE_" + str(index) for index, key in enumerate(names)}
    normalized = {"repository/explicit-model.py": {"bytes": 1, "sha256": "0" * 64}}
    old_return = ast.parse("def original_return(value):\n    return value\n").body[0].body[0]
    for role, assignment in callers:
        actual = execute(returns[0], assignment, value, normalized)
        S.check("complete-preparation-return-pair-" + role,
                actual[0] is value and actual[1] is normalized)
        S.refuses("original-twenty-five-key-dict-unpacking-reproducer-" + role,
                  lambda assignment=assignment: execute(old_return, assignment, value, normalized))
        two_keys = {"first-key": "EXPLICIT_NON_NATIVE_ONE", "second-key": "EXPLICIT_NON_NATIVE_TWO"}
        silent = execute(old_return, assignment, two_keys, normalized)
        S.check("two-key-dict-does-not-equal-required-object-protocol-" + role,
                silent == ["first-key", "second-key"]
                and all(item is not two_keys and item is not normalized for item in silent))
    return dict(classification="EXPLICIT_NON_NATIVE_ACTUAL_RETURN_EXPRESSION_AND_CALL_TARGETS",
        reports_source=C.identity(reports_raw), entry_source=C.identity(activate_raw),
        complete_actual_return_AST=ast.dump(returns[0], include_attributes=False),
        complete_actual_caller_assignments=[
            dict(role=role, complete_AST=ast.dump(node, include_attributes=False)) for role, node in callers],
        original_failure_report_key_population=names, complete_validator_predicates_executed=False,
        actual_source_report_revalidation=False, actual_native=False, actual_Torch=False)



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


def original_artifact_input_controls(S, spec, ctx, output):
    A = C.module(spec["local_inputs"]["activate.py"], "mse3991_original_artifact_controls_entry")
    source = C.decode(C.source_file(spec["dependencies"]["source_contract"]))
    units = C.decode(C.source_file(source["manifest"]))["units"]
    names = {"public/source.json", "native/runtime.hepta", "native/manifest.json",
             "native/source-check/source-report.json", "native/qualification/owners_probe.hepta",
             "native/source-check/complete-parent3963-source/source-report.json",
             "native/source-check/complete-parent3963-source/complete-parent3960-source/source-report.json",
             "native/complete-source-facts.json", "native/qualification/complete-source-facts.json",
             "native/qualification/composition.json", "native/source.json"}
    names.update("native/" + row["path"] for row in units)
    S.check("original-artifact-exact75-fixture-roles", len(names) == 75)
    root = output / "original-artifact-input-controls"
    root.mkdir()
    downloaded, receipt = root / "downloaded", root / "receipt"
    fresh, public, terminal = root / "fresh", root / "public", root / "terminal"
    for path in (downloaded, receipt, fresh, public, terminal):
        path.mkdir()
    contents = {}
    for ordinal, name in enumerate(sorted(names)):
        contents[name] = ("NON_NATIVE_SOURCE_" + str(ordinal) + "\n").encode("ascii")
    contents["native/runtime.hepta"] = bytes(range(256)) * 1921
    contents["native/qualification/owners_probe.hepta"] = b""
    contents["public/source.json"] = "NON_NATIVE_SOURCE \u03bb \U0001f642\n".encode("utf-8")
    for name, raw in contents.items():
        target = downloaded / name
        target.parent.mkdir(parents=True, exist_ok=True)
        C.E.write_new(target, raw)
    original = C.E.snapshot(downloaded, report_mode=True)
    A.exact_artifact_population(original, spec)
    memory = MemoryGit(ctx)
    exported = C.E.export_snapshot(original, ctx, memory, receipt)
    index, manifest = C.read_receipt(memory, exported["index"], ctx)
    part_pins = [part["stored_blob"] for row in manifest["complete_files"]
                 for part in row["complete_parts"]]
    for part in part_pins:
        memory.objects.pop(part["blob_sha"], None)
    missing_reader = MemoryGit(ctx, read_only=True)
    S.refuses("independent-data-blob-missing-still-refused",
              lambda: C.read_blob(missing_reader, part_pins[0]))
    request_count = len(memory.requests)
    def take(selected=manifest, context=ctx, path=downloaded, barriers=None):
        return C.original_artifact_snapshot(path, selected, index["manifest"], context,
            (fresh, public, terminal) if barriers is None else barriers)
    snapshot, proof = take()
    A.exact_artifact_population(snapshot, spec)
    S.check("explicit-original-artifact-with-no-available-data-blobs",
        all(snapshot["data"][name] == raw for name, raw in contents.items())
        and proof["source_data_blob_reads"] == 0 and proof["REST_failure_fallback"] is False
        and len(memory.requests) == request_count)
    S.check("original-artifact-whole75-and-cross-part-binary",
        proof["complete_snapshot_comparison"]["files"] == 75
        and proof["complete_snapshot_comparison"]["bytes"] == sum(map(len, contents.values()))
        and len(contents["native/runtime.hepta"]) > C.E.CHUNK_BYTES
        and proof["qualified_transport_manifest"] == index["manifest"]
        and proof["every_original_file_and_canonical_part_identity_checked"] is True)
    S.check("original-artifact-current-physical-evidence-is-separate",
        proof["complete_current_snapshot"]["root"] == str(downloaded)
        and len(proof["complete_current_snapshot"]["files"]) == 75
        and proof["complete_snapshot_comparison"]["physical_fields_are_separate_snapshot_receipts"] is True
        and proof["artifact_archive_bytes_independently_hashed"] is False
        and proof["native_qualification_granted"] is False)
    for field in ("run_id", "run_attempt", "artifact_id", "commit"):
        wrong = clone(ctx)
        wrong[field] = ("f" * 40 if field == "commit" else ctx[field] + 1)
        S.refuses("original-artifact-wrong-" + field, lambda wrong=wrong: take(context=wrong))
    for field, value in (("files", 74), ("files", True), ("bytes", manifest["bytes"] + 1)):
        wrong = clone(manifest); wrong[field] = value
        S.refuses("original-artifact-bad-" + field + "-" + str(value),
                  lambda wrong=wrong: take(selected=wrong))
    for field in ("sha256", "blob_sha"):
        wrong = clone(manifest)
        wrong["complete_files"][0]["original_file"][field] = "f" * (64 if field == "sha256" else 40)
        S.refuses("original-artifact-wrong-whole-" + field,
                  lambda wrong=wrong: take(selected=wrong))
    wrong = clone(manifest)
    wrong["complete_files"][0]["complete_parts"][0]["stored_blob"]["sha256"] = "f" * 64
    S.refuses("original-artifact-wrong-canonical-part", lambda: take(selected=wrong))
    wrong = clone(manifest)
    wrong["complete_files"][0]["complete_parts"][0]["byte_offset"] = 1
    S.refuses("original-artifact-wrong-part-offset", lambda: take(selected=wrong))
    selected = downloaded / "public/source.json"
    selected.write_bytes(contents["public/source.json"] + b"changed")
    S.refuses("original-artifact-changed-original-bytes", take)
    selected.write_bytes(contents["public/source.json"])
    selected.unlink()
    S.refuses("original-artifact-missing-file", take)
    C.E.write_new(selected, contents["public/source.json"])
    extra = downloaded / "unqualified-extra"
    C.E.write_new(extra, b"EXTRA")
    S.refuses("original-artifact-extra-file", take)
    extra.unlink()
    selected.unlink()
    selected.symlink_to(downloaded / "native/source.json")
    S.refuses("original-artifact-symlink-file", take)
    selected.unlink()
    C.E.write_new(selected, contents["public/source.json"])
    hard = downloaded / "hardlink"
    C.os.link(selected, hard)
    S.refuses("original-artifact-hardlink-file", take)
    hard.unlink()
    for label, barriers in (("same-root", (downloaded,)),
                            ("ancestor", (root,)),
                            ("descendant", (downloaded / "native",))):
        S.refuses("original-artifact-overlap-" + label,
                  lambda barriers=barriers: take(barriers=barriers))
    snapshot, proof = take()
    selected.write_bytes(contents["public/source.json"] + b"late-change")
    S.refuses("original-artifact-final-physical-recheck", lambda: C.E.recheck(snapshot))
    selected.write_bytes(contents["public/source.json"])
    snapshot, proof = take()
    C.E.recheck(snapshot)
    entry_raw = C.source_file(spec["local_inputs"]["activate.py"])
    tree = ast.parse(entry_raw)
    body = next(item for item in tree.body if isinstance(item, ast.FunctionDef) and item.name == "consume")
    calls = sorted((node.lineno, ast.unparse(node.func)) for node in ast.walk(body)
                   if isinstance(node, ast.Call))
    called = [name for line, name in calls]
    S.check("consume-primary-artifact-interface-has-no-data-blob-restore",
        called.count("C.original_artifact_snapshot") == 1
        and "C.restore_file" not in called and "C.read_blob" in called
        and called.index("C.read_receipt") < called.index("C.original_artifact_snapshot")
        and called.index("C.original_artifact_snapshot") < called.index("R.hia_report"))
    S.check("consume-all-original-report-and-native-admission-gates-still-called",
        called.count("R.hia_report") == 2 and called.count("R.preparation_report") == 1
        and called.count("R.compare_public") == 1 and called.count("B.source_admission") == 1
        and called.index("R.compare_public") < called.index("B.source_admission")
        and called.index("B.source_admission") < called.index("os.replace"))
    original_rechecks = [node.lineno for node in ast.walk(body)
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "C.E.recheck"
        and [ast.unparse(value) for value in node.args] == ["original_snapshot"]]
    replace_line = next(line for line, name in calls if name == "os.replace")
    S.check("consume-original-final-recheck-precedes-contract-mutation",
        len(original_rechecks) == 1
        and next(line for line, name in calls if name == "B.source_admission")
            < original_rechecks[0] < replace_line)
    main = next(item for item in tree.body if isinstance(item, ast.FunctionDef) and item.name == "main")
    guards = {}
    for node in ast.walk(main):
        if (isinstance(node, ast.Call) and ast.unparse(node.func) == "C.need"
                and len(node.args) == 2 and isinstance(node.args[1], ast.Constant)):
            guards[node.args[1].value] = ast.unparse(node.args[0])
    S.check("consume-explicit-argument-required-and-forbidden-in-other-phases",
        "args.original_source is not None" in guards["EXACT_CONSUME_ARGUMENTS"]
        and "args.original_source is None" in guards["EXACT_ADMISSION_ARGUMENTS"]
        and "args.original_source is None" in guards["EXACT_RECEIPT_OUTPUT_ARGUMENTS"])
    return {"scope": "EXPLICIT_NON_NATIVE_ORIGINAL_ARTIFACT_INPUT_CONTROLS",
            "complete_fixture_files": 75, "fixture_bytes": snapshot["bytes"],
            "complete_manifest_identity": index["manifest"],
            "explicit_original_artifact_binding": proof,
            "deleted_source_data_blob_objects": len({p["blob_sha"] for p in part_pins}),
            "fallback_HTTP_requests": len(memory.requests) - request_count,
            "actual_compiler": False, "actual_native": False, "actual_Torch": False}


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
        traceback_projection = traceback_projection_controls(S, spec)
        profile_projection = mse_profile_projection_controls(S, spec)
        archive_overlap = archive_overlap_controls(S, spec, output)
        comparison_diagnostic = comparison_diagnostic_controls(S, spec)
        preparation_return = preparation_return_controls(S, spec)
        descriptor = source_descriptor_controls(S, spec)
        census = mse_census_controls(S, spec)
        original_artifact = original_artifact_input_controls(S, spec, ctx, output)
        result = {"schema": "heptatorch.training-unified.offline-activation-controls.v1",
            "status": "PASS_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS",
            "complete_controls": S.rows, "checks": len(S.rows),
            "complete_fake_IO": io_result, "report_budget_controls": report_budget, "reference_census_controls": reference,
            "projection_controls": projection, "SOURCE_descriptor_controls": descriptor,
            "traceback_projection_controls": traceback_projection,
            "MSE_profile_projection_controls": profile_projection,
            "archive_overlap_controls": archive_overlap,
            "comparison_diagnostic_controls": comparison_diagnostic,
            "preparation_return_controls": preparation_return,
            "current_MSE_census_controls": census,
            "original_artifact_input_controls": original_artifact, "actual_HTTP_requests": 0,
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
