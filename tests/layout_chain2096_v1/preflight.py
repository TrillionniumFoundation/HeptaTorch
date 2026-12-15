#!/usr/bin/env python3
"""Verify the complete sparse-checkout inputs before the 2096 CI bootstrap."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = (
    "validation/owned-module-package.sha256",
    "validation/owned-session-package.sha256",
    "validation/stack-budget-package.sha256",
    "tools/current_runtime/entropy_linker/source-pins.sha256",
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def check():
    archive = load(ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py", "chain2096_archive_preflight")
    inputs = archive.WholeInputs()
    inputs.read(Path(__file__).resolve())
    inputs.read(ROOT / ".github/workflows/hia-layout-chain2096.yml")
    inputs.read(ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py")
    for name in ("tests/layout_extensions_v1/cold_pair.py", "tests/layout_extensions_v1/final.py",
                 "tests/layout_extensions_v1/oracle.py", "tests/layout_chain2096_v1/final.py",
                 "tools/strict_private_reference_v1/dependencies.py"):
        inputs.read(ROOT / name)
    packages = {}
    for relative in PACKAGES:
        entries = []
        for line in inputs.read(ROOT / relative).decode().splitlines():
            if line and not line.startswith("#"):
                expected, name = line.split("  ", 1)
                inputs.read(ROOT / name, dict(sha256=expected))
                entries.append(name)
        packages[relative] = entries
    modules = inputs.json(ROOT / "validation/native-modules.json")
    need(modules["status"] == "PASS", "fixed module authoring admission")
    for name, digest in modules["packaged_tools_sha256"].items():
        inputs.read(ROOT / name, dict(sha256=digest))
    lock = inputs.json(ROOT / "tools/current_runtime/typed_chain2077_recovery_v1/upstream-source-lock.json")
    need(lock["commit"] == "89917308c0df1b0de215e500de9d4cfbadfd5d58"
         and lock["qualification_transferred"] is False, "exact source-only recovery lock")
    for row in lock["files"]:
        inputs.read(ROOT / row["path"], {k: row[k] for k in ("bytes", "sha256", "git_blob_sha1")})
    for name in ("tools/current_runtime/rankn_i64_dim_reduce_v1/evidence/primary-sources.json",
                 "tools/current_runtime/rankn_i64_multi_reduce_v1/evidence/primary-sources.json"):
        inputs.json(ROOT / name)
    archive.verify_upstream(ROOT, inputs)
    rows, proof, binding = archive.read_reference(ROOT, inputs)
    need(len(rows) == 30 and binding["fresh_Torch_execution"] is False,
         "complete historical reference with honest execution scope")
    replay = load(ROOT / "tests/typed_chain2077_recovery_v1/replay_current.py", "chain2096_replay_preflight")
    inputs.read(ROOT / "tests/typed_chain2077_recovery_v1/replay_current.py")
    inputs.read(ROOT / "tests/typed_chain2077_recovery_v1/run.py", dict(sha256=replay.RUN_SHA))
    inputs.read(ROOT / "tests/typed_chain2077_recovery_v1/archive_reference.py", dict(sha256=replay.ARCHIVE_SHA))
    replay.derive(ROOT / archive.PACKAGE / "native/replay.py", inputs)
    oracle = load(ROOT / "tests/rankn_expand_v1/reference.py", "chain2096_oracle_api_preflight")
    for name in ("need", "file_identity", "installed_members"):
        need(callable(getattr(oracle, name)), "actual oracle custody API: " + name)
    return dict(schema="heptatorch.layout-chain2096.sparse-input-preflight.v1",
        status="PASS_COMPLETE_CHECKOUT_INPUTS_AND_HISTORICAL_REFERENCE",
        packages=packages, recovered_source_files=len(lock["files"]), historical_reference_rows=len(rows),
        historical_reference_proof=proof, historical_reference_binding=binding,
        complete_current_inputs=inputs.recheck(), native_executed=False,
        fresh_Torch_execution=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(not args.output.exists(), "new preflight receipt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = check()
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_LAYOUT_CHAIN2096_PREFLIGHT",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "recovered_source_files", "historical_reference_rows",
                     "native_executed", "fresh_Torch_execution")}, sort_keys=True))


if __name__ == "__main__":
    main()
