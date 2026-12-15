#!/usr/bin/env python3
"""GitHub Actions shell adapter retaining raw streams and exact process cleanup."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import types

ROOT = Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def file_sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def prepare_runtime_path(directory):
    """Expose required runner runtimes without inheriting the runner's PATH."""
    path = [str(Path(sys.executable).resolve().parent), os.defpath]
    bindings = []
    node = shutil.which("node")
    if node is not None:
        target = Path(node).resolve(strict=True)
        assert target.is_file() and os.access(target, os.X_OK)
        runtime_bin = directory / "runtime-bin"
        runtime_bin.mkdir()
        alias = runtime_bin / "node"
        alias.symlink_to(target)
        bindings.append(dict(name="node", selected_path=str(Path(node).absolute()),
                             target=str(target), alias=str(alias),
                             sha256=file_sha256(target)))
        path.insert(0, str(runtime_bin))
    (directory / "runtime-tools.json").write_text(json.dumps({
        "schema": "heptatorch.captured-runtime-tools.v1",
        "inherited_path_forwarded": False,
        "bindings": bindings,
    }, indent=2, sort_keys=True) + "\n")
    return os.pathsep.join(path), bindings


def recheck_runtime_tools(bindings):
    for binding in bindings:
        target = Path(binding["target"])
        alias = Path(binding["alias"])
        assert alias.is_symlink() and alias.resolve(strict=True) == target
        assert file_sha256(target) == binding["sha256"]


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert len(sys.argv) == 2 and sys.platform == "linux"
    script = Path(sys.argv[1]).resolve(strict=True)
    raw = script.read_bytes()
    label = re.sub(r"[^A-Za-z0-9_.-]", "_", os.environ.get("GITHUB_ACTION", script.stem))
    directory = Path(os.environ["RUNNER_TEMP"]) / "combined-ci/stage-processes" / label
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "script.sh").write_bytes(raw)
    own = Path(__file__).read_bytes()
    (directory / "capture.py").write_bytes(own)
    source = ROOT / "bootstrap/tests/current_runtime_process.py"
    implementation = source.read_bytes()
    assert hashlib.sha256(implementation).hexdigest() == SUPERVISOR
    (directory / "supervisor.py").write_bytes(implementation)
    module = types.ModuleType("original_native_process_supervisor")
    module.__file__ = str(source)
    exec(compile(implementation, str(source), "exec"), module.__dict__)
    allowed = ("RUNNER_TEMP", "GITHUB_WORKSPACE", "ATEN_CPU_CAPABILITY", "OMP_NUM_THREADS",
               "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "GITHUB_SHA", "PYTHONDONTWRITEBYTECODE")
    environment = [key + "=" + os.environ[key] for key in allowed if key in os.environ]
    runtime_path, runtime_tools = prepare_runtime_path(directory)
    environment.append("PATH=" + runtime_path)
    command = ["/usr/bin/env", *environment, "/bin/bash", "--noprofile", "--norc", "-e", "-o", "pipefail", str(script)]
    receipt = module.execute(command, directory, 14400, cwd=ROOT)
    assert script.read_bytes() == raw and Path(__file__).read_bytes() == own
    recheck_runtime_tools(runtime_tools)
    assert receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"]
    assert not receipt.get("timed_out") and not receipt.get("execution_error")
    assert not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
    assert not receipt["running_descendants_after_cleanup"]
    code = receipt["exit_code"]
    return code if code >= 0 else 128 - code


if __name__ == "__main__":
    raise SystemExit(main())
