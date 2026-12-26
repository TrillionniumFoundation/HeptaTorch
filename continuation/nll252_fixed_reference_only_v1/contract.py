"""Fixed source and pure byte checks for original NLL252 reference-only evidence."""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

PREFIX = "continuation/nll252_fixed_reference_only_v1/"
CONTROL_PREFIX = "continuation/nll252_current_runtime_control_layout_v1/controls/"
SOURCE_PINS = {
  "tests/pinned_reference_custody.py": {
    "blob_sha": "bd8f02a22ebee134580e87781352fe9f00a06598",
    "bytes": 52536,
    "sha256": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
  },
  "continuation/nll252_fixed_reference_only_v1/reference_custody.py": {
    "blob_sha": "47afbbd01596a7fcacdac91344343828b306d4da",
    "bytes": 53061,
    "sha256": "bd70f8ecdbc0b51512e155a836bbaf1d2614b2671e348180f5690a5acb1733a8"
  },
  "tests/current_runtime_process.py": {
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
  },
  "tests/pytorch_oracle.py": {
    "blob_sha": "14c26ef34b885b0e1ab3c7059effe0c6db1ca2b8",
    "bytes": 61783,
    "sha256": "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
  },
  "compatibility/pytorch-oracle-lock.json": {
    "blob_sha": "e6518f36fb7065145d6b2746e458b9d389b662ca",
    "bytes": 5018,
    "sha256": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
  },
  "compatibility/upstream-lock.json": {
    "blob_sha": "8f4933f0e641d12eaaaefdfc72a2412d80296176",
    "bytes": 2743,
    "sha256": "d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49"
  },
  "compatibility/pytorch-reference-requirements.txt": {
    "blob_sha": "ca2a75b08583618df47b76febea18e00bf104e80",
    "bytes": 447,
    "sha256": "cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89"
  },
  "compatibility/pytorch-official-wheel-members.json": {
    "blob_sha": "6f9073c409a3d7abcbe2475635a7c4f4254ef1f9",
    "bytes": 2227036,
    "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
  },
  "tests/prepare_independent_reference_wheel.py": {
    "blob_sha": "d3947affc98b20e4767d14c2f84026d35c9636dd",
    "bytes": 4634,
    "sha256": "33622d27709d77e9beb983404acfda31c7c6665839090b501ef5fd284d8f5cd8"
  },
  "continuation/nll252_current_runtime_control_layout_v1/controls/PLAN.json": {
    "blob_sha": "a9649dffdee858e5af1dacb707041fd2cac24d11",
    "bytes": 276644,
    "sha256": "1e6917c43801a7be33d50e6cbcccbd1080c71045c699891e9db876bff065a1f3"
  },
  "continuation/nll252_current_runtime_control_layout_v1/controls/CONTROL_SEMANTIC_LOCK.json": {
    "blob_sha": "cf6bd6885f2be850f3e8ba0b30e65f9075ed13c4",
    "bytes": 275874,
    "sha256": "cc95411fbaee935c1f00cfc3143a3239184fbb71c4ec65a9895234ff08496234"
  },
  "continuation/nll252_current_runtime_control_layout_v1/controls/worker.py": {
    "blob_sha": "8684cb5d211d521802e6dad4088b57e7b5c7c726",
    "bytes": 10564,
    "sha256": "e0dfde0c2f167045fdcbd330e326f86f51cce6477b89b47e00c2c8aca395c4d8"
  }
}
TIMEOUT_SECONDS = 300
EXPECTED_CASES = 252
REFERENCE_SCHEMA = "heptatorch.nll252.reference-only.saved-originals.v1"
READBACK_SCHEMA = "heptatorch.nll252.reference-only.stopped-originals.v1"
WORKER_SCHEMA = "heptatorch.nllloss-public-f32.observations.r46.v1"

def need(value, message):
    if not value:
        raise ValueError("fixed NLL reference-only: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    need(type(raw) is bytes, "complete immutable bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=sha(raw))

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def complete(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical ordinary file: " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary nonsymlink file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(tuple(getattr(before, k) for k in fields) == tuple(getattr(after, k) for k in fields),
         "whole file unchanged during read")
    record = dict(path=str(path), **identity(raw), mode=stat.S_IMODE(after.st_mode),
                  device=after.st_dev, inode=after.st_ino)
    if expected is not None:
        need({k: record[k] for k in ("blob_sha", "bytes", "sha256")} == expected,
             "whole fixed source identity: " + str(path))
    return raw, record

