#!/usr/bin/env python3
"""Run one independent current110 CI stage with observed cgroup limits."""
import argparse
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import pwd
import re
import resource
import stat
import subprocess
import sys
import time
import traceback
import zlib

MEMORY_MAX = 4294967296
WALL_SECONDS = 600
CONTROLS = "tools/current_runtime/current110_toolchain"
ENTRY = "tools/current_runtime/current110.py"
ENTRY_PIN = (11424, "8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91")
PROFILE = "runtime/current110/PROFILE.json"
PROFILE_PIN = (21724, "f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431")
MACHINE = "tools/current_runtime/current110_machine64.py"
MACHINE_PIN = (42267, "0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97")
API112 = "tools/current_runtime/current110_api112.py"
API112_PIN = (14359, "517d29c3e6612f39812aaa63f4e718b4e76885b78eb317a497eba1bef55d414c")
API112_INPUT_PINS = {
    "ADMISSION.py": (19478, "fc25f27055fabe67e4d329f2c27fd99f687f6191159dddc3847ff375fa585a17"),
    "ORIGINAL_CONTROLLER.py": (12176, "5794d5bad47d7fd4bec16a89c33b663b452401166f7c554748d3eefe0f1be4b2"),
    "ORIGINAL_LAUNCH.json": (543750, "23dbc1d592cea19bd7ae43c7c4a3a51bdb2702c584f9e07be7b0f77e5ca81fd8"),
    "ORIGINAL_PATCH.json": (427867, "aa9d8eb38543eed596dfadc931af74affba0a752e944dacc4c671bd0c5af32a3"),
    "ORIGINAL_PLAN.json": (58357, "432a394960e1523a9c09c3d53d7396eec71360fa3efc9ebeb2234f9af5d1c3d4"),
    "ORIGINAL_REQUEST.json": (503290, "87bddbaf86d871853defb0747c3ae3929202997f67adc443b2f40c93a2ea0d53"),
    "REQUIRED_TEN_FUNCTIONS.json": (103547, "45f891d288a03aa98d02d6a7d288b78ad0b014803499c1df272da34d2888a3be"),
    "CI_ADMISSION.py": (34307, "350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0"),
    "FACTORY.py": (12157, "31a27d7f48d44c45b3e3a16b0d77e926e21ae865082a2dc89a1363bee55d1258"),
}
SGD_LIFECYCLE = "tools/current_runtime/current110_sgd_lifecycle.py"
SGD_LIFECYCLE_PIN = (24328, "e4118c421f13cf06f4bc980d8bdc812b137c33b5d10656dfee9b64501a728ea2")
SGD_LIFECYCLE_INPUT_PINS = {
    "CI_BRIDGE.py": (7503, "62f0b8343bcd5defee23d0b039f3e2e4c23a82f7364d406f10dce2c361234904"),
    "SGD_RUN.py": (9449, "f7ddfe517900fa177e43f28e1350e026260b4f189734752e13a3f48df09c0a94"),
    "SGD_RUN_WHOLE_INVERSE.json": (22566, "2ad6e89f67c4c85263b80a8000b5a0910c6db90d2909c2b7812c0e00ac73b2ec"),
    "original/tests/integrated_compat_r53_v1/common.py": (7829, "2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392"),
    "original/tests/integrated_compat_r53_v1/verify.py": (15075, "cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f"),
    "original/tests/integrated_compat_r53_v1/FROZEN_INPUTS.json": (4465, "035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e"),
    "original/tests/integrated_compat_r53_v1/FIXED_PLANS.json": (52729, "2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c"),
    "original/tests/integrated_sgd_names_r54_v1/run.py": (8362, "f08d5f81c6ef57686ba82b4ec5dbf23fd12f96c4b1e14be29b11d847b33a2f64"),
    "original/tests/integrated_sgd_names_r54_v1/qualify_current_c8fd.py": (9669, "88e70ff46067aa064a7a18ed347d79a15df5bcc6f17dfc8a0a379f67891850fe"),
    "original/tests/integrated_sgd_names_r54_v1/cases.py": (7869, "bd7b7d865a1cabbe7040f18c5bb52467235d99c95fabb9ff23f25eb6d78f0ad2"),
    "original/tests/integrated_sgd_names_r54_v1/oracle.py": (2572, "ae442ae215e38f0a608ed8eed7a1d2ca27fe15588f5c98704fc4e8b8f315c5be"),
    "original/tests/integrated_sgd_names_r54_v1/EXPECTED.json": (66197, "0300d063db4d4288b3b32238ec4256d2da1669e8e331e06f8484ba98e2754630"),
    "original/tests/integrated_sgd_names_r54_v1/FROZEN_INPUTS.json": (4204, "e6e19ad9e7aba9761ef589e71d105fd62c91dd4a801e0fd6b0cd94d6733ccc49"),
    "original/tests/python_sgd_lifecycle_r52_v1/run.py": (15035, "ce6602739995aa0b6bacfc411d6eb0a71523b8e1c5fba1ddfb1991ed98cbbcae"),
    "original/tests/page_cursor_native_r53_v1/run.py": (18870, "a42abb0ead7f798b184256648e7d25f405ea5c2166143b533d1af58188a26f3d"),
    "original/tests/f32_multiaxis_sum_r53_v1/run.py": (14283, "fb3e3f9124eef048730542e6f5d5998dc1dae3a9e236431f56bed374e90f92a7"),
    "original/tests/integrated_sgd_names_r54_v1/qualify.py": (8126, "14d60e57bda8935fe03dc33132847bfd0e4fc14e9900c51b28c4bbc319a7d97f"),
    "original/tests/python_adam_gradient_lifecycle_r53_v1/run.py": (17619, "3a444924f59e17e6bab830917736d7fc4b3b1f5eff256dd0e73eeea80da306b6"),
    "original/tests/python_adam_gradient_lifecycle_r53_v1/truthiness.py": (7973, "acd7e8c426492fe7c7c88f2d6ea5895161dc990a615dd1312017f36c51a56bc5"),
    "original/tests/python_requires_grad_attribute_r53_v2/run.py": (13442, "838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813"),
    "original/tools/current_runtime/integrated_sgd_names_r54_v1/ci.py": (4729, "1642e5215dbfab6ce6547497e6c5d1feed1643acafde729aeff71bc86284898e"),
    "original/tools/current_runtime/integrated_sgd_names_r54_v1/upstream/LICENSE": (3464, "bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43"),
    "original/tools/current_runtime/integrated_sgd_names_r54_v1/upstream/optimizer.py": (52695, "4b0ecf48fa034f60e6ac1e5055846bbc907ec63c2f174b1bb81472354593075b"),
    "original/tools/current_runtime/integrated_sgd_names_r54_v1/upstream/sgd.py": (20307, "a187e9eded4e5b6ac269b8000fe18688b84a8bad53be9daa670f73ab5456fd08"),
}
COPY_FIXED = "tools/current_runtime/current110_copy_fixed.py"
COPY_FIXED_PIN = (34466, "14c373cb9d75b518cf8c27a7650a690742f56e9cc5140058814dd92cd28a4015")
COPY_FIXED_INPUTS = "tests/current110_copy_fixed/FROZEN_INPUTS.json"
COPY_FIXED_INPUTS_PIN = (13569, "a5a4985e4e7d87a6036e35c74958e1fb14b1ae526f640da1fe16f2124bad61ed")
ORIGINAL3043 = "tools/current_runtime/current110_original3043.py"
ORIGINAL3043_PIN = (36567, "a8cebfa4f0afd4dc88d6d8b3b6bd038f8830148f8f358ba5011a9e104aa6fd74")
ORIGINAL3043_INPUTS = "tests/current110_original3043/FROZEN_INPUTS.json"
ORIGINAL3043_INPUTS_PIN = (7499, "9452a4f642076023c9b247e8c311a5d5b60003f8cbfd41f7f3c4bdbdc09b8bcc")
SOURCE_PINS = {
    "BUILD.py": (10159, "d19ba230eb0d3975add4b67086cfce5251a9322e1f24ee0c1a4ae3688b32a4f4"),
    "audit.py": (6906, "348d654ea3b728f4e741a75a01d699178264db26eacda6b0de1da4177c5ef694"),
    "bootstrap.py": (3585, "8624652b36f60ebd9bcdcccf490af3a8c6520fcf3c78a39aeba08d0aa9d0dac6"),
    "image16_source.py": (4069, "399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"),
    "page_stack_source.py": (7824, "d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"),
    "entropy.hepta": (307121, "7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"),
    "bootstrap.tar.xz": (292156, "9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641"),
}
TOOLS = {
    "inputs/stack-module-compiler": (729088, "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
    "inputs/bootstrap-bridge": (421888, "caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286"),
    "parent-linker": (450560, "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"),
    "candidate-linker": (450560, "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def plain_path(path):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path refused: " + str(path))
    return path


def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def read(path, expected=None):
    path = plain_path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode), "ordinary file required: " + str(path))
        if expected is not None:
            need(before.st_size == expected[0], "wrong input length: " + str(path))
        blocks = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            blocks.append(block)
        raw = b"".join(blocks)
        after = os.fstat(fd)
        need(version(before) == version(after) == version(path.lstat()), "input changed: " + str(path))
        need(len(raw) == before.st_size, "whole input EOF required: " + str(path))
        if expected is not None:
            need((len(raw), identity(raw)["sha256"]) == expected, "whole input digest differs: " + str(path))
        return raw, {"path": str(path), **identity(raw), "version": list(version(after))}
    finally:
        os.close(fd)


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete output readback required")
    return identity(raw)


def duration_seconds(value):
    units = {"us": Decimal("0.000001"), "ms": Decimal("0.001"), "s": Decimal(1),
             "min": Decimal(60), "h": Decimal(3600), "d": Decimal(86400)}
    position, total = 0, Decimal(0)
    for match in re.finditer(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)", value):
        need(not value[position:match.start()].strip(), "unsupported systemd duration")
        total += Decimal(match[1]) * units[match[2]]
        position = match.end()
    need(position and not value[position:].strip(), "incomplete systemd duration")
    return total

