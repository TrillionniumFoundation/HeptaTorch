"""Preflight for the fixed NLL SOURCE/cold archive-recovery successor.

Read every complete runtime input and compile all declared Python files
under the original actual context, resource limits and whole-file gates.
The complete fixed archive role contract makes the new evidence domain explicit.
"""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import traceback

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
CONTEXT = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
           "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
           "GITHUB_WORKSPACE", "RUNNER_OS", "RUNNER_TEMP")
PREFIX = "continuation/main64_compact_report_source_cold_v1/outer-source-adapter-v1/"
SCHEMA = "heptatorch.main64-own-main-thread-diagnostic-two-cold.workflow-input.v1"
SOURCE_PROFILE = "main64-nll-public-api-source-v1"
COLD = {"path":"continuation/main64_compact_report_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"1830407f084cb9e49070b0b01b672730035b0ed4","bytes":62309,"sha256":"a552ba51fefc1e7052d30c285b94a9e39d228cd28cbc99f832565c3bc4772d53"}
COLD_INPUT = {"path":"continuation/main64_compact_report_source_cold_v1/cold-source-adapter-v1/input.json","blob_sha":"4a6a5ef1e3d305191b97ace08f95cd35895943cd","bytes":398187,"sha256":"54d2e75b54bb48f26e41ced502f9e688d8d03e4092410f4a994f37f10e931ff9"}
FINITE_STDOUT_TESTS = {"path":"continuation/main64_compact_report_source_cold_v1/tests/test_source_success_stdout.py","blob_sha":"545ff3c738c2d3500afe45db70cceefba6d75ca2","bytes":77775,"sha256":"1dac17fac75aa9f35f3a904ad0a97634de43f3d582b042de383c343de00f0ae1"}
STDOUT_BEFORE_Q = {"path":"continuation/main64_nll_projection_reverse_reuse_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"af7cbd815f49803d2bc5e1c9b8960f0a3262ed17","bytes":51543,"sha256":"b41e0b294fe0466445738c0cf38b96960c061ef47dbbf507436f3c68a2c16bdb"}
FINITE_STDOUT_TEST_METHODS = 11
HEADER_FINITE_TESTS = {"path":"continuation/main64_source_batch_header_scan_reuse_v1/test_header_scan.py","blob_sha":"175832f88c27e838fd07b9a4546541d00b570152","bytes":26070,"sha256":"311e2527eebeb5415c3b27e4aaaa4119a87491b49dea29122465b29be65f7804"}
HEADER_BEFORE_BATCH = {"path":"continuation/main64_source_batch_local_compute_reuse_v1/batch_source.py","blob_sha":"4f231b5ba0093f2ce981265fbe501aaf78008012","bytes":50367,"sha256":"3713514b5da7e08ed32468b8ef221aef214cf2384db4f3fe3d8f48a5d1e48911"}
HEADER_TEST_BATCH = {"path":"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/batch_source.py","blob_sha":"061a2f8152c3c0cd783f9bc60d328b77e7903248","bytes":58290,"sha256":"355a4f3ad3c836e5433b8475add887c1540e9c085005114953d42d4fb86fc012"}
MAIN_THREAD_DIAGNOSTIC = {"schema":"heptatorch.main64.own-main-thread-diagnostic-roles.v1","program":{"path":"continuation/main64_pure_shrink_scope_cold_v1/diagnostic-v1/sample_main_thread.py","blob_sha":"975225683aeaef30a76046e3c444749db24275a4","bytes":21910,"sha256":"56d9fbf0d4099c9c6490dfb6de7be934f169908a27c0dede904f18a47360248d"},"input":{"path":"continuation/main64_pure_shrink_scope_cold_v1/diagnostic-v1/input.json","blob_sha":"a8e6a88deffcb2397a7e24c73ac4f5f364309a99","bytes":3370,"sha256":"b5f3130d883393478dd8426805543197d4f1988143219da976ea60338d5e981a"},"original_batch":{"path":"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/batch_source.py","blob_sha":"e2e08e65c494f85a918f3eb5a34c06ee603c08ef","bytes":65002,"sha256":"f912675031abf29c2cfcf6fa622ae78e61fc47bcc505f2fe1eb54dd5a530d4e8"},"original_input":{"path":"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/input.json","blob_sha":"dc143962b42d6fcf49799a7584576e69c8e0ed56","bytes":356123,"sha256":"6d71e4c258a62f7b7c5ded24734afd092e086f2130c43fa20b7eaedb804f02d3"},"original_role_count":536,"optional_role_count":2,"role_count":538,"optional_emission_roles":[{"path":"build/processes/source-batch/main-thread-samples.jsonl","role":"build-source-batch-main-thread-samples-jsonl"},{"path":"build/processes/source-batch-read/main-thread-samples.jsonl","role":"build-source-batch-read-main-thread-samples-jsonl"}],"optional_priority_roles":["build-source-batch-main-thread-samples-jsonl","build-source-batch-read-main-thread-samples-jsonl"],"original_priority_role_count":209,"required_success_whole_role_count":25,"priority_policy":"after_all_original209_priority_roles","each_sidecar_maximum_bytes":65536,"sidecar_mode":384,"sidecar_nlink":1,"original_root_tree_includes_sidecars":True,"original_file_limit_bytes":67108864,"original_root_tree_limit_bytes":1073741824,"original_console_limit_bytes":2097152,"wrapper_and_sampler_inside_original_phase_seconds":600,"qualification_from_diagnostics":False,"incomplete_diagnostics_change_SOURCE_result":False,"body_availability":"WHOLE_UTF8 / INDEX_ONLY / MISSING / NOT_EMITTED remain distinct","missing_partial_late_or_footerless_status":"INCOMPLETE","original_underlying_stdout_and_stderr_unchanged":True}

EXECUTION_STEP_MINUTES = 211
JOB_MINUTES = 249
PHASE_SECONDS = {"run": 11524, "read": 600}
CONTROLLER_SECONDS = 12424
ORIGINAL_WORKFLOW = {"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow.py","blob_sha":"8f77b58fb256bfcccfd6274e1c587d14b7377e40","bytes":23480,"sha256":"6745a59642bf310a7e3fc9c000bca78c5fe3e56db578a3a6a756eea11ffb85f2"}
ORIGINAL_PREFLIGHT = {"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/preflight.py","blob_sha":"15decc1b76c7de274bd2a7a23c5c9490cd2a307e","bytes":7680,"sha256":"f37da56bb5abd1765428117912763dbaa186188b0e5492523d56e45f91d2c2a2"}
ORIGINAL_WORKFLOW_INPUT = {"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json","blob_sha":"4f2ba1b204df12059fc35784fbf2ef89c3d8d584","bytes":230349,"sha256":"4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"}
ADDED_ROLES = [{"path":"build/processes/source-batch/runner.json","role":"build-source-batch-runner-json"},{"path":"build/processes/source-batch/runner.stdout","role":"build-source-batch-runner-stdout"},{"path":"build/processes/source-batch/runner.stderr","role":"build-source-batch-runner-stderr"},{"path":"build/processes/source-batch/supervisor-mirror.stdout","role":"build-source-batch-supervisor-mirror-stdout"},{"path":"build/processes/source-batch-read/runner.json","role":"build-source-batch-read-runner-json"},{"path":"build/processes/source-batch-read/runner.stdout","role":"build-source-batch-read-runner-stdout"},{"path":"build/processes/source-batch-read/runner.stderr","role":"build-source-batch-read-runner-stderr"},{"path":"build/processes/source-batch-read/supervisor-mirror.stdout","role":"build-source-batch-read-supervisor-mirror-stdout"},{"path":"build/source-cascade/REPORT.json","role":"source-cascade-complete-source-report"},{"path":"build/source-cascade/FAILURE.json","role":"source-cascade-source-failure"},{"path":"build/remaining/REPORT.json","role":"remaining-complete-source-report"},{"path":"build/remaining/FAILURE.json","role":"remaining-source-failure"},{"path":"build/parameters/REPORT.json","role":"parameters-complete-source-report"},{"path":"build/parameters/FAILURE.json","role":"parameters-source-failure"},{"path":"build/pool/REPORT.json","role":"pool-complete-source-report"},{"path":"build/pool/FAILURE.json","role":"pool-source-failure"},{"path":"build/dropout/REPORT.json","role":"dropout-complete-source-report"},{"path":"build/dropout/FAILURE.json","role":"dropout-source-failure"},{"path":"build/gather/REPORT.json","role":"gather-complete-source-report"},{"path":"build/gather/FAILURE.json","role":"gather-source-failure"},{"path":"build/pure-shrink/REPORT.json","role":"pure-shrink-complete-source-report"},{"path":"build/pure-shrink/FAILURE.json","role":"pure-shrink-source-failure"},{"path":"build/batchnorm/REPORT.json","role":"batchnorm-complete-source-report"},{"path":"build/batchnorm/FAILURE.json","role":"batchnorm-source-failure"},{"path":"build/closed-round/REPORT.json","role":"closed-round-complete-source-report"},{"path":"build/closed-round/FAILURE.json","role":"closed-round-source-failure"},{"path":"build/shared-ua-entry/REPORT.json","role":"shared-ua-entry-complete-source-report"},{"path":"build/shared-ua-entry/FAILURE.json","role":"shared-ua-entry-source-failure"}]
ADDED_PRIORITIES = ["build-source-batch-runner-stderr","build-source-batch-runner-json","build-source-batch-read-runner-stderr","build-source-batch-read-runner-json","source-cascade-source-failure","remaining-source-failure","parameters-source-failure","pool-source-failure","dropout-source-failure","gather-source-failure","pure-shrink-source-failure","batchnorm-source-failure","closed-round-source-failure","build-source-batch-runner-stdout","build-source-batch-supervisor-mirror-stdout","build-source-batch-read-runner-stdout","build-source-batch-read-supervisor-mirror-stdout","source-cascade-complete-source-report","remaining-complete-source-report","parameters-complete-source-report","pool-complete-source-report","dropout-complete-source-report","gather-complete-source-report","pure-shrink-complete-source-report","batchnorm-complete-source-report","closed-round-complete-source-report","shared-ua-entry-source-failure","shared-ua-entry-complete-source-report"]
ADDED_REQUIRED = ["build-source-batch-runner-json", "build-source-batch-read-runner-json"]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read_complete(path, limit):
    need(path.is_absolute() and not path.is_symlink() and ".." not in path.parts,
         "canonical regular-file path")
    for parent in path.parents:
        need(not parent.is_symlink(), "no symlinked input parent")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "whole input file within fixed bound")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS),
             "same opened complete input")
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and len(raw) <= limit
         and all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS),
         "whole stable input and physical fields")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key: getattr(final, key) for key in FIELDS})


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON input key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON constant " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(len(raw) <= 2 << 20, "complete preflight report within fixed2MiB")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete preflight report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(read_complete(path, 2 << 20)[0] == raw, "entire preflight report readback")
    return identity(raw)


