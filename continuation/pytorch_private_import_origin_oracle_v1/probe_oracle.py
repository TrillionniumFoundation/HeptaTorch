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

ORIGIN_CONTRACT = {
    "schema": "heptatorch.frozen-pytorch.private-import-origins.v1",
    "source_commit": "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
    "source_files": {
        "torch": {
            "relative": "torch/__init__.py",
            "identity": {
                "blob_sha": "c2b2908922116f997b7dfeb92f0fdd8e18bf1a6d",
                "bytes": 133486,
                "sha256": "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"
            }
        },
        "torch._classes": {
            "relative": "torch/_classes.py",
            "identity": {
                "blob_sha": "a811c7c30be612bf0a89e5c8a5473e9d54d02ba3",
                "bytes": 1786,
                "sha256": "0db3dc302e28fd085065ea2883ce33fa4af406b9fd1439f2a431f053e9a764b9"
            }
        },
        "torch._ops": {
            "relative": "torch/_ops.py",
            "identity": {
                "blob_sha": "481846f08673facc383ec003294d8cfc40c428c9",
                "bytes": 67363,
                "sha256": "55e4d9a86949d4960649283a43d2a09e20340f7d5fd8e83621646be5806cd72a"
            }
        }
    },
    "synthetic_namespaces": {
        "torch.classes": {
            "owner": "torch._classes",
            "class_name": "_Classes",
            "export_name": "classes",
            "torch_attribute": "classes",
            "sentinel": "_classes.py"
        },
        "torch.ops": {
            "owner": "torch._ops",
            "class_name": "_Ops",
            "export_name": "ops",
            "torch_attribute": "ops",
            "sentinel": "_ops.py"
        }
    }
}

def imported_origins(torch, environment, result):
    need(ORIGIN_CONTRACT["source_commit"] == torch.version.git_version,
         "origin contract uses the exact frozen source commit")
    site = environment / "lib/python3.12/site-packages"
    owner_files = {}
    for name, descriptor in ORIGIN_CONTRACT["source_files"].items():
        owner = sys.modules[name]
        expected = site / descriptor["relative"]
        need(Path(vars(owner)["__file__"]).resolve() == expected,
             "frozen namespace owner is an exact private installed module: " + name)
        _, fact = whole(expected, 1 << 20)
        need({key: fact[key] for key in ("blob_sha", "bytes", "sha256")} == descriptor["identity"],
             "whole installed namespace owner matches frozen upstream bytes: " + name)
        owner_files[name] = fact
    result["import_origin_contract"] = ORIGIN_CONTRACT
    result["import_origin_owner_files"] = owner_files
    imported = {}
    synthetic = {}
    result["imported_torch_modules"] = imported
    result["synthetic_torch_modules"] = synthetic
    result["import_origin_scan_complete"] = False
    for name, module in sorted(sys.modules.items()):
        if name != "torch" and not name.startswith("torch."):
            continue
        spec = ORIGIN_CONTRACT["synthetic_namespaces"].get(name)
        if spec is not None:
            result["last_imported_module"] = dict(name=name, kind="frozen-synthetic-namespace")
            owner = sys.modules[spec["owner"]]
            cls = vars(owner)[spec["class_name"]]
            need(module is vars(torch)[spec["torch_attribute"]]
                 and module is vars(owner)[spec["export_name"]],
                 "the registered namespace is the original exported object: " + name)
            need(type(module) is cls and cls.__module__ == spec["owner"],
                 "the registered namespace has the exact frozen owner class: " + name)
            instance = vars(module)
            need(vars(cls)["__file__"] == spec["sentinel"] and "__file__" not in instance,
                 "the frozen namespace filename is its class sentinel: " + name)
            need(instance.get("__name__") == name
                 and instance.get("__spec__") is None
                 and instance.get("__loader__") is None
                 and instance.get("__package__") is None
                 and "__path__" not in instance,
                 "the namespace has no physical import-loader origin: " + name)
            synthetic[name] = dict(owner=spec["owner"], class_name=spec["class_name"],
                                   export_name=spec["export_name"],
                                   torch_attribute=spec["torch_attribute"],
                                   sentinel=spec["sentinel"], owner_file=owner_files[spec["owner"]],
                                   exact_registered_object=True, exact_owner_class=True,
                                   class_filename_sentinel=True, no_physical_loader_origin=True)
            continue
        location = getattr(module, "__file__", None)
        if location:
            resolved = Path(location).resolve()
            result["last_imported_module"] = dict(name=name, kind="physical-file",
                                                 location=str(location), resolved=str(resolved))
            need(resolved.is_relative_to(environment),
                 "all imported Torch files installed privately: " + name)
            imported[name] = str(resolved)
    need(set(synthetic) == set(ORIGIN_CONTRACT["synthetic_namespaces"]),
         "both exact frozen namespaces were independently inspected")
    result["import_origin_scan_complete"] = True
    return imported, synthetic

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
        result.update(version=version, torch_config=config, parallel_config=parallel)
        imported, synthetic = imported_origins(torch, environment, result)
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
