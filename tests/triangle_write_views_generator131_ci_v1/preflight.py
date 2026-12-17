#!/usr/bin/env python3
"""Execute full source inverses and syntax checks without substituting a runtime PASS."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
FIXTURES = {
    "validation/current-generator-original26/complete.tar.xz": "30249ad9a07bdf4aa63051199476e82167ad56feecac988137fb381556f48644",
    "validation/current-generator-original26/manifest.json": "0da4084676c8b864a7a0c6cffc1c28d589b3a06efb9550d4f3ff0899226f9ef5",
    "validation/current-generator-candidate/complete.tar.xz": "9fcbeccffeaa4aad12e5662cb35739baf94f880ba54944ceea62b052e1ba47c2",
    "validation/current-generator-candidate/manifest.json": "b1b1c5d41d7cda5976fdeb0d534de738b1177de522f76f7751bffc8b6598cf1e",
    "validation/current-generator131-source/complete.tar.xz": "08a61e25450142adcdcd9741ea298d2bcbfd9063fa195c2d824574217e394e88",
    "validation/current-generator131-source/manifest.json": "e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)



def check_json_source_contract(package, inverse):
    path = HERE / "ci_report.py"
    raw = path.read_bytes()
    checker = types.ModuleType("generator131_complete_json_contract_preflight")
    checker.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), checker.__dict__)
    serialized = json.loads((package / "complete-source-inverses.json").read_bytes())
    expected = checker.json_bytes(inverse)
    need(checker.json_bytes(serialized) == expected, "every complete inverse field survives its actual JSON boundary")
    need(len(inverse["original_inputs"]) == 11
         and all(isinstance(pair, tuple) and len(pair) == 2 for pair in inverse["original_inputs"].values()),
         "all eleven complete source pairs use the declared tuple-to-JSON-array boundary")
    controls = {}
    for name in ("changed-input-sha256", "changed-boolean-to-integer", "extra-proof-field"):
        changed = json.loads(json.dumps(serialized, allow_nan=False))
        if name == "changed-input-sha256":
            key = next(iter(changed["original_inputs"]))
            old = changed["original_inputs"][key][1]
            changed["original_inputs"][key][1] = ("0" if old[0] != "0" else "1") + old[1:]
        elif name == "changed-boolean-to-integer":
            need(changed["original_4035_persistent_frames_preserved"] is True, "original boolean scope claim")
            changed["original_4035_persistent_frames_preserved"] = 1
        else:
            changed["unqualified_extra_field"] = True
        controls[name] = checker.json_bytes(changed) != expected
        need(controls[name], "complete canonical JSON rejects " + name)
    need(path.read_bytes() == raw, "whole final checker source unchanged during source-only admission")
    return dict(producer=dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
        complete_contract_sha256=hashlib.sha256(expected).hexdigest(), complete_original_source_pairs=11,
        actual_serialized_and_regenerated_contracts_equal=True, integrity_controls=controls,
        all_fields_and_primitive_types_preserved=True, native_or_Torch_executed=False)

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--workflow", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated source-only complete preflight")
    repo = args.repository.resolve(strict=True)
    need(not args.output.exists(), "fresh preflight report")
    fixture_inputs = {}
    for relative, expected in FIXTURES.items():
        path = repo / relative
        need(path.is_file() and not path.is_symlink(), "complete fixed source fixture must be checked out: " + relative)
        value = path.read_bytes()
        need(hashlib.sha256(value).hexdigest() == expected, "whole original fixture bytes: " + relative)
        fixture_inputs[str(path)] = dict(bytes=len(value), sha256=expected)
    raw = (HERE / "derive.py").read_bytes()
    module = types.ModuleType("generator131_ci_preflight_derive")
    module.__file__ = str(HERE / "derive.py")
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    generated, inverse = module.derive(repo)
    package = args.output.parent / "preflight-derived-package"
    module.write(repo, package)
    json_source_contract = check_json_source_contract(package, inverse)
    coordinator = types.ModuleType("generator131_ci_preflight_original_outer")
    coordinator.__file__ = str(package / "coordinator.py")
    exec(compile(generated["coordinator.py"], coordinator.__file__, "exec", dont_inherit=True, optimize=0), coordinator.__dict__)
    unused, outer_inverse, pure = coordinator.derive_run(repo)
    files = {}
    for path in sorted(HERE.glob("*.py")):
        value = path.read_bytes()
        compile(ast.parse(value, filename=str(path)), str(path), "exec", dont_inherit=True, optimize=0)
        files[str(path)] = dict(bytes=len(value), sha256=hashlib.sha256(value).hexdigest())
    for name, value in generated.items():
        compile(ast.parse(value, filename=name), name, "exec", dont_inherit=True, optimize=0)
    workflow_raw = args.workflow.read_bytes()
    workflow = json.loads(workflow_raw)
    shells, inline = [], []
    for job in workflow["jobs"].values():
        for step in job["steps"]:
            if "run" not in step:
                continue
            body = step["run"]
            need(not any(line.startswith("+") for line in body.splitlines()), "no residual patch prefix in executable run body")
            result = subprocess.run(["bash", "-n"], input=body.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            need(result.returncode == 0 and not result.stdout and not result.stderr, "entire workflow Bash syntax: " + step["name"])
            shells.append(dict(name=step["name"], bytes=len(body.encode()), sha256=hashlib.sha256(body.encode()).hexdigest()))
            for found in re.finditer(r"python3\.12 -I -S -B - <<'([A-Z_]+)'\n(.*?)^\1$", body, re.S | re.M):
                compile(ast.parse(found.group(2), filename=step["name"]), step["name"], "exec", dont_inherit=True, optimize=0)
                inline.append(step["name"])
    need(shells and workflow["concurrency"]["cancel-in-progress"] is False, "complete explicit single-run workflow without cancelling other work")
    for name in ("stage.py", "ci_report.py", "derive.py"):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE / name), "--help"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        need(result.returncode == 0 and result.stdout and not result.stderr, "actual complete CLI import: " + name)
    report = dict(schema="heptatorch.generator2350.default-ci.preflight.v1",
        status="PASS_COMPLETE_ORIGINAL131_SOURCE_INVERSES_AND_WORKFLOW_PREFLIGHT_ONLY", sources=files,
        generated_python_files=len(generated), original_source_inverses=inverse, outer_source_inverse=outer_inverse,
        complete_fixture_archive_and_manifest_inputs=fixture_inputs,
        complete_JSON_source_inverse_contract=json_source_contract,
        original_entire_pure_block=dict(bytes=len(pure), sha256=hashlib.sha256(pure).hexdigest()),
        workflow=dict(bytes=len(workflow_raw), sha256=hashlib.sha256(workflow_raw).hexdigest()),
        complete_bash_bodies=shells, inline_python_bodies=inline, actual_CLI_help_imports=3,
        actual_HIA_executed=False, actual_Torch_executed=False, independent_CI_qualified=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], python_files=len(files), generated_files=len(generated),
                         bash_bodies=len(shells), inline_python_bodies=len(inline)), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