def require_bound():
    need(type(SOURCE_PROFILE) is str and bool(SOURCE_PROFILE),
            "UNBOUND: the actual final SOURCE profile is required before input access")
    for name, pin in (("Q", COLD), ("Q-input", COLD_INPUT)):
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["path"]) is str and pin["path"]
                and not pin["path"].startswith("/") and chr(92) not in pin["path"]
                and all(part not in ("", ".", "..") for part in pin["path"].split("/"))
                and type(pin["bytes"]) is int and pin["bytes"] > 0
                and type(pin["blob_sha"]) is str and len(pin["blob_sha"]) == 40
                and type(pin["sha256"]) is str and len(pin["sha256"]) == 64
                and all(c in "0123456789abcdef" for c in pin["blob_sha"] + pin["sha256"]),
                "UNBOUND: complete actual final " + name + " identity is required")
    need(type(EXECUTION_STEP_MINUTES) is int and EXECUTION_STEP_MINUTES > 0
            and type(JOB_MINUTES) is int and EXECUTION_STEP_MINUTES < JOB_MINUTES <= 360,
            "UNBOUND: explicit final outer step/job budget is required")


ARCHIVE_COLLECTOR_CONTRACT = {"path":"continuation/main64_recovery_archive_provider_v1/collector-readback-v1/archive-collector-contract.json","blob_sha":"75db3568d65270b3fd1dea141b11f2d602b0bf95","bytes":176320,"sha256":"b8ac5a72d21d0f0a39e3ac8a28087f2791143d72e2be5979f08def870d26cc24"}

