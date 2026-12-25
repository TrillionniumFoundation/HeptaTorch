#!/usr/bin/env python3
"""Fetch a real detached producer Git checkout outside the consumer workspace."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import sys
import time
import types

SUPPORT = {
    "blob_sha": "0e5f964a3a935ea19208a85c2ca2565df7a9950b",
    "bytes": 28089,
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/acquisition-v1/support.py",
    "sha256": "837b929870a22a22f69e78466c9e8229f23175de4cf6e98c9b43c773418c808a"
}
SCHEMA = "heptatorch.portable-source.producer-fetch.v1"
PASS = "PASS_COMPLETE_REAL_PRODUCER27_CHECKOUT"
READ_PASS = "PASS_COMPLETE_STOPPED_REAL_PRODUCER27_CHECKOUT"

def load_support(repository):
    root = Path(repository).absolute()
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    got = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                    usedforsecurity=False).hexdigest(),
               bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if got != {k: SUPPORT[k] for k in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("complete fixed acquisition support")
    module = types.ModuleType("portable_original_checkout_support")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def raw_file(A, path, raw):
    A.need(not path.exists() and path.parent.is_dir(), "fresh complete Git stream")
    with path.open("xb") as handle:
        os.chmod(path, 0o600)
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    return A.Custody().fact(path, limit=max(1, len(raw)))

class GitProcesses:
    def __init__(self, A, S, output, token):
        self.A, self.S, self.output = A, S, output
        self.records, self.network = [], True
        self.token = token
        self.encoded = base64.b64encode(("x-access-token:" + token).encode()).decode()
        (output / "processes").mkdir(mode=0o700)
        (output / "git-home").mkdir(mode=0o700)
    def environment(self):
        env = dict(PATH="/usr/bin:/bin", HOME=str(self.output / "git-home"),
                   LANG="C.UTF-8", LC_ALL="C.UTF-8", GIT_CONFIG_NOSYSTEM="1",
                   GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
                   GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0")
        configs = [("protocol.allow", "never"), ("http.followRedirects", "false"),
                   ("http.sslVerify", "true"), ("credential.helper", ""),
                   ("core.hooksPath", "/dev/null"), ("core.autocrlf", "false"), ("core.eol", "lf"),
                   ("core.logAllRefUpdates", "false")]
        if self.network:
            configs += [("protocol.https.allow", "always"),
                        ("http.https://github.com/.extraheader", "AUTHORIZATION: basic " + self.encoded)]
        env["GIT_CONFIG_COUNT"] = str(len(configs))
        for index, (key, value) in enumerate(configs):
            env["GIT_CONFIG_KEY_" + str(index)] = key
            env["GIT_CONFIG_VALUE_" + str(index)] = value
        public = {k: v for k, v in env.items()
                  if not (k.startswith("GIT_CONFIG_VALUE_") and v.startswith("AUTHORIZATION:"))}
        return env, public
    def forget_secret(self):
        self.network = False
        self.token = None
        self.encoded = None
    def command(self, argv, cwd, seconds, input_bytes=None):
        A, S = self.A, self.S
        cwd = A.plain(cwd)
        A.need(type(seconds) is int and seconds > 0 and argv and argv[0] == "/usr/bin/git",
               "fixed actual Git command and finite timeout")
        A.need(input_bytes is None or type(input_bytes) is bytes and len(input_bytes) <= 16384,
               "small exact sparse path input only")
        directory = self.output / "processes" / ("%04d" % len(self.records))
        directory.mkdir(mode=0o700)
        env, public = self.environment()
        row = dict(schema="heptatorch.portable-source.checkout-process.v1", stage="producer-checkout",
                   argv=list(argv), cwd=str(cwd), timeout_seconds=seconds,
                   environment_public=public, secret_environment_omitted=self.network,
                   authorization_only_fixed_github_git_host=self.network,
                   redirects_allowed=False, spawned=False, pid=None, returncode=None,
                   fully_waited=False, timed_out=False, stream_limit_exceeded=False,
                   process_group_cleanup=False, receipt=str(directory / "process.json"))
        self.records.append(row)
        streams = {"stdout": bytearray(), "stderr": bytearray()}
        proc, selector, failure = None, None, None
        start = time.monotonic()
        try:
            proc = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.PIPE if input_bytes is not None else subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            row.update(spawned=True, pid=proc.pid)
            if input_bytes is not None:
                proc.stdin.write(input_bytes)
                proc.stdin.close()
                row["stdin"] = A.identity(input_bytes)
            selector = selectors.DefaultSelector()
            for name, handle in (("stdout", proc.stdout), ("stderr", proc.stderr)):
                os.set_blocking(handle.fileno(), False)
                selector.register(handle, selectors.EVENT_READ, name)
            while selector.get_map():
                if time.monotonic() - start >= seconds:
                    row["timed_out"] = True
                    raise TimeoutError("Git command reached fixed time bound")
                for key, _ in selector.select(min(0.2, max(0.001, seconds - (time.monotonic() - start)))):
                    block = os.read(key.fileobj.fileno(), 65536)
                    if not block:
                        selector.unregister(key.fileobj)
                        continue
                    target = streams[key.data]
                    room = S.BUDGETS["stream_bytes"] - len(target)
                    target.extend(block[:max(0, room)])
                    if len(block) > room:
                        row["stream_limit_exceeded"] = True
                        raise ValueError("Git stream exceeded fixed whole limit")
            row["returncode"] = proc.wait(timeout=max(0.001, seconds - (time.monotonic() - start)))
            row["fully_waited"] = True
            try:
                os.killpg(proc.pid, 0)
            except ProcessLookupError:
                pass
            else:
                row["process_group_cleanup"] = True
                raise ValueError("Git process group remained after command exit")
            A.need(row["returncode"] == 0, "actual Git command succeeded")
        except BaseException as error:
            failure = error
            row["error"] = S.safe_error(error, "git")
        finally:
            if proc is not None and (not row["fully_waited"] or row["process_group_cleanup"]):
                row["process_group_cleanup"] = True
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    pass
                # Also terminate helpers when the Git leader has already exited.
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait(timeout=3)
                row["returncode"], row["fully_waited"] = proc.returncode, True
            if selector is not None:
                selector.close()
            if proc is not None:
                for handle in (proc.stdout, proc.stderr, proc.stdin):
                    if handle is not None and not handle.closed:
                        handle.close()
            row["elapsed_seconds"] = time.monotonic() - start
            row["complete_streams"] = failure is None
            secret_bytes = [v.encode() for v in (self.token, self.encoded) if v]
            secrets_present = any(secret in bytes(raw) for raw in streams.values() for secret in secret_bytes)
            if secrets_present:
                row["secret_output_rejected"] = True
                row["complete_streams"] = False
                streams = {"stdout": bytearray(), "stderr": bytearray()}
                if failure is None:
                    failure = ValueError("secret-bearing Git stream refused")
                    row["error"] = S.safe_error(failure, "git-output")
            for name, raw in streams.items():
                row[name] = raw_file(A, directory / name, bytes(raw))
            A.save(directory / "process.json", row)
        if failure is not None:
            raise failure
        return bytes(streams["stdout"])

def physical_files(A, checkout):
    names = []
    for directory, directories, files in os.walk(checkout, followlinks=False):
        base = Path(directory)
        if base == checkout:
            directories[:] = [name for name in directories if name != ".git"]
        for name in directories:
            A.need(not (base / name).is_symlink(), "actual producer directory without links")
        for name in files:
            path = A.plain(base / name)
            A.need(path.is_file(), "actual producer regular fixed file")
            names.append(path.relative_to(checkout).as_posix())
    return sorted(names)

def process_readback(X, S, output, rows):
    A, custody = X["A"], X["custody"]
    for index, row in enumerate(rows):
        directory = output / "processes" / ("%04d" % index)
        A.need(row["receipt"] == str(directory / "process.json")
               and A.same(A.decode(custody.read(directory / "process.json", limit=2 << 20)), row)
               and row["stage"] == "producer-checkout" and row["spawned"] is True
               and row["fully_waited"] is True and row["returncode"] == 0
               and row["timed_out"] is False and row["stream_limit_exceeded"] is False
               and row["process_group_cleanup"] is False and row["complete_streams"] is True
               and row.get("secret_output_rejected") is not True and "error" not in row,
               "every real Git child stopped successfully with complete streams")
        for name in ("stdout", "stderr"):
            fact = custody.fact(directory / name, row[name], S.BUDGETS["stream_bytes"])
            A.need(A.same(fact, row[name]), "whole Git stream and all nine current physical fields")
        A.need(all(not (k.startswith("GIT_CONFIG_VALUE_") and v.startswith("AUTHORIZATION:"))
                   for k, v in row["environment_public"].items()), "no saved authorization value")

def verify_saved(X, S, output, report):
    A = X["A"]
    context, output = S.context(X, output, "checkout", "read")
    A.need(report["schema"] == SCHEMA and report["status"] == PASS
           and A.same(report["context"], context) and A.same(report["input"], X["input"])
           and A.same(report["request"], X["request_fact"]) and report["output"] == str(output),
           "complete stopped producer checkout belongs to the same real current request")
    checkout = output / "checkout"
    A.need(checkout.is_dir() and (checkout / ".git").is_dir()
           and not checkout.is_relative_to(X["root"]), "a real Git repository outside the workspace")
    descriptors = A.checkout_spec(X["OI"], S.ORIGINAL_INPUT, S.ORIGINAL_WORKFLOW)
    process_readback(X, S, output, report["processes"])
    proof = A.verify_checkout(X["custody"], checkout, X["request"]["producer"]["head_sha"],
                              descriptors, report["git_proof"], report["processes"])
    A.need(A.same(proof, report["verified_checkout"])
           and physical_files(A, checkout) == [p["path"] for p in descriptors],
           "exact27 producer paths, modes, whole bytes and complete original Git proof")
    A.need(A.same(X["custody"].fact(checkout / ".git/config", report["local_git_config"], 1 << 20),
                  report["local_git_config"]), "complete nonsecret local Git configuration remains unchanged")
    X["custody"].stable()
    return dict(schema="heptatorch.portable-source.producer-fetch-readback.v1", status=READ_PASS,
                context=context, request=X["request"], producer_checkout=str(checkout), proof=proof,
                complete_process_count=len(report["processes"]),
                real_git_repository=True, original_producer_context_not_impersonated=True,
                unchanged_consumer_repeats_its_own_git_and_content_proof=True, **S.qualifications())

def run(repository, input_path, input_sha256, request_path, request_sha256, output):
    S = load_support(repository)
    X = S.bootstrap(repository, input_path, input_sha256, request_path, request_sha256, "checkout", __file__)
    A = X["A"]
    context, output = S.context(X, output, "checkout", "run")
    output.mkdir(mode=0o700)
    report = dict(schema=SCHEMA, status="FAIL_REAL_PRODUCER_CHECKOUT", context=context, input=X["input"],
                  request=X["request_fact"], output=str(output), stage="network-checkout", **S.qualifications())
    processes = None
    try:
        report["resources"] = S.resources(A, output, 0, memory=False)
        processes = GitProcesses(A, S, output, S.token())
        checkout = output / "checkout"
        descriptors = A.checkout_spec(X["OI"], S.ORIGINAL_INPUT, S.ORIGINAL_WORKFLOW)
        with A.deadline(S.BUDGETS["checkout_network"], "complete original Git fetch and exact sparse checkout"):
            processes.command(["/usr/bin/git", "init", "--quiet", "--object-format=sha1", str(checkout)], output, 30)
            processes.command(["/usr/bin/git", "remote", "add", "origin",
                               "https://github.com/" + S.REPOSITORY + ".git"], checkout, 30)
            processes.command(["/usr/bin/git", "fetch", "--filter=blob:none", "--no-tags", "--depth=1",
                               "origin", X["request"]["producer"]["head_sha"]], checkout, 300)
            processes.command(["/usr/bin/git", "sparse-checkout", "init", "--no-cone"], checkout, 30)
            sparse = "".join("/" + p["path"] + "\n" for p in descriptors).encode()
            processes.command(["/usr/bin/git", "sparse-checkout", "set", "--no-cone", "--stdin"],
                               checkout, 30, sparse)
            processes.command(["/usr/bin/git", "checkout", "--detach", "--force",
                               X["request"]["producer"]["head_sha"]], checkout, 300)
        processes.forget_secret()
        report["stage"] = "complete-git-proof"
        with A.deadline(S.BUDGETS["checkout_proof"], "whole original commit tree and27 paths"):
            report["git_proof"] = A.collect_checkout(processes, checkout, X["request"]["producer"]["head_sha"], descriptors)
            report["processes"] = processes.records
            report["verified_checkout"] = A.verify_checkout(X["custody"], checkout,
                X["request"]["producer"]["head_sha"], descriptors, report["git_proof"], report["processes"])
            A.need(physical_files(A, checkout) == [p["path"] for p in descriptors], "only the fixed27 worktree files")
            config = X["custody"].read(checkout / ".git/config", limit=1 << 20)
            A.need(b"AUTHORIZATION" not in config.upper() and b"extraheader" not in config.lower()
                   and b"https://github.com/TrillionniumFoundation/HeptaTorch.git" in config,
                   "genuine local Git configuration stores no authentication")
            report["local_git_config"] = X["custody"].fact(checkout / ".git/config", limit=1 << 20)
            report.update(status=PASS, stage="complete")
            fact = A.save(output / "REPORT.json", report)
            result = verify_saved(X, S, output, report)
            result["original_report"] = dict(fact=fact, value=report)
            return result
    except BaseException as error:
        report["status"] = "FAIL_REAL_PRODUCER_CHECKOUT"
        report["error"] = S.safe_error(error, report["stage"])
        if processes is not None:
            processes.forget_secret()
            report["processes"] = processes.records
        target = output / ("FAILURE.json" if (output / "REPORT.json").exists() else "REPORT.json")
        if not target.exists():
            A.save(target, report)
        raise

def read_complete(repository, input_path, input_sha256, request_path, request_sha256, output):
    S = load_support(repository)
    X = S.bootstrap(repository, input_path, input_sha256, request_path, request_sha256, "checkout", __file__)
    A = X["A"]
    _, output = S.context(X, output, "checkout", "read")
    report = A.decode(X["custody"].read(output / "REPORT.json", limit=S.BUDGETS["report_bytes"]))
    result = verify_saved(X, S, output, report)
    result["original_report"] = dict(fact=X["custody"].fact(output / "REPORT.json", limit=S.BUDGETS["report_bytes"]),
                                    value=report)
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "request", "request-sha256", "output", "read-output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    S = load_support(args.repository)
    A = S.common(args.repository)
    target = A.plain(args.read_output)
    A.need(target.parent.is_dir() and not target.exists()
           and all(not target.is_relative_to(A.plain(p)) for p in (args.repository, args.output, args.request)),
           "fresh complete checkout readback outside all verified trees")
    try:
        with A.deadline(S.BUDGETS["checkout"], "complete real producer checkout entry"):
            result = (run if args.mode == "run" else read_complete)(
                args.repository, args.input, args.input_sha256, args.request, args.request_sha256, args.output)
            saved = A.save(target, result)
        print(json.dumps(dict(status=result["status"], producer_checkout=result["producer_checkout"],
                              checkout_readback=dict(path=str(target), **A.simple(saved)),
                              exact_source_oracle_qualification=False), sort_keys=True))
        return 0
    except BaseException as error:
        failure = dict(status="FAIL_REAL_PRODUCER_CHECKOUT_ENTRY",
                       error=S.safe_error(error, "entry"), **S.qualifications())
        if not target.exists():
            A.save(target, failure)
        print(json.dumps(failure, sort_keys=True))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
