#!/usr/bin/env python3
"""Fixed contracts for acquiring a real, successful canonical CPU artifact.

This layer binds real GitHub records and complete original bytes. It grants no
source, installed-oracle, native, or numerical qualification. The unchanged
portable consumer must still verify its real producer checkout and every
original source, archive, wheel, process, and fresh installed member.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import types

PREFIX = "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1"
COMMON = {
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/common.py",
    "blob_sha": "25b4e00a48eea22b06d83030c3d609793e1d5f9a",
    "bytes": 16402,
    "sha256": "6bc63fa88bc2de91b3324231e4e05597af2f64c5283dc55723832a0b4c5f6e17"
}
PORTABLE_INPUT = {
    "blob_sha": "dd2faa43470f90edf634f1100146e6b63f27bf53",
    "bytes": 13035,
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/input.json",
    "sha256": "e5ec9a002c4bcf4e8a1515b03052963e1d233ebd393bbcccf49c4f6923aaf61f"
}
ORIGINAL_INPUT = {
    "blob_sha": "411ce82094d1bba20a6b6cadcca00aa598fc5cc4",
    "bytes": 27713,
    "path": "continuation/pytorch_private_import_origin_oracle_v1/input.json",
    "sha256": "541a59c5df349666d6ecda3604ced1c7b08c85dea5a746059af9f81dc77a834a"
}
ORIGINAL_WORKFLOW = {
    "blob_sha": "3426c2e1e24481145d4a9393c987373620e2c9d1",
    "bytes": 10700,
    "path": ".github/workflows/hia-pytorch-frozen-source-cpu-private-imports.yml",
    "sha256": "aa80d6e21ed392354c1bfe9e58fd173b4169fe96b373450ac8f7c67b6543453d"
}
ADMISSION = {
    "blob_sha": "a57ae1e8aebbbb2527b4aef92ad9f805fe3fc4c5",
    "bytes": 34568,
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/admission.py",
    "sha256": "5b78fe0ac759b675b49917f9421a059a8e0f6b3ea22da7139a782523792f6e16"
}
REPOSITORY = "TrillionniumFoundation/HeptaTorch"
BRANCH = "hia/continuation-20261215"
PRODUCER_JOB = "frozen-pytorch-cpu-canonical"
WORKFLOW_NAME = "Build exact frozen PyTorch CPU source and verify private module origins"
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
SOURCE_TREE = "156b7013e253ac50abaa4de8a4d2e6dd7acbbb56"
BUILD_VERSION = "2.15.0+cpu.frozen31a77fc9"
CONSUMER_JOB = "portable-pytorch-source-oracle"
TOKEN_ENV = "HEPTATORCH_ACQUISITION_TOKEN"
BUDGETS = dict(acquire=1200, metadata=120, download=600, extract_and_read=420,
               checkout=600, checkout_network=420, checkout_proof=120,
               read=600, api_bytes=16 << 20, origin_bytes=64 << 20,
               archive_bytes=64 << 30, expanded_bytes=128 << 30,
               member_bytes=16 << 30, report_bytes=512 << 20,
               stream_bytes=64 << 20, reserve_bytes=4 << 30,
               available_memory_bytes=8 << 30)
SCOPES = dict(acquire="heptatorch-portable-source-acquisition",
              checkout="heptatorch-portable-source-producer")
REQUEST_SCHEMA = "heptatorch.portable-source.real-artifact-request.v1"
INPUT_SCHEMA = "heptatorch.portable-source.acquisition-input.v1"
ORIGIN_SCHEMA = "heptatorch.portable-frozen-pytorch-source.origin.v1"

def load_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def common(repository):
    root = Path(repository).absolute()
    path = root / COMMON["path"]
    raw = path.read_bytes()
    got = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                    usedforsecurity=False).hexdigest(),
               bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if got != {k: COMMON[k] for k in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("complete fixed original portable common source")
    return load_module(raw, path, "portable_acquisition_common")

def descriptor(A, value):
    A.need(type(value) is dict and set(value) == {"path", "blob_sha", "bytes", "sha256"},
           "complete four-field fixed descriptor")
    A.relative(value["path"])
    A.need(type(value["bytes"]) is int and value["bytes"] >= 0
           and re.fullmatch(r"[0-9a-f]{40}", value["blob_sha"]) is not None
           and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None,
           "exact typed complete identities")
    return value

def request_value(A, value):
    A.need(type(value) is dict and set(value) == {"schema", "repository", "producer", "artifact"}
           and value["schema"] == REQUEST_SCHEMA and value["repository"] == REPOSITORY,
           "explicit externally fixed real acquisition request")
    p, artifact = value["producer"], value["artifact"]
    A.need(type(p) is dict and set(p) == {"run_id", "run_attempt", "job_id", "head_sha"}
           and all(type(p[k]) is int and p[k] > 0 for k in ("run_id", "run_attempt", "job_id"))
           and type(p["head_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}", p["head_sha"]) is not None,
           "real exact producer run, attempt, job and commit")
    A.need(type(artifact) is dict and set(artifact) == {"id", "name"}
           and type(artifact["id"]) is int and artifact["id"] > 0
           and artifact["name"] == "frozen-pytorch-cpu-private-imports-%d-%d" % (p["run_id"], p["run_attempt"]),
           "real exact artifact identity and original name")
    return value

def bootstrap(repository, input_path, input_sha256, request_path, request_sha256, role, script):
    A = common(repository)
    root = A.plain(repository)
    custody = A.Custody()
    A.need(root.is_dir() and role in ("acquire", "checkout", "preflight"), "fixed acquisition entry role")
    input_path, request_path = A.plain(input_path), A.plain(request_path)
    A.need(input_path == root / PREFIX / "input.json"
           and re.fullmatch(r"[0-9a-f]{64}", input_sha256) is not None
           and re.fullmatch(r"[0-9a-f]{64}", request_sha256) is not None,
           "fixed input path and two externally supplied complete SHAs")
    input_raw = custody.read(input_path, limit=8 << 20)
    request_raw = custody.read(request_path, limit=1 << 20)
    A.need(A.identity(input_raw)["sha256"] == input_sha256
           and A.identity(request_raw)["sha256"] == request_sha256,
           "complete input and real request match their external SHA")
    I, request = A.decode(input_raw), request_value(A, A.decode(request_raw))
    A.need(I["schema"] == INPUT_SCHEMA and I["repository"] == REPOSITORY
           and I["consumer_job"] == CONSUMER_JOB and A.same(I["budgets"], BUDGETS)
           and A.same(I["scopes"], SCOPES) and A.same(I["portable_input"], PORTABLE_INPUT)
           and I["original_source_commit"] == SOURCE_COMMIT,
           "unchanged acquisition scopes, budgets, consumer and original source")
    rows = I["files"]
    names = [descriptor(A, p)["path"] for p in rows]
    A.need(names == sorted(set(names)) and len(rows) == I["file_count"]
           and sum(p["bytes"] for p in rows) == I["file_bytes"]
           and sum(p["path"].endswith(".py") for p in rows) == I["python_files"],
           "entire unique runtime closure and census")
    bodies, pins = {}, {}
    for pin in rows:
        path = root / A.relative(pin["path"])
        body = custody.read(path, pin, 8 << 20)
        if pin["path"].endswith(".py"):
            compile(body, str(path), "exec")
        bodies[pin["path"]], pins[pin["path"]] = body, pin
    A.need(set(I["programs"]) == {"support", "acquire", "checkout", "preflight"}
           and Path(script).absolute() == root / I["programs"][role]["path"],
           "exact complete running entry, not a rebound historical context")
    for pin in [*I["programs"].values(), PORTABLE_INPUT, COMMON, ORIGINAL_INPUT, ORIGINAL_WORKFLOW, ADMISSION]:
        A.need(A.same(pins.get(pin["path"]), pin), "every explicit role appears in the complete closure")
    PI = A.decode(bodies[PORTABLE_INPUT["path"]])
    OI = A.decode(bodies[ORIGINAL_INPUT["path"]])
    A.need(OI["file_count"] == 25 and OI["python_files"] == 9 and OI["file_bytes"] == 2984626
           and OI["source"]["commit"] == SOURCE_COMMIT and OI["source"]["tree"] == SOURCE_TREE
           and OI["build_version"] == BUILD_VERSION,
           "fixed original25 and exact31a build contract")
    A.need(all(A.same(pins.get(p["path"]), p) for p in PI["files"]),
           "the full unchanged portable consumer closure remains available")
    workflow = A.decode(bodies[ORIGINAL_WORKFLOW["path"]])
    A.need(workflow["name"] == WORKFLOW_NAME and set(workflow["jobs"]) == {PRODUCER_JOB},
           "the exact original single-job workflow")
    AD = load_module(bodies[ADMISSION["path"]], root / ADMISSION["path"], "original_portable_admission")
    return dict(A=A, root=root, I=I, PI=PI, OI=OI, AD=AD, request=request, custody=custody,
                input=A.simple(custody.fact(input_path, limit=8 << 20)),
                request_fact=custody.fact(request_path, limit=1 << 20), files=pins)

def context(X, output, role, mode):
    A = X["A"]
    output = A.plain(output)
    spec = dict(consumer_job=CONSUMER_JOB, consumer_scope=SCOPES[role])
    value = A.consumer_context(X["root"], output, spec, mode)
    A.need(not Path(X["request_fact"]["path"]).is_relative_to(output),
           "external real acquisition request is not an output")
    return value, output

def resources(A, directory, needed, memory=True):
    directory = A.plain(directory)
    free = shutil.disk_usage(directory).free
    A.need(type(needed) is int and needed >= 0 and free >= needed + BUDGETS["reserve_bytes"],
           "actual disk space covers all declared bytes plus the fixed reserve")
    available = None
    if memory:
        rows = {}
        for line in Path("/proc/meminfo").read_text("ascii").splitlines():
            key, _, tail = line.partition(":")
            if key == "MemAvailable":
                parts = tail.split()
                A.need(len(parts) == 2 and parts[1] == "kB", "actual Linux available-memory units")
                available = int(parts[0]) * 1024
                rows[key] = available
        A.need(available is not None and available >= BUDGETS["available_memory_bytes"],
               "actual memory supports whole original reports")
    return dict(directory=str(directory), declared_needed_bytes=needed, free_bytes=free,
                reserve_bytes=BUDGETS["reserve_bytes"], available_memory_bytes=available)

def token():
    value = os.environ.pop(TOKEN_ENV, None)
    if not isinstance(value, str) or not value or len(value) > 8192 or not value.isascii() or any(c.isspace() for c in value):
        raise ValueError("one nonempty memory-only acquisition token is required")
    return value

def safe_error(error, stage):
    # Deliberately do not serialize exception text, repr, URL, headers or traceback.
    return dict(type=type(error).__name__, stage=str(stage),
                message="acquisition failed; inspect retained nonsecret evidence",
                secret_or_signed_url_text_saved=False)

def qualifications():
    return dict(actual_CPU_compilation=False, actual_Torch_executed=False, actual_HIA=False,
                exact_source_oracle_qualification=False, portable_installed_oracle_qualification=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False,
                historical_context_installed_as_current=False, historical_inodes_recreated=False)

def api_path(kind, request):
    p = request["producer"]
    base = "/repos/" + REPOSITORY + "/actions/"
    return dict(run=base + "runs/%d/attempts/%d" % (p["run_id"], p["run_attempt"]),
                jobs=base + "runs/%d/attempts/%d/jobs?per_page=100&page=1" % (p["run_id"], p["run_attempt"]),
                job=base + "jobs/%d" % p["job_id"],
                artifact=base + "artifacts/%d" % request["artifact"]["id"],
                archive=base + "artifacts/%d/zip" % request["artifact"]["id"])[kind]

def bind_metadata(A, request, values):
    A.need(set(values) == {"run", "jobs", "job", "artifact"}, "four complete real API records")
    run, jobs, job, artifact = (values[k] for k in ("run", "jobs", "job", "artifact"))
    p = request["producer"]
    A.need(type(run["id"]) is int and run["id"] == p["run_id"]
           and type(run["run_attempt"]) is int and run["run_attempt"] == p["run_attempt"]
           and run["head_sha"] == p["head_sha"] and run["head_branch"] == BRANCH
           and run["name"] == WORKFLOW_NAME and run["status"] == "completed"
           and run["conclusion"] == "success" and run["event"] in ("push", "workflow_dispatch"),
           "completed successful exact producer run and attempt")
    paths = {ORIGINAL_WORKFLOW["path"], ORIGINAL_WORKFLOW["path"] + "@" + BRANCH,
             ORIGINAL_WORKFLOW["path"] + "@refs/heads/" + BRANCH}
    A.need(run["path"] in paths and run["repository"]["full_name"] == REPOSITORY
           and run["head_repository"]["full_name"] == REPOSITORY
           and type(run["repository"]["id"]) is int and run["repository"]["id"] > 0
           and run["head_repository"]["id"] == run["repository"]["id"],
           "exact fixed workflow, repository and nonfork producer")
    A.need(type(jobs) is dict and type(jobs["total_count"]) is int and jobs["total_count"] == 1
           and type(jobs["jobs"]) is list and len(jobs["jobs"]) == 1
           and all(A.same(jobs["jobs"][0].get(k), job.get(k)) for k in (
               "id", "run_id", "head_sha", "head_branch", "workflow_name", "name", "status", "conclusion",
               "started_at", "completed_at", "steps")),
           "the complete attempt-specific job binds every consumed job field")
    A.need(type(job["id"]) is int and job["id"] == p["job_id"]
           and job["run_id"] == p["run_id"] and job["head_sha"] == p["head_sha"]
           and job["head_branch"] == BRANCH and job["workflow_name"] == WORKFLOW_NAME
           and job["name"] == PRODUCER_JOB and job["status"] == "completed"
           and job["conclusion"] == "success", "exact successful real original job association")
    A.need(type(artifact["id"]) is int and artifact["id"] == request["artifact"]["id"]
           and artifact["name"] == request["artifact"]["name"] and artifact["expired"] is False
           and type(artifact["size_in_bytes"]) is int and 0 < artifact["size_in_bytes"] <= BUDGETS["archive_bytes"]
           and type(artifact["digest"]) is str
           and re.fullmatch(r"sha256:[0-9a-f]{64}", artifact["digest"]) is not None,
           "actual unexpired complete artifact size and service SHA256")
    ar = artifact["workflow_run"]
    A.need(ar["id"] == p["run_id"] and ar["head_sha"] == p["head_sha"] and ar["head_branch"] == BRANCH
           and ar["repository_id"] == run["repository"]["id"]
           and ar["head_repository_id"] == run["head_repository"]["id"]
           and artifact["archive_download_url"] == "https://api.github.com" + api_path("archive", request),
           "actual artifact belongs to the fixed original run, head, repository and endpoint")
    def timestamp(value):
        A.need(type(value) is str and value.endswith("Z"), "complete UTC API timestamp")
        return datetime.datetime.fromisoformat(value[:-1] + "+00:00")
    A.need(timestamp(run["run_started_at"]) <= timestamp(artifact["created_at"]) <= timestamp(run["updated_at"])
           and timestamp(job["started_at"]) <= timestamp(job["completed_at"]),
           "artifact creation belongs to this completed attempt interval")
    return dict(repository=REPOSITORY, run_id=p["run_id"], run_attempt=p["run_attempt"],
                job_id=p["job_id"], head_sha=p["head_sha"], artifact_id=artifact["id"],
                artifact_name=artifact["name"], archive_bytes=artifact["size_in_bytes"],
                archive_sha256=artifact["digest"][7:], workflow=ORIGINAL_WORKFLOW,
                job_key=PRODUCER_JOB, branch_ref="refs/heads/" + BRANCH,
                event=run["event"], actor=run["actor"]["login"])

def locate_layout(A, names, request):
    p = request["producer"]
    basename = "heptatorch-frozen-pytorch-cpu-canonical-%d-%d" % (p["run_id"], p["run_attempt"])
    candidates = [PurePosixPath(name).parent for name in names
                  if PurePosixPath(name).name == "REPORT.json" and PurePosixPath(name).parent.name == basename]
    A.need(len(candidates) == 1, "one actual original output directory in the complete ZIP roster")
    output = candidates[0]
    transport = output.parent / (basename + "-transport")
    A.need(all(PurePosixPath(name).is_relative_to(output) or PurePosixPath(name).is_relative_to(transport)
               for name in names), "every original artifact file belongs to the two real producer domains")
    layout = dict(output=str(output), transport=str(transport))
    reports = dict(build=str(output / "REPORT.json"), readback=str(output / "READBACK.json"),
                   run_parent=str(transport / "run/parent-report.json"),
                   read_parent=str(transport / "read/parent-report.json"))
    A.need(all(name in names for name in reports.values()), "all four complete original reports exist")
    return layout, reports

def report_origin(X, root, rows, metadata):
    A, AD, OI, custody = X["A"], X["AD"], X["OI"], X["custody"]
    root = A.plain(root)
    members = {r["path"]: descriptor(A, r) for r in rows}
    A.need(len(members) == len(rows) and list(members) == sorted(members)
           and A.inventory(root) == sorted(members), "exact sorted full extracted artifact roster")
    layout, roles = locate_layout(A, members, X["request"])
    values = {role: A.decode(custody.read(root / name, members[name], BUDGETS["report_bytes"]))
              for role, name in roles.items()}
    report, readback = values["build"], values["readback"]
    context = report["context"]
    A.need(type(context) is dict and set(context) == set(A.CONTEXT_KEYS)
           and all(type(v) is str and v for v in context.values()), "ten complete original context strings")
    expected = dict(GITHUB_REPOSITORY=REPOSITORY, GITHUB_SHA=metadata["head_sha"],
                    GITHUB_REF="refs/heads/" + BRANCH, GITHUB_WORKFLOW=WORKFLOW_NAME,
                    GITHUB_JOB=PRODUCER_JOB, GITHUB_RUN_ID=str(metadata["run_id"]),
                    GITHUB_RUN_ATTEMPT=str(metadata["run_attempt"]), GITHUB_ACTOR=metadata["actor"],
                    GITHUB_EVENT_NAME=metadata["event"], GITHUB_SERVER_URL="https://github.com")
    A.need(A.same(context, expected), "original report context matches authenticated API origin")
    repository, output = AD._historical_absolute(report["repository"]), AD._historical_absolute(report["output"])
    expected_basename = PurePosixPath(layout["output"]).name
    A.need(output.name == expected_basename, "original output retains its actual run/attempt basename")
    transport = output.parent / (expected_basename + "-transport")
    A.need(report["schema"] == "heptatorch.frozen-pytorch-source.build.v1"
           and report["status"] == "PASS_EXACT_FROZEN_SOURCE_CPU_BUILD_AND_IDENTITY_ONLY"
           and A.same(report["input"], A.simple(ORIGINAL_INPUT))
           and A.same(report["source_contract"], OI["source"]) and report["build_version"] == BUILD_VERSION,
           "only the exact successful original build report is admitted")
    for name in ("actual_CPU_compilation", "actual_Torch_executed", "exact_source_oracle_qualification",
                 "original_oracle_unchanged"):
        A.need(report.get(name) is True, "required original build success flag " + name)
    for name in ("actual_HIA", "native_numeric_qualification", "full_PyTorch_qualification",
                 "source_commits_equated", "cross_run_binary_reproducibility_claimed", "hermetic_build_claimed"):
        A.need(report.get(name) is False, "unchanged original limited qualification " + name)
    A.need("error" not in report and "build_record_retention_error" not in report
           and readback["schema"] == "heptatorch.frozen-pytorch-source.stopped.v1"
           and readback["status"] == "PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK"
           and readback.get("exact_source_oracle_qualification") is True
           and readback.get("actual_Torch_executed") is True
           and readback.get("actual_HIA") is False and readback.get("native_numeric_qualification") is False
           and readback.get("full_PyTorch_qualification") is False
           and "error" not in readback and "original_error" not in readback
           and A.same(readback["original_report"]["value"], report),
           "a saved failed build or successful retention alone never qualifies")
    AD._historical_fact(readback["original_report"]["fact"], output / "REPORT.json")
    A.need(A.same(A.simple(readback["original_report"]["fact"]), A.simple(members[roles["build"]])),
           "whole original report identity in stopped reader")
    current_rows = {}
    def original_member(path):
        path = AD._historical_absolute(str(path))
        if path.is_relative_to(output):
            rel = str(PurePosixPath(layout["output"]) / path.relative_to(output))
        elif path.is_relative_to(transport):
            rel = str(PurePosixPath(layout["transport"]) / path.relative_to(transport))
        else:
            raise ValueError("original evidence outside its two historical domains")
        A.need(rel in members, "every original referenced file exists in the complete artifact")
        fact = custody.fact(root / rel, members[rel], BUDGETS["member_bytes"])
        current_rows[rel] = fact
        return dict(relative=rel, expected=members[rel], fact=fact)
    def member_json(rel, limit=BUDGETS["report_bytes"]):
        A.need(rel in members, "original complete JSON member")
        return A.decode(custody.read(root / rel, members[rel], limit))
    A.need(set(report["fixed_inputs"]) == {p["path"] for p in OI["files"]}, "all25 original fixed input facts")
    for pin in OI["files"]:
        old = report["fixed_inputs"][pin["path"]]
        AD._historical_fact(old, repository / pin["path"])
        A.need(A.same(A.simple(old), A.simple(pin)), "original fixed file retains its full three identities")
    retained = []
    for item in report["retained_files"]:
        A.need(type(item) is dict and set(item) == {"relative", "fact"}, "complete retained descriptor")
        local = AD._relative(item["relative"])
        A.need(local.parts[0] != "work" and str(local) not in AD.SKIPPED, "original retained domain")
        actual = original_member(output / local)
        AD._historical_fact(item["fact"], output / local)
        A.need(A.same(A.simple(item["fact"]), A.simple(actual["expected"])), "every original retained content")
        retained.append(str(local))
    A.need(retained == sorted(set(retained)), "whole original retained roster is ordered and unique")
    output_rel = PurePosixPath(layout["output"])
    observed = [str(PurePosixPath(n).relative_to(output_rel)) for n in members
                if PurePosixPath(n).is_relative_to(output_rel)]
    A.need(all(PurePosixPath(n).parts[0] != "work" for n in observed)
           and sorted(n for n in observed if n not in AD.SKIPPED) == retained
           and "READBACK-FAILURE.json" not in observed and "FAILURE.json" not in retained,
           "complete extracted output population equals original successful retained population")
    processes = AD._processes(report["processes"], output, original_member, member_json)
    A.need(type(readback["complete_process_count"]) is int
           and readback["complete_process_count"] == len(processes), "all original build processes stopped")
    for phase, role in (("run", "run_parent"), ("read", "read_parent")):
        parent = values[role]
        A.need(parent["schema"] == "heptatorch.frozen-pytorch-source.parent.v1"
               and parent["phase"] == phase and parent["status"] == "PASS_COMPLETE_EXACT_SOURCE_PARENT"
               and "error" not in parent and A.same(parent["context"], context)
               and A.same(parent["input"], A.simple(ORIGINAL_INPUT))
               and parent["actual_HIA"] is False and parent["native_numeric_qualification"] is False
               and parent["full_PyTorch_qualification"] is False
               and type(parent["processes"]) is list and len(parent["processes"]) == 1,
               "complete successful original parent and its limited scope")
        directory = transport / phase
        AD._processes(parent["processes"], directory, original_member, member_json)
        process = parent["processes"][0]
        seconds = OI["budgets"]["parent_seconds" if phase == "run" else "read_seconds"]
        argv = ["/usr/bin/python3.12", "-I", "-S", "-B", str(repository / OI["programs"]["build"]["path"]), phase,
                "--repository", str(repository), "--input", str(repository / ORIGINAL_INPUT["path"]),
                "--input-sha256", ORIGINAL_INPUT["sha256"], "--output", str(output)]
        A.need(process["argv"] == argv and process["cwd"] == str(repository)
               and process["stage"] == phase and process["timeout_seconds"] == seconds,
               "full original parent command and original bound")
        env = process["environment"]
        keys = set(A.CONTEXT_KEYS) | {"GITHUB_WORKSPACE", "RUNNER_TEMP", "HOME", "PATH", "LANG", "LC_ALL",
                                      "PYTHONNOUSERSITE", "PYTHONDONTWRITEBYTECODE"}
        A.need(set(env) == keys and {k: env[k] for k in A.CONTEXT_KEYS} == context
               and env["GITHUB_WORKSPACE"] == str(repository) and env["RUNNER_TEMP"] == str(output.parent)
               and env["PATH"] == "/usr/bin:/bin" and env["LANG"] == env["LC_ALL"] == "C.UTF-8"
               and env["PYTHONNOUSERSITE"] == env["PYTHONDONTWRITEBYTECODE"] == "1",
               "original complete environment is historical evidence only")
        AD._historical_absolute(env["HOME"])
        stdout = member_json(original_member(directory / "processes/0000/stdout")["relative"], 2 << 20)
        expected_stdout = (dict(schema=report["schema"], status=report["status"],
                                actual_CPU_compilation=True, actual_Torch_executed=True,
                                report=A.simple(members[roles["build"]])) if phase == "run" else
                           dict(status=readback["status"], original_report=A.simple(members[roles["build"]]),
                                exact_source_oracle_qualification=True))
        A.need(A.same(stdout, expected_stdout), "entire original child stdout")
        driver = PurePosixPath(layout["transport"]) / ("driver-" + phase)
        A.need(A.same(member_json(str(driver) + ".stdout", 2 << 20),
                      dict(status=parent["status"], phase=phase, process_count=1, output=str(directory))),
               "whole original driver stdout")
        exit_name = str(driver) + ".exit"
        A.need(custody.read(root / exit_name, members[exit_name], 1 << 20) == b"0\n",
               "complete original shell exit code")
    origin = dict(schema=ORIGIN_SCHEMA,
                  producer=dict(context10=context, repository_root=str(repository), output_root=str(output),
                                transport_root=str(transport)),
                  artifact=dict(id=metadata["artifact_id"], name=metadata["artifact_name"],
                                archive_sha256=metadata["archive_sha256"]),
                  layout=layout, members=rows, reports={k: members[v] for k, v in roles.items()})
    A.need(len(A.encode(origin)) <= BUDGETS["origin_bytes"], "complete origin fits unchanged consumer input bound")
    custody.stable()
    return origin, dict(original_reports=values, actual_current_report_facts={
        k: custody.fact(root / v, members[v], BUDGETS["report_bytes"]) for k, v in roles.items()},
        original_build_process_count=len(processes), original_producer_success_checked=True,
        final_unchanged_consumer_admission_still_required=True, **qualifications())