ARCHIVE_ROLE_REPLACEMENTS = [
  {
    "before": {
      "path": "build/recovery/driver/runner.json",
      "role": "retained-driver-runner-json"
    },
    "after": {
      "path": "build/recovery/driver/runner.json",
      "role": "archive-selected-worker-runner-json"
    }
  },
  {
    "before": {
      "path": "build/recovery/driver/runner.stdout",
      "role": "retained-driver-runner-stdout"
    },
    "after": {
      "path": "build/recovery/driver/runner.stdout",
      "role": "archive-selected-worker-runner-stdout"
    }
  },
  {
    "before": {
      "path": "build/recovery/driver/runner.stderr",
      "role": "retained-driver-runner-stderr"
    },
    "after": {
      "path": "build/recovery/driver/runner.stderr",
      "role": "archive-selected-worker-runner-stderr"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/restore-process/runner.json",
      "role": "retained-restore-runner-json"
    },
    "after": {
      "path": "build/recovery/recovered/custody-process/runner.json",
      "role": "archive-custody-runner-json"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/restore-process/runner.stdout",
      "role": "retained-restore-runner-stdout"
    },
    "after": {
      "path": "build/recovery/recovered/custody-process/runner.stdout",
      "role": "archive-custody-runner-stdout"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/restore-process/runner.stderr",
      "role": "retained-restore-runner-stderr"
    },
    "after": {
      "path": "build/recovery/recovered/custody-process/runner.stderr",
      "role": "archive-custody-runner-stderr"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/report.json",
      "role": "original-retained-report"
    },
    "after": {
      "path": "build/recovery/recovered/report.json",
      "role": "archive-selected-report"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/summary.json",
      "role": "original-retained-summary"
    },
    "after": {
      "path": "build/recovery/recovered/summary.json",
      "role": "archive-selected-summary"
    }
  },
  {
    "before": {
      "path": "build/recovery/driver-readback.json",
      "role": "original-driver-readback"
    },
    "after": {
      "path": "build/recovery/driver-readback.json",
      "role": "archive-selected-driver-readback"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/complete-current-readback.json",
      "role": "original-complete-current-readback"
    },
    "after": {
      "path": "build/recovery/recovered/complete-current-readback.json",
      "role": "archive-selected-current-readback"
    }
  },
  {
    "before": {
      "path": "build/recovery/recovered/original-restore/REPORT.json",
      "role": "original-restore-report"
    },
    "after": {
      "path": "build/recovery/recovered/original-restore/REPORT.json",
      "role": "archive-custody-report"
    }
  }
]

