#!/usr/bin/env python3
"""Fixed NLL public API SOURCE controller with explicit archive recovery.

The actual source profile and census bind the same PNLL producer.
Historical current14 and successor14 remain separate within the complete
M/Q reports; all original SOURCE histories are retained.
Eleven existing evidence roles explicitly identify archive custody and
selected-output evidence; the complete required25 and transport stay fixed.
The main4396 job, 211/249-minute budgets, stop gates and cold readers remain.
Binding claims no observed SOURCE runtime fit or native qualification.
"""
import argparse
import gzip
import hashlib
import os
from pathlib import Path
import platform
import stat
import sys
import traceback
import types

PREFIX = "continuation/main64_compact_report_source_cold_v1/outer-source-adapter-v1/"
JOB = "main4396-source-cold"
CURRENT = ".main4396-source-cold-current"
RETAINED = ".main4396-source-cold-retained"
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
DRIVER_VARIANT = "main64-object-layout-observation-v1"
UTILITY = {"blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"path":"continuation/integrated_root_seed_profile_v1/build.py","sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"}
ORIGINAL_WORKFLOW = {"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow.py","blob_sha":"8f77b58fb256bfcccfd6274e1c587d14b7377e40","bytes":23480,"sha256":"6745a59642bf310a7e3fc9c000bca78c5fe3e56db578a3a6a756eea11ffb85f2"}
ORIGINAL_PREFLIGHT = {"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/preflight.py","blob_sha":"15decc1b76c7de274bd2a7a23c5c9490cd2a307e","bytes":7680,"sha256":"f37da56bb5abd1765428117912763dbaa186188b0e5492523d56e45f91d2c2a2"}
ORIGINAL_WORKFLOW_INPUT = {"path":"continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json","blob_sha":"4f2ba1b204df12059fc35784fbf2ef89c3d8d584","bytes":230349,"sha256":"4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"}
FIXED_PROGRAMS = {"emitter":{"blob_sha":"64e56fb15d933d104233e480540e03350797e108","bytes":17618,"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py","sha256":"f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"},"parent_supervisor":{"blob_sha":"d975e931c43657e1a88d7eb772d8b8f7d3ab5e9a","bytes":12929,"path":"continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/parent_supervisor.py","sha256":"c8c2898edae55f2aeb98a254129e4aedfb03cd579775816165904ac74d6be684"},"supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"utilities":{"blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"path":"continuation/integrated_root_seed_profile_v1/build.py","sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"}}
ADDED_ROLES = [{"path":"build/processes/source-batch/runner.json","role":"build-source-batch-runner-json"},{"path":"build/processes/source-batch/runner.stdout","role":"build-source-batch-runner-stdout"},{"path":"build/processes/source-batch/runner.stderr","role":"build-source-batch-runner-stderr"},{"path":"build/processes/source-batch/supervisor-mirror.stdout","role":"build-source-batch-supervisor-mirror-stdout"},{"path":"build/processes/source-batch-read/runner.json","role":"build-source-batch-read-runner-json"},{"path":"build/processes/source-batch-read/runner.stdout","role":"build-source-batch-read-runner-stdout"},{"path":"build/processes/source-batch-read/runner.stderr","role":"build-source-batch-read-runner-stderr"},{"path":"build/processes/source-batch-read/supervisor-mirror.stdout","role":"build-source-batch-read-supervisor-mirror-stdout"},{"path":"build/source-cascade/REPORT.json","role":"source-cascade-complete-source-report"},{"path":"build/source-cascade/FAILURE.json","role":"source-cascade-source-failure"},{"path":"build/remaining/REPORT.json","role":"remaining-complete-source-report"},{"path":"build/remaining/FAILURE.json","role":"remaining-source-failure"},{"path":"build/parameters/REPORT.json","role":"parameters-complete-source-report"},{"path":"build/parameters/FAILURE.json","role":"parameters-source-failure"},{"path":"build/pool/REPORT.json","role":"pool-complete-source-report"},{"path":"build/pool/FAILURE.json","role":"pool-source-failure"},{"path":"build/dropout/REPORT.json","role":"dropout-complete-source-report"},{"path":"build/dropout/FAILURE.json","role":"dropout-source-failure"},{"path":"build/gather/REPORT.json","role":"gather-complete-source-report"},{"path":"build/gather/FAILURE.json","role":"gather-source-failure"},{"path":"build/pure-shrink/REPORT.json","role":"pure-shrink-complete-source-report"},{"path":"build/pure-shrink/FAILURE.json","role":"pure-shrink-source-failure"},{"path":"build/batchnorm/REPORT.json","role":"batchnorm-complete-source-report"},{"path":"build/batchnorm/FAILURE.json","role":"batchnorm-source-failure"},{"path":"build/closed-round/REPORT.json","role":"closed-round-complete-source-report"},{"path":"build/closed-round/FAILURE.json","role":"closed-round-source-failure"},{"path":"build/shared-ua-entry/REPORT.json","role":"shared-ua-entry-complete-source-report"},{"path":"build/shared-ua-entry/FAILURE.json","role":"shared-ua-entry-source-failure"}]
ADDED_PRIORITIES = ["build-source-batch-runner-stderr","build-source-batch-runner-json","build-source-batch-read-runner-stderr","build-source-batch-read-runner-json","source-cascade-source-failure","remaining-source-failure","parameters-source-failure","pool-source-failure","dropout-source-failure","gather-source-failure","pure-shrink-source-failure","batchnorm-source-failure","closed-round-source-failure","build-source-batch-runner-stdout","build-source-batch-supervisor-mirror-stdout","build-source-batch-read-runner-stdout","build-source-batch-read-supervisor-mirror-stdout","source-cascade-complete-source-report","remaining-complete-source-report","parameters-complete-source-report","pool-complete-source-report","dropout-complete-source-report","gather-complete-source-report","pure-shrink-complete-source-report","batchnorm-complete-source-report","closed-round-complete-source-report","shared-ua-entry-source-failure","shared-ua-entry-complete-source-report"]
ADDED_REQUIRED = ["build-source-batch-runner-json", "build-source-batch-read-runner-json"]
FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
          "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
          "GITHUB_WORKSPACE", "RUNNER_OS", "RUNNER_TEMP")