def save_raw(path, raw):
    path = Path(path)
    need(type(raw) is bytes and path.parent.is_dir(), "existing ordinary destination directory")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    result, record = complete(path)
    need(result == raw, "whole just-written original bytes")
    return record

def save_json(path, value):
    return save_raw(path, encoded(value))

def source_set(repository):
    repo = Path(repository)
    need(repo.is_absolute() and repo.resolve(strict=True) == repo and repo.is_dir(),
         "canonical existing repository")
    records = {}
    for relative, expected in SOURCE_PINS.items():
        _, records[relative] = complete(repo / relative, expected)
    return records

def load_source(repository, relative, name):
    raw, _ = complete(Path(repository) / relative, SOURCE_PINS[relative])
    module = types.ModuleType(name)
    module.__file__ = str(Path(repository) / relative)
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def controls(repository):
    repo = Path(repository)
    plan_raw, plan_fact = complete(repo / CONTROL_PREFIX / "PLAN.json",
                                  SOURCE_PINS[CONTROL_PREFIX + "PLAN.json"])
    semantic_raw, semantic_fact = complete(repo / CONTROL_PREFIX / "CONTROL_SEMANTIC_LOCK.json",
                                          SOURCE_PINS[CONTROL_PREFIX + "CONTROL_SEMANTIC_LOCK.json"])
    worker_raw, worker_fact = complete(repo / CONTROL_PREFIX / "worker.py",
                                      SOURCE_PINS[CONTROL_PREFIX + "worker.py"])
    plan = json.loads(plan_raw)
    semantic = json.loads(semantic_raw)
    need(semantic == dict(cases=plan["cases"], comparison_policy=plan["comparison_policy"]),
         "whole original semantic lock and complete unchanged plan")
    need(plan["schema"] == "heptatorch.nllloss-public-f32.frozen252.r46.v1"
         and len(plan["cases"]) == EXPECTED_CASES and plan["controls_frozen_before_NLLLoss_implementation"] is True,
         "only the original fixed 252 population")
    ids = [case["id"] for case in plan["cases"]]
    need(len(set(ids)) == EXPECTED_CASES
         and all(type(x) is str and PurePosixPath(x).name == x and x not in (".", "..") for x in ids),
         "complete unique original case directories")
    return plan, worker_raw, dict(plan=plan_fact, semantic_lock=semantic_fact, worker=worker_fact)

def unused_arguments(output):
    base = Path(output) / "REFERENCE_ONLY_NOT_CONSUMED"
    return dict(client=str(base / "client"), native=str(base / "native-image"),
                expected=str(base / "native-identity"))

def worker_argv(repository, output):
    repo, out = Path(repository), Path(output)
    ignored = unused_arguments(out)
    return [str(repo / CONTROL_PREFIX / "worker.py"),
            "--backend", "reference", "--plan", str(repo / CONTROL_PREFIX / "PLAN.json"),
            "--output", str(out / "worker"),
            "--client", ignored["client"], "--native", ignored["native"],
            "--expected", ignored["expected"]]

def check_unused(output):
    for path in unused_arguments(output).values():
        need(not Path(path).exists() and not Path(path).is_symlink(),
             "reference-only unused native argument must not designate a materialized entity")
    need(not any(name == "heptatorch" or name.startswith("heptatorch.") for name in sys.modules),
         "no HeptaTorch native client imported in reference-only controller")
    return dict(values=unused_arguments(output), read_for_native_identity=False,
                native_image_bound=False, native_client_bound=False, native_qualification=False)

def strict_provenance(custody, repository, torch, script):
    repo = Path(repository)
    support, _ = complete(repo / "tests/pytorch_oracle.py", SOURCE_PINS["tests/pytorch_oracle.py"])
    lock_raw, _ = complete(repo / "compatibility/pytorch-oracle-lock.json",
                          SOURCE_PINS["compatibility/pytorch-oracle-lock.json"])
    inventory_raw, _ = complete(repo / "compatibility/upstream-lock.json",
                               SOURCE_PINS["compatibility/upstream-lock.json"])
    lock, inventory = json.loads(lock_raw), json.loads(inventory_raw)
    expected = lock["oracle"]
    need(lock["format"] == "heptatorch.pytorch-oracle-lock.v1"
         and lock["inventory_commit"] == inventory["commit"] == custody.PIN
         and lock["inventory_tag"] == "v2.15.0"
         and lock["release_source_equivalence"]["inventory_commit"] == custody.PIN
         and lock["release_source_equivalence"]["wheel_build_commit"] == expected["git_commit"],
         "the original fixed inventory/build preconditions")
    distribution = importlib.metadata.distribution(expected["distribution"])
    direct_raw, _ = complete(Path(distribution._path).resolve(strict=True) / "direct_url.json")
    pip_raw, _ = complete(repo / expected["install_report"])
    observed = custody._observed_base(custody.actual_process(script), {
        "__version__": str(torch.__version__), "git_version": torch.version.git_version,
        **{name: getattr(torch.version, name, "MISSING") for name in expected["backend_versions"]}})
    observed.update(distribution_version=distribution.version, direct_url=json.loads(direct_raw),
                    install_report=custody._installed_record(json.loads(pip_raw)))
    checks = custody.checks_from_original(support, observed, expected)
    need(tuple(checks) == custody.CHECK_NAMES and all(type(x) is bool and x for x in checks.values()),
         "all eleven unchanged original predicates from genuine current installation inputs")
    return dict(status="PASS", lock_path=str(repo / "compatibility/pytorch-oracle-lock.json"),
                lock_sha256=sha(lock_raw), expected=expected, observed=observed, checks=checks,
                metadata_error=None, release_source_equivalence=lock["release_source_equivalence"])

