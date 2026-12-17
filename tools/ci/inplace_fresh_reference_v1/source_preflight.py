"""Only source derivation and real published-schema checks; never run native or Torch."""
import ast
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "tests/rankn_inplace_fresh_reference_v1"
spec = importlib.util.spec_from_file_location("actual_fresh_reference_source_check", HERE / "source.py")
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
c = source.c

def main():
    output = Path(sys.argv[1]).absolute()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated complete source check")
    output.mkdir(parents=True, exist_ok=False)
    config = c.read(HERE / "actual-reference-config.json")
    prepared = c.read(Path(__file__).parent / "inputs/source-preflight.json")
    installation = c.read(Path(__file__).parent / "inputs/installation-verification.json")
    original_float_stdout = c.read(Path(__file__).parent / "inputs/float-stdout.json")
    original_float_report = c.read(Path(__file__).parent / "inputs/float-report.json")
    inputs = {str(path): c.identity(path) for path in source.source_paths()
              | {Path(__file__).resolve()} | set((Path(__file__).parent / "inputs").iterdir())}
    original = source.lock()
    profile = source.original_resource_profile()
    c.need(profile["startup_disk_bytes"] == 640 << 20 and profile["disk_reserve_bytes"] == 512 << 20
           and profile["startup_memory_bytes"] == 1 << 30 and profile["memory_reserve_bytes"] == 512 << 20
           and profile["group_output_cap_bytes"] == 64 << 20 and profile["stop_before_group_bytes"] == 56 << 20
           and profile["timeout_seconds"] == 300 and profile["sample_interval_seconds"] == .25,
           "all complete original profile numbers unchanged")
    model, inverse = source.float_model(config, dict(complete_preflight=prepared,
        complete_derivation=prepared["changes"], all_actual_source_inputs=prepared["source_inputs"]))
    text = (source.FLOAT / "read_model.py").read_text()
    for row in inverse["edits"]:
        c.need(text.count(row["before"]) == row["occurrences"], "all original exact forward sites")
        text = text.replace(row["before"], row["after"])
    compile(text, "complete-original-float-model-effective.py", "exec", dont_inherit=True, optimize=0)
    for row in reversed(inverse["edits"]):
        c.need(text.count(row["after"]) == row["occurrences"], "all exact inverse sites")
        text = text.replace(row["after"], row["before"])
    c.need(text.encode() == (source.FLOAT / "read_model.py").read_bytes(), "full model recovered byte for byte")
    original_tree = ast.parse(text)
    derived_text = (source.FLOAT / "read_model.py").read_text()
    for row in inverse["edits"]:
        derived_text = derived_text.replace(row["before"], row["after"])
    new_tree = ast.parse(derived_text)
    original_helpers = {n.name: ast.dump(n, include_attributes=False) for n in original_tree.body
                        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name != "main"}
    new_helpers = {n.name: ast.dump(n, include_attributes=False) for n in new_tree.body
                   if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name != "main"}
    c.need(original_helpers == new_helpers, "all scalar model, geometry, complete snapshot and identity bodies unchanged")
    effective_producers = {}
    for relative in ("tests/rankn_inplace_logical_float_discovery_v1/producer.py",
                     "tests/rankn_inplace_logical_float_discovery_v1/resource.py"):
        row = prepared["changes"]["changes"][relative]
        raw = (ROOT / relative).read_bytes()
        body, proof = source.apply(raw, [(a, b, 1) for a, b in row["edits"]], relative)
        c.need(c.sha(raw) == row["original"]["sha256"] and len(raw) == row["original"]["bytes"]
               and c.sha(body.encode()) == row["effective"]["sha256"] and len(body.encode()) == row["effective"]["bytes"],
               "both actually published original/effective complete H producer identities")
        a = [ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        b = [ast.dump(n, include_attributes=False) for n in ast.parse(body).body
             if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        c.need(a == b, "all actual effective H collector/resource function bodies unchanged")
        effective_producers[relative] = proof
    c.need(installation["status"] == "PASS_COMPLETE_FIXED_ORACLE_INSTALLATION"
           and installation["fresh_install"] is True and installation["copied_old_environment"] is False
           and installation["full_wheel_crc_verified"] is True
           and installation["full_wheel_member_count"] == 13337 and installation["immutable_installed_members"] == 12567,
           "real unmodified P8 original report meets the original reference-reader installation schema")
    c.need(original_float_stdout == {key: original_float_report[key] for key in
           ("status", "cases", "noad_cases", "observation_rows", "actual_inplace_Torch_calls", "successful_calls", "failed_calls")},
           "real whole float stdout schema, including noad_cases")
    compiled = {}
    for name in ("source.py", "reference.py", "freeze.py"):
        path = HERE / name
        raw = path.read_bytes()
        compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        compiled[name] = c.identity(path)
    reader = c.load(HERE / "reference.py", "fresh_reference_actual_import")
    c.need(reader._CONTEXT is None and not any(n == "torch" or n.startswith("torch.") for n in sys.modules),
           "no runtime paths were configured, no old native/Oracle qualification executed")
    c.need({path: c.identity(path) for path in inputs} == inputs, "complete inputs before/after equal")
    result = dict(schema="heptatorch.fresh-inplace-reference.source-preflight.v1",
        status="PASS_WHOLE_ORIGINAL_SOURCE_INVERSES_AND_ACTUAL_REPORT_SCHEMA_ONLY",
        inputs=inputs, compiled=compiled, complete_float_reader_inverse=inverse,
        unchanged_complete_original_numeric_helpers=sorted(original_helpers),
        effective_H_producer_inverses=effective_producers, original_resource_profile=profile,
        original_base_reader_sha256=original["original_sources"]["tests/rankn_inplace_not_v1/reference.py"]["sha256"],
        all_inputs_unchanged=True, Torch_calls=0, native_calls=0,
        actual_H_physical_reader_executed=False, actual_cold_binding_executed=False,
        numerical_native_qualification=False)
    c.save(output / "report.json", result)
    print(json.dumps(dict(status=result["status"], inputs=len(inputs),
        original_numeric_helpers=len(original_helpers), report=c.identity(output / "report.json")), sort_keys=True))

if __name__ == "__main__":
    main()
