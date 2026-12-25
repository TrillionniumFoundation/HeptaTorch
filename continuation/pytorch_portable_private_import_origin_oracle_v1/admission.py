#!/usr/bin/env python3
"""Read original canonical CPU artifact admission facts without its old context.

This module never launches Git, imports Torch, installs a wheel, rewrites an
original, or calls O.bind/O.context/O.read_complete. The caller must separately
verify the authenticated artifact archive and the supervised original-commit
Git/tree proof. Admission alone grants no portable oracle qualification.
"""
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat

ORIGIN_SCHEMA = "heptatorch.portable-frozen-pytorch-source.origin.v1"
SCHEMA = "heptatorch.portable-frozen-pytorch-source.admission.v1"
INPUT = dict(
    path="continuation/pytorch_private_import_origin_oracle_v1/input.json",
    blob_sha="411ce82094d1bba20a6b6cadcca00aa598fc5cc4",
    bytes=27713,
    sha256="541a59c5df349666d6ecda3604ced1c7b08c85dea5a746059af9f81dc77a834a")
WORKFLOW = dict(
    path=".github/workflows/hia-pytorch-frozen-source-cpu-private-imports.yml",
    blob_sha="3426c2e1e24481145d4a9393c987373620e2c9d1",
    bytes=10700,
    sha256="aa80d6e21ed392354c1bfe9e58fd173b4169fe96b373450ac8f7c67b6543453d")
CONTEXT = ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
           "GITHUB_JOB", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
           "GITHUB_ACTOR", "GITHUB_EVENT_NAME", "GITHUB_SERVER_URL")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
REPORT_LIMIT = 512 << 20
ARCHIVE_LIMIT = 16 << 30
SKIPPED = ("REPORT.json", "READBACK.json", "READBACK-FAILURE.json", "console-index.json")

def _need(value, message):
    if not value:
        raise ValueError(message)

def _same(left, right):
    return json.dumps(left, sort_keys=True, ensure_ascii=True, allow_nan=False) == json.dumps(
        right, sort_keys=True, ensure_ascii=True, allow_nan=False)

def _decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            _need(key not in result, "unique complete JSON object keys")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("finite complete JSON values: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def _relative(value):
    _need(type(value) is str and value and "\\" not in value and "\0" not in value,
          "canonical nonempty relative artifact path")
    path = PurePosixPath(value)
    _need(not path.is_absolute() and str(path) == value
          and all(part not in ("", ".", "..") for part in path.parts),
          "exact relative path spelling")
    return path

def _historical_absolute(value):
    _need(type(value) is str and value.startswith("/") and "\\" not in value
          and "\0" not in value, "original absolute Linux path")
    path = PurePosixPath(value)
    _need(str(path) == value and all(part not in (".", "..") for part in path.parts),
          "canonical historical path spelling")
    return path

def _physical(path):
    _need(isinstance(path, Path), "Path argument for physical inputs")
    path = path.absolute()
    _need(path.resolve(strict=True) == path, "physical canonical input path")
    current = path
    while True:
        _need(not current.is_symlink(), "physical input path components")
        if current.parent == current:
            break
        current = current.parent
    return path

def _three(value):
    _need(type(value) is dict, "complete identity object")
    _need(type(value.get("bytes")) is int and value["bytes"] >= 0,
          "exact integer complete byte count")
    _need(type(value.get("blob_sha")) is str
          and re.fullmatch(r"[0-9a-f]{40}", value["blob_sha"]) is not None,
          "full Git blob identity")
    _need(type(value.get("sha256")) is str
          and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None,
          "full SHA256 identity")
    return {key: value[key] for key in ("blob_sha", "bytes", "sha256")}

def _historical_fact(value, expected_path):
    pin = _three(value)
    _need(set(value) == {"path", "blob_sha", "bytes", "sha256", "stat"},
          "complete original file fact shape")
    _need(value["path"] == str(expected_path), "exact original physical path")
    fields = value["stat"]
    _need(type(fields) is dict and set(fields) == set(FIELDS)
          and all(type(fields[key]) is int for key in FIELDS),
          "all nine original physical fields with exact integer types")
    _need(stat.S_ISREG(fields["st_mode"]) and fields["st_size"] == pin["bytes"],
          "original complete regular file size")
    return pin

def _current_fact(custody, path, expected, limit):
    fact = custody.fact(_physical(path), expected=_three(expected), limit=limit)
    _need(_same(_three(fact), _three(expected)), "complete relocated content identity")
    _historical_fact(fact, path)
    return fact

def _read(custody, path, expected, limit):
    raw = custody.read(_physical(path), expected=_three(expected), limit=limit)
    _need(type(raw) is bytes, "whole input bytes")
    return raw

def _tree_files(root):
    paths = []
    for directory, directories, files in os.walk(root, followlinks=False):
        directory = Path(directory)
        for name in directories:
            path = directory / name
            _need(not path.is_symlink() and stat.S_ISDIR(path.lstat().st_mode),
                  "physical artifact directory")
        for name in files:
            path = directory / name
            _need(not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode),
                  "complete regular artifact member")
            paths.append(path.relative_to(root).as_posix())
    return sorted(paths)