def observe_limits(unit, expected_nice, memory_max=MEMORY_MAX, wall_seconds=WALL_SECONDS):
    need(re.fullmatch(r"heptatorch-current110-(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical)-[0-9]+-[0-9]+", unit),
         "explicit CI stage service name required")
    cgroup_text = Path("/proc/self/cgroup").read_text()
    rows = [line[3:] for line in cgroup_text.splitlines() if line.startswith("0::")]
    need(len(rows) == 1, "one unified cgroup required")
    relative = PurePosixPath(rows[0])
    need(relative.is_absolute() and ".." not in relative.parts and str(relative) == rows[0],
         "canonical cgroup required")
    cgroup = Path("/sys/fs/cgroup").joinpath(*relative.parts[1:])
    memory = (cgroup / "memory.max").read_text().strip()
    need(memory == str(memory_max), "observed aggregate memory.max must equal the exact stage budget")
    nice = os.getpriority(os.PRIO_PROCESS, 0)
    need(nice == expected_nice, "observed process nice differs from the stage policy")
    names = ("MemoryMax", "RuntimeMaxUSec", "Nice", "KillMode", "User", "ControlGroup",
             "ExecMainPID", "CPUQuotaPerSecUSec")
    command = ["/usr/bin/systemctl", "show", unit] + ["--property=" + name for name in names]
    result = subprocess.run(command, capture_output=True, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    need(result.returncode == 0 and not result.stderr, "actual service property read failed")
    properties = {}
    for line in result.stdout.decode("utf-8", "strict").splitlines():
        key, value = line.split("=", 1)
        need(key in names and key not in properties, "unique requested service properties required")
        properties[key] = value
    need(set(properties) == set(names), "complete service property response required")
    need(properties["MemoryMax"] == memory and properties["Nice"] == str(expected_nice)
         and duration_seconds(properties["RuntimeMaxUSec"]) == wall_seconds
         and properties["KillMode"] == "control-group"
         and properties["ControlGroup"] == rows[0]
         and properties["ExecMainPID"] == str(os.getpid())
         and properties["User"] in (str(os.geteuid()), pwd.getpwuid(os.geteuid()).pw_name)
         and properties["CPUQuotaPerSecUSec"] == "infinity",
         "actual service limits, owner, or process identity differ")
    need(resource.getrlimit(resource.RLIMIT_CPU) == (resource.RLIM_INFINITY, resource.RLIM_INFINITY),
         "no additional per-process CPU quota")
    cpu_limits = []
    for parent in (cgroup, *cgroup.parents):
        if parent != Path("/sys/fs/cgroup") and Path("/sys/fs/cgroup") not in parent.parents:
            break
        maximum = parent / "cpu.max"
        if maximum.exists():
            raw = maximum.read_text().strip()
            quota, period = raw.split()
            need((quota == "max" or quota.isdecimal()) and period.isdecimal() and int(period) > 0,
                 "valid actual CPU controller record required")
            cpu_limits.append({"cgroup": str(parent), "cpu_max": raw, "quota": quota, "period": int(period)})
    need(cpu_limits and cpu_limits[0]["cgroup"] == str(cgroup) and cpu_limits[0]["quota"] == "max",
         "the stage must not impose a CPU quota")
    return {"aggregate_memory_max_bytes": memory_max, "runtime_max_seconds": wall_seconds,
            "nice": nice, "service_CPU_quota": None, "ancestor_CPU_limits": cpu_limits,
            "service": unit, "properties": properties,
            "systemctl_argv": command, "systemctl_stdout": result.stdout.decode(),
            "systemctl_stderr": result.stderr.decode(), "cgroup": rows[0],
            "cgroup_membership": cgroup_text,
            "memory_events_before": (cgroup / "memory.events").read_text()}


def child(argv, root, output, cgroup_name):
    stdout_path, stderr_path = output / "child.stdout", output / "child.stderr"
    environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}
    start = time.monotonic()
    with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                   cwd=root, env=environment)
        code = process.wait()
        stdout.flush()
        stderr.flush()
        os.fsync(stdout.fileno())
        os.fsync(stderr.fileno())
    cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(cgroup_name).parts[1:])
    members = (cgroup / "cgroup.procs").read_text()
    pids = {int(value) for value in members.split()}
    child_cgroups = sorted(str(path) for path in cgroup.iterdir() if path.is_dir())
    descendants_gone = pids == {os.getpid()} and not child_cgroups
    if not descendants_gone:
        save(output / "CHILD.json", {"argv": argv, "pid": process.pid, "exit_code": code,
             "cgroup_members_after_child_exit": members, "child_cgroups": child_cgroups,
             "stdout_EOF": False, "stderr_EOF": False,
             "status": "FAIL_LIVE_CGROUP_DESCENDANTS_AFTER_CHILD_EXIT"})
        raise ValueError("complete stream EOF unavailable: cgroup descendants remain")
    _, out_row = read(stdout_path)
    _, err_row = read(stderr_path)
    record = {"argv": argv, "cwd": str(root), "environment": environment, "pid": process.pid,
              "exit_code": code, "elapsed_seconds": time.monotonic() - start, "child_reaped": True,
              "stdout": out_row, "stderr": err_row, "stdout_EOF": True, "stderr_EOF": True,
              "cgroup_members_after_child_exit": members, "child_cgroups": child_cgroups,
              "all_child_processes_terminated": descendants_gone,
              "outer_timeout_enforcer": "observed systemd RuntimeMaxUSec; whole cgroup KillMode"}
    save(output / "CHILD.json", record)
    return code, read(stdout_path)[0], read(stderr_path)[0], record