STATUS = "PASS_ACTUAL_FINAL_MAIN64_OBSERVING_SOURCE_AND_TWO_COLD_BUILD_ONLY"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def require_bound():
    require(type(SOURCE_PROFILE) is str and bool(SOURCE_PROFILE),
            "UNBOUND: the actual final SOURCE profile is required before input access")
    for name, pin in (("Q", COLD), ("Q-input", COLD_INPUT)):
        require(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["path"]) is str and pin["path"]
                and not pin["path"].startswith("/") and chr(92) not in pin["path"]
                and all(part not in ("", ".", "..") for part in pin["path"].split("/"))
                and type(pin["bytes"]) is int and pin["bytes"] > 0
                and type(pin["blob_sha"]) is str and len(pin["blob_sha"]) == 40
                and type(pin["sha256"]) is str and len(pin["sha256"]) == 64
                and all(c in "0123456789abcdef" for c in pin["blob_sha"] + pin["sha256"]),
                "UNBOUND: complete actual final " + name + " identity is required")
    require(type(EXECUTION_STEP_MINUTES) is int and EXECUTION_STEP_MINUTES > 0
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


def workflow_contract(repository, P, custody, W, I, bodies):
    require_bound()
    donor = P.decode(custody.read(repository / ORIGINAL_WORKFLOW_INPUT["path"],
                                  ORIGINAL_WORKFLOW_INPUT, 2 << 20))
    previous = dict(previous_observing_workflow=ORIGINAL_WORKFLOW,
                    previous_observing_preflight=ORIGINAL_PREFLIGHT,
                    previous_observing_workflow_input=ORIGINAL_WORKFLOW_INPUT)
    require(set(W) == set(donor) | set(previous) | {"archive_recovery", "main_thread_diagnostic"}
            and all(P.same(W[key], pin) for key, pin in previous.items())
            and set(W["programs"]) == set(donor["programs"])
            and set(W["inputs"]) == set(donor["inputs"])
            and all(P.same(W["programs"][key], pin) for key, pin in FIXED_PROGRAMS.items())
            and P.same(W["programs"]["cold"], COLD)
            and P.same(W["inputs"]["cold"], COLD_INPUT)
            and all(P.same(W["inputs"][key], donor["inputs"][key])
                    for key in donor["inputs"] if key != "cold")
            and P.same(W["qualification"], donor["qualification"])
            and P.same(W["actual_context"], donor["actual_context"])
            and donor["post_capture"]["profile_report_is_original_P_encode_ASCII_JSON"] is True
            and W["post_capture"]["profile_report_is_original_P_encode_ASCII_JSON"] is False
            and P.same(W["post_capture"], dict(
                donor["post_capture"], profile_report_is_original_P_encode_ASCII_JSON=False))
            and P.same(W["component_derivation"], donor["component_derivation"])
            and P.same(W["retained_files"], donor["retained_files"])
            and W["retained_commit"] == donor["retained_commit"]
            and W["retained_tree"] == donor["retained_tree"]
            and len(W["retained_files"]) == 68,
            "complete explicit original outer input fields and historical contracts")
    require(P.same(I["program"], COLD)
            and I["profile"] == SOURCE_PROFILE
            and I["build_driver_variant"] == DRIVER_VARIANT,
            "complete actual final Q input, not a draft or retargeted Conv input")
    expected = {}

    def add(pin):
        prior = expected.get(pin["path"])
        require(prior is None or P.same(prior, pin), "one fixed whole runtime identity per path")
        expected[pin["path"]] = pin

    for pin in donor["files"] + I["files"]:
        add(pin)
    for pin in (*previous.values(), *W["programs"].values(), COLD_INPUT,
                FINITE_STDOUT_TESTS, STDOUT_BEFORE_Q, ARCHIVE_COLLECTOR_CONTRACT,
                HEADER_FINITE_TESTS, HEADER_BEFORE_BATCH, HEADER_TEST_BATCH):
        add(pin)
    require([pin["path"] for pin in W["files"]] == sorted(expected)
            and all(P.same(pin, expected[pin["path"]]) for pin in W["files"]),
            "complete old outer and final Q union with exact new self/preflight/program roles")
    archive_contract = P.decode(bodies[ARCHIVE_COLLECTOR_CONTRACT["path"]])
    archive_roles, archive_priorities, archive_required = project_archive_recovery_roles(
        donor["emission_roles"] + ADDED_ROLES,
        donor["priority_roles"] + ADDED_PRIORITIES,
        donor["required_success_whole_roles"] + ADDED_REQUIRED)
    require(archive_contract["schema"] == "heptatorch.retained-r46.archive-collector-source-succession.v1"
            and P.same(W["archive_recovery"], archive_contract["workflow_field"])
            and P.same(archive_roles, archive_contract["after"]["emission_roles"])
            and P.same(archive_priorities, archive_contract["after"]["priority_roles"])
            and P.same(archive_required, archive_contract["after"]["required_success_whole_roles"]),
            "explicit archive logical5771 and selected86 physical evidence domain")
    require(P.same(W["main_thread_diagnostic"], MAIN_THREAD_DIAGNOSTIC)
            and P.same(I["source_batch_diagnostic_program"], MAIN_THREAD_DIAGNOSTIC["program"])
            and P.same(I["source_batch_diagnostic_input"], MAIN_THREAD_DIAGNOSTIC["input"])
            and P.same(I["source_batch_program"], MAIN_THREAD_DIAGNOSTIC["original_batch"])
            and P.same(I["source_batch_input"], MAIN_THREAD_DIAGNOSTIC["original_input"])
            and len(archive_roles) == 536
            and P.same(W["emission_roles"], archive_roles
                       + MAIN_THREAD_DIAGNOSTIC["optional_emission_roles"])
            and W["role_count"] == len(W["emission_roles"]) == 538
            and P.same(W["priority_roles"], archive_priorities)
            and len(W["priority_roles"]) == 209
            and P.same(W["required_success_whole_roles"], archive_required)
            and len(W["required_success_whole_roles"]) == 25
            and len({row["role"] for row in W["emission_roles"]}) == 538
            and W["console_bytes"] == donor["console_bytes"] == 2 << 20,
            "original536 unchanged, two separately optional bounded sidecars, original209/25 and2MiB")
    Q = module(bodies[COLD["path"]], repository / COLD["path"], "final_bound_cold_contract")
    Q.require_bound()
    require(Q.PROFILE == SOURCE_PROFILE and Q.PHASE_COUNT == 16
            and Q.RUN_PHASE_SECONDS == 10500 and Q.RUN_SECONDS == PHASE_SECONDS["run"]
            and Q.READ_SECONDS == PHASE_SECONDS["read"]
            and Q.CONTROLLER_SECONDS == CONTROLLER_SECONDS
            and P.same(Q.STAGES, ("cold-a", "cold-b"))
            and P.same(Q.MATERIALIZER, I["materializer"])
            and P.same(Q.MATERIALIZER_INPUT, I["materializer_input"])
            and P.same(Q.SOURCE_BATCH, I["source_batch_program"])
            and P.same(Q.SOURCE_BATCH_INPUT, I["source_batch_input"])
            and P.same(Q.SOURCE_BATCH_DIAGNOSTIC_PROGRAM, MAIN_THREAD_DIAGNOSTIC["program"])
            and P.same(Q.SOURCE_BATCH_DIAGNOSTIC_INPUT, MAIN_THREAD_DIAGNOSTIC["input"]),
            "actual bound Q and exact16-phase/run/read/controller contract")
    final = {role: I["final_source_" + role] for role in ("program", "input", "derivation", "ready")}
    require(all(P.same(final[role], getattr(Q, "FINAL_SOURCE_" + role.upper()))
                for role in final), "all actual Q final authority constants")
    FI = P.decode(bodies[final["input"]["path"]])
    FD = P.decode(bodies[final["derivation"]["path"]])
    FR = P.decode(bodies[final["ready"]["path"]])
    MI = P.decode(bodies[I["materializer_input"]["path"]])
    require(FI["profile"] == FD["profile"] == FR["profile"] == SOURCE_PROFILE
            and P.same(FI["program"], final["program"])
            and P.same(FD["program"], final["program"])
            and P.same(FR["program"], final["program"])
            and P.same(FI["derivation"], final["derivation"])
            and P.same(FR["input"], final["input"])
            and P.same(FR["derivation"], final["derivation"])
            and P.same(MI["final_source"], final)
            and MI["source_profile"] == SOURCE_PROFILE,
            "whole final SOURCE program/input/derivation/READY and M authority")
    counts = {}
    names = ("functions", "blocks", "instructions", "units", "external_calls")
    require(set(MI["final_census_paths"]) == set(names), "all five final derivation census locations")
    for name in names:
        route, value = MI["final_census_paths"][name], FD
        require(type(route) is list and route and all(type(key) is str and key for key in route),
                "explicit final census path")
        for key in route:
            require(type(value) is dict and key in value, "complete final derivation path exists")
            value = value[key]
        require(type(value) is int and value > 0, "typed actual final count")
        counts[name] = value
    require(P.same(counts, MI["final_census"])
            and counts["functions"] == 4403 and counts["units"] == 64
            and 0 < counts["external_calls"] < 32768
            and P.same(FI["source82"], FD["source82_after"])
            and P.same(FI["source82"], MI["source82_before"])
            and P.same(FI["client14"], MI["client14"])
            and P.same(FI["source_runtime"], FD["after_runtime"])
            and P.same(FI["source_runtime"], FR["after_runtime"])
            and P.same(FI["original14_limits"], I["limits"])
            and P.same(FI["original14_limits"], FD["original14_limits"])
            and P.same(FI["original14_limits"], FR["original14_limits"])
            and len(I["limits"]) == 14 and FI["qualification_transferred"] is False,
            "complete final maps, census and all original14 limits")
    require(P.same(W["build_scope"], I["build_scope"])
            and P.same(W["source_provider"], final["ready"])
            and P.same(W["source_runtime"], FI["source_runtime"])
            and all(W["build_scope"][name] == counts[name] for name in names)
            and W["build_scope"]["original_whole_unit_objects"] == len(I["unchanged_original_objects"]),
            "outer current source scope is entirely the sealed final authority")
    budget, old_budget = W["budget"], donor["budget"]
    require(P.same(budget, I["budget"])
            and P.same(W["phase_seconds"], PHASE_SECONDS)
            and W["controller_seconds"] == CONTROLLER_SECONDS
            and budget["phase_count"] == 16
            and budget["run_phase_cap_sum_seconds"] == 10500
            and budget["new_run_process_envelope_seconds"] == 11524
            and budget["independent_complete_reader_seconds"] == 600
            and budget["new_combined_parent_envelope_seconds"] == 12424
            and budget["explicit_supervisor_wait_seconds_all_phases_conservative"] == 16 * 31
            and budget["remaining_run_validation_io_margin_after_explicit_waits_seconds"] == 528,
            "same exact final Q and outer budgets")
    fixed_budget = (
        "builder_seconds_each", "tool_seconds_each", "controller_margin_seconds",
        "new_main_source_recovery_seconds", "original_SOURCE_run_seconds",
        "original_SOURCE_read_seconds", "original_archive_restore_seconds",
        "original_retained_child_seconds", "original_retained_driver_seconds",
        "outer_shell_kill_after_seconds", "preflight_and_emission_kill_after_seconds",
        "preflight_shell_seconds", "emission_shell_seconds",
        "explicit_supervisor_wait_seconds_per_phase_conservative")
    require(all(budget[key] == old_budget[key] for key in fixed_budget)
            and budget["outer_shell_timeout_seconds"] == CONTROLLER_SECONDS
                + old_budget["outer_shell_timeout_seconds"] - donor["controller_seconds"]
            and W["execution_step_minutes"] == budget["step_minutes"][4] == EXECUTION_STEP_MINUTES
            and budget["step_minutes"] == old_budget["step_minutes"][:4]
                + [EXECUTION_STEP_MINUTES] + old_budget["step_minutes"][5:]
            and budget["execution_step_margin_seconds"] == EXECUTION_STEP_MINUTES * 60 - CONTROLLER_SECONDS
            and budget["execution_step_margin_seconds"] >= old_budget["execution_step_margin_seconds"]
            and budget["total_step_minutes"] == sum(budget["step_minutes"])
            and W["job_minutes"] == budget["job_minutes"] == JOB_MINUTES
            and JOB_MINUTES - budget["total_step_minutes"]
                >= donor["job_minutes"] - old_budget["total_step_minutes"]
            and budget["actual_runtime_pending"] is True and budget["actual_duration_pending"] is True,
            "original ancillary caps and all original cleanup margins; new step/job must be explicit")
    return dict(input=FI, derivation=FD, ready=FR, materializer_input=MI,
                final_source_pins=final, counts=counts,
                original_object_expectations=I["unchanged_original_objects"])


def setup(repository, input_path, input_sha256, scope):
    require_bound()
    require(__debug__ and sys.version_info[:2] == (3, 12)
            and sys.implementation.name == "cpython" and sys.flags.isolated == 1
            and sys.flags.no_site == 1 and sys.dont_write_bytecode
            and sys.flags.optimize == 0, "actual CPython3.12 -I-S-B controller")
    repository, scope = Path(repository).resolve(strict=True), Path(scope).resolve(strict=True)
    P = module(initial_read(repository / UTILITY["path"], UTILITY),
               repository / UTILITY["path"], "main4396_original_workflow_utilities")
    custody = P.Custody()
    context = {key: os.environ[key] for key in FIELDS}
    require(all(type(value) is str and value for value in context.values())
            and context["GITHUB_ACTIONS"] == "true"
            and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
            and context["GITHUB_JOB"] == JOB and context["RUNNER_OS"] == "Linux"
            and platform.machine() == "x86_64"
            and repository == Path(context["GITHUB_WORKSPACE"]) / CURRENT
            and Path.cwd() == repository
            and scope == Path(context["GITHUB_WORKSPACE"]) /
                (JOB + "-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
            "all actual job fields, x86_64 and exact physical roots")
    require(custody.read(repository / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode(),
            "actual detached current checkout")
    require(P.same(P.decode(custody.read(scope / "current-job.json")), context),
            "complete actual preflight job context")
    path = Path(input_path).resolve(strict=True)
    require(path == repository / PREFIX / "workflow-input.json", "fixed workflow input path")
    raw = custody.read(path, limit=2 << 20)
    require(P.identity(raw)["sha256"] == input_sha256, "whole workflow input SHA")
    W = P.decode(raw)
    require(W["schema"] == SCHEMA and W["job"] == JOB and W["profile"] == SOURCE_PROFILE
            and W["build_driver_variant"] == DRIVER_VARIANT
            and P.same(W["programs"]["cold"], COLD)
            and P.same(W["inputs"]["cold"], COLD_INPUT)
            and P.same(W["programs"]["utilities"], UTILITY),
            "exact explicit final observing controller bindings")
    require(P.same(W["phase_seconds"], PHASE_SECONDS)
            and W["controller_seconds"] == CONTROLLER_SECONDS and W["job_minutes"] == JOB_MINUTES
            and W["execution_step_minutes"] == EXECUTION_STEP_MINUTES and W["console_bytes"] == 2 << 20,
            "fixed explicit composition budget and original console cap")
    names = [pin["path"] for pin in W["files"]]
    require(names == sorted(set(names)) and len(names) == W["file_count"]
            and sum(pin["bytes"] for pin in W["files"]) == W["full_file_bytes"],
            "whole runtime census")
    bodies, count = {}, 0
    for pin in W["files"]:
        target = P.relative(repository, pin["path"])
        body = custody.read(target, pin, 64 << 20)
        bodies[pin["path"]] = body
        if pin["path"].endswith(".py"):
            compile(body, str(target), "exec", dont_inherit=True, optimize=0)
            count += 1
    require(count == W["python_count"], "all complete runtime Python compiled")
    own = W["programs"]["workflow"]
    require(repository / own["path"] == Path(__file__).resolve(strict=True)
            and bodies[own["path"]] == custody.read(Path(__file__).resolve(), own),
            "whole executing workflow")
    I = P.decode(bodies[COLD_INPUT["path"]])
    workflow_contract(repository, P, custody, W, I, bodies)
    require(P.same(W["retained_files"], I["retained_files"])
            and W["retained_commit"] == I["retained_commit"]
            and W["retained_tree"] == I["retained_tree"]
            and all(P.same(next(pin for pin in W["files"] if pin["path"] == old["path"]), old)
                    for old in I["files"]), "entire cold closure and retained68 preserved")
    retained = Path(context["GITHUB_WORKSPACE"]) / RETAINED
    require(custody.read(retained / ".git/HEAD") == (W["retained_commit"] + "\n").encode(),
            "exact detached retained checkout")
    for pin in W["retained_files"]:
        custody.read(P.relative(retained, pin["path"]), pin, 64 << 20)
    S = module(bodies[W["programs"]["supervisor"]["path"]],
               repository / W["programs"]["supervisor"]["path"], "main4396_inner_supervisor")
    O = module(bodies[W["programs"]["parent_supervisor"]["path"]],
               repository / W["programs"]["parent_supervisor"]["path"], "main4396_parent_supervisor")
    interpreter = Path(sys.executable).resolve(strict=True)
    custody.read(interpreter)
    return repository, retained, scope, P, S, O, W, I, custody, bodies, context, str(interpreter)


def child_command(state, mode):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    return [interpreter, "-I", "-S", "-B", str(repository / COLD["path"]),
            "--mode", mode, "--repository", str(repository),
            "--input", str(repository / COLD_INPUT["path"]),
            "--input-sha256", COLD_INPUT["sha256"],
            "--retained-root", str(retained), "--output", str(scope / "build")]

def complete_result(state, label):
    require_bound()
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    authority = workflow_contract(repository, P, custody, W, I, bodies)
    counts, MI, FI = authority["counts"], authority["materializer_input"], authority["input"]
    phase = scope / ("phase-" + label)
    row = P.decode(custody.read(phase / "runner.stdout", limit=64 << 20))
    require(row["status"] == "PASS_COMPLETE_STOPPED_FINAL_MAIN64_OBSERVING_TWO_COLD_READBACK"
            and row["functions"] == counts["functions"] and row["units"] == counts["units"]
            and row["products_per_build"] == 68 and row["numerical_qualification"] is False
            and row["linked_HIA_image_executed"] is False,
            "whole exact final cold run/read stdout")
    path = scope / "build/REPORT.json"
    require(row["report"]["path"] == str(path), "same physical complete cold report")
    complete = custody.read(path, row["report"], 64 << 20)
    value = P.decode(complete)
    require(value["schema"] == "heptatorch.main64-final-observing-two-cold.report.v1"
            and value["status"] == "PASS_COMPLETE_FINAL_MAIN64_OBSERVING_SOURCE_AND_TWO_COLD_ONLY"
            and value["profile"] == SOURCE_PROFILE
            and value["build_driver_variant"] == DRIVER_VARIANT
            and value["functions"] == counts["functions"] and value["blocks"] == counts["blocks"]
            and value["instructions"] == counts["instructions"] and value["units"] == counts["units"]
            and value["tools_per_build"] == 65 and value["products_per_build"] == 68
            and value["original_unchanged_objects"] == len(authority["original_object_expectations"])
            and value["actual_external_relocations_per_build"] == counts["external_calls"]
            and value["all68_products_equal"] is True
            and value["cold_build_executed"] is True
            and value["linked_HIA_image_executed"] is False
            and value["public_client_merge_complete"] is True
            and value["complete_merged_client14"] is True
            and value["complete_SOURCE_chain"] is True
            and value["numerical_qualification"] is False
            and value["Torch_executed"] is False
            and value["historical_qualification_transferred"] is False,
            "complete actual final result and no numerical qualification")
    require(P.same(value["all14_limits"], I["limits"]) and value["retained68_complete"] is True,
            "all original build limits retained")
    require(len(value["terminals"]) == 16
            and [record["label"] for record in value["terminals"]][-4:]
                == ["source-batch", "source-batch-read", "cold-a", "cold-b"],
            "complete sixteen original/new SOURCE and cold process receipts")
    source = value["source"]
    admission = source["observing_SOURCE_admission"]
    final_authority = source["final_SOURCE_authority"]
    require(P.same(final_authority["input"], FI)
            and P.same(final_authority["derivation"], authority["derivation"])
            and P.same(final_authority["ready"], authority["ready"])
            and P.same(final_authority["counts"], counts)
            and P.same(final_authority["complete_authority_facts"], authority["final_source_pins"])
            and P.same(source["final_counts"], counts),
            "whole independently bound final SOURCE authority and census in the complete Q report")
    require(source["build_driver_variant"] == DRIVER_VARIANT
            and admission["status"] == "PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK"
            and admission["profile"] == "main64-nll-public-api-observing-source-v1"
            and admission["source_profile"] == SOURCE_PROFILE
            and admission["build_driver_variant"] == DRIVER_VARIANT
            and source["source_root"] == admission["source_root"]
                == str(scope / "build/observing-source/source82")
            and admission["client_root"] == str(scope / "build/shared-ua-entry/client14")
            and P.same(source["original_SOURCE_state"], admission["original_source_state"])
            and P.same(source["source82"], MI["source82_after"])
            and P.same(FI["source82"], MI["source82_before"])
            and P.same(source["complete_merged_client14"], MI["client14"])
            and P.same(admission["whole_client14"], MI["client14"])
            and len(source["source82"]) == 82
            and len(source["complete_merged_client14"]) == 14,
            "complete original Conv, final shared-UA-entry and observing SOURCE domains remain separate")
    object_admission, domain = admission["original_object_admission"], admission["original_object_domain"]
    require(P.same(source["original_object_admission"], object_admission)
            and P.same(source["original_object_domain"], domain)
            and P.same(object_admission["domain"], domain)
            and object_admission["candidate_root"] == str(scope / "build/shared-ua-entry/source82")
            and object_admission["status"] == "PASS_COMPLETE_PHYSICAL_ORIGINAL_OBJECT_DOMAIN_READ"
            and object_admission["physical_source82_whole_read"] is True
            and object_admission["physical_unit64_whole_read"] is True
            and object_admission["qualification_transferred"] is False
            and P.same(object_admission["source82"], FI["source82"])
            and P.same(domain["unchanged_original_objects"], authority["original_object_expectations"])
            and source["original_object_names"] == admission["original_object_names"]
                == sorted(authority["original_object_expectations"])
            and P.same(source["object_domain_transfer"], admission["object_domain_transfer"])
            and P.same(admission["object_domain_transfer"], dict(
                admission_root=str(scope / "build/shared-ua-entry/source82"),
                observing_root=str(scope / "build/observing-source/source82"),
                source82_before=FI["source82"], source82_after=source["source82"],
                changed_paths=["tools/current_runtime/build.py"], unchanged_file_count=81,
                whole_manifest_equal=True, all64_units_equal=True, complete_domain_equal=True,
                helper_invoked_on_observing_root=False, pure_authority_substituted=False,
                qualification_transferred=False)),
            "complete actual object authority and exact81-file domain transfer, never inherited25")
    admission_path = scope / "build/observing-source/SOURCE-ADMISSION.json"
    require(admission["report"]["fact"]["path"] == str(admission_path),
            "same physical complete final observing admission")
    admission_raw = custody.read(admission_path, admission["report"]["fact"]["identity"], 64 << 20)
    admission_value = admission["report"]["value"]
    require(P.same(custody.files[str(admission_path)], admission["report"]["fact"])
            and admission_raw == P.encode(admission_value)
            and P.same(P.decode(admission_raw), admission_value)
            and admission_value["schema"] == "heptatorch.main64-final-observing-source.admission.v1"
            and admission_value["status"] == "PASS_COMPLETE_FINAL_OBSERVING_SOURCE_ADMISSION"
            and admission_value["build_driver_variant"] == DRIVER_VARIANT
            and admission_value["original_source_root"] == str(scope / "build/shared-ua-entry/source82")
            and admission_value["observing_source_root"] == str(scope / "build/observing-source/source82")
            and P.same(admission_value["original14_limits"], I["limits"])
            and P.same(admission_value["source_checks"]["census"], counts)
            and P.same(admission_value["complete_final_SOURCE"], source["complete_final_SOURCE"])
            and P.same(source["complete_final_SOURCE"], admission["complete_final_SOURCE"])
            and admission_value["complete_independent_batch_readback"]["independent_batch_report_recomputed"] is True
            and admission["source_only"] is True
            and admission["compiler_executed"] is False
            and admission["linker_executed"] is False
            and admission["native_executed"] is False
            and admission["Torch_executed"] is False
            and admission["numerical_qualification"] is False
            and admission["compatibility_qualification"] is False
            and admission["qualification_transferred"] is False
            and admission["original_Q_modified"] is False
            and admission["original_batch_or_SOURCE_stages_modified"] is False,
            "entire saved final admission bytes, whole SOURCE readers and unchanged qualification")
    custody.stable()
    return dict(report=dict(path=str(path), **P.identity(complete)), value=value)


def run_workflow(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    phase, rows = "run", []
    report = dict(schema="heptatorch.main64-final-observing-two-cold.workflow-report.v1",
                  status="FAIL", job_context=context, phases=rows, numerical_qualification=False,
                  linked_HIA_image_executed=False, default_profile_promoted=False)
    try:
        reports = []
        for phase in ("run", "read"):
            observed = P.run_process(P.api(), custody, S, child_command(state, phase),
                scope / ("phase-" + phase), W["phase_seconds"][phase],
                repository, {0,1}, False)
            rows.append(dict(label=phase, complete_original_supervisor=observed))
            require(observed["value"]["exit_code"] == 0
                    and observed["value"]["stderr_bytes"] == 0,
                    "original cold child success with complete stopped streams")
            reports.append(complete_result(state, phase))
        require(P.same(reports[0], reports[1]), "entire run/read results equal after both stops")
        report.update(status=STATUS, complete_cold_report=reports[1]["report"],
                      all_original_phases_completed=True)
        custody.stable()
    except BaseException as error:
        report["error"] = dict(phase=phase, type=type(error).__name__, message=str(error),
                              traceback=traceback.format_exc())
    P.put_report(scope / "workflow-report.json", report)
    return report


def supervise_workflow(state, input_path, input_sha256):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    directory = scope / "controller-parent"
    directory.mkdir(mode=0o700)
    argv = [interpreter, "-I", "-S", "-B", str(repository / W["programs"]["workflow"]["path"]),
            "--mode", "run", "--repository", str(repository), "--input", str(input_path),
            "--input-sha256", input_sha256, "--scope", str(scope)]
    result = dict(schema="heptatorch.main64-final-observing-two-cold.stopped-workflow.v1",
                  status="FAIL", numerical_qualification=False, linked_HIA_image_executed=False)
    try:
        returned = O.execute(argv, directory, CONTROLLER_SECONDS, cwd=repository,
                             mirror_stderr=False, mirror_stdout=False)
        complete = P.stopped(P.api(), custody, O, directory, argv, CONTROLLER_SECONDS,
                             returned, {0,1}, False)
        result["complete_controller_supervisor"] = complete
        raw = custody.read(scope / "workflow-report.json", limit=64 << 20)
        value = P.decode(raw)
        result["complete_workflow_report"] = dict(path=str(scope / "workflow-report.json"),
                                                  **P.identity(raw))
        require(returned["exit_code"] == 0 and returned["stderr_bytes"] == 0
                and value["status"] == STATUS, "complete successful original controller")
        result.update(status=STATUS, source_cold_only=True)
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error),
                              traceback=traceback.format_exc())
    P.put_report(scope / "workflow-summary.json", result)
    return result


def retain_failed_tool(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    rows = []
    for label in ("cold-a", "cold-b"):
        root = scope / "build" / label / "native"
        path = root / "build.json"
        if not path.exists():
            continue
        raw = custody.read(path, limit=4 << 20)
        value = P.decode(raw)
        row = dict(label=label, report=dict(path=str(path), **P.identity(raw)),
                   status=value["status"])
        failed = [item for item in value.get("processes", [])
                  if item.get("exit_code") != 0 or item.get("timed_out")]
        if failed:
            item = failed[-1]
            row["last_failed_original_process"] = item
            row["streams"] = {}
            for role, name in (("stderr", item["name"] + ".stderr"),
                               ("stdout", "link.stdout" if item["name"] == "link"
                                else item["name"] + ".o")):
                actual = root / name
                if actual.exists():
                    body = custody.read(actual, limit=64 << 20)
                    row["streams"][role] = dict(path=str(actual), **P.identity(body))
                    target = scope / (label + "-failed-tool." + role)
                    require(not target.exists(), "fresh complete failed-stream retention")
                    P.put(target, body)
        rows.append(row)
    observing = []
    summary = scope / "workflow-summary.json"
    completed = summary.exists() and P.decode(custody.read(summary, limit=64 << 20))["status"] == STATUS
    for name in ("SOURCE-ADMISSION.json", "FAILURE.json"):
        path = scope / "build/observing-source" / name
        if not path.exists():
            observing.append(dict(path=str(path), state="MISSING", qualification=False))
            continue
        raw = custody.read(path, limit=64 << 20)
        value = P.decode(raw)
        require(raw == P.encode(value), "entire canonical observing SOURCE evidence")
        row = dict(path=str(path), state="COMPLETE", identity=P.identity(raw),
                   original_file_retained=True, qualification=False)
        if completed and name == "SOURCE-ADMISSION.json":
            row["complete_value_in_successful_cold_report"] = True
        else:
            row["value"] = value
        observing.append(row)
    P.put_report(scope / "failed-tool-retention.json",
        dict(schema="heptatorch.main4396-observing-failed-tool-retention.v1", records=rows,
             observing_SOURCE_evidence=observing,
             original_failures_preserved=True, numerical_qualification=False))


def seal_common_report(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    raw = custody.read(scope / "build/REPORT.json", limit=64 << 20)
    body = gzip.compress(raw, compresslevel=9, mtime=0)
    P.put(scope / "complete-cold-report.json.gz", body)
    actual = custody.read(scope / "complete-cold-report.json.gz", limit=64 << 20)
    require(gzip.decompress(actual) == raw, "whole common-report gzip inverse")
    P.put_report(scope / "complete-cold-report-encoding.json",
        dict(schema="heptatorch.main4396-complete-report-encoding.v1",
             original=dict(path=str(scope / "build/REPORT.json"), **P.identity(raw)),
             compressed=dict(path=str(scope / "complete-cold-report.json.gz"), **P.identity(body)),
             complete_decompressed_body_equal=True, original_file_retained=True,
             partial_payload_is_not_complete=True))


def emit_workflow(state):
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    stop_error = None
    root_receipt = scope / "controller-parent/runner.json"
    if root_receipt.exists():
        try:
            saved = P.decode(custody.read(root_receipt, limit=4 << 20))
            P.stopped(P.api(), custody, O, root_receipt.parent, saved["argv"], CONTROLLER_SECONDS,
                      saved, {0,1}, False)
        except BaseException as error:
            stop_error = error
            P.put_report(scope / "emission-stop-error.json",
                dict(type=type(error).__name__, message=str(error),
                     traceback=traceback.format_exc(), qualification=False))
    try:
        retain_failed_tool(state)
    except BaseException as error:
        P.put_report(scope / "failed-tool-retention-error.json",
            dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        if stop_error is None:
            stop_error = error
    success = False
    if (scope / "workflow-summary.json").exists():
        success = P.decode(custody.read(scope / "workflow-summary.json",
                                       limit=64 << 20))["status"] == STATUS
    if success and stop_error is None:
        seal_common_report(state)
    E = module(bodies[W["programs"]["emitter"]["path"]],
               repository / W["programs"]["emitter"]["path"], "main4396_complete_emitter")
    require(E.LIMIT == W["console_bytes"] == 2 << 20, "original single2MiB console limit")
    # Optional diagnostics share the same original2MiB admission; INDEX is not a body.
    emission_priority = (W["priority_roles"]
                         + W["main_thread_diagnostic"]["optional_priority_roles"])
    E.ROLE_PRIORITY = {name:index for index,name in enumerate(emission_priority)}
    roles = [(row["role"], row["path"]) for row in W["emission_roles"]]
    result = E.emit_complete_or_index(scope, roles, sys.stdout.buffer)
    P.put_report(scope / "emission-index.json", result)
    if stop_error is not None:
        raise stop_error
    if success:
        modes = {row["role"]:row["mode"] for row in result["entries"]}
        require(all(modes.get(role) == "complete" for role in W["required_success_whole_roles"]),
                "successful cold workflow requires all selected complete evidence bodies")
    return result


def main():
    require_bound()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "supervise", "emit"), required=True)
    for name in ("repository", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    state = setup(args.repository, args.input, args.input_sha256, args.scope)
    if args.mode == "emit":
        emit_workflow(state)
        return 0
    repository, retained, scope, P, S, O, W, I, custody, bodies, context, interpreter = state
    preflight = P.decode(custody.read(scope / "preflight-report.json", limit=2 << 20))
    finite = preflight.get("finite_stdout_tests")
    require(preflight.get("status") == "PASS_ACTUAL_COMPLETE_OPERATOR_PROFILE_PREFLIGHT"
            and type(finite) is dict
            and finite.get("schema") == "heptatorch.finite-cli-stdout-tests.v1"
            and finite.get("status") == "PASS_FINITE_CLI_STDOUT_TESTS"
            and P.same(finite.get("program"), FINITE_STDOUT_TESTS)
            and P.same(finite.get("before_Q"), STDOUT_BEFORE_Q)
            and finite.get("declared_test_methods") == FINITE_STDOUT_TEST_METHODS
            and finite.get("invocation_attempted") is True and finite.get("returned") is True
            and type(finite.get("exit_code")) is int and finite["exit_code"] == 0
            and finite.get("stdout_role") == "preflight-stdout"
            and finite.get("stderr_role") == "preflight-stderr"
            and finite.get("argv") == [
                str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                str(repository / FINITE_STDOUT_TESTS["path"]), "--repository", str(repository)],
            "complete fixed finite CLI stdout test invocation succeeded before builds")
    result = (run_workflow(state) if args.mode == "run" else
              supervise_workflow(state, Path(args.input).resolve(strict=True), args.input_sha256))
    sys.stdout.buffer.write(state[3].encode(dict(status=result["status"],
                                                numerical_qualification=False)))
    return 0 if result["status"] == STATUS else 1


if __name__ == "__main__":
    raise SystemExit(main())
