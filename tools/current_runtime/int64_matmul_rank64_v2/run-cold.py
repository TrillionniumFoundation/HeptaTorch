#!/usr/bin/env python3
"""Run one explicit new Int64 source and two cold builds under the original supervisor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
def need(v, m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def save(p, j):
    with p.open("x") as f: f.write(json.dumps(j, sort_keys=True, indent=2) + "\n")

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for k in ("project", "parent", "toolchain", "output"): p.add_argument("--" + k, type=Path, required=True)
    p.add_argument("--expected-source-sha256", required=True)
    p.add_argument("--expected-source-bytes", type=int, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "actual isolated cold controller")
    source_index = json.loads((HERE / "source-index.json").read_bytes())
    for name, expected in source_index["files"].items():
        need(pin((HERE / name).read_bytes()) == expected, "complete immutable source " + name)
    need(pin(a.parent.read_bytes()) == dict(bytes=9476461, sha256="7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252"), "whole latest2846 parent")
    deps = json.loads((HERE / "build-dependencies.json").read_bytes())
    for name, expected in deps["project_inputs"].items(): need(pin((a.project / name).read_bytes()) == expected, "whole fixed project input")
    for name, filename in (("compiler", "stack-module-compiler"), ("linker_image16", "stack-linker-session")):
        need(pin((a.toolchain / filename).read_bytes()) == deps[name], "whole original native tool")
    supervisor = HERE / "process.py"
    need(pin(supervisor.read_bytes()) == dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"), "whole original supervisor")
    spec = importlib.util.spec_from_file_location("int64mm_cold_process", supervisor)
    process = importlib.util.module_from_spec(spec); spec.loader.exec_module(process)
    a.output.mkdir(parents=True, exist_ok=False)
    outer = a.output / "actual-cold"; outer.mkdir(); (outer / "process").mkdir()
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "build.py"), "--project", str(a.project),
            "--parent", str(a.parent), "--compiler", str(a.toolchain / "stack-module-compiler"),
            "--linker-image16", str(a.toolchain / "stack-linker-session"), "--output", str(a.output / "paired-v1"), "--timeout", "1800"]
    save(outer / "request.json", dict(argv=argv, controller=pin(Path(__file__).read_bytes()), supervisor=pin(supervisor.read_bytes()),
        source_index=pin((HERE / "source-index.json").read_bytes()), intended_source_sha256=a.expected_source_sha256,
        prior_runtime_qualifications_transferred=False))
    receipt = process.execute(argv, outer / "process", 3000, cwd=a.output, mirror_stderr=True)
    save(outer / "receipt.json", receipt)
    need(receipt.get("started") is True and receipt.get("exit_code") == 0 and receipt.get("stdout_EOF") is True
         and receipt.get("stderr_EOF") is True and receipt.get("stderr_bytes") == 0 and receipt.get("forced_cleanup") is False
         and not any(receipt.get(k) for k in ("timed_out", "execution_error", "cleanup_errors", "terminated_process_groups", "running_descendants_after_cleanup")),
         "actual complete two cold build terminal")
    raw = (a.output / "paired-v1/report.json").read_bytes(); j = json.loads(raw)
    need(j["status"] == "PASS_TYPED_MATMUL2856_PAIRED_COLD_BUILD_ONLY" and j["functions"] == 2856
         and j["source"] == dict(bytes=a.expected_source_bytes, sha256=a.expected_source_sha256)
         and j["complete_products_identical"] and j["complete_parent_inverse"] and j["all_inputs_unchanged"], "all original paired build predicates")
    result = dict(status="PASS_INT64MM2856_ACTUAL_TWO_COLD_BUILDS", source=j["source"], functions=2856,
        native_sha256=j["native_sha256"], units=j["builds"]["native-first"]["units"], products=j["paired_artifacts"],
        paired_report=pin(raw), actual_receipt=receipt, numerical_qualification=False, full_pytorch_rewrite_complete=False)
    save(outer / "summary.json", result)
    print(json.dumps({k:v for k,v in result.items() if k != "actual_receipt"}), flush=True)

if __name__ == "__main__": main()
