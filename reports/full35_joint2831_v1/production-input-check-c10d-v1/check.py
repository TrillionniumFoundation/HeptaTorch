#!/usr/bin/env python3
"""Read the complete joint-controller sources and fixed driver inputs without executing suites."""
import ast
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import types

INPUT = Path("/tmp/heptatorch-full35-joint-final-source-inputs-c10d-v1.json")
OUTPUT = Path("/tmp/heptatorch-full35-joint-final-source-check-c10d-v1")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(raw)

def identity(path):
    row = path.lstat()
    return {name: getattr(row, name) for name in FIELDS}

def read(path):
    need(path.resolve(strict=True) == path, "canonical complete source path")
    before = identity(path)
    need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1, "one original regular source")
    raw = path.read_bytes()
    need(identity(path) == before and len(raw) == before["st_size"], "unchanged complete source")
    return raw, before

def dump(node):
    return ast.dump(node, include_attributes=False)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled isolated source audit")
    need(not OUTPUT.exists(), "one new audit root")
    OUTPUT.mkdir()
    result = dict(schema="heptatorch.joint-controller.complete-source-audit.v1", status="FAIL",
        native_application_executed=False, Torch_executed=False, source33_executed=False,
        F64_qualified=False, original35_qualified=False, full_pytorch_rewrite_complete=False,
        final_consumer_closure_still_required=False)
    try:
        payload, payload_ident = read(INPUT)
        data = json.loads(payload)
        save(OUTPUT / "inputs.json", payload)
        for name in ("original", "actual"):
            row = data[name]
            raw = row["source"].encode()
            need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "whole " + name + " controller")
            ast.parse(raw)
            compile(raw, name + ".py", "exec", dont_inherit=True, optimize=0)
            save(OUTPUT / (name + ".py"), raw)
        original, actual = data["original"]["source"], data["actual"]["source"]
        restored = actual
        for edit in reversed(data["inverse_edits"]):
            need(restored.count(edit["after"]) == edit["count"], "exact complete inverse occurrence")
            restored = restored.replace(edit["after"], edit["before"])
        need(restored == original, "entire 27168-byte predecessor is recovered")
        before, after = ast.parse(original), ast.parse(actual)
        old_defs = {node.name: node for node in before.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        new_defs = {node.name: node for node in after.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        need(set(old_defs) == set(new_defs), "no original function or class removed")
        allowed = {"need", "source_inputs", "run"}
        unchanged = [name for name in old_defs if name not in allowed]
        for name in unchanged:
            need(dump(old_defs[name]) == dump(new_defs[name]), "unchanged original definition: " + name)
        old_globals = [dump(node) for node in before.body if isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign))]
        new_globals = [dump(node) for node in after.body if isinstance(node, (ast.Import, ast.ImportFrom, ast.Assign))]
        need(old_globals == new_globals, "all original imports and constant assignments unchanged")
        need(dump(before.body[-1]) == dump(after.body[-1]), "the exact original CLI and flags remain")
        save(OUTPUT / "inverse-edits.json", encoded(data["inverse_edits"]))
        repository = Path(data["repository"]).resolve(strict=True)
        paths = sorted(set(data["expected_source_files"]) | set(data["additional_sources"]))
        command = ["/usr/bin/git", "-C", str(repository), "ls-files", "-s", "--", *paths]
        index = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        need(not index.stderr, "complete clean Git index read")
        rows = {}
        for line in index.stdout.decode().splitlines():
            meta, path = line.split("\t", 1)
            mode, digest, stage = meta.split()
            need(stage == "0" and path not in rows, "unique stage-zero Git entry")
            rows[path] = (int(mode, 8), digest)
        need(set(rows) == set(paths), "all fixed sources: missing=" + repr(sorted(set(paths) - set(rows))))
        head = subprocess.run(["/usr/bin/git", "-C", str(repository), "rev-parse", "HEAD"],
                              check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        need(not head.stderr and len(head.stdout.strip()) == 40, "complete repository identity")
        tree = subprocess.run(["/usr/bin/git", "-C", str(repository), "ls-tree", "-r", "--name-only", "HEAD"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        need(not tree.stderr, "complete instruction-path read")
        result["repository_instruction_files"] = [name for name in tree.stdout.decode().splitlines() if name == "AGENTS.md" or name.endswith("/AGENTS.md")]
        inputs, identities = {}, {}
        for name in paths:
            raw, ident = read(repository / name)
            blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            fact = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(ident["st_mode"]),
                        git_sha1=blob, source_commit=head.stdout.decode().strip())
            need(rows[name] == (stat.S_IFREG | fact["mode"], blob), "whole source matches the actual Git index")
            if name in data["expected_source_files"]:
                expected = data["expected_source_files"][name]
                need(all(fact[key] == expected[key] for key in ("bytes", "sha256", "mode", "git_sha1")),
                     "all fixed whole source declarations agree: " + name)
            if name.endswith(".py"):
                ast.parse(raw, filename=name)
                compile(raw, name, "exec", dont_inherit=True, optimize=0)
            inputs[name], identities[name] = fact, ident
        for name, fact in inputs.items():
            raw, ident = read(repository / name)
            need(sha(raw) == fact["sha256"] and ident == identities[name], "every complete source remains unchanged")
        need(read(INPUT) == (payload, payload_ident), "whole audit input remains unchanged")
        need(not result["repository_instruction_files"], "new repository instructions require prior read")
        need(head.stdout.decode().strip() == data["commit"], "exact final published driver commit")
        closure = {}
        for relative in data["closure_entrypoints"]:
            path = repository / relative
            need(relative in inputs, "explicit complete source entrypoint")
            module = types.ModuleType("final_closure_" + str(len(closure)))
            module.__file__ = str(path)
            sys.modules[module.__name__] = module
            exec(compile(read(path)[0], str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
            members = []
            for member in module.source_paths():
                member = Path(member)
                need(member.is_relative_to(repository), "consumer dependency is inside the driver")
                name = member.relative_to(repository).as_posix()
                need(name in inputs and sha(read(member)[0]) == inputs[name]["sha256"],
                     "all whole consumer dependencies are in the fixed lock: " + name)
                members.append(name)
            closure[relative] = sorted(set(members))
        command = [sys.executable, "-I", "-S", "-B",
            str(repository / "tools/ci/full35_joint2831_v1/run.py"),
            "--repository", str(repository), "--output", str(OUTPUT / "controller-input-check"), "--check-inputs"]
        save(OUTPUT / "controller-check-request.json", encoded(dict(argv=command, timeout_seconds=180)))
        child = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
        save(OUTPUT / "controller-check.stdout", child.stdout)
        save(OUTPUT / "controller-check.stderr", child.stderr)
        save(OUTPUT / "controller-check-terminal.json", encoded(dict(argv=command, exit_code=child.returncode,
            stdout_EOF=True, stderr_EOF=True, stdout_bytes=len(child.stdout), stdout_sha256=sha(child.stdout),
            stderr_bytes=len(child.stderr), stderr_sha256=sha(child.stderr))))
        need(child.returncode == 0 and not child.stderr, "actual production source-only entrypoint")
        check = json.loads(read(OUTPUT / "controller-input-check/report.json")[0])
        need(check["status"] == "PASS_COMPLETE_JOINT_CONTROLLER_INPUTS_SOURCE_ONLY"
             and check["all_inputs_unchanged"] is True and check["check_inputs_only"] is True
             and check["native_application_executed"] is False and check["actual_Torch_import_executed"] is False
             and check["F64_qualified"] is False and check["full_original35_qualified"] is False,
             "whole complete production source-only admission")
        for name, fact in inputs.items():
            raw, ident = read(repository / name)
            need(sha(raw) == fact["sha256"] and ident == identities[name], "all inputs unchanged after production check")
        result["complete_consumer_closure"] = closure
        result["original_controller_check"] = check
        save(OUTPUT / "git-index.stdout", index.stdout)
        save(OUTPUT / "git-index.stderr", index.stderr)
        result.update(status="PASS_FINAL_JOINT_CONTROLLER_AND_SOURCE_CLOSURE_ONLY",
            original_sha256=data["original"]["sha256"], actual_sha256=data["actual"]["sha256"],
            inverse_edits=len(data["inverse_edits"]), unchanged_definitions=unchanged,
            all_original_constants_imports_and_cli_unchanged=True,
            whole_predecessor_inverse=True, fixed_source_inputs=inputs,
            fixed_source_count=len(inputs), complete_source_bytes=sum(row["bytes"] for row in inputs.values()),
            all_source_bytes_modes_and_git_blobs_unchanged=True)
    except BaseException:
        result["error"] = traceback.format_exc()
    save(OUTPUT / "report.json", encoded(result))
    print(json.dumps({key: result.get(key) for key in ("status", "fixed_source_count", "inverse_edits", "error")}), flush=True)
    return 0 if result["status"].startswith("PASS_") else 1

if __name__ == "__main__":
    raise SystemExit(main())