def worker_originals(repository, output):
    plan, _, control_facts = controls(repository)
    root = Path(output) / "worker"
    raw, report_fact = complete(root / "REPORT.json")
    report = json.loads(raw)
    need(set(report) == {"schema", "backend", "plan_sha256", "python", "torch_git", "cpu",
                         "cases", "captured", "native_imported_oracle_modules"},
         "complete original reference worker report fields")
    need(report["schema"] == WORKER_SCHEMA and report["backend"] == "reference"
         and report["plan_sha256"] == control_facts["plan"]["sha256"]
         and report["torch_git"] == plan["torch_git"]
         and report["captured"] == EXPECTED_CASES and len(report["cases"]) == EXPECTED_CASES
         and report["native_imported_oracle_modules"] == [],
         "complete original fixed reference observations, no native qualification")
    expected_files = {"REPORT.json"}
    expected_directories = set()
    files = {"REPORT.json": report_fact}
    for case, row in zip(plan["cases"], report["cases"]):
        need(type(row) is dict and row["id"] == case["id"] and row["status"] == "CAPTURED",
             "every original case captured in exact original order")
        relative = case["id"] + "/RESULT.json"
        case_raw, case_fact = complete(root / relative)
        need(case_raw == encoded(row), "whole original per-case bytes equal their full original report row")
        files[relative] = case_fact
        expected_files.add(relative)
        expected_directories.add(case["id"])
    files_seen, directories_seen = set(), set()
    for path in root.rglob("*"):
        need(not path.is_symlink(), "no alias in complete original reference output")
        relative = path.relative_to(root).as_posix()
        mode = path.lstat().st_mode
        if stat.S_ISREG(mode):
            files_seen.add(relative)
        elif stat.S_ISDIR(mode):
            directories_seen.add(relative)
        else:
            need(False, "only ordinary original reference files and directories")
    need(files_seen == expected_files and directories_seen == expected_directories,
         "exact 253 original reference files and 252 case directories; no native/wire substitution")
    expected_stdout = (json.dumps(dict(cases=EXPECTED_CASES, captured=EXPECTED_CASES,
                                      report_sha256=sha(raw)), sort_keys=True) + "\n").encode()
    return dict(report=report, report_fact=report_fact, files=files,
                expected_worker_stdout=expected_stdout, original_report_bytes=raw)

def stopped(supervisor, receipt):
    need(receipt["started"] is True and type(receipt["pid"]) is int and receipt["pid"] > 0
         and receipt["exit_code"] == 0 and receipt["timeout_seconds"] == TIMEOUT_SECONDS
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error") and not receipt.get("error")
         and receipt["cleanup_errors"] == [] and receipt["running_descendants_after_cleanup"] == []
         and receipt["terminated_process_groups"] == []
         and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
         "the unchanged supervisor completed one full reference child within its original 300-second gate")
    rows = receipt["tracked_processes"]
    need(any(row["pid"] == receipt["pid"] for row in rows), "actual child PID incarnation was tracked")
    for row in rows:
        need(type(row["pid"]) is int and row["pid"] > 0
             and type(row["start_ticks"]) is int and row["start_ticks"] >= 0,
             "complete exact tracked PID incarnation")
        try:
            current = supervisor.process_row(row["pid"])
        except (FileNotFoundError, ProcessLookupError):
            continue
        need(current["start_ticks"] != row["start_ticks"] or current["state"] in ("Z", "X"),
             "no still-running actual owned PID incarnation")
    return True