def complete_machine_result(result, native_result, output, bind):
    need(result["schema"] == "heptatorch.current110.ci-machine64.v1"
         and result["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"
         and result["units_decoded"] == 64 and result["error"] is None and result["observed_nice"] == 19
         and result["execution_origin"] == "new-independent-CI-execution"
         and result["historical_H_job_completion_claimed"] is False,
         "complete new CI all64 machine result required")
    for key in ("all_inputs_unchanged", "all110_files_fully_read", "all65_products_fully_read",
                "all64_call_matrices_recomputed", "all64_machine_frames_decoded",
                "whole_stack_longest_path_recomputed", "all14_limits_unchanged",
                "original65_process_records_fully_verified", "original65_child_argv_cwd_env_runtime_observed",
                "all_canonical_input_versions_unchanged", "all_ci_metadata_versions_unchanged"):
        need(result[key] is True, "complete machine predicate: " + key)
    need(result["native"] == native_result["native"] and result["original65"] == native_result["build"]
         and result["runtime_qualified"] is False and result["native_execution"] is False
         and result["full_SOURCE_admission"] is None and result["numerical_qualification"] is None,
         "this same CI65 image remains unqualified for application semantics")
    result_root = output / "result"
    def whole_row(row, name):
        need(set(row) == {"path", "bytes", "sha256"}
             and row["path"] == str(result_root / name)
             and type(row["bytes"]) is int and row["bytes"] >= 0,
             "exact new machine output row")
        return bind(result_root / name, (row["bytes"], row["sha256"]))
    for key, name in (("request", "REQUEST.json"), ("source_index", "CANONICAL_SOURCE_INDEX.json"),
                      ("complete_ci65_binding", "COMPLETE_CI65_ACTUAL_BINDING.json"),
                      ("complete_current_image_startup_stack", "COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json")):
        whole_row(result[key], name)
    handoff = parse(bind(result_root / "HANDOFF.json"))
    whole_row(handoff["report"], "REPORT.json")
    need(handoff["status"] == result["status"] and handoff["native"] == result["native"]
         and handoff["source_index"] == result["source_index"]
         and handoff["complete_machine_proof"] == result["complete_machine_proof"]
         and handoff["full_SOURCE_admission"] is None and handoff["numerical_qualification"] is None,
         "complete actual machine handoff")
    packed = whole_row(result["complete_machine_proof"]["compressed"], "COMPLETE64_MACHINE_STACK_PROOF.json.zlib")
    expected = result["complete_machine_proof"]["decoded"]
    need(set(expected) == {"bytes", "sha256"} and type(expected["bytes"]) is int
         and 0 < expected["bytes"] <= 268435456, "bounded complete machine proof")
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed, expected["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and identity(raw) == expected, "entire single zlib machine proof identity")
    proof = parse(raw)
    need((json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n").encode() == raw,
         "complete machine proof JSON bytes preserved")
    need(proof["schema"] == "heptatorch.current110.ci-machine64.complete-proof.v1"
         and proof["execution_origin"] == result["execution_origin"]
         and proof["source_index"] == result["source_index"] and proof["native"] == result["native"]
         and proof["original_build"] == result["original65"]
         and proof["original_limits"] == result["original_limits"]
         and proof["complete_ci65_binding"] == result["complete_ci65_binding"]
         and proof["original_processes"] == native_result["preserved_original_process_records"]
         and proof["runtime_observed_children"] == native_result["children"]
         and len(proof["units"]) == 64 and proof["all64_call_matrices_recomputed"] is True
         and proof["all64_machine_frames_decoded"] is True
         and proof["original65_child_argv_cwd_env_runtime_observed"] is True
         and proof["native_executed"] is False and proof["historical_H_job_completion_claimed"] is False
         and proof["full_SOURCE_admission"] is None and proof["numerical_qualification"] is None,
         "complete proof belongs to this entire new CI65")
    paths = proof["complete_stack"]["per_function_path_bytes"]
    expected_paths = {str(i) + ":" + str(j) for i, unit in enumerate(proof["units"])
                      for j, _ in enumerate(unit["decoded"]["records"])}
    need(paths and set(paths) == expected_paths
         and max(paths.values()) == result["stack"]["maximum_path_bytes"]
         and all(type(value) is int and 0 <= value <= result["stack"]["maximum_path_bytes"] for value in paths.values())
         and {k: v for k, v in proof["complete_stack"].items() if k != "per_function_path_bytes"} == result["stack"],
         "every decoded function path retained in the complete proof")
    return {"complete_machine_proof": result["complete_machine_proof"],
            "full_decoded_proof_verified": True, "all_function_paths": len(paths),
            "all_original_processes": len(proof["original_processes"]), "all_units": len(proof["units"])}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("stage", choices=("source", "toolchain", "native", "machine", "api112", "copy112", "fixed208", "sgd-lifecycle", "original3043-matching", "original3043-canonical"))
    parser.add_argument("--unit", required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--toolchain", type=Path)
    parser.add_argument("--supervisor", type=Path)
    parser.add_argument("--supervisor-bytes", type=int)
    parser.add_argument("--supervisor-sha256")
    parser.add_argument("--native-report", type=Path)
    parser.add_argument("--machine-report", type=Path)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled standard-library execution required")
    root, output = plain_path(args.repo), plain_path(args.output)
    need(re.fullmatch(r"[0-9a-f]{40}", args.head), "fixed checkout commit required")
    need(not output.exists() and root != output and root not in output.parents and output not in root.parents,
         "fresh CI output outside the repository required")
    output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.current110.independent-ci-stage.v1", "status": "FAIL",
              "stage": args.stage, "head": args.head, "input_files": [],
              "H_original_job_completed": False, "runtime_qualified": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "START.json", dict(report))
    watched = []
    def bind(path, pin=None):
        raw, row = read(path, pin)
        try:
            relative = plain_path(path).relative_to(root).as_posix()
        except ValueError:
            relative = None
        if relative is not None:
            command = ["/usr/bin/git", "--no-replace-objects", "-C", str(root),
                       "cat-file", "blob", args.head + ":" + relative]
            original = subprocess.check_output(command, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            need(original == raw, "committed input differs from working file: " + relative)
            row["commit_path"] = relative
            row["whole_commit_blob_equal"] = True
            row["git_blob_sha1"] = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        watched.append((path, raw, row))
        report["input_files"].append(row)
        return raw
    failure = None
    try:
        bind(Path(__file__))
        actual_head = subprocess.check_output(["/usr/bin/git", "-C", str(root), "rev-parse", "HEAD"],
                                              timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip()
        need(actual_head == args.head, "checkout differs from requested commit")
        report["limits"] = observe_limits(args.unit, 19 if args.stage in ("toolchain", "machine", "api112", "copy112", "fixed208", "sgd-lifecycle") else 0,
                                         536870912 if args.stage == "api112" else MEMORY_MAX,
                                         130 if args.stage == "api112" else 900 if args.stage == "sgd-lifecycle" else 420 if args.stage in ("copy112", "fixed208") else 1300 if args.stage.startswith("original3043-") else WALL_SECONDS)
        save(output / "OBSERVED_LIMITS.json", report["limits"])
        report["python"] = {"executable": sys.executable, "version": sys.version,
                            "platform": platform.platform(), "machine": platform.machine()}
        report["python"]["image"] = read(Path(sys.executable).resolve())[1]
        if args.stage == "toolchain":
            controls = root / CONTROLS
            for name, pin in SOURCE_PINS.items():
                bind(controls / name, pin)
            command = [sys.executable, "-I", "-S", "-B", str(controls / "BUILD.py"),
                       "--repo", str(controls), "--bootstrap-capsule", str(controls / "bootstrap.tar.xz"),
                       "--output", str(output / "build"), "--expected-native", TOOLS["candidate-linker"][1]]
        else:
            bind(root / PROFILE, PROFILE_PIN)
            bind(root / ENTRY, ENTRY_PIN)
            if args.stage == "source":
                command = [sys.executable, "-I", "-S", "-B", str(root / ENTRY),
                           "--package", str(root / "runtime/current110"), "check"]
            elif args.stage == "machine":
                need(args.native_report is not None, "actual completed CI65 report required")
                native_report = plain_path(args.native_report)
                need(native_report.name == "REPORT.json" and native_report.parent.name == "result",
                     "exact native stage result path")
                native_root = native_report.parent.parent
                need(native_root.name == "native" and native_root.parent == output.parent
                     and output.name == "machine", "same CI run output roots")
                native_outer = parse(bind(native_root / "REPORT.json"))
                native_result = parse(bind(native_report))
                need(native_outer["schema"] == report["schema"] and native_outer["stage"] == "native"
                     and native_outer["head"] == args.head
                     and native_outer["status"] == "PASS_INDEPENDENT_NATIVE_BUILD_ONLY"
                     and native_outer["all_watched_inputs_unchanged"] is True
                     and native_outer["native_result"] == native_result
                     and native_outer["limits"]["aggregate_memory_max_bytes"] == MEMORY_MAX
                     and native_outer["limits"]["runtime_max_seconds"] == WALL_SECONDS
                     and native_outer["limits"]["nice"] == 0
                     and native_outer["limits"]["service_CPU_quota"] is None,
                     "same new completed CI65 with observed original resource limits")
                p = native_outer["process"]
                need(p["exit_code"] == 0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                     and p["all_child_processes_terminated"] is True and p["stderr"]["bytes"] == 0,
                     "actual native supervisor complete exit and stream EOF")
                bind(root / MACHINE, MACHINE_PIN)
                command = [sys.executable, "-I", "-S", "-B", str(root / MACHINE),
                           "--package", str(root / "runtime/current110"), "--report", str(native_report),
                           "--output", str(output / "result")]
            elif args.stage in ("api112", "copy112", "fixed208", "sgd-lifecycle", "original3043-matching", "original3043-canonical"):
                need(args.native_report is not None and args.machine_report is not None,
                     "actual complete new CI65 and machine64 reports required")
                native_report = plain_path(args.native_report)
                machine_report = plain_path(args.machine_report)
                native_root, machine_root = native_report.parent.parent, machine_report.parent.parent
                need(native_report.name == machine_report.name == "REPORT.json"
                     and native_report.parent.name == machine_report.parent.name == "result"
                     and native_root.name == "native" and machine_root.name == "machine"
                     and native_root.parent == machine_root.parent == output.parent
                     and output.name == args.stage, "one explicit CI run and new family output")
                native_outer = parse(bind(native_root / "REPORT.json"))
                native_result = parse(bind(native_report))
                machine_outer = parse(bind(machine_root / "REPORT.json"))
                machine_result = parse(bind(machine_report))
                for previous, stage_name, expected, child_result in (
                    (native_outer, "native", "PASS_INDEPENDENT_NATIVE_BUILD_ONLY", native_result),
                    (machine_outer, "machine", "PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY", machine_result)):
                    need(previous["schema"] == report["schema"] and previous["stage"] == stage_name
                         and previous["head"] == args.head and previous["status"] == expected
                         and previous["all_watched_inputs_unchanged"] is True
                         and previous["native_result" if stage_name == "native" else "machine_result"] == child_result,
                         "whole previous genuine CI stage")
                    need(previous["limits"]["aggregate_memory_max_bytes"] == MEMORY_MAX
                         and previous["limits"]["runtime_max_seconds"] == WALL_SECONDS
                         and previous["limits"]["nice"] == (0 if stage_name == "native" else 19)
                         and previous["limits"]["service_CPU_quota"] is None,
                         "both original prerequisite resource budgets")
                    p = previous["process"]
                    need(p["exit_code"] == 0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                         and p["all_child_processes_terminated"] is True and p["stderr"]["bytes"] == 0,
                         "complete prerequisite terminal and streams")
                report["machine_prerequisite"] = complete_machine_result(
                    machine_result, native_result, machine_root, bind)
                if args.stage == "api112":
                    bind(root / API112, API112_PIN)
                    for name, identity in API112_INPUT_PINS.items():
                        bind(root / "tools/current_runtime/current110_api112" / name, identity)
                    command = [sys.executable, "-I", "-S", "-B", str(root / API112),
                               "--package", str(root / "runtime/current110"),
                               "--native-report", str(native_report), "--machine-report", str(machine_report),
                               "--head", args.head, "--output", str(output / "result")]
                elif args.stage == "sgd-lifecycle":
                    bind(root / SGD_LIFECYCLE, SGD_LIFECYCLE_PIN)
                    bind(root / "tools/current_runtime/current110_api112/CI_ADMISSION.py",
                         API112_INPUT_PINS["CI_ADMISSION.py"])
                    for name, pin in SGD_LIFECYCLE_INPUT_PINS.items():
                        bind(root / "tools/current_runtime/current110_sgd_lifecycle" / name, pin)
                    command = [sys.executable, "-I", "-S", "-B", str(root / SGD_LIFECYCLE),
                               "--package", str(root / "runtime/current110"),
                               "--native-report", str(native_report), "--machine-report", str(machine_report),
                               "--head", args.head, "--output", str(output / "result")]
                elif args.stage.startswith("original3043-"):
                    bind(root / ORIGINAL3043, ORIGINAL3043_PIN)
                    frozen = parse(bind(root / ORIGINAL3043_INPUTS, ORIGINAL3043_INPUTS_PIN))
                    need(frozen["schema"] == "heptatorch.current110.original3043.frozen-inputs.v1"
                         and frozen["population"] == 3043 and frozen["batch_size"] == 128
                         and frozen["batches"] == 24 and frozen["children"] == 48
                         and len(frozen["original"]) == 23,
                         "complete original3043 population and all original input declarations")
                    declared = list(frozen["original"].values()) + [frozen["shared_ci_admission"]]
                    for row in declared:
                        relative = PurePosixPath(row["path"])
                        need(not relative.is_absolute() and ".." not in relative.parts,
                             "explicit committed original3043 input path")
                        bind(root.joinpath(*relative.parts), (row["bytes"], row["sha256"]))
                    command = [sys.executable, "-I", "-S", "-B", str(root / ORIGINAL3043),
                               "--repo", str(root), "--package", str(root / "runtime/current110"),
                               "--native-report", str(native_report), "--machine-report", str(machine_report),
                               "--client-kind", args.stage.split("-", 1)[1], "--head", args.head,
                               "--output", str(output / "result")]
                else:
                    bind(root / COPY_FIXED, COPY_FIXED_PIN)
                    frozen = parse(bind(root / COPY_FIXED_INPUTS, COPY_FIXED_INPUTS_PIN))
                    need(frozen["schema"] == "heptatorch.current110.copy-fixed-ci.fixed-inputs.v1",
                         "complete original family fixed input declarations")
                    declared = list(frozen["original"].values()) + [frozen["common_admission"]]
                    declared += [row for item in frozen["historical"].values()
                                 for row in item["files"].values()]
                    need(len(frozen["original"]) == 11
                         and set(frozen["historical"]) == {"copy112", "fixed208"}
                         and all(len(item["files"]) == 10 for item in frozen["historical"].values()),
                         "all eleven original sources and twenty historical actual records")
                    for row in declared:
                        relative = PurePosixPath(row["path"])
                        need(not relative.is_absolute() and ".." not in relative.parts,
                             "explicit committed probe input path")
                        bind(root.joinpath(*relative.parts), (row["bytes"], row["sha256"]))
                    command = [sys.executable, "-I", "-S", "-B", str(root / COPY_FIXED),
                               "--repository", str(root), "--package", str(root / "runtime/current110"),
                               "--native-report", str(native_report), "--machine-report", str(machine_report),
                               "--family", args.stage, "--head", args.head,
                               "--output", str(output / "result")]
            else:
                need(args.toolchain is not None and args.supervisor is not None
                     and args.supervisor_bytes is not None and args.supervisor_bytes > 0
                     and args.supervisor_sha256 and re.fullmatch(r"[0-9a-f]{64}", args.supervisor_sha256),
                     "complete fixed native supervisor and newly built toolchain required")
                tools = plain_path(args.toolchain)
                for name, pin in TOOLS.items():
                    bind(tools / name, pin)
                supervisor = plain_path(args.supervisor)
                bind(supervisor, (args.supervisor_bytes, args.supervisor_sha256))
                command = [sys.executable, "-I", "-S", "-B", str(supervisor),
                           "--package", str(root / "runtime/current110"),
                           "--compiler", str(tools / "inputs/stack-module-compiler"),
                           "--linker", str(tools / "candidate-linker"),
                           "--output", str(output / "result")]
        code, stdout, stderr, process = child(command, root, output, report["limits"]["cgroup"])
        report["process"] = process
        need(code == 0 and not stderr, "CI child failed; complete streams are retained")
        if args.stage == "toolchain":
            result = parse(bind(output / "build/build.json"))
            need(result["status"] == "PASS_NEW_NATIVE_PAGE_STACK_BUILD"
                 and result["actual_native_processes"] == 4 and len(result["processes"]) == 4
                 and result["all_complete_inputs_unchanged"] is True
                 and result["candidate_identity_locked"] is True, "complete new four-process build required")
            for name, pin in TOOLS.items():
                bind(output / "build" / name, pin)
            report["products"] = result["products"]
            report["status"] = "PASS_NEW_EXACT_TOOLCHAIN_BUILD"
        elif args.stage == "source":
            result = parse(stdout)
            need(result["status"] == "PASS_COMPLETE110_SOURCE_ONLY"
                 and result["source_files"] == 110 and result["all_inputs_unchanged"] is True
                 and result["native_tools_executed"] is False, "complete source-only result required")
            report["source_result"] = result
            report["status"] = "PASS_COMPLETE110_SOURCE_ONLY"
        elif args.stage == "machine":
            result = parse(bind(output / "result/REPORT.json"))
            report["machine_proof_readback"] = complete_machine_result(result, native_result, output, bind)
            report["machine_result"] = result
            report["status"] = "PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY"
        elif args.stage == "api112":
            result = parse(bind(output / "result/REPORT.json"))
            need(result["schema"] == "heptatorch.current110.api112.ci-result.v1"
                 and result["status"] == "PASS_CURRENT110_ORIGINAL112_DEFAULT_OUTPUT_API_CASES"
                 and result["execution_origin"] == "new-independent-CI-execution"
                 and result["head"] == args.head and result["all_inputs_unchanged"] is True
                 and result["historical_H_job_completion_claimed"] is False
                 and result["native"] == native_result["native"]
                 and result["source_index"] == machine_result["source_index"],
                 "this same actual current CI65/machine API execution")
            need(result["planned_cases"] == result["passed"] == result["actual_native_children"] == 112
                 and result["original18_complex_cases_passed"] == 18 and result["native_execution"] is True
                 and result["runtime_qualified"] is False and result["full_SOURCE_admission"] is None
                 and result["resources"] == {"cpu_seconds": 90, "alarm_seconds": 120,
                     "timeout_seconds": 130, "memory_max_bytes": 536870912, "nice": 19},
                 "all original112 cases,18 complex cases and original API resources")
            api = result["api_result"]
            need(api["status"] == "PASS_112_DEFAULT_OUTPUT_API_CASES"
                 and len(api["cases"]) == len(api["actual_children"]) == api["passed"] == 112
                 and api["fatal"] is None and api["native"] == result["native"]
                 and all(case["status"] == "PASS_DEFAULT_OUTPUT_CASE" for case in api["cases"]),
                 "complete original numerical/API result retained")
            for key in ("report", "handoff"):
                row = result["complete_actual_validation"][key]
                bind(Path(row["path"]), (row["bytes"], row["sha256"]))
            row = result["worker_process"]
            worker = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
            need(worker["exit_code"] == 0 and worker["child_reaped"] is True
                 and worker["env"] == {} and worker["stderr"]["bytes"] == 0,
                 "complete original worker process")
            for key in ("stdout", "stderr"):
                row = worker[key]
                bind(Path(row["path"]), (row["bytes"], row["sha256"]))
            report["api112_result"] = result
            report["status"] = "PASS_INDEPENDENT_ORIGINAL112_DEFAULT_OUTPUT_API_ONLY"
        elif args.stage == "sgd-lifecycle":
            result_root = output / "result"
            result = parse(bind(result_root / "REPORT.json"))
            need(result["schema"] == "heptatorch.current110.sgd112-lifecycle52.ci-result.v1"
                 and result["status"] == "PASS_CURRENT110_SGD112_AND_LIFECYCLE52"
                 and result["execution_origin"] == "new-independent-CI-execution"
                 and result["head"] == args.head and result["all_inputs_unchanged"] is True
                 and result["error"] is None and result["native_execution"] is True
                 and result["native"] == native_result["native"]
                 and result["source_index"] == machine_result["source_index"],
                 "this actual current CI image complete original SGD and lifecycle results")
            need(result["planned_named_cases"] == result["named_passed"] == 112
                 and result["planned_lifecycle_cases"] == result["lifecycle_passed"] == 52
                 and result["planned_native_processes"] == result["actual_native_processes"] == 164,
                 "all112 named-SGD and all52 lifetime cases and native captures")
            need(result["original_resources"] == dict(qualifier_seconds=900, group_seconds=600,
                 native_session_seconds=120, child_cleanup_seconds=10, new_cpu_limit=None,
                 new_memory_limit=None, new_outer_timeout=None)
                 and result["ci_outer_policy"] == dict(timeout_seconds=900,
                 memory_max_bytes=4294967296, nice=19, cpu_quota=None),
                 "original group and native limits with explicit bounded CI envelope")
            need(result["historical_H_job_completion_claimed"] is False
                 and result["historical_baseline112_not_rerun"] is True
                 and result["original276_qualification"] is False
                 and result["full_SOURCE_admission"] is result["original32_qualification"] is None
                 and result["full_optimizer_contract_qualified"] is False
                 and result["full_pytorch_rewrite_complete"] is False,
                 "finite new164 results cannot transfer old276 or full SOURCE/32")
            expected_groups = [(kind, role, count) for kind, count in (("named", 56), ("lifecycle", 26))
                               for role in ("client14", "canonical-client14")]
            need([(g["kind"], g["role"], g["total"]) for g in result["groups"]] == expected_groups,
                 "all four current groups executed in original order")
            for g, (kind, role, count) in zip(result["groups"], expected_groups):
                need(g["status"] == "PASS" and g["passed"] == g["native_processes"] == count
                     and len(g["whole_original_transports"]) == count and not g["failures"],
                     "complete original numerical and ownership comparison")
                p = g["process"]
                need(p["status"] == "PASS" and p["exit_code"] == 0 and p["started"] is True
                     and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                     and p["timed_out"] is False and p["timeout_seconds"] == 600
                     and p["stderr"]["bytes"] == 0, "original600 group termination and both EOFs")
                for key in ("stdout", "stderr", "process_original"):
                    row = g[key]
                    need(set(row) == {"path", "bytes", "sha256"}
                         and Path(row["path"]).parent == result_root, "complete group receipt locator")
                    bind(Path(row["path"]), (row["bytes"], row["sha256"]))
                name = kind + "-" + role
                raw = bind(result_root / name / ("REPORT.json" if kind == "named" else "report.json"),
                           (g["report"]["bytes"], g["report"]["sha256"]))
                complete = parse(raw)
                need(len(complete["cases"]) == complete["passed"] == complete["total"] == count
                     and all(case["status"] == "PASS" for case in complete["cases"]),
                     "entire original per-case result population")
            row = result["complete_admission"]
            admission = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
            need(admission["native"] == native_result["native"]
                 and admission["source_index"] == machine_result["source_index"]
                 and admission["units_decoded"] == 64 and admission["processes"] == 65
                 and admission["all64_views_and_whole_stack_recomputed"] is True
                 and admission["whole_link_request_equal"] is True,
                 "complete fresh shared current65/object/stack/link gate")
            row = result["complete_output_inventory"]
            need(row["path"] == str(result_root / "COMPLETE_OUTPUT_INVENTORY.json"),
                 "exact complete output inventory locator")
            inventory = parse(bind(Path(row["path"]), (row["bytes"], row["sha256"])))
            actual_names = set()
            for path in result_root.rglob("*"):
                need(not path.is_symlink(), "ordinary complete application result tree")
                if path.is_file():
                    actual_names.add(path.relative_to(result_root).as_posix())
            need(actual_names == set(inventory) | {"COMPLETE_OUTPUT_INVENTORY.json", "REPORT.json"},
                 "complete source, control, case and raw trace output inventory")
            for name, row in inventory.items():
                part = PurePosixPath(name)
                need(not part.is_absolute() and ".." not in part.parts
                     and row["path"] == str(result_root.joinpath(*part.parts)), "fixed whole output path")
                bind(Path(row["path"]), (row["bytes"], row["sha256"]))
            report["sgd_lifecycle_result"] = result
            report["status"] = "PASS_INDEPENDENT_ORIGINAL_SGD112_AND_LIFECYCLE52_ONLY"
        elif args.stage in ("copy112", "fixed208"):
            result_root = output / "result"
            result = parse(bind(result_root / "REPORT.json"))
            count = 112 if args.stage == "copy112" else 208
            need(result["schema"] == "heptatorch.current110.copy-fixed-ci.actual.v1"
                 and result["status"] == "PASS_COMPLETE_ORIGINAL_NATIVE_COMPARISON"
                 and result["family"] == args.stage and result["head"] == args.head
                 and result["execution_origin"] == "new-independent-CI-execution"
                 and result["historical_H_job_completion_claimed"] is False
                 and result["native"] == native_result["native"]
                 and result["case_count"] == result["comparison_passed"] == count
                 and result["error"] is None and result["all_inputs_unchanged"] is True
                 and result["native_execution"] is True and result["Torch_execution"] is False
                 and result["qualification"] is None and result["full_SOURCE_admission"] is None
                 and result["full_pytorch_rewrite_complete"] is False,
                 "whole actual original comparison, never observation-only success")
            need(result["resources"] == {"worker_timeout_seconds": 330, "comparator_timeout_seconds": 30,
                 "native_and_replay_timeout_seconds": 10, "outer_timeout_seconds": 420,
                 "memory_max_bytes": 4294967296, "nice": 19, "cpu_quota": None},
                 "all original native and comparison resource bounds")
            def whole_probe(row, name):
                need(set(row) == {"path", "bytes", "sha256"}
                     and row["path"] == str(result_root / name), "exact complete family output row")
                return bind(result_root / name, (row["bytes"], row["sha256"]))
            comparison = parse(whole_probe(result["comparison"], "COMPARISON.json"))
            actual = parse(whole_probe(result["actual"], "actual/REPORT.json"))
            plan = parse(whole_probe(result["plan"], "EXECUTED_PLAN.json"))
            whole_probe(result["plan_relation"], "COMPLETE_PLAN_WHOLE_INVERSE.json")
            admission = parse(whole_probe(result["complete_admission"], "COMPLETE_ADMISSION.json"))
            source_lock = parse(whole_probe(result["source_lock"], "SOURCE_LOCK.json"))
            actual_lock = parse(whole_probe(result["actual_lock"], "ACTUAL_LOCK.json"))
            need(admission["units_decoded"] == 64 and admission["processes"] == 65
                 and admission["all64_views_and_whole_stack_recomputed"] is True
                 and admission["whole_link_request_equal"] is True
                 and admission["native"] == native_result["native"]
                 and source_lock["source_index"] == machine_result["source_index"]
                 and actual_lock["cold_report"]["path"] == str(native_report)
                 and actual_lock["machine_report"]["path"] == str(machine_report),
                 "full same-run source/object/stack/link admission before original worker")
            need(comparison["status"] == "PASS"
                 and comparison["count"] == comparison["passed"] == count
                 and comparison["actual"] == result["actual"] and comparison["plan"] == result["plan"]
                 and len(plan["cases"]) == len(actual["cases"]) == len(comparison["cases"]) == count
                 and actual["observed"] == actual["native_sessions"] == count
                 and actual["backend"] == "native" and actual["native_imported_oracle_modules"] == []
                 and actual["immutable_installation"] is None
                 and [r["id"] for r in plan["cases"]] == [r["id"] for r in actual["cases"]]
                     == [r["id"] for r in comparison["cases"]]
                 and all(r["pass"] is True and r["differences"] == [] for r in comparison["cases"]),
                 "every original case and every compared field actually passes")
            for key in ("exact_all_integer_words_including_NaN_signed_zero_and_infinity",
                        "exact_metadata_identity_error_type_message_warnings", "original_cpu_profile_unchanged"):
                need(comparison[key] is True, "whole original comparison predicate: " + key)
            need(all(r["status"] == "PASS_OBSERVATION"
                     and r["ownership"]["only_descriptor_pages_remain"] is True
                     and r["ownership"]["all_eight_tables_checked"] is True
                     and r["replay"]["all_wire_bytes_equal"] is True for r in actual["cases"]),
                 "all original Owner cleanups and fresh complete wire replays")
            if args.stage == "copy112":
                need(actual["entry_policy"] == "current" and actual["raw_refusals"] == 448
                     and all(len(r["raw_version_refusals"]) == 4
                             and r["public_copy_wire"]["actual_copy_call_verified"] is True
                             for r in actual["cases"]), "all112 public copies and448 original raw refusals")
            need(len(result["processes"]) == 2 and result["worker"] == result["processes"][0],
                 "one original worker and one unchanged comparator")
            for row, stem, timeout in zip(result["processes"],
                    ("WORKER", "COMPARISON_PROCESS"), (330, 30)):
                p = parse(whole_probe(row, stem + ".json"))
                need(p["exit_code"] == 0 and p["timed_out"] is False
                     and p["timeout_seconds"] == timeout and p["child_reaped"] is True
                     and p["stdout_EOF"] is True and p["stderr_EOF"] is True
                     and p["stderr"]["bytes"] == 0
                     and p["execution_origin"] == "new-independent-CI-execution"
                     and p["original_H_job_completion_claimed"] is False,
                     "actual original worker/comparator terminal and EOF")
                whole_probe(p["stdout"], stem + ".stdout.bin")
                whole_probe(p["stderr"], stem + ".stderr.bin")
            for key, name in (("request", "REQUEST.json"),
                              ("historical_reference", "COMPLETE_HISTORICAL_REFERENCE_BINDING.json"),
                              ("complete_inputs", "COMPLETE_INPUT_READBACK.json"),
                              ("output_inventory", "COMPLETE_OUTPUT_INVENTORY.json")):
                whole_probe(result[key], name)
            handoff = parse(bind(result_root / "HANDOFF.json"))
            whole_probe(handoff["report"], "REPORT.json")
            need(handoff["status"] == result["status"] and handoff["comparison"] == result["comparison"]
                 and handoff["actual"] == result["actual"] and handoff["case_count"] == count
                 and handoff["execution_origin"] == "new-independent-CI-execution"
                 and handoff["historical_H_job_completion_claimed"] is False
                 and handoff["full_runtime_qualification"] is None, "whole original family handoff")
            report["copy_fixed_result"] = result
            report["status"] = "PASS_INDEPENDENT_ORIGINAL_" + args.stage.upper() + "_NATIVE_ONLY"
        elif args.stage.startswith("original3043-"):
            result_root = output / "result"
            result = parse(bind(result_root / "REPORT.json"))
            client_kind = args.stage.split("-", 1)[1]
            need(result["schema"] == "heptatorch.current110.original3043.v1"
                 and result["status"] == "PASS_CI_COMPLETE_ORIGINAL3043"
                 and result["client_kind"] == client_kind and result["head"] == args.head
                 and result["execution_origin"] == "new-independent-CI-execution"
                 and result["historical_H_job_completion_claimed"] is False
                 and result["native"] == native_result["native"]
                 and result["population"] == result["counts"]["cases"] == result["counts"]["observed"]
                 == result["counts"]["matched"] == 3043 and result["counts"]["mismatched"] == 0
                 and result["error"] is None and result["all_watched_inputs_unchanged"] is True
                 and result["native_execution"] is True
                 and result["full_SOURCE_admission"] is None and result["original32_qualification"] is None
                 and result["numerical_qualification_inherited"] is False,
                 "all3043 original comparisons with genuine independent current native")
            need(result["resources"] == {"worker_timeout_seconds": 1200, "outer_timeout_seconds": 1300,
                 "memory_max_bytes": 4294967296, "nice": 0, "cpu_quota": None,
                 "native_session_timeout_seconds": 30, "replay_session_timeout_seconds": 10},
                 "all original3043 worker/outer/memory/native/replay limits")
            def whole3043(row, name):
                need(set(row) == {"path", "bytes", "sha256"}
                     and row["path"] == str(result_root / name), "exact complete original3043 output row")
                return bind(result_root / name, (row["bytes"], row["sha256"]))
            comparison = parse(whole3043(result["complete_comparison"], "COMPLETE_COMPARISON.json"))
            actual = parse(whole3043(result["complete_original_report"], "actual/REPORT.json"))
            need(comparison["population"] == comparison["observed"] == comparison["matched"] == 3043
                 and comparison["mismatched"] == 0 and comparison["batches"] == 24
                 and comparison["native_children"] == 48 and comparison["pass"] is True
                 and comparison["entire_original_comparator_recomputed"] is True
                 and comparison["all_actual_differences_equal"] is True
                 and comparison["all_original_terminal_checks_required"] is True,
                 "complete original strict comparer and every original Owner/wire batch")
            admission = parse(whole3043(result["complete_ci_admission"], "COMPLETE_CI_ADMISSION.json"))
            source_lock = parse(whole3043(result["source_lock"], "SOURCE_LOCK.json"))
            actual_lock = parse(whole3043(result["actual_lock"], "ACTUAL_LOCK.json"))
            need(admission["units_decoded"] == 64 and admission["processes"] == 65
                 and admission["all64_views_and_whole_stack_recomputed"] is True
                 and admission["whole_link_request_equal"] is True
                 and admission["native"] == native_result["native"]
                 and source_lock["source_index"] == machine_result["source_index"]
                 and actual_lock["cold_report"]["path"] == str(native_report)
                 and actual_lock["machine_report"]["path"] == str(machine_report),
                 "same-run complete source65/object64/stack/link admission")
            need(actual["status"] == "PASS_NATIVE_CAST_AUTOGRAD_3043"
                 and actual["client_kind"] == client_kind and actual["native"] == native_result["native"]
                 and actual["counts"] == result["counts"] and actual["batch_size"] == 128
                 and actual["expected_native_sessions"] == len(actual["batches"]) == 24
                 and len(actual["actual_children"]) == 48
                 and actual["Python_numerical_fallback"] is False and actual["Torch_executed"] is False
                 and actual["SOURCE_admission"] is False and actual["full_PyTorch_qualification"] is False
                 and actual["upstream_original_pass_count"] is None,
                 "whole original native report, no historical partial384 or qualification transfer")
            for i, batch in enumerate(actual["batches"]):
                need(batch["index"] == i and batch["first_child"] == 2 * i
                     and batch["label"] == "case-" + str(i * 128)
                     and batch["status"] == "PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"
                     and batch["audit_after_release"] is True
                     and batch["replay"]["all_wire_bytes_equal"] is True
                     and batch["replay"]["owner"]["status"] == "PASS",
                     "all24 exact original Owner and complete replay batches")
                for terminal in (batch["native_terminal"], batch["replay"]["terminal"]):
                    need(terminal["exit_code"] == 0 and terminal["clean_eof"] is True
                         and terminal["process_stopped"] is True and terminal["error"] is None
                         and terminal["cleanup_errors"] == []
                         and terminal["stderr"]["bytes"] == terminal["stdout_after_responses"]["bytes"] == 0,
                         "all48 original native/replay clean EOF and empty diagnostic tails")
            for native_child in actual["actual_children"]:
                need(native_child == {"executable": native_result["native"]["path"],
                     "argv": [native_result["native"]["path"]], "cwd": None, "env": {"PATH": ""}},
                     "all48 original native-only argv/cwd/env records")
            worker = parse(whole3043(result["worker_process"], "WORKER_PROCESS.json"))
            need(worker["timeout_seconds"] == 1200 and worker["exit_code"] == 0
                 and worker["timed_out"] is False and worker["stdout_EOF"] is True
                 and worker["stderr_EOF"] is True and worker["child_reaped"] is True
                 and worker["all_descendants_reaped"] is True and worker["unexpected_descendants"] is False
                 and worker["stderr"]["bytes"] == 0
                 and worker["env"] == {"PYTHONHASHSEED": "0"} and worker["cwd"] == str(root)
                 and worker["argv"] == [sys.executable, "-I", "-S", "-B", result["worker"]["path"]]
                 and worker["execution_origin"] == "new-independent-CI-execution"
                 and worker["original_H_job_completion_claimed"] is False,
                 "one complete original bounded worker process")
            custody = parse(whole3043(worker["descendant_custody"], "WORKER_DESCENDANT_CUSTODY.json"))
            need(custody["schema"] == "heptatorch.current110.original3043.descendant-custody.v1"
                 and custody["cleanup_timeout_seconds"] == 15 and custody["pre_existing_children"] == []
                 and custody["adopted_children"] == [] and custody["remaining_children"] == []
                 and custody["all_descendants_reaped"] is True and custody["restored_subreaper"] is True
                 and custody["unexpected_descendants"] is False and custody["timed_out"] is False
                 and custody["cleanup_error"] is None and custody["worker_kill"] is None,
                 "successful original worker left no live independent-session descendants")
            stdout = whole3043(worker["stdout"], "worker.stdout")
            whole3043(worker["stderr"], "worker.stderr")
            summaries = [parse(line) for line in stdout.splitlines()]
            need(len(summaries) == 25, "all24 original batch stdout plus final original summary")
            for i, summary in enumerate(summaries[:-1], 1):
                count = min(i * 128, 3043)
                need(summary == {"stage": "batch_complete", "batch": i,
                     "observed": count, "matched": count, "mismatched": 0},
                     "each original batch complete summary")
            need(summaries[-1] == {"status": actual["status"], "report": result["complete_original_report"],
                 "counts": actual["counts"], "failure": None}, "entire original final stdout record")
            whole3043(result["worker"], "NATIVE_ORIGINAL3043.py")
            whole3043(result["worker_request"], "WORKER_REQUEST.json")
            relation = parse(whole3043(result["worker_relation"], "WHOLE_WORKER_FORWARD_INVERSE.json"))
            need(relation["all13_definition_bytes_equal"] is True
                 and relation["all5_original_rankn_Owner_definitions_equal"] is True
                 and relation["whole_original_tail"] == {"bytes": 9567,
                    "sha256": "fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5"}
                 and relation["complete_forward_equal"] is True and relation["complete_reverse_equal"] is True
                 and relation["historical_SOURCE_and_original32_qualification_inherited"] is False,
                 "entire original worker function and inverse relation")
            for key, name in (("request", "REQUEST.json"),
                              ("original_reference_mapping", "ORIGINAL_REFERENCE_MAPPING.json"),
                              ("complete_output_inventory", "COMPLETE_OUTPUT_INVENTORY.json")):
                whole3043(result[key], name)
            handoff = parse(bind(result_root / "HANDOFF.json"))
            whole3043(handoff["report"], "REPORT.json")
            need(handoff["status"] == result["status"] and handoff["client_kind"] == client_kind
                 and handoff["population"] == 3043 and handoff["counts"] == result["counts"]
                 and handoff["complete_original_report"] == result["complete_original_report"]
                 and handoff["worker_process"] == result["worker_process"]
                 and handoff["historical_H_job_completion_claimed"] is False
                 and handoff["full_SOURCE_admission"] is None and handoff["original32_qualification"] is None
                 and handoff["error"] is None, "complete independent original3043 handoff")
            report["original3043_result"] = result
            report["status"] = "PASS_INDEPENDENT_ORIGINAL3043_" + client_kind.upper() + "_ONLY"
        else:
            result = parse(bind(output / "result/REPORT.json"))
            need(result["status"] == "PASS_CI_FRESH_ORIGINAL65_BUILD"
                 and len(result["children"]) == 65 and result["all65_children_completed"] is True
                 and result["all65_products_fully_read"] is True
                 and result["all_canonical_input_versions_unchanged"] is True
                 and result["runtime_qualified"] is False, "complete independent native supervision required")
            report["native_result"] = result
            report["status"] = "PASS_INDEPENDENT_NATIVE_BUILD_ONLY"
        for path, before, row in watched:
            after, current = read(path, (row["bytes"], row["sha256"]))
            need(after == before and current["version"] == row["version"], "CI input changed after execution")
        report["all_watched_inputs_unchanged"] = True
        cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(report["limits"]["cgroup"]).parts[1:])
        report["memory_events_after"] = (cgroup / "memory.events").read_text()
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report_pin = save(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "stage": args.stage, "report": report_pin,
                      "runtime_qualified": False, "full_pytorch_rewrite_complete": False}, sort_keys=True))
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0



# Independent capacity stages. The entire original ten-stage implementation above is retained.
CAP_PREFIX = "tools/current_runtime/current110_capacity_v2"
CAP_META = "tests/current110_capacity"
CAP_ASSETS_PIN = (12397, "16b4e130f26d8da7bb073e2396da103edfefbd4ec3c3abfab0c1813ee181d6ca")
CAP_CONTRACT_PIN = (12119, "4d79360089969779e9d261125460baf813842d05457b71cfb0978ad2fde05089")
CAP_STAGES = ("capacity-semantics", "capacity-prepare", "capacity-native", "capacity-machine", "capacity-readback")
CAP_COUNTS = {"functions":4470,"blocks":44443,"instructions":210257,"units_planned":64}
CAP_PROFILE = (21730, "40d0d5457f756fedeae1348da60aaf5a3ad358efbe83f51657c5e11eef5a743e")
CAP_INDEX = (24070, "964bb10c77d6c30b1b391fd673ed21b06e613b25c8ba284ac9af0764fe2abe94")
CAP_SCHEMA = "heptatorch.current110.capacity-ci-stage.v2"
CAP_PASS = {
    "capacity-semantics":"PASS_COMPLETE_NEW_CAPACITY_SEMANTICS_ONLY",
    "capacity-prepare":"PASS_PRIVATE110_AND_COMPLETE_BASELINE64_ONLY",
    "capacity-native":"PASS_FRESH_CAPACITY_NATIVE65_BUILD_ONLY",
    "capacity-machine":"PASS_COMPLETE_CAPACITY_MACHINE64_ONLY",
    "capacity-readback":"PASS_COMPLETE_DIAGNOSTIC_CAPACITY_READBACK_ONLY",
}

def cap_identity(row):
    return {key:row[key] for key in ("bytes","sha256")}

def cap_exact_row(row, path, bind, expected=None):
    need(set(row)=={"path","bytes","sha256"} and row["path"]==str(path)
         and type(row["bytes"])is int and row["bytes"]>=0, "exact capacity artifact row")
    if expected is not None:
        need((row["bytes"],row["sha256"])==expected,"fixed capacity artifact identity")
    return bind(path,(row["bytes"],row["sha256"]))

def cap_fixed_assets(root, bind):
    manifest=parse(bind(root/CAP_META/"ASSETS.json",CAP_ASSETS_PIN))
    need(manifest["schema"]=="heptatorch.capacity-ci.installed57.v2"
         and manifest["prefix"]==CAP_PREFIX and manifest["file_count"]==57
         and len(manifest["files"])==57 and manifest["total_bytes"]==2274823,
         "complete exact installed57 declaration")
    assets=root/CAP_PREFIX;actual=set();directories=set()
    need(assets.is_dir()and not assets.is_symlink(),"ordinary installed asset root")
    for path in assets.rglob("*"):
        need(not path.is_symlink(),"no symlink in frozen candidate assets")
        if path.is_dir():
            directories.add(path.relative_to(assets).as_posix());continue
        need(path.is_file()and path.stat().st_nlink==1,"ordinary single-link installed asset")
        actual.add(path.relative_to(assets).as_posix())
    need(actual==set(manifest["files"]),"closed complete57 asset tree")
    expected_directories={str(parent)for name in manifest["files"]for parent in PurePosixPath(name).parents if str(parent)!="."}
    need(directories==expected_directories,"exact complete57 directory membership")
    total=0
    for name,row in manifest["files"].items():
        rel=PurePosixPath(name)
        need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==name,"canonical asset relative path")
        raw=bind(assets.joinpath(*rel.parts),(row["bytes"],row["sha256"]))
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob"],
             "complete original immutable asset blob")
        total+=len(raw)
    need(total==2274823,"complete installed57 total bytes")
    contract=parse(bind(root/CAP_META/"CI_INTEGRATION_CONTRACT.json",CAP_CONTRACT_PIN))
    need(tuple(s["name"]for s in contract["stages"])==CAP_STAGES
         and contract["candidate_native"]is None and contract["candidate_machine"]is None
         and contract["qualification"]is None and contract["runtime_qualified"]is False,
         "complete unbound five-stage contract")
    return manifest,contract

