#!/usr/bin/env python3
"""Complete fixed Python compile and three existing checkout identities only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import traceback

PREFIX = "continuation/i64_tensor_power_v1/portable-private-import-workflow-v1/"
RETAINED = "fbacd3681ba12533e41ee1aba2cfc664490a526b"
BASE3 = dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def plain(value):
    path = Path(value).absolute()
    need(path.resolve() == path and all(not p.is_symlink() for p in (path, *path.parents)),
         "canonical complete preflight path")
    return path

def whole(path, expected=None):
    path = plain(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and a.st_size <= 64 << 20, "whole regular preflight input")
    raw = path.read_bytes()
    b = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == a.st_size and all(getattr(a,k) == getattr(b,k) for k in keys), "stable complete input")
    actual = identity(raw)
    if expected is not None:
        need(all(expected[k] == actual[k] and type(expected[k]) is type(actual[k]) for k in actual),
             "all complete fixed preflight identities")
    return raw

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    need(whole(path) == raw, "whole preflight report readback")
    return dict(path=str(path), **identity(raw))

def git_head(directory, label, output, expected):
    argv = ["/usr/bin/git", "-C", str(directory), "rev-parse", "--verify", "HEAD"]
    env = dict(BASE3, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL="/dev/null")
    result = subprocess.run(argv, cwd=directory, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=False)
    for name, data in (("stdout", result.stdout), ("stderr", result.stderr)):
        with (output / (label + "." + name)).open("xb") as stream:
            stream.write(data)
    value = dict(argv=argv, timeout_seconds=30, exit_code=result.returncode,
                 stdout=identity(result.stdout), stderr=identity(result.stderr))
    save(output / (label + ".json"), value)
    need(result.returncode == 0 and result.stderr == b""
         and result.stdout == (expected + "\n").encode("ascii"), "exact real " + label + " Git HEAD")
    return value

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "producer-checkout", "retained-root",
                 "artifact-root", "artifact-archive", "origin", "origin-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    root, output = plain(args.repository), plain(args.output)
    expected = plain(os.environ["RUNNER_TEMP"]) / ("heptatorch-i64-power-portable-preflight-"
               + os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"])
    need(output == expected and not output.exists() and not output.is_relative_to(root),
         "fresh independent current preflight output")
    output.mkdir(mode=0o700)
    result = dict(schema="heptatorch.portable-power.actual-preflight.v1", complete=False,
                  status="FAIL_COMPLETE_PORTABLE_POWER_PREFLIGHT", actual_CPython=True,
                  actual_Torch=False, actual_HIA=False, native_numeric_qualification=False,
                  full_PyTorch_qualification=False)
    code, started = 1, time.monotonic()
    def timeout(signum, frame):
        raise TimeoutError("complete preflight 300 seconds")
    old = signal.signal(signal.SIGALRM, timeout)
    signal.setitimer(signal.ITIMER_REAL, 300)
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
             and sys.flags.isolated == 1 and sys.flags.no_site == 1
             and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0
             and Path.cwd() == root and sys.platform == "linux" and os.uname().machine == "x86_64",
             "actual isolated CPython3.12 Linux x86_64 preflight")
        need(os.environ["GITHUB_JOB"] == "portable-pytorch-source-oracle"
             and plain(os.environ["GITHUB_WORKSPACE"]) == root, "real current consumer job and workspace")
        path = plain(args.input)
        need(path == root / PREFIX / "workflow-input.json", "fixed controller input")
        raw = whole(path)
        need(identity(raw)["sha256"] == args.input_sha256, "entire externally fixed input")
        W = json.loads(raw)
        rows = W["files"]
        need([p["path"] for p in rows] == sorted({p["path"] for p in rows})
             and len(rows) == W["file_count"] and sum(p["bytes"] for p in rows) == W["file_bytes"]
             and sum(p["path"].endswith(".py") for p in rows) == W["python_count"], "complete runtime counts")
        compiled, observed = [], []
        for pin in rows:
            need(set(pin) == {"path","blob_sha","bytes","sha256"}
                 and not Path(pin["path"]).is_absolute() and ".." not in Path(pin["path"]).parts,
                 "fixed relative complete descriptor")
            body = whole(root / pin["path"], pin)
            if pin["path"].endswith(".py"):
                compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
                compiled.append(pin["path"])
            observed.append(pin)
        result["complete_runtime"], result["compiled_python"] = observed, compiled
        retained_root = plain(args.retained_root)
        original_profile = json.loads(whole(root / W["fixed"]["profile_input"]["path"],
                                           W["fixed"]["profile_input"]))
        need(W["retained_commit"] == original_profile["retained_commit"] == RETAINED
             and W["retained_files"] == original_profile["retained_files"], "original complete retained contract")
        retained_compiled = []
        for pin in W["retained_files"]:
            body = whole(retained_root / pin["path"], pin)
            if pin["path"].endswith(".py"):
                compile(body, str(retained_root / pin["path"]), "exec", dont_inherit=True, optimize=0)
                retained_compiled.append(pin["path"])
        result["complete_retained_runtime"] = W["retained_files"]
        result["compiled_retained_python"] = retained_compiled
        origin_raw = whole(args.origin)
        need(identity(origin_raw)["sha256"] == args.origin_sha256, "real externally fixed origin")
        origin = json.loads(origin_raw)
        producer, retained, artifact = map(plain, (args.producer_checkout,args.retained_root,args.artifact_root))
        original_files = [plain(args.origin), plain(args.artifact_archive)]
        domains = [root,producer,retained,artifact]
        need(all(a != b and not a.is_relative_to(b) and not b.is_relative_to(a)
                 for i,a in enumerate(domains) for b in domains[i+1:]), "independent checkout/artifact domains")
        need(all(not output.is_relative_to(p) and not p.is_relative_to(output)
                 for p in domains + original_files), "preflight preserves every original domain")
        result["heads"] = dict(current=git_head(root,"current",output,os.environ["GITHUB_SHA"]),
            retained=git_head(retained,"retained",output,RETAINED),
            producer=git_head(producer,"producer",output,origin["producer"]["context10"]["GITHUB_SHA"]))
        result["status"], result["complete"] = "PASS_COMPLETE_PORTABLE_POWER_PREFLIGHT", True
        code = 0
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)
        result["elapsed_seconds"] = time.monotonic() - started
        result["report"] = save(output / "REPORT.json", result)
    print(json.dumps(dict(status=result["status"], report=result["report"]), sort_keys=True), flush=True)
    return code

if __name__ == "__main__":
    raise SystemExit(main())
