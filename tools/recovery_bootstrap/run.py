#!/usr/bin/env python3
"""Bootstrap fixed HIA tools and a separately installed CPython 3.12 oracle.

This is orchestration, not a production numerical implementation. Each phase
requires a fresh receipt directory. A stopped or unknown phase is never resumed
or overwritten automatically. Resource limits belong to the enclosing durable
job or systemd scope; all subprocesses inherit that scope.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import re
import shlex
import signal
import stat
import subprocess
import sys
import time

HEPTA = "f33d8da316de8fdf27b504371f1a5310997ff548"
LEGACY = "31d5b1483714b32254730ba56787884c5c76e2fb"
BOOTSTRAP_CONTRACT_SHA256 = "93ded9b8b8c9dbd7fa515759e5d818fd2343ecbd53a7898ffc9dd72e5f81af86"
ORACLE_LOCK = "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
REQUIREMENTS_BLOB = "ca2a75b08583618df47b76febea18e00bf104e80"
PROBE_BLOB = "f14690e00072f6dc8f130195acac37f3b8293889"
STEP_NAMES = [
    "Bootstrap and reproduce the native HIA compiler",
    "Expand and reproduce the HIA compiler capacity profile",
    "Verify the pinned module adaptation inputs",
    "Author and reproduce three native module-compiler generations",
    "Reproduce the owned-resource ABI2 compiler and native syscall allocator",
    "Reproduce checked owned-state interactive entry and cleanup tools",
    "Reproduce ABI3 native stack admission and guarded startup",
    "Reproduce the native four-argument entropy linker",
]
TOOLS = {
    "hepta-compiler/native-compiler": "87c247e4d1c3c9a449d2947fd4227fdc186d519bffd203a04cafce7861a4ed54",
    "hepta-expanded/hia-native-compiler": "c5a9c2b95a3061e080a21298f5b26000936ed9dac519690d845b0699a15744c6",
    "hepta-stack-budget/native/stack-module-compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "hepta-stack-budget/native/stack-linker-runtime": "0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7",
    "hepta-current-entropy/generator-session-linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
}

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def dump(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)

def identity(path):
    a = path.stat()
    require(path.is_file() and not path.is_symlink(), "regular artifact required: " + str(path))
    raw = path.read_bytes()
    b = path.stat()
    require((a.st_dev, a.st_ino, a.st_size, a.st_mtime_ns, a.st_ctime_ns) ==
            (b.st_dev, b.st_ino, b.st_size, b.st_mtime_ns, b.st_ctime_ns),
            "artifact changed while read: " + str(path))
    return {"path": str(path.absolute()), "bytes": len(raw), "sha256": sha(raw),
            "mode": stat.S_IMODE(b.st_mode)}

def admit_bootstrap_workflow(path):
    """Admit the eight original step records, in their original relative order.

    This deliberately recognizes only the workflow's fixed, literal step
    spelling. It does not interpret YAML or execute any surrounding workflow
    step. Every name, metadata line and indented shell byte belongs to the
    frozen record; unindented empty separator lines do not.
    """
    contract_path = Path(__file__).absolute().parent / "bootstrap-steps.json"
    contract_id = identity(contract_path)
    require(contract_id["sha256"] == BOOTSTRAP_CONTRACT_SHA256,
            "bootstrap step contract changed; review before bootstrap")
    contract_raw = contract_path.read_bytes()
    require(sha(contract_raw) == contract_id["sha256"], "bootstrap contract changed while read")
    contract = json.loads(contract_raw)
    require(contract["schema"] == "heptatorch.recovery-bootstrap-steps.v1"
            and [row["name"] for row in contract["steps"]] == STEP_NAMES,
            "bootstrap step contract schema or order differs")
    workflow_id = identity(path)
    raw = path.read_bytes()
    require(sha(raw) == workflow_id["sha256"], "workflow changed while read")
    lines = raw.splitlines(keepends=True)
    positions, admitted = [], []
    for expected in contract["steps"]:
        name = expected["name"]
        marker = ("      - name: " + name + "\n").encode()
        found = [i for i, line in enumerate(lines) if line == marker]
        require(len(found) == 1, "bootstrap step missing or duplicated: " + name)
        start = found[0]
        end = start + 1
        while end < len(lines) and (not lines[end].strip() or lines[end].startswith(b"        ")):
            end += 1
        # Empty, unindented lines separate YAML steps. Whitespace inside an
        # indented shell line remains part of the exact recorded block.
        while lines[end - 1] in (b"\n", b"\r\n"):
            end -= 1
        block = b"".join(lines[start:end])
        require(len(block) == expected["step_bytes"] and sha(block) == expected["step_sha256"],
                "bootstrap step bytes differ: " + name)
        require(block.count(b"        run: |\n") == 1, "literal bootstrap run block required: " + name)
        body = block.split(b"        run: |\n", 1)[1].splitlines(keepends=True)
        require(all(line == b"\n" or line.startswith(b"          ") for line in body),
                "unexpected bootstrap run indentation: " + name)
        script = b"".join(line if line == b"\n" else line[10:] for line in body)
        require(len(script) == expected["script_bytes"] and sha(script) == expected["script_sha256"],
                "bootstrap shell bytes differ: " + name)
        positions.append(start)
        admitted.append(dict(expected, start_line=start + 1, script=script.decode()))
    require(positions == sorted(positions), "bootstrap step order differs")
    binding = {"contract": contract_id, "workflow": workflow_id,
               "workflow_git_blob": blob(raw), "source_workflow": contract["source_workflow"],
               "all_eight_step_records_match": True,
               "surrounding_workflow_steps_executed": False}
    return admitted, binding

def bootstrap_contract(p):
    steps, binding = admit_bootstrap_workflow(p.repo / ".github/workflows/current-runtime.yml")
    return dict(binding, steps=[{k: v for k, v in step.items() if k != "script"} for step in steps],
                native_toolchain_built=False, native_cases_executed=0)

def host_observation():
    cpu = {}
    cpu_path = Path("/proc/cpuinfo")
    if cpu_path.exists():
        for line in cpu_path.read_text().splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                if key.strip() in ("vendor_id", "model name", "flags"):
                    cpu.setdefault(key.strip(), [])
                    if value.strip() not in cpu[key.strip()]:
                        cpu[key.strip()].append(value.strip())
    limits = {}
    group = Path("/proc/self/cgroup")
    if group.exists():
        unified = next((line[3:] for line in group.read_text().splitlines()
                        if line.startswith("0::")), None)
        if unified is not None:
            root = Path("/sys/fs/cgroup") / unified.lstrip("/")
            for name in ("cpu.max", "memory.max"):
                path = root / name
                if path.is_file():
                    limits[name] = path.read_text().strip()
    return {"platform": platform.platform(), "machine": platform.machine(),
            "driver_python": sys.version, "cpu": cpu, "cgroup_limits": limits,
            "cpu_affinity": sorted(os.sched_getaffinity(0))}

class Phase:
    def __init__(self, repo, output, name, python):
        self.repo, self.output, self.python = repo, output, python
        output.mkdir(parents=True, exist_ok=True)
        self.directory = output / ("phase-" + name)
        self.directory.mkdir(exist_ok=False)
        self.rows = []
        self.temporary = self.directory / "tmp"
        self.temporary.mkdir(mode=0o700)
        self.base = {"schema": "heptatorch.recovery-bootstrap-phase.v1",
                     "phase": name, "repository": str(repo), "output": str(output),
                     "driver": identity(Path(__file__).absolute()),
                     "supervisor_pid": os.getpid(), "started_unix_ns": time.time_ns(),
                     "host": host_observation(),
                     "native_runtime_qualified": False,
                     "old_execution_evidence_migrated": False}
        dump(self.directory / "phase.json", dict(self.base, status="PREPARING", processes=[]))

    def run(self, name, argv, cwd=None, env=None, timeout=900):
        cwd = cwd or self.repo
        env = dict({"TMPDIR": str(self.temporary), "TMP": str(self.temporary),
                    "TEMP": str(self.temporary)}, **(env or {}))
        request = {"name": name, "argv": [str(x) for x in argv], "cwd": str(cwd),
                   "environment_overrides": env or {}, "timeout_seconds": timeout,
                   "started_unix_ns": time.time_ns()}
        dump(self.directory / (name + ".intent.json"), request)
        started = time.monotonic()
        with (self.directory / (name + ".stdout")).open("xb") as stdout, \
             (self.directory / (name + ".stderr")).open("xb") as stderr:
            child = subprocess.Popen(request["argv"], cwd=cwd,
                                     env=dict(os.environ, **(env or {})),
                                     stdout=stdout, stderr=stderr, start_new_session=True)
            timed_out = False
            try:
                code = child.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(child.pid, signal.SIGKILL)
                code = child.wait()
        row = dict(request, pid=child.pid, exit_code=code, timed_out=timed_out,
                   seconds=time.monotonic()-started,
                   stdout=identity(self.directory / (name + ".stdout")),
                   stderr=identity(self.directory / (name + ".stderr")))
        dump(self.directory / (name + ".process.json"), row)
        self.rows.append(row)
        dump(self.directory / "phase.json", dict(self.base, status="RUNNING", processes=self.rows))
        print(json.dumps({"step": name, "exit_code": code, "timed_out": timed_out}), flush=True)
        require(code == 0 and not timed_out, "actual child failed: " + name)
        return (self.directory / (name + ".stdout")).read_bytes()

    def finish(self, result):
        report = dict(self.base, status="PASS_PHASE_ONLY", processes=self.rows,
                      finished_unix_ns=time.time_ns(), result=result)
        dump(self.directory / "phase.json", report)
        print(json.dumps({"status": report["status"], "phase": self.base["phase"], "result": result}), flush=True)

    def fail(self, error):
        dump(self.directory / "phase.json", dict(self.base, status="FAIL",
             processes=self.rows, finished_unix_ns=time.time_ns(), error=str(error)))

def prepare_sources(p):
    source_home = getattr(p, "source_home", p.output)
    for name, url, commit, paths in [
        ("hepta", "https://github.com/TrillionniumFoundation/Hepta.git", HEPTA,
         ["hepta", "tools", "examples/hia_bootstrap", "docs"]),
        ("heptatorch-legacy", "https://github.com/TrillionniumFoundation/HeptaTorch.git", LEGACY,
         ["src"]),
    ]:
        target = source_home / name
        require(not target.exists(), "source destination already exists; inspect original phase")
        p.run(name+"-clone", ["git", "clone", "--filter=blob:none", "--no-checkout",
                             "--depth", "1", url, target], timeout=1800)
        p.run(name+"-fetch", ["git", "-C", target, "fetch", "--depth", "1", "origin", commit], timeout=1800)
        p.run(name+"-sparse", ["git", "-C", target, "sparse-checkout", "set", "--cone", *paths])
        p.run(name+"-checkout", ["git", "-C", target, "checkout", "--detach", commit])
        head = p.run(name+"-head", ["git", "-C", target, "rev-parse", "HEAD"]).decode().strip()
        require(head == commit, "wrong pinned source")
    return {"hepta": HEPTA, "legacy": LEGACY}

def compiler(p):
    source_home = getattr(p, "source_home", p.output)
    steps, binding = admit_bootstrap_workflow(p.repo / ".github/workflows/current-runtime.yml")
    for name, expected in [("hepta", HEPTA), ("heptatorch-legacy", LEGACY)]:
        head = p.run("compiler-"+name+"-head", ["git", "-C", source_home/name, "rev-parse", "HEAD"]).decode().strip()
        require(head == expected, "wrong source head")
    shim = p.directory / "bin"
    shim.mkdir()
    (shim / "python3").symlink_to(p.python)
    env = {"RUNNER_TEMP": str(p.output), "GITHUB_WORKSPACE": str(p.repo),
           "PATH": str(shim) + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin")}
    extracted = []
    for i, step in enumerate(steps):
        name, original = step["name"], step["script"]
        script = "set -euo pipefail\n" + original
        for suffix in ("hepta", "heptatorch-legacy"):
            script = script.replace("Path('.toolchain/"+suffix+"')", "Path("+repr(str(source_home/suffix))+")")
            script = script.replace('"$GITHUB_WORKSPACE/.toolchain/'+suffix+'"', shlex.quote(str(source_home/suffix)))
        require(".toolchain/" not in script, "unbound source path")
        stem = str(i).zfill(2)
        (p.directory/(stem+".original.sh")).write_text(original)
        path = p.directory/(stem+".sh")
        path.write_text(script)
        extracted.append({"name": name, "original": identity(p.directory/(stem+".original.sh")),
                          "rendered": identity(path), "workflow_step_sha256": step["step_sha256"],
                          "workflow_step_bytes": step["step_bytes"]})
        p.run("step-"+stem, ["/bin/bash", path], env=env, timeout=1800)
    tools = {}
    for name, expected in TOOLS.items():
        row = identity(p.output/name)
        require(row["sha256"] == expected, "native tool identity: " + name)
        tools[name] = row
    return {"workflow_git_blob": binding["workflow_git_blob"], "bootstrap_admission": binding,
            "steps": extracted, "tools": tools}

def independent_compiler(p):
    """Build tools with private fixed inputs, separate from the unknown source job."""
    p.source_home = p.directory/"inputs"
    p.source_home.mkdir(mode=0o700)
    p.base["independent_compiler_inputs"] = str(p.source_home)
    p.base["prior_source_preparation"] = {
        "host": "rog", "job_id": "1a23f1bea89-e37d-7631",
        "idempotency_key": "heptatorch-20261204-toolchain-sources-v1",
        "status": "OUTCOME_UNKNOWN",
        "original_output_root": str(p.output),
        "original_output_paths_reused_or_modified": False,
        "terminal_state_inferred": False,
    }
    inputs = prepare_sources(p)
    result = compiler(p)
    result["fixed_source_commits"] = inputs
    result["prior_source_preparation_closed"] = False
    return result

def oracle(p):
    lock_path = p.repo/"compatibility/pytorch-oracle-lock.json"
    raw = lock_path.read_bytes()
    require(sha(raw) == ORACLE_LOCK, "oracle lock changed")
    lock = json.loads(raw)["oracle"]
    requirements = p.repo/"compatibility/pytorch-reference-requirements.txt"
    require(blob(requirements.read_bytes()) == REQUIREMENTS_BLOB, "reference requirements changed")
    probe = p.run("python-version", [p.python, "-I", "-c",
        "import json,sys,platform; print(json.dumps(dict(version=list(sys.version_info[:3]),"
        "full=sys.version,implementation=sys.implementation.name,platform=sys.platform,machine=platform.machine())))"])
    version = json.loads(probe)
    require(version["version"][:2] == [3,12] and version["implementation"] == "cpython"
            and version["platform"] == "linux" and version["machine"] == "x86_64",
            "reference requires CPython 3.12/Linux/x86_64")
    venv = p.output/"torch-env"
    if not getattr(p, "reuse_failed_oracle_venv", False):
        require(not venv.exists(), "reference venv already exists; inspect prior install")
        p.run("venv", [p.python, "-m", "venv", venv])
    else:
        require((venv/"pyvenv.cfg").is_file(), "previously created venv missing")
        p.run("pip-state-before-retry", [venv/"bin/python", "-m", "pip", "list", "--format=json"])
    python = (venv/"bin/python").absolute()  # Preserve the venv entry; never resolve().
    install = p.output/"pytorch-install.json"
    require(not install.exists(), "pip receipt already exists")
    cache = p.output/"pip-cache"
    wheel_url = lock["wheel"]["url"]+"#sha256="+lock["wheel"]["sha256"]
    p.run("pip-install", [python, "-m", "pip", "install", "--disable-pip-version-check",
        "--cache-dir", cache, "--index-url", "https://download.pytorch.org/whl/cpu",
        "--report", install, "-r", requirements, wheel_url], timeout=2400)
    p.run("strict-import", [python, "-I", "-B", "-W", "error", "-c", "import numpy; import torch"], timeout=120)
    helper = p.repo/"tools/current_runtime/opt_in_integral_prod/qualify.py"
    require(blob(helper.read_bytes()) == PROBE_BLOB, "pinned reference probe changed")
    proof = p.directory/"oracle-probe"
    proof.mkdir()
    code = (
        "import json,runpy,sys; from pathlib import Path; "
        "repo=Path(sys.argv[1]); out=Path(sys.argv[2]); install=Path(sys.argv[3]); "
        "m=runpy.run_path(str(repo/'tools/current_runtime/opt_in_integral_prod/qualify.py'),run_name='bootstrap_probe'); "
        "rows,checks=m['observe'](repo,out,install,[]); import torch,numpy; "
        "assert not rows and len(checks)==11 and all(checks.values()); "
        "result=dict(checks=checks,torch=torch.__version__,torch_git=torch.version.git_version,"
        "numpy=numpy.__version__,python=sys.version,python_executable=sys.executable,"
        "torch_capability=torch.backends.cpu.get_cpu_capability(),torch_threads=torch.get_num_threads(),"
        "torch_config=torch.__config__.show()); "
        "(out/'environment.json').write_text(json.dumps(result,indent=2)+'\\n'); print(json.dumps(result))"
    )
    p.run("eleven-oracle-checks", [python, "-I", "-B", "-W", "error", "-c", code, p.repo, proof, install], timeout=180)
    wheel_home = p.output/"wheels"
    wheel_home.mkdir()
    p.run("retain-wheel", [python, "-m", "pip", "download", "--disable-pip-version-check",
        "--cache-dir", cache, "--no-deps", "--dest", wheel_home, wheel_url], timeout=900)
    wheel = wheel_home/lock["wheel"]["filename"]
    wheel_id = identity(wheel)
    require(wheel_id["sha256"] == lock["wheel"]["sha256"], "raw wheel identity")
    environment = json.loads((proof/"environment.json").read_text())
    require(environment["torch"] == "2.15.0+cpu" and environment["numpy"] == "2.3.5",
            "exact installed distributions")
    return {"python": str(python), "actual_cpython": version, "wheel": wheel_id,
            "install_report": identity(install), "environment": identity(proof/"environment.json"),
            "oracle_checks": environment["checks"], "installed_snapshot_created": False,
            "native_cases_executed": 0}

def retry_oracle(p):
    """Retry the observed completed quota failure in a new receipt directory."""
    old_path = p.output/"phase-oracle/phase.json"
    old_id = identity(old_path)
    old = json.loads(old_path.read_bytes())
    require(old["status"] == "FAIL" and old["error"] == "actual child failed: pip-install",
            "only a completed pip-install failure can be continued")
    require(old["output"] == str(p.output) and old["repository"] == str(p.repo),
            "prior failure belongs to another task")
    require(old["driver"]["sha256"] == "6a8e4cd1cc85c97dc9077da36a572d088405d993b40ff6c98165030015b425ee",
            "unreviewed prior driver")
    rows = old["processes"]
    require([row["name"] for row in rows] == ["python-version", "venv", "pip-install"]
            and [row["exit_code"] for row in rows] == [0, 0, 1]
            and not any(row["timed_out"] for row in rows), "prior process sequence")
    require(rows[0]["argv"][0] == str(p.python), "prior interpreter changed")
    for row in rows:
        for name in ("stdout", "stderr"):
            require(identity(Path(row[name]["path"])) == row[name], "prior raw output changed")
    require(rows[-1]["stderr"]["sha256"] ==
            "edb58c97ef4763aaec10d7f1872989da20bc4667b35045b052ad43087017dadf",
            "retry is specific to the observed disk-quota failure")
    p.base["prior_completed_failure"] = old_id
    p.base["prior_failure_reexecuted"] = False
    p.base["temporary_files_in_own_task_directory"] = str(p.temporary)
    p.reuse_failed_oracle_venv = True
    result = oracle(p)
    require(identity(old_path) == old_id, "prior failure report changed")
    result["prior_completed_failure_preserved"] = old_id
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--python", type=Path, default=Path("/usr/bin/python3.12"))
    parser.add_argument("--phase", choices=("sources", "compiler", "oracle", "oracle-retry", "compiler-independent", "bootstrap-contract"), required=True)
    args = parser.parse_args()
    require(__debug__, "assertions must remain enabled")
    p = Phase(args.repository.absolute(), args.output.absolute(), args.phase, args.python.absolute())
    try:
        result = {"sources": prepare_sources, "compiler": compiler, "oracle": oracle,
                  "oracle-retry": retry_oracle, "compiler-independent": independent_compiler,
                  "bootstrap-contract": bootstrap_contract}[args.phase](p)
        p.finish(result)
    except BaseException as error:
        p.fail(error)
        raise

if __name__ == "__main__":
    main()
