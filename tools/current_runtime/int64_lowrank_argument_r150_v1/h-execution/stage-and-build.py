#!/usr/bin/env python3
"""Stage the complete fixed portable package and execute its unchanged builder."""
import base64, gzip, hashlib, importlib.util, json, os, stat, sys, traceback
from pathlib import Path

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, name) == getattr(after, name)
         for name in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete input: " + str(path))
    return raw

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "complete staged input: " + str(path))

def save(path, value):
    write(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated checked execution")
    config = json.loads(sys.argv[1])
    packed = base64.b64decode(sys.stdin.buffer.read().strip(), validate=True)
    need(pin(packed) == config["transport"], "complete fixed transport")
    payload_raw = gzip.decompress(packed)
    need(pin(payload_raw) == config["payload"], "complete decoded input package")
    payload = json.loads(payload_raw)
    need(payload["source_commit"] == config["source_commit"] and len(payload["files"]) == 25,
         "complete remote-frozen source set")
    old = read(config["base_gzip_path"])
    need(pin(old) == config["base_gzip"], "whole fixed base archive")
    base = base64.b64encode(old) + b"\n"
    need(pin(base) == config["files"]["base-aggregate.hepta.gz.b64"], "complete base64 reconstruction")
    need(set(payload["files"]) | {"base-aggregate.hepta.gz.b64"} == set(config["files"]),
         "all 26 fixed package inputs")
    for name, content in payload["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts and str(relative) == name,
             "normalized fixed package member")
        need(pin(content.encode()) == config["files"][name], "complete package member: " + name)
    for name, row in config["tools"].items():
        need(pin(read(row["path"])) == row["identity"], "complete fixed native tool: " + name)
    root = Path(config["root"])
    os.umask(0o022)
    root.mkdir(parents=True, exist_ok=False)
    result = {"schema": "heptatorch.fixed-host-portable-paired.r150.v1", "status": "FAIL_PRESERVED",
              "source_commit": config["source_commit"], "root": str(root),
              "native_application_executed": False, "Torch_executed": False,
              "numerical_qualification_transferred": False, "full_pytorch_rewrite_complete": False}
    try:
        inputs = root / "inputs"
        inputs.mkdir()
        for name, content in payload["files"].items():
            write(inputs / name, content.encode())
        write(inputs / "base-aggregate.hepta.gz.b64", base)
        write(root / "transport/input-package.json.gz", packed)
        save(root / "config.json", config)
        staged = {name: pin(read(inputs / name)) for name in config["files"]}
        need(staged == config["files"], "all complete staged inputs")
        save(root / "staging.json", {"status": "PASS_COMPLETE_FIXED_INPUT_STAGING",
             "files": staged, "source_commit": config["source_commit"],
             "base_gzip": config["base_gzip"], "transport": pin(packed), "payload": pin(payload_raw)})
        spec = importlib.util.spec_from_file_location("original_fixed_process", inputs / "native/process.py")
        process = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(process)
        logs = root / "execution"
        logs.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(inputs / "portable.py"),
                "--compiler", config["tools"]["compiler"]["path"],
                "--linker", config["tools"]["linker"]["path"], "--output", str(root / "paired")]
        save(logs / "request.json", {"argv": argv, "cwd": str(root), "timeout_seconds": 6300})
        terminal = process.execute(argv, logs, 6300, cwd=root, mirror_stderr=True)
        save(logs / "terminal.json", terminal)
        result["terminal"] = terminal
        for channel in ("stdout", "stderr"):
            need(pin(read(logs / ("runner." + channel))) ==
                 {"bytes": terminal[channel + "_bytes"], "sha256": terminal[channel + "_sha256"]},
                 "complete outer process stream: " + channel)
        need(terminal["started"] and terminal["exit_code"] == 0 and terminal["stdout_EOF"] and
             terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and not any(terminal.get(key)
             for key in ("timed_out", "execution_error", "forced_cleanup", "cleanup_errors",
                         "terminated_process_groups", "running_descendants_after_cleanup")),
             "original complete outer process terminal")
        report_raw = read(root / "paired/report.json")
        report = json.loads(report_raw)
        need(report["status"] == "PASS_PORTABLE_SOURCE_AND_PAIRED_NATIVE_BUILD" and
             report["source"] == config["source"] and report["native"] == config["native"] and
             report["functions"] == 3397 and report["units"] == 29 and report["products_per_build"] == 94,
             "complete fixed source and paired native identity")
        need(report["all_inputs_unchanged"] and report["original_native_block_unmodified"] and
             report["original_native_product_mode_process_and_reread_predicates_preserved"],
             "all original portable native predicates")
        need({name: pin(read(inputs / name)) for name in config["files"]} == staged,
             "all 26 staged inputs unchanged")
        need(pin(read(config["base_gzip_path"])) == config["base_gzip"], "fixed base archive unchanged")
        for name, row in config["tools"].items():
            need(pin(read(row["path"])) == row["identity"], "fixed tool unchanged: " + name)
        result.update(status="PASS_FIXED_HOST_PORTABLE_PAIRED_NATIVE_BUILD", source=report["source"],
                      native=report["native"], functions=3397, units=29, products_per_build=94,
                      portable_report=pin(report_raw), all_inputs_unchanged=True,
                      original_full_controller_source_prefix_executed=False)
    except BaseException:
        result["error"] = traceback.format_exc()
    save(root / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "source", "native", "units", "products_per_build", "error")
                      if key in result}, sort_keys=True), flush=True)
    return int(result["status"] != "PASS_FIXED_HOST_PORTABLE_PAIRED_NATIVE_BUILD")

if __name__ == "__main__":
    raise SystemExit(main())
