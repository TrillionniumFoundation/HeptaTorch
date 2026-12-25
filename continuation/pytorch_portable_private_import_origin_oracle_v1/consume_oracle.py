#!/usr/bin/env python3
"""Install and read a relocated, completely verified exact31a CPU oracle.

The old canonical producer and its historical file/process facts remain
unchanged. This consumer uses a separately fixed origin, the original complete
artifact archive and its exact extracted members, and a real checkout of the
original producer commit. No numeric or HIA qualification is conferred.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import time
import traceback
import types

PREFIX = "continuation/pytorch_portable_private_import_origin_oracle_v1"
COMMON = {
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/common.py",
    "blob_sha": "25b4e00a48eea22b06d83030c3d609793e1d5f9a",
    "bytes": 16402,
    "sha256": "6bc63fa88bc2de91b3324231e4e05597af2f64c5283dc55723832a0b4c5f6e17"
}
SCHEMA = "heptatorch.portable-frozen-pytorch-source.installation.v1"
PASS = "PASS_PORTABLE_EXACT31A_CPU_ORACLE_INSTALLATION"
READ_PASS = "PASS_COMPLETE_PORTABLE_EXACT31A_CPU_ORACLE_READBACK"
BUDGETS = dict(checkout=300, export_read=1200, install=600, identity=300,
               run=4200, read=2400, report_bytes=512 << 20, source_bytes=32 << 30,
               source_archive_bytes=16 << 30, file_bytes=2 << 30,
               wheel_bytes=4 << 30, artifact_bytes=64 << 30,
               expanded_artifact_bytes=128 << 30)

def load_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def bootstrap(repository, input_path, input_sha256):
    root = Path(repository).absolute()
    common_path = root / COMMON["path"]
    common_raw = common_path.read_bytes()
    import hashlib
    observed = dict(blob_sha=hashlib.sha1(b"blob " + str(len(common_raw)).encode() + b"\0" + common_raw,
                                        usedforsecurity=False).hexdigest(),
                    bytes=len(common_raw), sha256=hashlib.sha256(common_raw).hexdigest())
    if observed != {k: COMMON[k] for k in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("whole fixed portable common library")
    A = load_module(common_raw, common_path, "portable_frozen_source_common")
    root = A.plain(root)
    custody = A.Custody()
    input_path = A.plain(input_path)
    A.need(input_path == root / PREFIX / "input.json"
           and re.fullmatch(r"[0-9a-f]{64}", input_sha256) is not None,
           "exact independent input path and external SHA")
    raw = custody.read(input_path, limit=8 << 20)
    A.need(A.identity(raw)["sha256"] == input_sha256, "complete portable input SHA")
    I = A.decode(raw)
    A.need(I["schema"] == "heptatorch.portable-frozen-pytorch-source.input.v1"
           and I["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
           and I["source_tree"] == "156b7013e253ac50abaa4de8a4d2e6dd7acbbb56"
           and I["build_version"] == "2.15.0+cpu.frozen31a77fc9"
           and I["consumer_job"] == "portable-pytorch-source-oracle"
           and I["consumer_scope"] == "heptatorch-portable-pytorch-source"
           and A.same(I["budgets"], BUDGETS), "fixed portable scope, identity and explicit limits")
    files = I["files"]
    names = [p["path"] for p in files]
    A.need(names == sorted(set(names)) and len(names) == I["file_count"]
           and sum(p["bytes"] for p in files) == I["file_bytes"]
           and sum(n.endswith(".py") for n in names) == I["python_files"],
           "complete unique portable execution closure")
    bodies, by_path = {}, {}
    for pin in files:
        A.need(set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "whole fixed runtime descriptor")
        path = root / A.relative(pin["path"])
        body = custody.read(path, pin, limit=8 << 20)
        if pin["path"].endswith(".py"):
            compile(body, str(path), "exec")
        bodies[pin["path"]], by_path[pin["path"]] = body, pin
    A.need(A.same(I["programs"]["common"], COMMON)
           and I["programs"]["consumer"]["path"] == PREFIX + "/consume_oracle.py"
           and Path(__file__).absolute() == root / I["programs"]["consumer"]["path"],
           "exact complete running consumer and common source")
    A.need(set(I["programs"]) == {"common", "consumer", "admission", "source_content", "preflight"}
           and set(I["producer"]) == {"program", "input", "workflow", "probe"},
           "explicit new and original program domains")
    for pin in [*I["programs"].values(), *I["producer"].values()]:
        A.need(pin["path"] in by_path and A.same(by_path[pin["path"]], pin),
               "every executable/input/workflow pin belongs to whole closure")
    OI = A.decode(bodies[I["producer"]["input"]["path"]])
    A.need(OI["file_count"] == 25 and OI["python_files"] == 9
           and OI["file_bytes"] == 2984626
           and OI["source"]["commit"] == I["source_commit"]
           and OI["source"]["tree"] == I["source_tree"]
           and OI["build_version"] == I["build_version"]
           and A.same(OI["programs"]["build"], I["producer"]["program"])
           and A.same(OI["programs"]["probe"], I["producer"]["probe"]),
           "unchanged exact original canonical input and probe")
    for pin in OI["files"]:
        A.need(pin["path"] in by_path and A.same(pin, by_path[pin["path"]]),
               "all25 complete original producer inputs remain fixed")
    O = load_module(bodies[I["producer"]["program"]["path"]],
                    root / I["producer"]["program"]["path"], "portable_original_source_producer")
    modules = {name: load_module(bodies[I["programs"][name]["path"]],
                                root / I["programs"][name]["path"], "portable_" + name)
               for name in ("admission", "source_content")}
    return A, custody, I, O, OI, modules, root, custody.facts[str(input_path)]

def roots(A, repository, producer_checkout, artifact_root, artifact_archive, output):
    checkout, artifact = A.plain(producer_checkout), A.plain(artifact_root)
    archive, output = A.plain(artifact_archive), A.plain(output)
    A.need(checkout.is_dir() and artifact.is_dir() and archive.is_file()
           and checkout != repository and not checkout.is_relative_to(artifact)
           and not artifact.is_relative_to(checkout), "separate actual producer checkout and extracted artifact")
    for path in (repository, checkout, artifact, archive):
        A.need(path != output and not path.is_relative_to(output)
               and not output.is_relative_to(path), "current output does not modify any supplied source")
    A.need(not archive.is_relative_to(artifact) and not archive.is_relative_to(checkout)
           and not checkout.is_relative_to(archive), "archive is independent of its complete extracted tree")
    return checkout, artifact, archive, output

def read_origin(A, custody, path, sha256):
    path = A.plain(path)
    A.need(re.fullmatch(r"[0-9a-f]{64}", sha256) is not None,
           "caller must supply an externally fixed complete origin SHA")
    raw = custody.read(path, limit=64 << 20)
    A.need(A.identity(raw)["sha256"] == sha256, "entire externally fixed original provenance")
    origin = A.decode(raw)
    A.need(origin["schema"] == "heptatorch.portable-frozen-pytorch-source.origin.v1"
           and set(origin) == {"schema", "producer", "artifact", "layout", "members", "reports"}
           and set(origin["producer"]) == {"context10", "repository_root", "output_root", "transport_root"}
           and set(origin["artifact"]) == {"id", "name", "archive_sha256"}
           and set(origin["layout"]) == {"output", "transport"},
           "explicit complete portable historical origin schema")
    context = origin["producer"]["context10"]
    A.need(set(context) == set(A.CONTEXT_KEYS)
           and all(type(v) is str and v for v in context.values())
           and context["GITHUB_SERVER_URL"] == "https://github.com",
           "all ten separate historical producer context fields")
    return origin, custody.facts[str(path)], raw

def current_environment(output):
    work = output / "work"
    return dict(PATH="/usr/bin:/bin", HOME=str(work / "home"), TMPDIR=str(work / "tmp"),
                LANG="C.UTF-8", LC_ALL="C.UTF-8", PYTHONNOUSERSITE="1",
                PYTHONDONTWRITEBYTECODE="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
                PIP_NO_CACHE_DIR="1", PIP_CONFIG_FILE="/dev/null", PIP_NO_INPUT="1", PIP_NO_INDEX="1",
                GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1",
                GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
                GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="protocol.allow", GIT_CONFIG_VALUE_0="never",
                XDG_CACHE_HOME=str(work / "cache"), OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                TORCHINDUCTOR_CACHE_DIR=str(work / "cache/torchinductor"))

def retained(A, custody, output):
    result = []
    skipped = {"REPORT.json", "READBACK.json", "READBACK-FAILURE.json"}
    names = []
    for directory, directories, files in os.walk(output, followlinks=False):
        directory = Path(directory)
        if directory == output and "work" in directories:
            directories.remove("work")
        for name in directories:
            A.need(not (directory / name).is_symlink(), "physical retained output directory")
        for name in files:
            path = A.plain(directory / name)
            relative = path.relative_to(output).as_posix()
            if relative not in skipped:
                names.append(relative)
    A.need(len(names) == len(set(names)), "unique complete retained current outputs")
    for relative in sorted(names):
        result.append(dict(relative=relative,
                           fact=custody.fact(output / relative, limit=(512 + 64) << 20)))
    return result

def process_readback(A, custody, records, success):
    A.need(type(records) is list and len(records) <= 8192, "complete bounded new process list")
    result = []
    for index, row in enumerate(records):
        A.need(row["schema"] == "heptatorch.frozen-pytorch-source.process.v1"
               and row["fully_waited"] is True, "every actual new child was stopped")
        raw = custody.read(row["receipt"], limit=2 << 20)
        A.need(A.same(A.decode(raw), row), "whole current process receipt equals report")
        streams = {}
        for name in ("stdout", "stderr"):
            fact = custody.fact(row[name]["path"], limit=(512 + 64) << 20)
            A.need(A.same(fact, row[name]), "complete current process stream and all nine fields")
            streams[name] = fact
        if success:
            A.need(row["spawned"] is True and type(row["returncode"]) is int and row["returncode"] == 0
                   and row["timed_out"] is False and row["stream_limit_exceeded"] is False
                   and row["process_group_cleanup"] is False and "error" not in row,
                   "all successful portable children completed without cleanup or timeout")
        result.append(dict(receipt=custody.facts[str(A.plain(row["receipt"]))], value=row, streams=streams))
    return result

def verify_export(A, O, OI, I, modules, custody, checkout, artifact, archive, origin, proof, processes):
    descriptors = A.checkout_spec(OI, I["producer"]["input"], I["producer"]["workflow"])
    git = A.verify_checkout(custody, checkout, origin["producer"]["context10"]["GITHUB_SHA"],
                            descriptors, proof, processes)
    for row in processes:
        if row["stage"] == "producer-checkout":
            A.need(A.same(row["environment"], current_environment(Path(proof["consumer_output"]))),
                   "all original-checkout Git commands use current offline consumer environment")
    admitted = modules["admission"].admit_original(A, O, OI, checkout, artifact, origin, custody)
    A.need(admitted["status"] == "PASS_COMPLETE_ORIGINAL_CANONICAL_ARTIFACT_ADMISSION_ONLY"
           and admitted["producer_checkout"]["git_commit_tree_verification_required_from_caller"] is True,
           "historical artifact admission remains distinct from real Git proof")
    archive_read = modules["source_content"].verify_artifact_archive(A, origin, archive, custody)
    content = modules["source_content"].verify_content(A, O, OI, origin, artifact, custody)
    A.need(content["status"] == "PASS_COMPLETE_RELOCATED_SOURCE_AND_WHEEL_CONTENT",
           "whole relocated source, submodules, materialization and wheels")
    custody.stable()
    return dict(schema="heptatorch.portable-frozen-source.complete-export.v1",
                producer_checkout=git, original_admission=admitted,
                downloaded_archive=archive_read, content=content,
                original_context_invoked=False, historical_inodes_recreated=False,
                actual_Torch_reexecuted=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)


def install_commands(OI, output, artifact, origin, content):
    environment = output / "work/installed"
    exported = artifact / Path(origin["layout"]["output"])
    python = environment / "bin/python"
    return [
        ("installed-venv", ["/usr/bin/python3.12", "-I", "-m", "venv", "--copies", str(environment)], 180),
        ("offline-runtime-dependencies", [str(python), "-I", "-m", "pip", "install",
          "--no-index", "--find-links", str(exported / "dependency-wheels"),
          "--require-hashes", "--no-compile", "--report", str(output / "runtime-dependency-install.json"),
          "--requirement", str(exported / "runtime-dependencies.lock")], 600),
        ("offline-source-wheel", [str(python), "-I", "-m", "pip", "install",
          "--no-index", "--no-deps", "--no-compile", "--require-hashes",
          "--report", str(output / "source-wheel-install.json"),
          "--requirement", str(output / "source-wheel.lock")], 300),
        ("installed-dependency-check", [str(python), "-I", "-m", "pip", "check"], 120)
    ]

def identity_request(OI, output, artifact, origin, origin_fact, content, consumer_context):
    return dict(schema="heptatorch.frozen-pytorch-source.identity-request.v1",
                source_commit=OI["source"]["commit"], build_version=OI["build_version"],
                environment=str(output / "work/installed"),
                source=str(artifact), cwd=str(output / "work/import-directory"),
                source_boundary="complete archived producer evidence; import exclusion root",
                wheel=content["built_wheel"]["file"], context=consumer_context,
                historical_producer_context=origin["producer"]["context10"],
                complete_origin=dict(path=origin_fact["path"], blob_sha=origin_fact["blob_sha"],
                                     bytes=origin_fact["bytes"], sha256=origin_fact["sha256"]))

def identity_command(OI, repository, output, request_fact):
    return [str(output / "work/installed/bin/python"), "-I", "-B",
            str(repository / OI["programs"]["probe"]["path"]),
            "--request", str(output / "identity-request.json"),
            "--request-sha256", request_fact["sha256"],
            "--output", str(output / "identity.json")]

def identity_environment(output):
    environment = output / "work/installed"
    result = current_environment(output)
    result.update(PATH=str(environment / "bin") + ":/usr/bin:/bin", VIRTUAL_ENV=str(environment),
                  LD_LIBRARY_PATH=str(environment / "lib"), PIP_NO_INDEX="1")
    return result

def validate_installation(A, O, OI, modules, custody, repository, output, artifact,
                          origin, origin_fact, content, job, processes, roles, proof):
    wanted_roles = {"consumer-head", "installed-venv", "offline-runtime-dependencies",
                    "offline-source-wheel", "installed-dependency-check", "installed-identity"}
    A.need(set(roles) == wanted_roles and len(set(roles.values())) == len(roles)
           and all(type(i) is int and 0 <= i < len(processes) for i in roles.values()),
           "exact six current critical process roles")
    git_indices = {proof["head_process"], proof["commit_process"],
                   *(item["process"] for item in proof["tree_processes"])}
    A.need(not git_indices.intersection(roles.values())
           and git_indices.union(roles.values()) == set(range(len(processes))),
           "every actual child belongs to fixed Git proof or installation/identity role")
    head = processes[roles["consumer-head"]]
    A.need(head["argv"] == ["/usr/bin/git", "rev-parse", "HEAD"]
           and head["cwd"] == str(repository) and head["stage"] == "producer-checkout"
           and head["timeout_seconds"] == 60
           and A.same(head["environment"], current_environment(output))
           and custody.read(head["stdout"]["path"], head["stdout"], 1 << 20) ==
               (job["GITHUB_SHA"] + "\n").encode(), "actual current consumer checkout HEAD")
    for role, argv, seconds in install_commands(OI, output, artifact, origin, content):
        row = processes[roles[role]]
        A.need(row["argv"] == argv and row["cwd"] == str(output)
               and row["stage"] == "fresh-offline-installation" and row["timeout_seconds"] == seconds
               and A.same(row["environment"], current_environment(output)),
               "complete actual offline installation command: " + role)
    wheel = content["built_wheel"]
    lock = ("torch @ " + Path(wheel["file"]["path"]).as_uri()
            + " --hash=sha256:" + wheel["file"]["sha256"] + "\n").encode()
    A.need(custody.read(output / "source-wheel.lock") == lock,
           "fresh lock uses only the complete original exact-source wheel")
    by_name = {}
    for detail in content["dependencies"]["complete_wheels"]:
        key = O.canonical_name(detail["metadata"]["name"])
        by_name[key] = dict(version=detail["metadata"]["version"],
                            sha256=detail["file"]["sha256"], uri=Path(detail["file"]["path"]).as_uri())
    runtime_names = content["dependencies"]["runtime_distribution_names"]
    runtime = {name: by_name[name] for name in runtime_names}
    runtime_report = modules["source_content"].pip_report(
        A, O, custody.read(output / "runtime-dependency-install.json"), runtime)
    source_report = modules["source_content"].pip_report(
        A, O, custody.read(output / "source-wheel-install.json"),
        {"torch": dict(version=OI["build_version"], sha256=wheel["file"]["sha256"],
                       uri=Path(wheel["file"]["path"]).as_uri())})
    A.need(len(source_report["install"]) == 1, "one actual source-wheel install in a fresh environment")
    request_raw = custody.read(output / "identity-request.json", limit=1 << 20)
    request = A.decode(request_raw)
    expected_request = identity_request(OI, output, artifact, origin, origin_fact, content, job)
    A.need(A.same(request, expected_request),
           "fresh actual identity request separates historical producer and current consumer")
    request_fact = custody.facts[str(output / "identity-request.json")]
    row = processes[roles["installed-identity"]]
    A.need(row["argv"] == identity_command(OI, repository, output, request_fact)
           and row["cwd"] == str(output / "work/import-directory")
           and row["stage"] == "installed-cpu-identity" and row["timeout_seconds"] == 300
           and A.same(row["environment"], identity_environment(output)),
           "exact original identity probe in this new stopped private environment")
    probe_raw = custody.read(output / "identity.json")
    probe = A.decode(probe_raw)
    A.need(probe["schema"] == "heptatorch.frozen-pytorch-source.identity.v1"
           and probe["status"] == "PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY"
           and probe["actual_Torch_executed"] is True and probe["actual_HIA"] is False
           and probe["native_numeric_qualification"] is False
           and probe["full_PyTorch_qualification"] is False and "error" not in probe,
           "whole successful fixed private-import probe, not a git-version string substitute")
    A.need(A.same(probe["request"], request_fact)
           and probe["process"]["pid"] == row["pid"]
           and probe["process"]["cwd"] == str(output / "work/import-directory")
           and probe["python"]["prefix"] == str(output / "work/installed")
           and probe["python"]["executable"] == str(output / "work/installed/bin/python")
           and probe["python"]["implementation"] == "CPython",
           "real request, private Python and exact current child PID")
    A.need(A.same(probe["version"], content["historical_identity"]["version"])
           and probe["version"]["git_version"] == OI["source"]["commit"]
           and probe["version"]["version"] == OI["build_version"]
           and probe["version"]["debug"] is False
           and all(probe["version"][k] is None for k in ("cuda", "hip", "rocm", "xpu")),
           "actual fresh exact31a CPU installed identity agrees with original source build")
    distributions = {}
    for dist in probe["installed_distributions"]:
        name = O.canonical_name(dist["name"])
        A.need(name not in distributions, "one version per fresh installed distribution")
        distributions[name] = dist["version"]
    expected_versions = dict(content["dependencies"]["runtime_versions"], torch=OI["build_version"])
    A.need(A.same(distributions, expected_versions),
           "fresh installed distribution inventory equals complete frozen runtime closure and Torch")
    installed = O.installed_wheel_files(wheel, output / "work/installed")
    saved_installed = A.decode(custody.read(output / "installed-files.json"))
    A.need(A.same(installed, saved_installed), "every complete installed Torch wheel member and nine fields")
    for fact in installed["files"].values():
        A.need(A.same(custody.fact(fact["path"], limit=O.FILE_LIMIT), fact),
               "all newly installed payload files remain complete and stable")
    for item in installed["installer_rewritten"]:
        fact = item["installed"]
        A.need(A.same(custody.fact(fact["path"], limit=O.FILE_LIMIT), fact),
               "complete pip-written RECORD remains separately retained")
    private_origins = O.read_private_import_origins(
        probe, installed, output / "work/installed", OI["private_import_origins"])
    for fact in probe["files"].values():
        A.need(A.same(custody.fact(fact["path"], limit=O.FILE_LIMIT), fact),
               "all original-probe imported files match current installed physical facts")
    expected_stdout = dict(status=probe["status"], actual_Torch_executed=True, report=A.identity(probe_raw))
    A.need(A.same(A.decode(custody.read(row["stdout"]["path"], row["stdout"], 2 << 20)), expected_stdout),
           "entire stopped actual identity stdout")
    custody.stable()
    return dict(environment=str(output / "work/installed"),
                python=str(output / "work/installed/bin/python"),
                import_directory=str(output / "work/import-directory"),
                identity=probe, installed_wheel_members=installed,
                private_import_origins=private_origins,
                runtime_install=runtime_report, source_install=source_report,
                request=request, request_fact=request_fact,
                actual_fresh_Torch_import=True, actual_HIA=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)


def run(repository, input_path, input_sha256, origin_path, origin_sha256,
        producer_checkout, artifact_root, artifact_archive, output):
    A, custody, I, O, OI, modules, root, input_fact = bootstrap(repository, input_path, input_sha256)
    checkout, artifact, archive, output = roots(A, root, producer_checkout, artifact_root, artifact_archive, output)
    job = A.consumer_context(root, output, I, "run")
    output.mkdir()
    (output / "work").mkdir()
    environment = A.clean_environment(output)
    A.need(A.same(environment, current_environment(output)), "exact new private offline process environment")
    supervisor = O.Supervisor(output, time.monotonic() + I["budgets"]["run"], environment)
    report = dict(schema=SCHEMA, status="FAIL_PORTABLE_EXACT31A_CPU_ORACLE_INSTALLATION",
                  input=A.simple(input_fact), consumer_context=job, producer_context=None,
                  repository=str(root), output=str(output), producer_checkout=str(checkout),
                  artifact_root=str(artifact), artifact_archive=str(archive),
                  origin_path=str(A.plain(origin_path)), origin_sha256=origin_sha256,
                  actual_CPU_compilation=False, actual_Torch_executed=False, actual_HIA=False,
                  exact_source_oracle_qualification=False, portable_installed_oracle_qualification=False,
                  native_numeric_qualification=False, full_PyTorch_qualification=False,
                  original_producer_modified=False, original_context_invoked=False,
                  historical_inodes_recreated=False)
    roles = {}
    def invoke(role, argv, cwd, seconds, env=None):
        A.need(role not in roles, "unique actual consumer role")
        roles[role] = len(supervisor.records)
        return supervisor.command(argv, cwd, seconds, env)
    try:
        origin, origin_fact, origin_raw = read_origin(A, custody, origin_path, origin_sha256)
        report["producer_context"] = origin["producer"]["context10"]
        report["origin"] = origin_fact
        with (output / "origin.json").open("xb") as handle:
            handle.write(origin_raw)
        custody.fact(output / "origin.json", A.identity(origin_raw), 64 << 20)
        report["initial_resources"] = O.resources(output)
        supervisor.start_stage("producer-checkout", I["budgets"]["checkout"])
        head = invoke("consumer-head", ["/usr/bin/git", "rev-parse", "HEAD"], root, 60)
        A.need(head == (job["GITHUB_SHA"] + "\n").encode(), "actual consumer source commit")
        descriptors = A.checkout_spec(OI, I["producer"]["input"], I["producer"]["workflow"])
        proof = A.collect_checkout(supervisor, checkout, origin["producer"]["context10"]["GITHUB_SHA"], descriptors)
        proof["consumer_output"] = str(output)
        report["checkout_proof"] = A.save(output / "producer-checkout-proof.json", proof)
        supervisor.start_stage("complete-export-before", I["budgets"]["export_read"])
        with A.deadline(I["budgets"]["export_read"], "complete original export before fresh installation"):
            before = verify_export(A, O, OI, I, modules, custody, checkout, artifact, archive,
                                   origin, proof, supervisor.records)
            before_fact = A.save(output / "export-before.json", before)
        supervisor.check()
        content = before["content"]
        report["original_export_before"] = before_fact
        wheel = content["built_wheel"]["file"]
        with (output / "source-wheel.lock").open("xb") as handle:
            handle.write(("torch @ " + Path(wheel["path"]).as_uri()
                          + " --hash=sha256:" + wheel["sha256"] + "\n").encode())
        supervisor.start_stage("fresh-offline-installation", I["budgets"]["install"])
        for role, argv, seconds in install_commands(OI, output, artifact, origin, content):
            invoke(role, argv, output, seconds)
        (output / "work/import-directory").mkdir()
        request = identity_request(OI, output, artifact, origin, origin_fact, content, job)
        request_fact = A.save(output / "identity-request.json", request)
        supervisor.start_stage("installed-cpu-identity", I["budgets"]["identity"])
        report["actual_Torch_executed"] = None
        invoke("installed-identity", identity_command(OI, root, output, request_fact),
               output / "work/import-directory", I["budgets"]["identity"], identity_environment(output))
        probe = A.decode(custody.read(output / "identity.json"))
        A.need(probe["status"] == "PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY"
               and probe["actual_Torch_executed"] is True, "complete fresh original-probe success")
        report["actual_Torch_executed"] = True
        installed = O.installed_wheel_files(content["built_wheel"], output / "work/installed")
        A.save(output / "installed-files.json", installed)
        process_readback(A, custody, supervisor.records, True)
        fresh = validate_installation(A, O, OI, modules, custody, root, output, artifact,
                                      origin, origin_fact, content, job, supervisor.records, roles, proof)
        report["fresh_installation"] = A.save(output / "fresh-installation.json", fresh)
        supervisor.check()
        supervisor.start_stage("complete-export-after", I["budgets"]["export_read"])
        with A.deadline(I["budgets"]["export_read"], "complete original export after fresh installation"):
            after = verify_export(A, O, OI, I, modules, custody, checkout, artifact, archive,
                                  origin, proof, supervisor.records)
            A.need(A.same(before, after), "every complete original artifact and Git proof unchanged after installation")
            report["original_export_after"] = A.save(output / "export-after.json", after)
        supervisor.check()
        custody.stable()
        report.update(status=PASS, source=content["source"], complete_built_wheel=content["built_wheel"]["file"],
                      fresh_environment=fresh["environment"], fresh_python=fresh["python"],
                      exact_source_oracle_qualification=True, portable_installed_oracle_qualification=True)
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc(), stage=supervisor.stage)
        A.save(output / "FAILURE.json", report["error"])
    finally:
        report["critical_processes"] = roles
        report["processes"] = supervisor.records
        report["fixed_inputs"] = {p["path"]: custody.facts[str(root / p["path"])] for p in I["files"]}
        try:
            report["final_resources"] = O.resources(output)
            report["retained_files"] = retained(A, custody, output)
            custody.stable()
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_PORTABLE_SOURCE_COMPLETE_RETENTION"
        if report["status"] != PASS:
            report["exact_source_oracle_qualification"] = False
            report["portable_installed_oracle_qualification"] = False
        A.save(output / "REPORT.json", report)
    return report

def read_installation(repository, input_path, input_sha256, origin_path, origin_sha256,
                      producer_checkout, artifact_root, artifact_archive, output):
    A, custody, I, O, OI, modules, root, input_fact = bootstrap(repository, input_path, input_sha256)
    checkout, artifact, archive, output = roots(A, root, producer_checkout, artifact_root, artifact_archive, output)
    job = A.consumer_context(root, output, I, "read")
    raw = custody.read(output / "REPORT.json")
    report = A.decode(raw)
    report_fact = custody.facts[str(output / "REPORT.json")]
    A.need(report["schema"] == SCHEMA and A.same(report["input"], A.simple(input_fact))
           and A.same(report["consumer_context"], job)
           and report["repository"] == str(root) and report["output"] == str(output)
           and report["producer_checkout"] == str(checkout)
           and report["artifact_root"] == str(artifact) and report["artifact_archive"] == str(archive)
           and report["origin_path"] == str(A.plain(origin_path))
           and report["origin_sha256"] == origin_sha256,
           "entire current installation report belongs to real consumer and supplied sources")
    A.need(set(report["fixed_inputs"]) == {p["path"] for p in I["files"]},
           "complete fixed consumer runtime input history")
    for pin in I["files"]:
        A.need(A.same(report["fixed_inputs"][pin["path"]], custody.facts[str(root / pin["path"])]),
               "all complete consumer program bytes and physical fields unchanged")
    A.need(A.same(retained(A, custody, output), report["retained_files"]),
           "all complete retained output bytes, inventory and physical fields unchanged")
    for index, row in enumerate(report["processes"]):
        A.need(row["receipt"] == str(output / "processes" / ("%04d" % index) / "process.json")
               and row["stdout"]["path"] == str(output / "processes" / ("%04d" % index) / "stdout")
               and row["stderr"]["path"] == str(output / "processes" / ("%04d" % index) / "stderr"),
               "exact current process population and relative output paths")
    complete_processes = process_readback(A, custody, report["processes"], report["status"] == PASS)
    if report["status"] != PASS:
        A.need(report["exact_source_oracle_qualification"] is False
               and report["portable_installed_oracle_qualification"] is False,
               "failed installation retains no oracle authority")
        custody.stable()
        return dict(schema="heptatorch.portable-frozen-source.stopped.v1",
                    status="PASS_COMPLETE_FAILED_PORTABLE_SOURCE_RETENTION",
                    original_report=dict(fact=report_fact, value=report), complete_processes=complete_processes,
                    consumer_context=job, producer_context=report["producer_context"],
                    exact_source_oracle_qualification=False, portable_installed_oracle_qualification=False,
                    actual_Torch_executed=report["actual_Torch_executed"],
                    actual_Torch_reexecuted=False, actual_HIA=False,
                    native_numeric_qualification=False, full_PyTorch_qualification=False)
    A.need(report["exact_source_oracle_qualification"] is True
           and report["portable_installed_oracle_qualification"] is True
           and report["actual_Torch_executed"] is True and report["actual_CPU_compilation"] is False
           and report["actual_HIA"] is False and report["native_numeric_qualification"] is False
           and report["full_PyTorch_qualification"] is False
           and report["original_producer_modified"] is False
           and report["original_context_invoked"] is False and report["historical_inodes_recreated"] is False
           and "error" not in report and "retention_error" not in report,
           "only full exact-source portable installation success admits a reusable oracle")
    origin, origin_fact, origin_raw = read_origin(A, custody, origin_path, origin_sha256)
    A.need(A.same(origin_fact, report["origin"])
           and custody.read(output / "origin.json", limit=64 << 20) == origin_raw
           and A.same(origin["producer"]["context10"], report["producer_context"]),
           "entire fixed origin and distinct producer context unchanged")
    proof_raw = custody.read(output / "producer-checkout-proof.json", report["checkout_proof"])
    proof = A.decode(proof_raw)
    A.need(proof["consumer_output"] == str(output), "whole current Git-proof output scope")
    with A.deadline(I["budgets"]["export_read"], "stopped complete original source artifact"):
        exported = verify_export(A, O, OI, I, modules, custody, checkout, artifact, archive,
                                 origin, proof, report["processes"])
    for name, key in (("export-before.json", "original_export_before"),
                      ("export-after.json", "original_export_after")):
        original = A.decode(custody.read(output / name, report[key]))
        A.need(A.same(exported, original), "entire source evidence before/after and stopped recomputation")
    content = exported["content"]
    fresh = validate_installation(A, O, OI, modules, custody, root, output, artifact,
                                  origin, origin_fact, content, job,
                                  report["processes"], report["critical_processes"], proof)
    A.need(A.same(fresh, A.decode(custody.read(output / "fresh-installation.json", report["fresh_installation"])))
           and A.same(content["source"], report["source"])
           and A.same(content["built_wheel"]["file"], report["complete_built_wheel"])
           and fresh["environment"] == report["fresh_environment"]
           and fresh["python"] == report["fresh_python"], "entire fresh installation and fixed source binding")
    custody.stable()
    return dict(schema="heptatorch.portable-frozen-source.stopped.v1", status=READ_PASS,
                original_report=dict(fact=report_fact, value=report),
                consumer_context=job, producer_context=report["producer_context"],
                complete_origin=origin_fact, complete_source=content["source"],
                complete_built_wheel=content["built_wheel"]["file"],
                producer_checkout=exported["producer_checkout"],
                complete_original_export=report["original_export_after"],
                fresh_installation=dict(fact=report["fresh_installation"], value=fresh),
                complete_processes=complete_processes,
                actual_Torch_executed=True, actual_Torch_reexecuted=False, actual_CPU_compilation=False,
                exact_source_oracle_qualification=True, portable_installed_oracle_qualification=True,
                historical_inodes_recreated=False, actual_HIA=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "origin", "origin-sha256",
                 "producer-checkout", "artifact-root", "artifact-archive", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--read-output")
    args = parser.parse_args()
    arguments = (args.repository, args.input, args.input_sha256, args.origin, args.origin_sha256,
                 args.producer_checkout, args.artifact_root, args.artifact_archive, args.output)
    A, _, I, _, _, _, _, _ = bootstrap(args.repository, args.input, args.input_sha256)
    try:
        if args.mode == "run":
            A.need(args.read_output is None, "run keeps its complete report in the fresh output")
            with A.deadline(I["budgets"]["run"], "portable source installation"):
                result = run(*arguments)
            code = 0 if result["status"] == PASS else 1
            print(json.dumps(dict(status=result["status"],
                                  actual_Torch_executed=result["actual_Torch_executed"],
                                  exact_source_oracle_qualification=result["exact_source_oracle_qualification"],
                                  portable_installed_oracle_qualification=result["portable_installed_oracle_qualification"],
                                  report=A.identity((Path(args.output) / "REPORT.json").read_bytes())),
                             sort_keys=True))
            return code
        A.need(args.read_output is not None, "independent full readback output is required")
        target = A.plain(args.read_output)
        for root in map(A.plain, (args.output, args.repository, args.producer_checkout, args.artifact_root)):
            A.need(not target.is_relative_to(root), "readback output is separate from every verified file tree")
        with A.deadline(I["budgets"]["read"], "portable source complete stopped read"):
            result = read_installation(*arguments)
            fact = A.save(target, result)
        print(json.dumps(dict(status=result["status"],
                              exact_source_oracle_qualification=result["exact_source_oracle_qualification"],
                              portable_installed_oracle_qualification=result["portable_installed_oracle_qualification"],
                              complete_readback=A.simple(fact)), sort_keys=True))
        return 0
    except BaseException as error:
        failure = dict(schema="heptatorch.portable-frozen-source.entry-failure.v1",
                       status="FAIL_PORTABLE_SOURCE_ENTRY", error=dict(type=type(error).__name__,
                           message=str(error), traceback=traceback.format_exc()),
                       exact_source_oracle_qualification=False, portable_installed_oracle_qualification=False,
                       actual_HIA=False, native_numeric_qualification=False, full_PyTorch_qualification=False)
        if args.mode == "read" and args.read_output is not None:
            target = A.plain(args.read_output)
            if not target.exists():
                A.save(target, failure)
        print(json.dumps(failure, sort_keys=True))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