def _manifest(custody, root, rows):
    _need(type(rows) is list and rows, "complete externally bound artifact manifest")
    by_path, current = {}, []
    for row in rows:
        _need(type(row) is dict and set(row) == {"path", "blob_sha", "bytes", "sha256"},
              "complete artifact member descriptor")
        relative = str(_relative(row["path"]))
        _need(relative not in by_path, "unique artifact member")
        _need(_three(row)["bytes"] <= ARCHIVE_LIMIT, "original complete retained-file bound")
        fact = _current_fact(custody, root / relative, row, ARCHIVE_LIMIT)
        by_path[relative] = dict(expected=row, fact=fact)
        current.append(dict(relative=relative, fact=fact))
    _need(_tree_files(root) == sorted(by_path), "exact full artifact file roster")
    return by_path, current

def _processes(rows, original_directory, original_member, member_json):
    _need(type(rows) is list and rows, "complete original supervised process array")
    retained = []
    for index, row in enumerate(rows):
        _need(type(row) is dict and row.get("schema") == "heptatorch.frozen-pytorch-source.process.v1",
              "original process schema")
        directory = original_directory / "processes" / ("%04d" % index)
        _need(row.get("receipt") == str(directory / "process.json"),
              "exact original process sequence and receipt path")
        receipt = original_member(directory / "process.json")
        _need(_same(member_json(receipt["relative"], 2 << 20), row),
              "entire original process receipt equals original parent report")
        _need(row.get("spawned") is True and row.get("fully_waited") is True
              and type(row.get("pid")) is int and row["pid"] > 0
              and type(row.get("returncode")) is int and row["returncode"] == 0,
              "original successful child was spawned and fully waited")
        for key in ("timed_out", "stream_limit_exceeded", "process_group_cleanup"):
            _need(row.get(key) is False, "original complete process success: " + key)
        _need("error" not in row, "original successful process contains no saved error")
        _need(type(row.get("timeout_seconds")) is int and row["timeout_seconds"] > 0,
              "original integer command deadline")
        elapsed = row.get("elapsed_seconds")
        _need(type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0,
              "complete finite original elapsed time")
        _need(type(row.get("argv")) is list and row["argv"]
              and all(type(item) is str for item in row["argv"]),
              "complete original argv")
        _historical_absolute(row["cwd"])
        _need(type(row.get("environment")) is dict
              and all(type(k) is str and type(v) is str for k, v in row["environment"].items()),
              "complete original string environment")
        streams = {}
        for name in ("stdout", "stderr"):
            item = original_member(directory / name)
            pin = _historical_fact(row[name], directory / name)
            _need(_same(pin, _three(item["expected"])), "whole original " + name + " identity")
            streams[name] = item["fact"]
        retained.append(dict(receipt=receipt["fact"], streams=streams))
    return retained