def cap_command(stage, root, run_root, contract):
    need(stage in CAP_STAGES,"explicit capacity stage")
    spec=next(s for s in contract["stages"]if s["name"]==stage)
    nice=0 if stage=="capacity-native" else 19
    need(spec["resource_policy"]=={
        "authority":"existing external systemd driver with observed cgroup limits",
        "memory_max_bytes":4294967296,"timeout_seconds":600,"nice":nice,
        "cpu_quota":None,"rlimit_as_is_not_memorymax":True},"unchanged capacity stage resources")
    substitutions={"$"+"{CAPACITY_ASSETS}":str(root/CAP_PREFIX),
                   "$"+"{CURRENT110_CI_ROOT}":str(run_root),
                   "$"+"{GITHUB_WORKSPACE}":str(root)}
    command=[]
    for value in spec["argv_template"]:
        need(type(value)is str,"literal argv string")
        for key,replacement in substitutions.items():value=value.replace(key,replacement)
        need("$"+"{"not in value,"fully bound argv")
        command.append(value)
    need(command[:4]==["python3","-I","-S","-B"],"original isolated child flags")
    command[0]=sys.executable
    need(command[-2:]==["--output",str(run_root/stage/"result")],"fresh stage-specific result")
    return command,spec

def cap_process_complete(report, outer, bind):
    p=report["process"]
    need(p==parse(bind(outer/"CHILD.json"))and p["exit_code"]==0
         and p["child_reaped"]is True and p["stdout_EOF"]is True and p["stderr_EOF"]is True
         and p["all_child_processes_terminated"]is True and p["child_cgroups"]==[]
         and p["stderr"]["bytes"]==0,"entire prior child exit and EOF")
    for key,name in(("stdout","child.stdout"),("stderr","child.stderr")):
        row=p[key];need(row["path"]==str(outer/name),"original child stream path")
        raw=bind(outer/name,(row["bytes"],row["sha256"]))
        if key=="stderr":need(raw==b"","empty successful child stderr")
    observed=parse(bind(outer/"OBSERVED_LIMITS.json"))
    need(observed==report["limits"],"complete original observed limits record")
    need(observed["aggregate_memory_max_bytes"]==4294967296
         and observed["runtime_max_seconds"]==600 and observed["service_CPU_quota"]is None,
         "original aggregate memory/wall/no-quota limits")
    return p

