#!/usr/bin/env python3
"""Execute only the new retained-record comparison, with a complete source contract."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("official-payload", "production-root", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--source-only", action="store_true")
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    out = args.output.absolute()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    started = time.monotonic()
    state = dict(schema="heptatorch.select60003.corrected2364-retained-comparison-entry.v1",
                 strict_comparison_started=False, strict_comparison=None,
                 original_native_rerun=False, original_pure_rerun=False, original_Torch_rerun=False,
                 native_executed=False, Torch_executed=False, compiler_executed=False)
    try:
        lock_raw = (HERE / "reader-source-lock.json").read_bytes()
        assert sha(lock_raw) == args.source_lock_sha256, "explicit whole new reader source lock"
        lock = json.loads(lock_raw)
        assert lock["schema"] == "heptatorch.select60003.corrected2364-reader-sources.v1"
        raw_support = (HERE / "support.py").read_bytes()
        assert sha(raw_support) == "411b38807ded0ba90230a6db9f6f162f6c3da2d232ad921053a44f1e2a0a45b2"
        support = module(HERE / "support.py", "new_reader_source_io")
        inputs = support.Inputs()
        inputs.read(HERE / "reader-source-lock.json")
        for name, expected in lock["files"].items():
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            inputs.read(HERE / name, expected)
        old = inputs.read(HERE / "template/compare_reference.py").decode()
        new = inputs.read(HERE / "compare_reference.py").decode()
        assert old[old.index("def main():"):] == new[new.index("def main():"):], "whole original comparison entry is byte identical"
        for name in ("cases.py", "numeric.py", "public_arguments.py", "support.py"):
            assert inputs.read(HERE / name) == inputs.read(HERE / "template" / name), "unchanged comparison dependency"
        import ast
        for name in lock["files"]:
            if name.endswith(".py"):
                ast.parse(inputs.read(HERE / name), filename=name)
        inputs.recheck()
        source = dict(status="PASS_COMPLETE_NEW_READER_SOURCE_CONTRACT",
                      source_lock_sha256=args.source_lock_sha256,
                      original_main_bytes=len(old[old.index("def main():"):].encode()),
                      original_main_sha256=sha(old[old.index("def main():"):].encode()),
                      original_main_byte_identical=True, unchanged_comparison_dependencies=True,
                      files=len(lock["files"]), inputs=inputs.rows)
        save(out / "source-admission.json", source)
        if args.source_only:
            state.update(status="PASS_SOURCE_ONLY_NO_COMPARISON", source_contract=source["source_lock_sha256"])
        else:
            official = args.official_payload.resolve(strict=True)
            production = args.production_root.resolve(strict=True)
            comparison = module(HERE / "compare_reference.py", "new_retained_strict_comparison")
            original_argv = sys.argv
            sys.argv = [str(HERE / "compare_reference.py"),
                "--repository", str(official / "reference-repository"),
                "--reference-capture", str(official / "capture"),
                "--production-root", str(production),
                "--reference-source-lock-sha256", "548425844752a4a2e5d35431041da62b14e313efe4c6bbc39c02959d5ebf4c3c",
                "--output", str(out / "comparison.json")]
            state["strict_comparison_started"] = True
            try:
                comparison.main()
            finally:
                sys.argv = original_argv
                if hasattr(comparison, "REFERENCE_BINDING"):
                    save(out / "historical-reference-input-binding.json", comparison.REFERENCE_BINDING)
            result_raw = (out / "comparison.json").read_bytes()
            result = json.loads(result_raw)
            assert result["status"] == "PASS_FINITE_STRICT17_NUMERIC_PUBLIC_REFERENCE_COMPARISON"
            assert result["Version_exceptions"] == result["numeric_tolerance"] == 0
            assert result["byte_normalization"] is False and result["differences"] == []
            state.update(status="PASS_CORRECTED2364_SELECT144_AGAINST_ORIGINAL_OFFICIAL144",
                         strict_comparison=dict(bytes=len(result_raw), sha256=sha(result_raw)),
                         historical_reference_not_recaptured=True)
        inputs.recheck()
        state["elapsed_seconds"] = time.monotonic() - started
        save(out / "entry-report.json", state)
        print(json.dumps({k: state[k] for k in ("status", "strict_comparison_started", "native_executed", "Torch_executed")}, sort_keys=True), flush=True)
    except BaseException:
        state.update(status="FAIL_NEW_READER", elapsed_seconds=time.monotonic() - started,
                     traceback=traceback.format_exc())
        save(out / "entry-failure.json", state)
        raise

if __name__ == "__main__":
    main()
