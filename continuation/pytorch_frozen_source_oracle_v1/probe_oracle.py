#!/usr/bin/env python3
"""Read an independently installed exact-commit CPU build; no HIA qualification."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import stat
import sys
import traceback

def need(value, message):
    if not value:
        raise ValueError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode()

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                    usedforsecurity=False).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def fields(st):
    return {name: getattr(st, name) for name in (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
        "st_size", "st_mtime_ns", "st_ctime_ns")}

def whole(path, limit):
    path = Path(path)
    before = fields(path.lstat())
    need(stat.S_ISREG(before["st_mode"]) and before["st_nlink"] == 1,
         "one complete regular input file")
    need(0 <= before["st_size"] <= limit, "fixed complete input bound")
    raw = path.read_bytes()
    after = fields(path.lstat())
    need(before == after and len(raw) == before["st_size"], "stable complete input")
    return raw, dict(path=str(path), **identity(raw), stat=after)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True)
    parser.add_argument("--request-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output)
    need(not output.exists(), "fresh identity report")
    result = dict(schema="heptatorch.frozen-pytorch-source.identity.v1",
                  status="FAIL_EXACT_FROZEN_CPU_IDENTITY",
                  actual_Torch_executed=False, actual_HIA=False,
                  native_numeric_qualification=False, full_PyTorch_qualification=False)
    exit_code = 1
    try:
        raw, request_fact = whole(args.request, 1 << 20)
        need(identity(raw)["sha256"] == args.request_sha256, "complete request SHA256")
        request = json.loads(raw)
        need(request["schema"] == "heptatorch.frozen-pytorch-source.identity-request.v1",
             "fixed identity request")
        need(sys.version_info[:2] == (3, 12) and platform.machine() == "x86_64"
             and sys.platform == "linux", "CPython3.12 Linux x86_64")
        environment = Path(request["environment"]).absolute()
        need(Path(sys.prefix).absolute() == environment
             and Path(sys.executable).absolute() == environment / "bin/python",
             "exact fresh installed environment")
        need(Path.cwd().resolve() == Path(request["cwd"]).resolve(), "outside-source import directory")
        source = Path(request["source"]).resolve()
        need(not Path.cwd().resolve().is_relative_to(source), "probe outside checkout")
        for entry in sys.path:
            if entry:
                need(not Path(entry).resolve().is_relative_to(source), "no source checkout import")
        result["request"] = request_fact
        result["actual_Torch_executed"] = None
        import torch
        result["actual_Torch_executed"] = True
        origin = Path(torch.__file__).resolve()
        extension = Path(torch._C.__file__).resolve()
        need(origin.is_relative_to(environment) and extension.is_relative_to(environment),
             "Torch and compiled extension come from installed wheel")
        version = dict(version=str(torch.__version__),
                       git_version=torch.version.git_version,
                       cuda=torch.version.cuda, hip=torch.version.hip,
                       rocm=getattr(torch.version, "rocm", None),
                       xpu=getattr(torch.version, "xpu", None),
                       debug=bool(torch.version.debug))
        need(version["git_version"] == request["source_commit"], "exact frozen upstream Git commit")
        need(version["version"] == request["build_version"], "explicit distinct source-build version")
        need(all(version[key] is None for key in ("cuda", "hip", "rocm", "xpu")),
             "all four accelerator version fields are None")
        need(version["debug"] is False, "Release build")
        need(torch.backends.cuda.is_built() is False, "CUDA backend was not built")
        need(torch.cuda.is_available() is False, "no CUDA execution authority")
        config = torch.__config__.show()
        parallel = torch.__config__.parallel_info()
        imported = {}
        for name, module in sorted(sys.modules.items()):
            if name == "torch" or name.startswith("torch."):
                location = getattr(module, "__file__", None)
                if location:
                    resolved = Path(location).resolve()
                    need(resolved.is_relative_to(environment), "all imported Torch files installed privately")
                    imported[name] = str(resolved)
        distributions = sorted(
            ({"name": dist.metadata["Name"], "version": dist.version}
             for dist in importlib.metadata.distributions()),
            key=lambda item: (item["name"].lower(), item["version"]))
        files = {}
        for name, path in (("torch_init", origin), ("torch_extension", extension),
                           ("torch_version", Path(torch.version.__file__).resolve())):
            _, files[name] = whole(path, 2 << 30)
        result.update(status="PASS_EXACT_FROZEN_COMMIT_CPU_IDENTITY_ONLY",
                      version=version, files=files, imported_torch_modules=imported,
                      torch_config=config, parallel_config=parallel,
                      installed_distributions=distributions,
                      python=dict(executable=sys.executable, prefix=sys.prefix,
                                  base_prefix=sys.base_prefix, version=sys.version,
                                  implementation=platform.python_implementation(),
                                  sys_path=list(sys.path)),
                      process=dict(pid=os.getpid(), ppid=os.getppid(),
                                   cwd=str(Path.cwd().resolve())),
                      source_commit_matches_upstream=True,
                      original_official_wheel_replaced=False)
        exit_code = 0
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc())
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as handle:
        handle.write(encode(result))
    print(json.dumps(dict(status=result["status"],
                          actual_Torch_executed=result["actual_Torch_executed"],
                          report=identity(encode(result))), sort_keys=True))
    return exit_code

if __name__ == "__main__":
    raise SystemExit(main())