def project_archive_recovery_roles(emission, priorities, required):
    if type(emission) is not list or type(priorities) is not list or type(required) is not list:
        raise ValueError("exact original role-list types")
    if len(emission) != 536 or len(priorities) != 209 or len(required) != 25:
        raise ValueError("original536/209/25 role population")
    if any(type(row) is not dict or set(row) != {"path", "role"}
           or type(row["path"]) is not str or type(row["role"]) is not str
           for row in emission):
        raise ValueError("complete original role/path records")
    if any(type(name) is not str for name in priorities + required):
        raise ValueError("complete original role names")
    names = [row["role"] for row in emission]
    if len(set(names)) != 536 or len(set(priorities)) != 209 or len(set(required)) != 25:
        raise ValueError("unique original role domains")
    if not set(priorities) <= set(names) or not set(required) <= set(names):
        raise ValueError("priority/required membership")
    by_name = {change["before"]["role"]: change for change in ARCHIVE_ROLE_REPLACEMENTS}
    if len(by_name) != 11 or not set(by_name) <= set(names):
        raise ValueError("all eleven explicit prior roles")
    seen = set()
    result = []
    for row in emission:
        change = by_name.get(row["role"])
        if change is None:
            result.append(dict(row))
        else:
            if row != change["before"]:
                raise ValueError("exact complete old role/path before-image")
            seen.add(row["role"])
            result.append(dict(change["after"]))
    if seen != set(by_name) or len({row["role"] for row in result}) != 536:
        raise ValueError("complete collision-free role succession")
    renamed = {old: change["after"]["role"] for old, change in by_name.items()}
    new_priority = [renamed.get(name, name) for name in priorities]
    new_required = [renamed.get(name, name) for name in required]
    if sum(a != b for a, b in zip(priorities, new_priority)) != 2 or new_required != required:
        raise ValueError("only two priority renames and all25 required roles unchanged")
    return result, new_priority, new_required


