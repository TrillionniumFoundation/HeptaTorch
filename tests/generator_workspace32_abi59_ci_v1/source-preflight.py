#!/usr/bin/env python3
"""Run all complete source inverses before any native bootstrap or ABI execution."""
import argparse
import json
from pathlib import Path
import sys
import traceback


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "support", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    repository, support = args.repository.resolve(strict=True), args.support.resolve(strict=True)
    package = repository / "tests/generator_workspace32_abi59_ci_v1"
    sys.path.insert(0, str(package))
    import support as S
    import ci
    import stage
    assert sys.path.pop(0) == str(package)
    S.flags()
    sys.addaudithook(S.pure_audit)
    output = args.output.absolute()
    S.need(not output.exists(), "fresh complete source preflight")
    output.mkdir(parents=True)
    inputs = S.Inputs()
    result = dict(schema="heptatorch.workspace32.original59.source-preflight.v1",
        status="FAIL_SOURCE_PREFLIGHT", error=None, native_executed=False,
        ABI59_qualified=False, original131_qualified=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        inputs.bind(Path(__file__).resolve())
        pair = ci.inspect_own_sources(repository, inputs)
        with S.fixture_modules(support, inputs) as modules:
            fixture = modules["current_runtime_generator_fixtures"]
            original = fixture.restore_qualifier740(support, output / "original740", inputs)
            original_proof = fixture.verify_qualifier740(original, inputs)
        files, changes, modes = stage.derive(original, inputs)
        for name, raw in files.items():
            if name.endswith(".py"):
                compile(raw, name, "exec", dont_inherit=True, optimize=0)
        S.need(len(files) == 8, "all original execution and raw-reader dependencies")
        result.update(status="PASS_COMPLETE_PYTHON_AST_AND_ORIGINAL_BYTE_INVERSES",
            pair=pair, original_qualifier=original_proof, changes=changes,
            derived_files={name: dict(S.pin(raw), mode=modes[name]) for name, raw in files.items()})
        inputs.finish()
        code = 0
    except BaseException:
        result["error"] = traceback.format_exc()
    result["inputs"] = dict(inputs.rows)
    S.save(output / "report.json", result)
    print(json.dumps({key: result[key] for key in
        ("status", "native_executed", "ABI59_qualified", "original131_qualified")}, sort_keys=True))
    if result["error"]:
        print(result["error"], file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
