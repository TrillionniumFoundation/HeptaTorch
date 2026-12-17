import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

INDEX = Path("/tmp/heptatorch-full35-generator-tool-c10d-v1-sources-v2.json")
ROOT = Path("/tmp/heptatorch-full35-generator-tool-c10d-v1")
EXPECTED_INDEX = "d6174a9bfdf7227939190c825a067551579dfa52f6e667d1c241febbc646478c"

def ident(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    assert path.read_bytes() == raw

def loaded(path, role):
    spec = importlib.util.spec_from_file_location(role, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

raw = INDEX.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED_INDEX
value = json.loads(raw)
assert value["schema"] == "heptatorch.full35-generator-tools.remote-source-stage.v1"
assert not ROOT.exists()
ROOT.mkdir(mode=0o700)
result = dict(schema="heptatorch.full35-generator-tools.remote-actual-execution.v1",
              status="FAIL", interpreter=sys.version, executable=sys.executable,
              source_index=ident(raw), application_executed=False, torch_executed=False)
try:
    (ROOT / "source-index.json").write_bytes(raw)
    repo = ROOT / "repository"
    rows = {}
    for name, entry in value["files"].items():
        relative = Path(name)
        assert not relative.is_absolute() and ".." not in relative.parts and str(relative) == name
        if "remote_source" in entry:
            path = Path(entry["remote_source"])
            before = path.stat()
            assert path.resolve(strict=True) == path and before.st_nlink == 1 and stat.S_ISREG(before.st_mode)
            data = path.read_bytes()
            after = path.stat()
            assert before == after
        elif entry["encoding"] == "base64":
            data = base64.b64decode(entry["content"], validate=True)
        else:
            data = entry["content"].encode("utf-8")
        if "bytes" in entry:
            assert len(data) == entry["bytes"]
        if "git_blob_sha" in entry:
            assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == entry["git_blob_sha"]
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(data)
        target.chmod(0o400)
        assert target.read_bytes() == data
        if name.endswith(".py"):
            compile(data, str(target), "exec", dont_inherit=True, optimize=0)
        rows[name] = dict(**ident(data), mode=0o400, original_git_blob=entry.get("git_blob_sha"))
    save(ROOT / "complete-source-preparation.json",
         dict(status="PASS_ALL_FIXED_SOURCE_BYTES_AND_PYTHON_SYNTAX",
              files=rows, source_ref=value["source_ref"], native_execution_during_preparation=False))
    path = repo / "tools/current_runtime/generator131_full35_tools_v1/build.py"
    runner = loaded(path, "root_full35_tool_build")
    built = runner.build(repo, ROOT / "build-v1")
    result["native_build"] = {k: built.get(k) for k in ("status", "actual_native_processes", "error")}
    assert built["status"] == "PASS_SIX_NATIVE_TOOL_BUILD_PROCESSES_ONLY", built.get("error")
    reader = loaded(path.with_name("common.py"), "root_full35_tool_readback")
    build_raw = (ROOT / "build-v1/build.json").read_bytes()
    readback = reader.readback(ROOT / "build-v1", hashlib.sha256(build_raw).hexdigest())
    save(ROOT / "complete-readback-v1.json", readback)
    result.update(status="PASS_SEPARATE_TOOL_BUILD_AND_COMPLETE_READBACK",
                  readback={k: readback[k] for k in ("status", "actual_native_processes",
                      "original_result_files", "original_result_bytes", "complete_reads")},
                  build=ident(build_raw), complete_readback=ident((ROOT / "complete-readback-v1.json").read_bytes()))
except BaseException:
    result["error"] = traceback.format_exc()
finally:
    save(ROOT / "actual-execution.json", result)
    print(json.dumps(result, sort_keys=True))
raise SystemExit(0 if result["status"] == "PASS_SEPARATE_TOOL_BUILD_AND_COMPLETE_READBACK" else 1)