def validate_workflow_contract(repository, W):
    require_bound()
    old_raw, _ = read_complete(repository / ORIGINAL_WORKFLOW_INPUT["path"],
                              ORIGINAL_WORKFLOW_INPUT["bytes"])
    need(identity(old_raw) == {key: ORIGINAL_WORKFLOW_INPUT[key] for key in ("blob_sha", "bytes", "sha256")},
         "whole original outer input identity")
    donor = decode(old_raw)
    cold_raw, _ = read_complete(repository / COLD_INPUT["path"], COLD_INPUT["bytes"])
    need(identity(cold_raw) == {key: COLD_INPUT[key] for key in ("blob_sha", "bytes", "sha256")},
         "whole fixed final Q input identity")
    I = decode(cold_raw)
    previous = dict(previous_observing_workflow=ORIGINAL_WORKFLOW,
                    previous_observing_preflight=ORIGINAL_PREFLIGHT,
                    previous_observing_workflow_input=ORIGINAL_WORKFLOW_INPUT)
    need(set(W) == set(donor) | set(previous) | {"archive_recovery", "main_thread_diagnostic"}
         and all(W[key] == pin for key, pin in previous.items())
         and set(W["programs"]) == set(donor["programs"])
         and set(W["inputs"]) == set(donor["inputs"])
         and all(W["programs"][key] == donor["programs"][key]
                 for key in donor["programs"] if key not in ("cold", "workflow", "preflight"))
         and W["programs"]["cold"] == I["program"] == COLD
         and W["inputs"]["cold"] == COLD_INPUT
         and all(W["inputs"][key] == donor["inputs"][key]
                 for key in donor["inputs"] if key != "cold")
         and I["profile"] == W["profile"] == SOURCE_PROFILE
         and W["source_provider"] == I["final_source_ready"]
         and W["build_scope"] == I["build_scope"]
         and W["build_scope"]["functions"] == 4403 and W["build_scope"]["units"] == 64
         and W["source_runtime"] == I["build_scope"]["runtime"],
         "whole explicit final Q and unchanged original program/input roles")
    need(all(W[key] == donor[key] for key in (
             "actual_context", "build_driver_variant", "component_derivation",
             "console_bytes", "job", "qualification",
             "retained_commit", "retained_files", "retained_tree"))
         and donor["post_capture"]["profile_report_is_original_P_encode_ASCII_JSON"] is True
         and W["post_capture"]["profile_report_is_original_P_encode_ASCII_JSON"] is False
         and W["post_capture"] == dict(
             donor["post_capture"], profile_report_is_original_P_encode_ASCII_JSON=False)
         and W["retained_files"] == I["retained_files"] and len(W["retained_files"]) == 68,
         "one exact report-format declaration and every other original context, decoder, limit and qualification field")
    expected = {}

    def add(pin):
        prior = expected.get(pin["path"])
        need(prior is None or prior == pin, "single runtime identity per path")
        expected[pin["path"]] = pin

    for pin in donor["files"] + I["files"]:
        add(pin)
    for pin in (*previous.values(), *W["programs"].values(), COLD_INPUT,
                FINITE_STDOUT_TESTS, STDOUT_BEFORE_Q, ARCHIVE_COLLECTOR_CONTRACT,
                HEADER_FINITE_TESTS, HEADER_BEFORE_BATCH, HEADER_TEST_BATCH):
        add(pin)
    need([pin["path"] for pin in W["files"]] == sorted(expected)
         and all(pin == expected[pin["path"]] for pin in W["files"]),
         "complete original plus final runtime union, without a fabricated count")
    archive_raw, _ = read_complete(repository / ARCHIVE_COLLECTOR_CONTRACT["path"],
                                   ARCHIVE_COLLECTOR_CONTRACT["bytes"])
    need(identity(archive_raw) == {key: ARCHIVE_COLLECTOR_CONTRACT[key]
                                  for key in ("blob_sha", "bytes", "sha256")},
         "whole fixed archive collector contract")
    archive_contract = decode(archive_raw)
    archive_roles, archive_priorities, archive_required = project_archive_recovery_roles(
        donor["emission_roles"] + ADDED_ROLES,
        donor["priority_roles"] + ADDED_PRIORITIES,
        donor["required_success_whole_roles"] + ADDED_REQUIRED)
    need(archive_contract["schema"] == "heptatorch.retained-r46.archive-collector-source-succession.v1"
         and W["archive_recovery"] == archive_contract["workflow_field"]
         and archive_roles == archive_contract["after"]["emission_roles"]
         and archive_priorities == archive_contract["after"]["priority_roles"]
         and archive_required == archive_contract["after"]["required_success_whole_roles"],
         "explicit archive logical5771 and selected86 physical evidence domain")
    need(W["main_thread_diagnostic"] == MAIN_THREAD_DIAGNOSTIC
         and I["source_batch_diagnostic_program"] == MAIN_THREAD_DIAGNOSTIC["program"]
         and I["source_batch_diagnostic_input"] == MAIN_THREAD_DIAGNOSTIC["input"]
         and I["source_batch_program"] == MAIN_THREAD_DIAGNOSTIC["original_batch"]
         and I["source_batch_input"] == MAIN_THREAD_DIAGNOSTIC["original_input"]
         and len(archive_roles) == 536
         and W["emission_roles"] == archive_roles + MAIN_THREAD_DIAGNOSTIC["optional_emission_roles"]
         and W["priority_roles"] == archive_priorities
         and W["required_success_whole_roles"] == archive_required
         and W["role_count"] == len(W["emission_roles"]) == 538
         and len(W["priority_roles"]) == 209 and len(W["required_success_whole_roles"]) == 25
         and len({row["role"] for row in W["emission_roles"]}) == 538
         and W["console_bytes"] == 2 << 20,
         "original536 unchanged, two separately optional bounded sidecars, original209/25 and2MiB")
    need(W["phase_seconds"] == PHASE_SECONDS
         and W["controller_seconds"] == CONTROLLER_SECONDS
         and W["execution_step_minutes"] == EXECUTION_STEP_MINUTES
         and W["job_minutes"] == JOB_MINUTES
         and W["budget"] == I["budget"]
         and W["budget"]["phase_count"] == 16
         and W["budget"]["run_phase_cap_sum_seconds"] == 10500
         and W["budget"]["new_run_process_envelope_seconds"] == 11524
         and W["budget"]["independent_complete_reader_seconds"] == 600
         and W["budget"]["new_combined_parent_envelope_seconds"] == 12424,
         "exact real16-phase and run/read/controller declarations before project entry")


