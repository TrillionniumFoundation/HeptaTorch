#!/usr/bin/env python3
"""Bind the actual official CPU Torch installation used by both layout references."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import urllib.parse

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("wheel", "install-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
        parser.error("use isolated Python -I -B without optimization")
    path = ROOT / "tests/rankn_expand_v1/reference.py"
    spec = importlib.util.spec_from_file_location("layout_oracle_custody", path)
    custody = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    need = custody.need
    lock = json.loads((ROOT / "compatibility/pytorch-oracle-lock.json").read_bytes())["oracle"]
    need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
         and sys.platform == "linux" and platform.machine() == "x86_64", "fixed oracle platform")
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    need(str(torch.__version__) == lock["version"] and torch.version.git_version == lock["git_commit"],
         "actual fixed Torch version and build commit")
    need(all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")),
         "CPU-only Torch reference")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    need(torch.backends.cpu.get_cpu_capability() == "AVX2", "actual fixed AVX2 dispatch")
    wheel = custody.file_identity(args.wheel)
    need(wheel == dict(bytes=209530490, sha256=lock["wheel"]["sha256"]),
         "complete original pinned official CPU wheel")
    anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
    need(custody.file_identity(anchor_path)["sha256"] ==
         "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0",
         "entire immutable official wheel-member anchor")
    anchor = json.loads(anchor_path.read_bytes())
    need(anchor["schema"] == "heptatorch.pinned-pytorch-wheel-members.v1"
         and anchor["wheel"]["sha256"] == wheel["sha256"]
         and anchor["member_count"] == len(anchor["members"]) == 13337,
         "complete pinned wheel-member population")
    installed = custody.installed_members(torch, anchor)
    prefix = Path(sys.prefix).resolve()
    need(Path(installed["root"]).is_relative_to(prefix), "private interpreter owns the oracle installation")
    installation = json.loads(args.install_report.read_bytes())
    rows = [row for row in installation["install"] if row["metadata"]["name"].lower() == "torch"]
    need(len(rows) == 1 and rows[0]["metadata"]["version"] == lock["version"], "actual pip Torch installation")
    download = rows[0]["download_info"]
    need(download["archive_info"]["hashes"]["sha256"] == wheel["sha256"]
         and urllib.parse.unquote(download["url"]) == urllib.parse.unquote(lock["wheel"]["url"]),
         "actual pip installation from the complete pinned official URL")
    maps = Path("/proc/self/maps").read_text()
    need(str(Path(installed["root"]) / "torch/lib/libtorch_cpu.so") in maps,
         "the verified libtorch_cpu is actually mapped")
    report = dict(schema="heptatorch.layout-extensions.oracle-identity.v1",
        status="PASS_PINNED_TORCH_ORACLE_IDENTITY", torch_version=str(torch.__version__),
        torch_git=torch.version.git_version, cpu_capability=torch.backends.cpu.get_cpu_capability(),
        threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
        executable=str(Path(sys.executable).resolve()), interpreter=custody.file_identity(sys.executable),
        prefix=str(prefix), wheel=wheel, installed=installed,
        pip_install_report=custody.file_identity(args.install_report),
        custody_reader=custody.file_identity(path), immutable_installed_members=12567,
        numerical_comparison_executed=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    need(not args.output.exists(), "new oracle identity result")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    args.output.with_suffix(".maps.txt").write_text(maps)
    print(json.dumps({k: v for k, v in report.items() if k != "installed"}, sort_keys=True))


if __name__ == "__main__":
    main()