def cap_previous(run_root, stage, head, run_id, attempt, bind):
    outer=run_root/stage;report=parse(bind(outer/"REPORT.json"))
    baseline={"source":"PASS_COMPLETE110_SOURCE_ONLY","toolchain":"PASS_NEW_EXACT_TOOLCHAIN_BUILD",
              "native":"PASS_INDEPENDENT_NATIVE_BUILD_ONLY","machine":"PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY"}
    expected=baseline[stage]if stage in baseline else CAP_PASS[stage]
    schema="heptatorch.current110.independent-ci-stage.v1"if stage in baseline else CAP_SCHEMA
    need(report["schema"]==schema and report["stage"]==stage and report["head"]==head
         and report["status"]==expected and report["all_watched_inputs_unchanged"]is True
         and report["H_original_job_completed"]is False and report["runtime_qualified"]is False,
         "genuine same-head successful predecessor")
    cap_process_complete(report,outer,bind)
    nice=0 if stage in("source","native","capacity-native") else 19
    need(report["limits"]["nice"]==nice and report["limits"]["service"]==
         "heptatorch-current110-"+stage+"-"+run_id+"-"+attempt,"exact prior same-run service")
    if stage not in baseline:
        need(report["run_id"]==run_id and report["run_attempt"]==attempt
             and report["job"]=="capacity"and report["ci_root"]==str(run_root),"exact independent capacity run context")
        name="RUNNER_REPORT.json"if stage=="capacity-semantics"else"REPORT.json"
        inner=parse(cap_exact_row(report["complete_stage_result"],outer/"result"/name,bind))
        need(inner==report["stage_result"],"entire preceding capacity producer result remains bound")
    return report

