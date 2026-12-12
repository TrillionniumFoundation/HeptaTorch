"""Verify retained reference streams and three official-wheel member anchors."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def check(directory, report, process):
    need(report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["cpu_capability"] == "AVX2", "fixed CPU Torch backend")
    raw = (ROOT / "compatibility/pytorch-official-wheel-members.json").read_bytes()
    need(sha(raw) == "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0",
         "fixed official wheel member inventory")
    official = json.loads(raw)["members"]
    before = report["package_files_before"]
    need(before == report["package_files_after"] and len(before) == 3,
         "three loaded package files stable across the actual reference")
    seen = set()
    for path, identity in before.items():
        relative = "torch/" + path.split("/torch/", 1)[1]
        seen.add(relative)
        need(identity["sha256"] == official[relative]["sha256"]
             and identity["bytes"] == official[relative]["bytes"],
             "loaded core file equals the pinned official wheel member")
    need(seen == {"torch/__init__.py", "torch/_C.cpython-312-x86_64-linux-gnu.so",
                  "torch/lib/libtorch_cpu.so"}, "exact three-member identity scope")
    need(process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"],
         "actual reference exit and stream EOFs")
    for name in ("stdout", "stderr"):
        stream = (directory / ("process." + name)).read_bytes()
        need(sha(stream) == process[name + "_sha256"] and len(stream) == process[name + "_bytes"],
             "original reference process stream")
    need(process["stderr_bytes"] == 0, "reference has clean stderr")
    for name in ("maps-before.txt", "maps-after.txt"):
        maps = (directory / name).read_text()
        need("/torch/lib/libtorch_cpu.so" in maps, "retained actual CPU library mappings")