def admit_original(A, O, OI, producer_checkout, artifact_root, expected_origin, custody):
    """Admit retained originals; caller must also verify archive and Git proof.

    A supplies need/same/identity. Custody supplies read/fact/stable with exact
    expected identities and full streaming facts. O is fixed d64984, OI fixed
    411ce8. No original job environment is installed in this process.
    """
    root = _physical(artifact_root)
    checkout = _physical(producer_checkout)
    _need(root.is_dir() and checkout.is_dir() and root != checkout
          and not root.is_relative_to(checkout) and not checkout.is_relative_to(root),
          "independent physical artifact and original producer checkout directories")
    _need(type(expected_origin) is dict and expected_origin.get("schema") == ORIGIN_SCHEMA,
          "explicit externally bound portable origin")
    origin = expected_origin
    producer, artifact, layout = origin["producer"], origin["artifact"], origin["layout"]
    _need(type(producer) is dict and type(artifact) is dict and type(layout) is dict,
          "separate producer, artifact and relative layout records")
    context = producer["context10"]
    _need(type(context) is dict and set(context) == set(CONTEXT)
          and all(type(context[name]) is str and context[name] for name in CONTEXT),
          "all ten complete historical producer context fields")
    _need(context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
          and context["GITHUB_JOB"] == "frozen-pytorch-cpu-canonical"
          and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
          "exact original repository, canonical CPU job and designated branch")
    _need(re.fullmatch(r"[0-9a-f]{40}", context["GITHUB_SHA"]) is not None
          and context["GITHUB_EVENT_NAME"] in ("push", "workflow_dispatch"),
          "original actual commit and supported event")
    for key in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"):
        _need(re.fullmatch(r"[1-9][0-9]*", context[key]) is not None,
              "original actual positive run and attempt")
    repository = _historical_absolute(producer["repository_root"])
    output = _historical_absolute(producer["output_root"])
    transport = _historical_absolute(producer["transport_root"])
    basename = ("heptatorch-frozen-pytorch-cpu-canonical-" + context["GITHUB_RUN_ID"]
                + "-" + context["GITHUB_RUN_ATTEMPT"])
    _need(output.name == basename and transport == output.parent / (basename + "-transport"),
          "original exact run/attempt scope and sibling transport")
    output_rel, transport_rel = _relative(layout["output"]), _relative(layout["transport"])
    _need(output_rel.name == output.name and transport_rel.name == transport.name
          and output_rel.parent == transport_rel.parent,
          "explicit artifact layout preserves both original sibling basenames")
    _need(type(artifact["id"]) is int and artifact["id"] > 0
          and artifact["name"] == ("frozen-pytorch-cpu-private-imports-" + context["GITHUB_RUN_ID"]
                                   + "-" + context["GITHUB_RUN_ATTEMPT"])
          and type(artifact["archive_sha256"]) is str
          and re.fullmatch(r"[0-9a-f]{64}", artifact["archive_sha256"]) is not None,
          "fixed original artifact id/name and full archive digest")

    input_raw = _read(custody, checkout / INPUT["path"], INPUT, 8 << 20)
    fixed_input = _decode(input_raw)
    _need(_same(A.identity(input_raw), _three(INPUT)) and _same(fixed_input, OI),
          "complete original input three identities and entire OI value")
    _need(OI["schema"] == "heptatorch.frozen-pytorch-source.input.v1"
          and OI["file_count"] == 25 and OI["python_files"] == 9
          and OI["file_bytes"] == 2984626, "fixed original25/9/2984626 input census")
    _need(OI["source"]["commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
          and OI["source"]["tree"] == "156b7013e253ac50abaa4de8a4d2e6dd7acbbb56"
          and OI["build_version"] == "2.15.0+cpu.frozen31a77fc9",
          "exact original frozen source identity and distinct build version")
    _need(O.SCHEMA == "heptatorch.frozen-pytorch-source.build.v1"
          and O.PASS == "PASS_EXACT_FROZEN_SOURCE_CPU_BUILD_AND_IDENTITY_ONLY",
          "fixed original producer report interface")
    fixed_files = {}
    for descriptor in OI["files"]:
        name = str(_relative(descriptor["path"]))
        _need(name not in fixed_files, "unique fixed original input path")
        fixed_files[name] = _current_fact(custody, checkout / name, descriptor, 8 << 20)
    _need(len(fixed_files) == 25
          and sum(fact["bytes"] for fact in fixed_files.values()) == 2984626
          and sum(name.endswith(".py") for name in fixed_files) == 9,
          "all fixed producer inputs read in full")
    workflow_raw = _read(custody, checkout / WORKFLOW["path"], WORKFLOW, 8 << 20)
    workflow = _decode(workflow_raw)
    _need(workflow["name"] == context["GITHUB_WORKFLOW"]
          and workflow["jobs"]["frozen-pytorch-cpu-canonical"]["timeout-minutes"] == 360,
          "complete fixed original workflow and historical workflow name")
    _need(_same(_three(fixed_files[OI["programs"]["build"]["path"]]),
                _three(OI["programs"]["build"])), "whole original producer source")
    _read(custody, Path(O.__file__).absolute(), OI["programs"]["build"], 8 << 20)

    members, manifest = _manifest(custody, root, origin["members"])
    def member_json(relative, limit=REPORT_LIMIT):
        relative = str(_relative(relative))
        _need(relative in members, "required original JSON is in complete artifact manifest")
        row = members[relative]
        return _decode(_read(custody, root / relative, row["expected"], limit))
    def original_member(path):
        path = _historical_absolute(str(path))
        if path.is_relative_to(output):
            relative = str(output_rel / path.relative_to(output))
        elif path.is_relative_to(transport):
            relative = str(transport_rel / path.relative_to(transport))
        else:
            raise ValueError("original retained path belongs to neither producer domain")
        _need(relative in members, "every original retained path is present in artifact")
        return dict(relative=relative, **members[relative])
    required_reports = dict(build=str(output_rel / "REPORT.json"),
                            readback=str(output_rel / "READBACK.json"),
                            run_parent=str(transport_rel / "run/parent-report.json"),
                            read_parent=str(transport_rel / "read/parent-report.json"))
    _need(type(origin["reports"]) is dict and set(origin["reports"]) == set(required_reports),
          "all four externally bound original report roles")
    values = {}
    for role, relative in required_reports.items():
        _need(origin["reports"][role]["path"] == relative
              and relative in members
              and _same(origin["reports"][role], members[relative]["expected"]),
              "exact complete report member for " + role)
        values[role] = member_json(relative)
    report, readback = values["build"], values["readback"]

    _need(report["schema"] == O.SCHEMA and report["status"] == O.PASS
          and _same(report["input"], _three(INPUT)),
          "only complete successful original build admits an oracle")
    _need(_same(report["context"], context)
          and report["repository"] == str(repository) and report["output"] == str(output),
          "complete original report belongs to externally bound producer domain")
    _need(_same(report["source_contract"], OI["source"])
          and report["build_version"] == OI["build_version"],
          "entire fixed original source contract")
    for key in ("actual_CPU_compilation", "actual_Torch_executed",
                "exact_source_oracle_qualification", "original_oracle_unchanged"):
        _need(report.get(key) is True, "original build success flag: " + key)
    for key in ("actual_HIA", "native_numeric_qualification", "full_PyTorch_qualification",
                "source_commits_equated", "cross_run_binary_reproducibility_claimed",
                "hermetic_build_claimed"):
        _need(report.get(key) is False, "original limited qualification flag: " + key)
    _need("error" not in report and "build_record_retention_error" not in report,
          "no original build or retention failure is admitted")
    _need(type(report["fixed_inputs"]) is dict and set(report["fixed_inputs"]) == set(fixed_files),
          "complete original25 fixed-input history")
    for name, fact in fixed_files.items():
        old = report["fixed_inputs"][name]
        _historical_fact(old, repository / name)
        _need(_same(_three(old), _three(fact)), "all original and recovered program bytes agree")
    _need(readback["schema"] == "heptatorch.frozen-pytorch-source.stopped.v1"
          and readback["status"] == "PASS_COMPLETE_EXACT_FROZEN_CPU_SOURCE_BUILD_READBACK",
          "failed-build retention or incomplete reader never qualifies")
    _need(readback["exact_source_oracle_qualification"] is True
          and readback["actual_Torch_executed"] is True
          and readback["actual_HIA"] is False
          and readback["native_numeric_qualification"] is False
          and readback["full_PyTorch_qualification"] is False,
          "exact original source identity-only readback scope")
    _need("original_error" not in readback and "error" not in readback
          and _same(readback["original_report"]["value"], report),
          "entire successful original report preserved in readback")
    old_report = readback["original_report"]["fact"]
    _historical_fact(old_report, output / "REPORT.json")
    _need(_same(_three(old_report), _three(origin["reports"]["build"])),
          "full original build report identity, not just parsed status")
    retained_rows = report["retained_files"]
    _need(type(retained_rows) is list, "complete original retained-file roster")
    retained, retained_names = [], []
    for row in retained_rows:
        _need(type(row) is dict and set(row) == {"relative", "fact"}, "original retained descriptor")
        rel = _relative(row["relative"])
        _need(rel.parts[0] != "work" and str(rel) not in SKIPPED,
              "original retained roster excludes only its original omitted domains")
        item = original_member(output / rel)
        old = row["fact"]
        _historical_fact(old, output / rel)
        _need(_same(_three(old), _three(item["expected"])),
              "complete retained original equals relocated complete content")
        retained_names.append(str(rel))
        retained.append(dict(relative=str(rel), artifact_relative=item["relative"], fact=item["fact"]))
    _need(retained_names == sorted(set(retained_names)), "unique sorted original retained roster")
    observed = []
    for name in members:
        rel = PurePosixPath(name)
        if rel.is_relative_to(output_rel):
            local = rel.relative_to(output_rel)
            _need(local.parts and local.parts[0] != "work",
                  "artifact must not silently include omitted live work state")
            if str(local) not in SKIPPED:
                observed.append(str(local))
    _need(sorted(observed) == retained_names, "exact complete retained source-output population")
    _need(str(output_rel / "READBACK-FAILURE.json") not in members
          and "FAILURE.json" not in retained_names,
          "no failed original build/readback is relabeled as successful")

    processes = _processes(report["processes"], output, original_member, member_json)
    _need(type(readback["complete_process_count"]) is int
          and readback["complete_process_count"] == len(processes),
          "complete original process count")
    critical = report["critical_processes"]
    _need(type(critical) is dict and len(set(critical.values())) == len(critical)
          and all(type(index) is int and 0 <= index < len(processes) for index in critical.values()),
          "complete distinct original critical process indices")
    for role in ("git-fetch", "submodule-checkout", "cpu-build", "offline-source-wheel", "installed-identity"):
        _need(role in critical, "original critical successful phase retained: " + role)
    fetch = report["processes"][critical["git-fetch"]]
    _need(fetch["argv"] == ["/usr/bin/git", "fetch", "--depth=1", "--no-tags", "origin",
                            OI["source"]["commit"]], "exact frozen upstream fetch command")
    build = report["processes"][critical["cpu-build"]]
    _need(build["argv"] == [str(output / "work/build-environment/bin/python"), "-I", "-m", "build",
                            "--wheel", "--no-isolation", "--outdir", str(output / "wheels"),
                            str(output / "work/source")]
          and build["cwd"] == str(output / "work/source")
          and build["timeout_seconds"] == OI["budgets"]["build_seconds"]
          and _same(build["environment"], report["build_environment"]),
          "complete original actual CPU build command and unchanged budget")
    before = member_json(str(output_rel / "source-before.json"))
    after = member_json(str(output_rel / "source-after.json"))
    _need(_same(O.semantic_source(before), O.semantic_source(after)),
          "whole historical before/after canonical source semantics")
    summary = dict(commit=after["root_commit"], tree=after["root_tree"],
                   repositories=after["repository_count"], files=after["complete_file_count"],
                   bytes=after["complete_file_bytes"])
    _need(_same(readback["source"], summary)
          and summary["commit"] == OI["source"]["commit"]
          and summary["tree"] == OI["source"]["tree"]
          and summary["commit"] == report["complete_source_commit"]
          and summary["tree"] == report["complete_source_tree"]
          and summary["repositories"] == report["complete_recursive_repositories"]
          and summary["files"] == report["complete_source_files"],
          "complete original source summary and fixed commit/tree")
    _need(_same(readback["archive"], dict(complete_members=summary["files"],
                                        complete_bytes=summary["bytes"])),
          "original complete canonical archive summary")
    source_archive = original_member(output / "source-tracked-complete.tar.gz")
    _historical_fact(report["source_archive"], output / "source-tracked-complete.tar.gz")
    _need(_same(_three(report["source_archive"]), _three(source_archive["expected"])),
          "entire original canonical source archive retained")
    _need(_same(readback["complete_built_wheel"], report["built_wheel"])
          and _same(readback["identity"], report["installed_identity"]),
          "complete original wheel and installed identity agree across original reports")
    wheel_path = _historical_absolute(report["built_wheel"]["path"])
    _need(wheel_path.parent == output / "wheels" and wheel_path.suffix == ".whl",
          "actual original built wheel belongs to its exact wheel directory")
    wheel_member = original_member(wheel_path)
    _historical_fact(report["built_wheel"], wheel_path)
    _need(_same(_three(report["built_wheel"]), _three(wheel_member["expected"])),
          "actual whole built wheel content in complete artifact")
    wheel_names = [name for name in members
                   if PurePosixPath(name).is_relative_to(output_rel / "wheels")]
    _need(wheel_names == [wheel_member["relative"]], "one original complete built wheel")
    _need(readback["identity"]["git_version"] == OI["source"]["commit"]
          and readback["identity"]["version"] == OI["build_version"]
          and readback["identity"]["debug"] is False
          and all(readback["identity"][key] is None for key in ("cuda", "hip", "rocm", "xpu")),
          "original exact frozen CPU identity remains a necessary provenance field")
    installed = member_json(str(output_rel / "installed-files.json"))
    _need(type(readback["installed_members"]) is int
          and readback["installed_members"] == installed["complete_compared_members"],
          "original installed-member comparison count preserved")

    parents = {}
    parent_processes = {}
    for phase, role in (("run", "run_parent"), ("read", "read_parent")):
        parent = values[role]
        seconds = OI["budgets"]["parent_seconds" if phase == "run" else "read_seconds"]
        _need(parent["schema"] == "heptatorch.frozen-pytorch-source.parent.v1"
              and parent["phase"] == phase and parent["status"] == "PASS_COMPLETE_EXACT_SOURCE_PARENT"
              and "error" not in parent
              and _same(parent["context"], context) and _same(parent["input"], _three(INPUT)),
              "complete successful original " + phase + " parent")
        _need(parent["actual_HIA"] is False and parent["native_numeric_qualification"] is False
              and parent["full_PyTorch_qualification"] is False,
              "original parent grants no HIA numerical qualification")
        _need(type(parent["processes"]) is list and len(parent["processes"]) == 1,
              "exactly one original producer child per parent phase")
        phase_directory = transport / phase
        stopped = _processes(parent["processes"], phase_directory, original_member, member_json)
        process = parent["processes"][0]
        argv = ["/usr/bin/python3.12", "-I", "-S", "-B",
                str(repository / OI["programs"]["build"]["path"]), phase,
                "--repository", str(repository), "--input", str(repository / INPUT["path"]),
                "--input-sha256", INPUT["sha256"], "--output", str(output)]
        _need(process["argv"] == argv and process["cwd"] == str(repository)
              and process["stage"] == phase and process["timeout_seconds"] == seconds,
              "exact original parent argv/cwd/stage and unchanged deadline")
        environment = process["environment"]
        expected_keys = set(CONTEXT) | {"GITHUB_WORKSPACE", "RUNNER_TEMP", "HOME", "PATH",
                                       "LANG", "LC_ALL", "PYTHONNOUSERSITE",
                                       "PYTHONDONTWRITEBYTECODE"}
        _need(set(environment) == expected_keys
              and {key: environment[key] for key in CONTEXT} == context
              and environment["GITHUB_WORKSPACE"] == str(repository)
              and environment["RUNNER_TEMP"] == str(output.parent)
              and environment["PATH"] == "/usr/bin:/bin"
              and environment["LANG"] == "C.UTF-8" and environment["LC_ALL"] == "C.UTF-8"
              and environment["PYTHONNOUSERSITE"] == "1"
              and environment["PYTHONDONTWRITEBYTECODE"] == "1",
              "entire original parent environment is historical evidence, not current environment")
        _historical_absolute(environment["HOME"])
        child_stdout = member_json(original_member(
            phase_directory / "processes/0000/stdout")["relative"], 2 << 20)
        if phase == "run":
            expected_stdout = dict(schema=O.SCHEMA, status=O.PASS,
                                   actual_CPU_compilation=True, actual_Torch_executed=True,
                                   report=_three(origin["reports"]["build"]))
        else:
            expected_stdout = dict(status=readback["status"],
                                   original_report=_three(origin["reports"]["build"]),
                                   exact_source_oracle_qualification=True)
        _need(_same(child_stdout, expected_stdout), "whole original producer child stdout")
        driver_stdout = member_json(str(transport_rel / ("driver-" + phase + ".stdout")), 2 << 20)
        _need(_same(driver_stdout, dict(status=parent["status"], phase=phase,
                                      process_count=1, output=str(phase_directory))),
              "whole original driver stdout")
        exit_name = str(transport_rel / ("driver-" + phase + ".exit"))
        _need(exit_name in members and _read(custody, root / exit_name,
              members[exit_name]["expected"], 1 << 20) == b"0\n",
              "complete original shell exit record")
        parents[phase] = parent
        parent_processes[phase] = stopped

    probe = member_json(str(output_rel / "identity.json"))
    request = member_json(str(output_rel / "identity-request.json"), 1 << 20)
    request_member = original_member(output / "identity-request.json")
    _historical_fact(probe["request"], output / "identity-request.json")
    historical_retained = {row["relative"]: row["fact"] for row in retained_rows}
    _need(_same(probe["request"], historical_retained["identity-request.json"])
          and _same(_three(probe["request"]), _three(request_member["expected"])),
          "whole original identity request and its historical physical facts")
    _need(probe["status"] == "PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY"
          and probe["actual_Torch_executed"] is True
          and _same(probe["version"], readback["identity"]),
          "complete original installed identity report")
    identity_process = report["processes"][critical["installed-identity"]]
    _need(type(probe["process"]["pid"]) is int
          and probe["process"]["pid"] == identity_process["pid"],
          "original identity report belongs to exact fully stopped child")
    _need(request["schema"] == "heptatorch.frozen-pytorch-source.identity-request.v1"
          and _same(request["context"], context)
          and request["source_commit"] == OI["source"]["commit"]
          and request["build_version"] == OI["build_version"]
          and _same(request["wheel"], report["built_wheel"])
          and request["environment"] == str(output / "work/installed")
          and request["source"] == str(output / "work/source")
          and request["cwd"] == str(output / "work/import-directory"),
          "entire original source/wheel/job/installation request domain")
    _need(identity_process["argv"] == [
        str(output / "work/installed/bin/python"), "-I", "-B",
        str(repository / OI["programs"]["probe"]["path"]),
        "--request", str(output / "identity-request.json"),
        "--request-sha256", request_member["expected"]["sha256"],
        "--output", str(output / "identity.json")],
        "exact original supervised installed identity command")

    for fact in probe["files"].values():
        location = _historical_absolute(fact["path"])
        site = output / "work/installed/lib/python3.12/site-packages"
        _need(location.is_relative_to(site), "original imported identity file belongs to installed site")
        relative = str(location.relative_to(site))
        _historical_fact(fact, location)
        _need(relative in installed["files"] and _same(fact, installed["files"][relative]),
              "complete original imported identity matches installed-file history")
    _need(_tree_files(root) == sorted(members), "artifact roster unchanged after all original reads")
    custody.stable()
    result = dict(
        schema=SCHEMA,
        status="PASS_COMPLETE_ORIGINAL_CANONICAL_ARTIFACT_ADMISSION_ONLY",
        origin=origin,
        history=dict(
            producer_context=context,
            repository_root=str(repository),
            output_root=str(output),
            transport_root=str(transport),
            readback=readback,
            parent_reports=parents,
            build_report_member=origin["reports"]["build"],
            readback_member=origin["reports"]["readback"],
            fixed_input_members=report["fixed_inputs"]),
        manifest=manifest,
        retained=retained,
        process_readback=dict(build=processes, parents=parent_processes),
        report_facts={role: members[name]["fact"] for role, name in required_reports.items()},
        source_archive=dict(relative=source_archive["relative"], fact=source_archive["fact"]),
        built_wheel=dict(relative=wheel_member["relative"], fact=wheel_member["fact"]),
        producer_checkout=dict(
            path=str(checkout),
            expected_commit=context["GITHUB_SHA"],
            fixed_files=fixed_files,
            input=_current_fact(custody, checkout / INPUT["path"], INPUT, 8 << 20),
            workflow=_current_fact(custody, checkout / WORKFLOW["path"], WORKFLOW, 8 << 20),
            fixed_file_count=25,
            complete_program_input_workflow_paths=27,
            git_commit_tree_verification_required_from_caller=True),
        remaining_required_by_caller=[
            "Authenticate actual producer run/head/attempt and downloaded artifact archive identity.",
            "Verify the actual supervised original-commit Git object and all27 path/tree/blob proofs.",
            "Verify complete source trees/Gitlinks/materializations/archive members, dependency wheels/locks and CPU build content.",
            "Verify complete built-wheel members and fresh offline installation with actual identity probe before and after use."
        ],
        historical_physical_facts_preserved=True,
        relocated_physical_facts_separate=True,
        original_context_invoked=False,
        artifact_archive_identity_verification_required_from_caller=True,
        portable_source_oracle_qualification=False,
        actual_Torch_reexecuted=False,
        actual_HIA=False,
        native_numeric_qualification=False,
        full_PyTorch_qualification=False)
    custody.stable()
    return result