def cap_baseline(run_root, head, run_id, attempt, bind):
    rows={stage:cap_previous(run_root,stage,head,run_id,attempt,bind)
          for stage in("source","toolchain","native","machine")}
    native=parse(bind(run_root/"native/result/REPORT.json"))
    machine_result=parse(bind(run_root/"machine/result/REPORT.json"))
    need(rows["native"]["native_result"]==native and rows["machine"]["machine_result"]==machine_result,
         "entire same-run original native and machine reports")
    proof=complete_machine_result(machine_result,native,run_root/"machine",bind)
    need((native["native"]["bytes"],native["native"]["sha256"])==
         (16756736,"8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d"),
         "complete canonical baseline image identity")
    for name,pin in TOOLS.items():bind(run_root/"toolchain/build"/name,pin)
    return {"native":native,"machine":machine_result,"proof":proof}

def cap_whole_proof(row, bind):
    need(set(row)=={"compressed","decoded"},"whole compressed proof envelope")
    c=row["compressed"];raw=bind(Path(c["path"]),(c["bytes"],c["sha256"]))
    d=row["decoded"];need(set(d)=={"bytes","sha256"}and type(d["bytes"])is int
                         and 0<d["bytes"]<=16777216,"bounded complete proof")
    dec=zlib.decompressobj();decoded=dec.decompress(raw,d["bytes"]+1)
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and identity(decoded)==d,
         "single exact proof stream and decoded bytes")
    return parse(decoded)