def main():
    require_bound()
    need(len(sys.argv) == 5, "ROOT INPUT SHA SCOPE required")
    repository, input_path, expected_sha, scope = (
        Path(sys.argv[1]).resolve(strict=True), Path(sys.argv[2]).resolve(strict=True),
        sys.argv[3], Path(sys.argv[4]).resolve(strict=True))
    report = dict(schema="heptatorch.main64-final-observing-two-cold.actual-preflight.v1",
        status="FAIL_ACTUAL_OPERATOR_PROFILE_PREFLIGHT", records=[], failures=[],
        actual_CPython=True, actual_SOURCE_controls=False, actual_HIA=False, actual_Torch=False)
    exit_code = 1
    try:
        need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
             and sys.flags.no_site and sys.dont_write_bytecode,
             "actual CPython3.12 -I -S -B before project entry")
        context = {key: os.environ[key] for key in CONTEXT}
        need(context["GITHUB_ACTIONS"] == "true" and context["GITHUB_JOB"] == "main4396-source-cold"
             and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
             and context["RUNNER_OS"] == "Linux"
             and repository == Path(context["GITHUB_WORKSPACE"]) / ".main4396-source-cold-current"
             and Path.cwd() == repository
             and scope == Path(context["GITHUB_WORKSPACE"]) /
                 ("main4396-source-cold-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
             "real fixed workflow job, checkout and run-attempt scope")
        save(scope / "current-job.json", context)
        need(input_path == repository / PREFIX / "workflow-input.json",
             "fixed optional-profile workflow input")
        raw, fact = read_complete(input_path, 1 << 20)
        need(identity(raw)["sha256"] == expected_sha, "whole workflow input SHA256")
        W = decode(raw)
        need(W["schema"] == SCHEMA
             and W["build_driver_variant"] == "main64-object-layout-observation-v1"
             and W["profile"] == SOURCE_PROFILE and W["job"] == context["GITHUB_JOB"],
             "fixed explicit optional profile")
        validate_workflow_contract(repository, W)
        report["input"] = fact
        rows = W["files"]
        need(type(rows) is list and [pin["path"] for pin in rows] == sorted({pin["path"] for pin in rows}),
             "complete unique sorted runtime paths")
        total, compiled = 0, 0
        for pin in rows:
            row = dict(path=pin["path"], status="FAIL")
            try:
                relative = Path(pin["path"])
                need(not relative.is_absolute() and ".." not in relative.parts
                     and type(pin["bytes"]) is int and 0 <= pin["bytes"] <= 32 << 20,
                     "fixed input relative path and exact byte bound")
                body, whole = read_complete(repository / relative, pin["bytes"])
                need(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
                     "entire declared runtime identity")
                total += len(body)
                row["whole_file"] = whole
                if pin["path"].endswith(".py"):
                    compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)
                    compiled += 1
                    row["compiled"] = True
                row["status"] = "PASS"
            except BaseException as error:
                failure = dict(path=pin["path"], type=type(error).__name__,
                               message=str(error), traceback=traceback.format_exc())
                row["error"] = failure
                report["failures"].append(failure)
            report["records"].append(row)
        report.update(files=len(rows), compiled_python=compiled, full_file_bytes=total)
        need(len(rows) == W["file_count"] and total == W["full_file_bytes"]
             and compiled == W["python_count"]
             and compiled == sum(pin["path"].endswith(".py") for pin in rows)
             and report["failures"] == [],
             "every whole runtime input and every Python program pass before project execution")
        # Run the fixed adapter-only suite inside the existing270s preflight envelope.
        # Inherit both real streams, including unittest's ordinary stderr summary.
        # No output is captured, truncated or treated as a SOURCE/numeric result.
        test_argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                     str(repository / FINITE_STDOUT_TESTS["path"]),
                     "--repository", str(repository)]
        finite = dict(schema="heptatorch.finite-cli-stdout-tests.v1",
            status="INCOMPLETE", program=FINITE_STDOUT_TESTS, before_Q=STDOUT_BEFORE_Q,
            argv=test_argv, declared_test_methods=FINITE_STDOUT_TEST_METHODS,
            invocation_attempted=True, returned=False, exit_code=None,
            stdout_role="preflight-stdout", stderr_role="preflight-stderr")
        report["finite_stdout_tests"] = finite
        completed = subprocess.run(test_argv, cwd=repository, check=False)
        finite.update(returned=True, exit_code=completed.returncode)
        need(completed.returncode == 0, "all fixed finite CLI stdout tests passed")
        finite["status"] = "PASS_FINITE_CLI_STDOUT_TESTS"
        header_argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                       str(repository / HEADER_FINITE_TESTS["path"]),
                       "--repository", str(repository),
                       "--output", str(scope / "finite-header-scan")]
        header_finite = dict(schema="heptatorch.finite-fixed-header-scan-tests.v1",
            status="INCOMPLETE", program=HEADER_FINITE_TESTS, argv=header_argv,
            declared_test_methods=10, declared_complete_units=64,
            invocation_attempted=True, returned=False, exit_code=None,
            stdout_role="preflight-stdout", stderr_role="preflight-stderr",
            actual_SOURCE_controls=False, actual_cold=False)
        report["finite_header_scan_tests"] = header_finite
        header_completed = subprocess.run(header_argv, cwd=repository, check=False)
        header_finite.update(returned=True, exit_code=header_completed.returncode)
        need(header_completed.returncode == 0,
             "all fixed complete64 pure HEADER tests passed on actual CPython3.12")
        header_finite["status"] = "PASS_FINITE_PURE_HEADER_SCAN_TESTS"
        report["status"] = "PASS_ACTUAL_COMPLETE_OPERATOR_PROFILE_PREFLIGHT"
        exit_code = 0
    except BaseException as error:
        report["primary_error"] = dict(type=type(error).__name__, message=str(error),
                                       traceback=traceback.format_exc())
    pin = save(scope / "preflight-report.json", report)
    print(json.dumps(dict(status=report["status"], report=pin,
        files=report.get("files", 0), compiled_python=report.get("compiled_python", 0),
        failures=len(report["failures"]), actual_HIA=False, actual_Torch=False),
        sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