def cap_validate_result(stage, output, run_root, manifest, baseline, bind, stdout):
    result_root=output/"result"
    name="RUNNER_REPORT.json"if stage=="capacity-semantics"else"REPORT.json"
    raw=bind(result_root/name);result=parse(raw);result_row={"path":str(result_root/name),**identity(raw)}
    summaries=[parse(line)for line in stdout.splitlines()]
    need(summaries and all(type(x)is dict for x in summaries),"whole structured capacity stdout")
    if stage=="capacity-semantics":
        need(result["status"]=="PASS_FULL_NEW_V2_SEMANTIC_CHECKER"and result["native_execution"]is False
             and result["qualification"]is None,"complete new semantic checker result")
        actual=parse(cap_exact_row(result["actual_report"],result_root/"checked-v2/REPORT.json",bind))
        need(actual["status"]=="PASS_NEW_V2_FULL_TYPED_BOUNDARY_CHECK"and actual["concrete_cases"]==4271
             and actual["whole_function_trap_prefixes"]==68 and actual["symbolic_read_trap_prefixes"]==61
             and actual["typed_mutants_rejected"]==13 and actual["native_executed"]is False
             and actual["old_v1_checks_inherited"]is False,"full new semantic controls and scope")
        for proof_name,row in actual["complete_evidence"].items():
            cap_whole_proof({"compressed":{"path":str(result_root/"checked-v2"/(proof_name+".json.zlib")),**row["compressed"]},
                             "decoded":row["decoded"]},bind)
        need(summaries==[actual,{"status":result["status"],"report":result["actual_report"]}],
             "entire two semantic stdout objects")
    elif stage=="capacity-prepare":
        need(result["status"]=="PASS_PRIVATE110_PREPARATION_AND_BASELINE64_READBACK_ONLY"
             and result["candidate_package"]==str(result_root/"package")
             and result["candidate_cold_report"]is None and result["candidate_machine_report"]is None
             and result["native_execution"]is False and result["runtime_qualified"]is False
             and result["old_v1_diagnostic_result_inherited"]is False,
             "private110 preparation has no inherited native qualification")
        cap_exact_row(result["candidate_profile"],result_root/"package/PROFILE.json",bind,CAP_PROFILE)
        cap_exact_row(result["candidate_source_index"],result_root/"relations/SOURCE_CANDIDATE_INDEX.json",bind,CAP_INDEX)
        profile=parse(bind(result_root/"package/PROFILE.json",CAP_PROFILE))
        need(profile["source_counts"]==CAP_COUNTS and len(profile["files"])==110
             and profile["original14_limits"]==result["source_relation"]["all_original_14_limits"],
             "private full source and original14 limits")
        for name,row in result["controls"].items():
            expected_name="CHECK_COMPLETE_ORIGINAL_HEADER.py"if name=="CHECK_COMPLETE_ORIGINAL_HEADER.py"else"derived/"+name
            e=manifest["files"][expected_name]
            cap_exact_row(row,result_root/"controls"/name,bind,(e["bytes"],e["sha256"]))
        base=parse(cap_exact_row(result["baseline"]["report"],result_root/"baseline-machine/REPORT.json",bind))
        need(base["status"]=="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"and base["units_decoded"]==64
             and base["native"]==baseline["native"]["native"]
             and base["actual_ci65_report"]["path"]==str(run_root/"native/result/REPORT.json")
             and base["error"]is None and result["baseline"]["proof"]==base["complete_machine_proof"],
             "original unchanged complete baseline machine was actually re-executed")
        cap_whole_proof(base["complete_machine_proof"],bind)
        cap_exact_row(result["complete_input_readback"],result_root/"COMPLETE_INPUT_READBACK.json",bind)
        need(summaries[-1]=={"status":result["status"],"report":result_row},"whole private preparation stdout")
    elif stage=="capacity-native":
        need(result["status"]=="PASS_CI_FRESH_ORIGINAL65_BUILD"and result["error"]is None
             and result["source_counts"]==CAP_COUNTS
             and result["source_origin_index"]=={"bytes":CAP_INDEX[0],"sha256":CAP_INDEX[1]}
             and len(result["children"])==65 and result["all65_children_completed"]is True
             and result["all65_products_fully_read"]is True
             and result["all_canonical_input_versions_unchanged"]is True
             and result["runtime_qualified"]is False and result["qualification"]is None
             and result["native_execution"]is False and result["historical_H_job_completion_claimed"]is False,
             "all fresh candidate65 and exact new source only")
        build=parse(cap_exact_row(result["build"],result_root/"cold/build.json",bind))
        need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["objects_reused"]is False
             and len(build["processes"])==65 and len(build["units"])==64
             and all(build[k]==v for k,v in CAP_COUNTS.items())
             and build["limits"]["image_bytes"]==16777216 and len(build["limits"])==14,
             "fresh full64 plus link with unchanged image cap")
        image=cap_exact_row(result["native"],result_root/"cold/heptatorch",bind)
        need(len(image)<=16777216 and identity(image)=={"bytes":build["native_bytes"],"sha256":build["native_sha256"]},
             "entire new native image")
        cap_exact_row(result["product_readback"],result_root/"ORIGINAL65_PRODUCT_READBACK.json",bind)
        cap_exact_row(result["complete_input_readback"],result_root/"COMPLETE_INPUT_READBACK.json",bind)
        handoff=parse(bind(result_root/"HANDOFF.json"))
        need(handoff["report"]==result_row and handoff["native"]==result["native"]and handoff["error"]is None
             and summaries[-1]=={"status":result["status"],"report":result_row,
                 "handoff":{"path":str(result_root/"HANDOFF.json"),**identity(bind(result_root/"HANDOFF.json"))},
                 "native":result["native"],"error":None,"elapsed_seconds":result["elapsed_seconds"]},
             "whole fresh native stdout and handoff")
    elif stage=="capacity-machine":
        native=parse(bind(run_root/"capacity-native/result/REPORT.json"))
        complete_machine_result(result,native,output,bind)
        need(result["expected_source_counts"]=={"functions":4470,"blocks":44443,"instructions":210257,
             "external_calls":26562,"unit_count":64},"all candidate machine population")
        need(summaries[-1]["status"]==result["status"]and summaries[-1]["report"]==result_row
             and summaries[-1]["units_decoded"]==64 and summaries[-1]["error"]is None,
             "whole candidate machine stdout")
    else:
        need(stage=="capacity-readback"and result["status"]=="PASS_FRESH65_AND_COMPLETE64_DIAGNOSTIC_CAPACITY_CHECK"
             and result["units"]==64 and result["fresh_compiler_children"]==64
             and result["fresh_linker_children"]==1 and result["objects_reused"]is False
             and result["unchanged_fresh_objects"]==63 and result["active_PROFILE_modified"]is False
             and result["old_v1_compilation_result_inherited"]is False
             and result["native_execution"]is False and result["native_numerical_regression"]is None
             and result["full_SOURCE_admission"]is None and result["runtime_qualified"]is False
             and result["qualification"]is None and result["same_run_stage_root"]==str(run_root),
             "complete fresh diagnostic capacity readback only")
        for row in result["complete_inputs"]:
            path=plain_path(row["path"]);need(run_root in path.parents or path==run_root,"closed actual run input")
            bind(path,(row["bytes"],row["sha256"]))
        need(summaries==[{"status":result["status"],"report":result_row,
             "image_bytes_saved":result["image_bytes_saved"],"qualification":None}],
             "complete final diagnostic stdout")
    return result,result_row

def capacity_main(argv=None):
    parser=argparse.ArgumentParser(description="Isolated private capacity candidate; original ten stages remain unchanged.",allow_abbrev=False)
    parser.add_argument("stage",choices=CAP_STAGES)
    for name in("unit","head","run-id","run-attempt","job"):parser.add_argument("--"+name,required=True)
    for name in("repo","output"):parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled capacity controller")
    root,output=plain_path(args.repo),plain_path(args.output);run_root=output.parent
    need(re.fullmatch("[0-9a-f]{40}",args.head)and re.fullmatch("[1-9][0-9]*",args.run_id)
         and re.fullmatch("[1-9][0-9]*",args.run_attempt)and args.job=="capacity","complete actual workflow context")
    need(output.name==args.stage and run_root.name=="heptatorch-current110-capacity-"+args.run_id+"-"+args.run_attempt
         and args.unit=="heptatorch-current110-"+args.stage+"-"+args.run_id+"-"+args.run_attempt,
         "one exact fresh capacity run namespace and service")
    need(not output.exists()and root!=output and root not in output.parents and output not in root.parents,
         "fresh capacity output outside checkout")
    output.mkdir(parents=True,exist_ok=False)
    report={"schema":CAP_SCHEMA,"status":"FAIL","stage":args.stage,"head":args.head,
            "run_id":args.run_id,"run_attempt":args.run_attempt,"job":args.job,"ci_root":str(run_root),
            "execution_origin":"new-independent-CI-capacity-execution","H_original_job_completed":False,
            "runtime_qualified":False,"full_pytorch_rewrite_complete":False,"full_SOURCE_admission":None,
            "numerical_qualification":None,"qualification":None,"input_files":[],
            "active_PROFILE_modified":False,"previous_candidate_native_inherited":False}
    save(output/"START.json",dict(report));watched=[];failure=None
    def bind(path,expected=None):
        path=plain_path(path)
        need(root in path.parents or run_root in path.parents,"capacity inputs restricted to checkout and same run")
        raw,row=read(path,expected)
        if root in path.parents:
            relative=path.relative_to(root).as_posix()
            command=["/usr/bin/git","--no-replace-objects","-C",str(root),"cat-file","blob",args.head+":"+relative]
            original=subprocess.check_output(command,timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
            need(original==raw,"complete committed capacity input differs: "+relative)
            row.update(commit_path=relative,whole_commit_blob_equal=True,
                       git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
        watched.append((path,raw,row));report["input_files"].append(row);return raw
    try:
        bind(Path(__file__))
        actual_head=subprocess.check_output(["/usr/bin/git","-C",str(root),"rev-parse","HEAD"],
            timeout=10,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"}).decode().strip()
        need(actual_head==args.head,"actual checkout commit equals workflow head")
        report["limits"]=observe_capacity_limits(args.unit,0 if args.stage=="capacity-native"else 19)
        save(output/"OBSERVED_LIMITS.json",report["limits"])
        report["python"]={"executable":sys.executable,"version":sys.version,"platform":platform.platform(),
                          "machine":platform.machine(),"image":read(Path(sys.executable).resolve())[1]}
        manifest,contract=cap_fixed_assets(root,bind)
        baseline=cap_baseline(run_root,args.head,args.run_id,args.run_attempt,bind)
        report["baseline_machine_proof"]=baseline["proof"]
        dependencies={
            "capacity-semantics":(),
            "capacity-prepare":("capacity-semantics",),
            "capacity-native":("capacity-prepare",),
            "capacity-machine":("capacity-native",),
            "capacity-readback":("capacity-semantics","capacity-prepare","capacity-native","capacity-machine"),
        }
        prerequisites={}
        for stage in dependencies[args.stage]:
            prerequisites[stage]=cap_previous(run_root,stage,args.head,args.run_id,args.run_attempt,bind)
        report["prerequisites"]={stage:{"path":str(run_root/stage/"REPORT.json"),
            **identity(bind(run_root/stage/"REPORT.json"))}for stage in prerequisites}
        command,spec=cap_command(args.stage,root,run_root,contract)
        expected_program={
            "capacity-semantics":"RUN_SEMANTICS.py","capacity-prepare":"PREPARE_CAPACITY.py",
            "capacity-native":"derived/current110_supervised65.py","capacity-machine":"derived/current110_machine64.py",
            "capacity-readback":"VERIFY_CAPACITY_RESULT.py",
        }[args.stage]
        e=manifest["files"][expected_program];bind(Path(command[4]),(e["bytes"],e["sha256"]))
        if args.stage in("capacity-native","capacity-machine","capacity-readback"):
            prepared=parse(bind(run_root/"capacity-prepare/result/REPORT.json"))
            for name,row in prepared["controls"].items():
                key=name if name=="CHECK_COMPLETE_ORIGINAL_HEADER.py"else"derived/"+name
                e=manifest["files"][key]
                cap_exact_row(row,run_root/"capacity-prepare/result/controls"/name,bind,(e["bytes"],e["sha256"]))
            bind(run_root/"capacity-prepare/result/package/PROFILE.json",CAP_PROFILE)
            bind(run_root/"capacity-prepare/result/relations/SOURCE_CANDIDATE_INDEX.json",CAP_INDEX)
        report["command"]=command;report["resource_policy"]=spec["resource_policy"]
        save(output/"REQUEST.json",{"schema":"heptatorch.current110.capacity-ci-request.v2",
            "stage":args.stage,"argv":command,"head":args.head,"run_id":args.run_id,
            "run_attempt":args.run_attempt,"job":args.job,"service":args.unit,
            "original14_limits":contract["original14_limits"],"resource_policy":spec["resource_policy"],
            "asset_prefix":str(root/CAP_PREFIX),"candidate_native_prebound":False,
            "historical_H_execution_claimed":False,"qualification":None})
        code,stdout,stderr,process=child(command,root,output,report["limits"]["cgroup"])
        report["process"]=process
        need(code==0 and not stderr,"capacity child completed with exact exit0 and empty stderr")
        stage_result,stage_row=cap_validate_result(args.stage,output,run_root,manifest,baseline,bind,stdout)
        report["stage_result"]=stage_result;report["complete_stage_result"]=stage_row
        for path,before,row in watched:
            after,current=read(path,(row["bytes"],row["sha256"]))
            need(after==before and current["version"]==row["version"],"whole capacity input unchanged after execution")
        report["all_watched_inputs_unchanged"]=True
        cgroup=Path("/sys/fs/cgroup").joinpath(*PurePosixPath(report["limits"]["cgroup"]).parts[1:])
        report["memory_events_after"]=(cgroup/"memory.events").read_text()
        report["status"]=CAP_PASS[args.stage]
    except BaseException:
        failure=traceback.format_exc();report["status"]="FAIL";report["error"]=failure
    report_pin=save(output/"REPORT.json",report)
    print(json.dumps({"status":report["status"],"stage":args.stage,"report":report_pin,
                      "runtime_qualified":False,"qualification":None},sort_keys=True))
    if failure:print(failure,file=sys.stderr)
    return 1 if failure else 0

def observe_capacity_limits(unit, expected_nice, memory_max=MEMORY_MAX, wall_seconds=WALL_SECONDS):
    need(re.fullmatch(r"heptatorch-current110-(?:capacity-semantics|capacity-prepare|capacity-native|capacity-machine|capacity-readback)-[0-9]+-[0-9]+", unit),
         "explicit CI stage service name required")
    cgroup_text = Path("/proc/self/cgroup").read_text()
    rows = [line[3:] for line in cgroup_text.splitlines() if line.startswith("0::")]
    need(len(rows) == 1, "one unified cgroup required")
    relative = PurePosixPath(rows[0])
    need(relative.is_absolute() and ".." not in relative.parts and str(relative) == rows[0],
         "canonical cgroup required")
    cgroup = Path("/sys/fs/cgroup").joinpath(*relative.parts[1:])
    memory = (cgroup / "memory.max").read_text().strip()
    need(memory == str(memory_max), "observed aggregate memory.max must equal the exact stage budget")
    nice = os.getpriority(os.PRIO_PROCESS, 0)
    need(nice == expected_nice, "observed process nice differs from the stage policy")
    names = ("MemoryMax", "RuntimeMaxUSec", "Nice", "KillMode", "User", "ControlGroup",
             "ExecMainPID", "CPUQuotaPerSecUSec")
    command = ["/usr/bin/systemctl", "show", unit] + ["--property=" + name for name in names]
    result = subprocess.run(command, capture_output=True, timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    need(result.returncode == 0 and not result.stderr, "actual service property read failed")
    properties = {}
    for line in result.stdout.decode("utf-8", "strict").splitlines():
        key, value = line.split("=", 1)
        need(key in names and key not in properties, "unique requested service properties required")
        properties[key] = value
    need(set(properties) == set(names), "complete service property response required")
    need(properties["MemoryMax"] == memory and properties["Nice"] == str(expected_nice)
         and duration_seconds(properties["RuntimeMaxUSec"]) == wall_seconds
         and properties["KillMode"] == "control-group"
         and properties["ControlGroup"] == rows[0]
         and properties["ExecMainPID"] == str(os.getpid())
         and properties["User"] in (str(os.geteuid()), pwd.getpwuid(os.geteuid()).pw_name)
         and properties["CPUQuotaPerSecUSec"] == "infinity",
         "actual service limits, owner, or process identity differ")
    need(resource.getrlimit(resource.RLIMIT_CPU) == (resource.RLIM_INFINITY, resource.RLIM_INFINITY),
         "no additional per-process CPU quota")
    cpu_limits = []
    for parent in (cgroup, *cgroup.parents):
        if parent != Path("/sys/fs/cgroup") and Path("/sys/fs/cgroup") not in parent.parents:
            break
        maximum = parent / "cpu.max"
        if maximum.exists():
            raw = maximum.read_text().strip()
            quota, period = raw.split()
            need((quota == "max" or quota.isdecimal()) and period.isdecimal() and int(period) > 0,
                 "valid actual CPU controller record required")
            cpu_limits.append({"cgroup": str(parent), "cpu_max": raw, "quota": quota, "period": int(period)})
    need(cpu_limits and cpu_limits[0]["cgroup"] == str(cgroup) and cpu_limits[0]["quota"] == "max",
         "the stage must not impose a CPU quota")
    return {"aggregate_memory_max_bytes": memory_max, "runtime_max_seconds": wall_seconds,
            "nice": nice, "service_CPU_quota": None, "ancestor_CPU_limits": cpu_limits,
            "service": unit, "properties": properties,
            "systemctl_argv": command, "systemctl_stdout": result.stdout.decode(),
            "systemctl_stderr": result.stderr.decode(), "cgroup": rows[0],
            "cgroup_membership": cgroup_text,
            "memory_events_before": (cgroup / "memory.events").read_text()}

if __name__ == "__main__":
    raise SystemExit(capacity_main() if len(sys.argv)>1 and sys.argv[1] in CAP_STAGES else main())
