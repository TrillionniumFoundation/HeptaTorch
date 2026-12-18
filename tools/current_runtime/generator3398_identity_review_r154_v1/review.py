#!/usr/bin/env python3
"""Review only complete source identities; never import a project runner."""
import ast
import hashlib
import json
from pathlib import Path

BASE = Path("/dev/shm/heptatorch-audit-source33-3398-r153-v2")
ROOT = BASE / "out/overlay"
OUT = Path("/dev/shm/heptatorch-owner-generator-review-r154-v1")
PINS = {
"tests/current_runtime_generator_binding.py": (20051, "00f90160b99e90d513ec0eb17d9c678599e34856dd2a5bc4b5e86c53360fea06"),
"tests/current_runtime_generator_fixtures.py": (22339, "d6d895e6d7f320eb7c40d8b670251296ad7e340f0f4f576a5fa8546ebceb3364"),
"tools/current_runtime/generator131_full35_tools_r151_v1/source.py": (25536, "4a5f588f29c45083c3e3aaabe0933435be1f76d9656f4d44432f897b99b7a9ef"),
"tools/current_runtime/successor_admission/runtime.py": (12012, "a6eaf401deafad3039302dc02f6d457a3a46549fd25bba31709efc9c559db3b1"),
"tools/current_runtime/successor_admission/cold_binding.py": (4051, "ab092969757969ec6b0179164dfdaf74c89d8cd54f3e0eb0231fda17c65fef7e"),
"tools/current_runtime/successor_admission/run-config.json": (129072, "4d7636e43e882e68461b9777ad10ad1844b4c0f6abf990d65236ff233514f34d"),
"tools/current_runtime/successor_admission/actual-profile.json": (5360, "c4a94ee51774a36db5ef0e595121bf1317325d648c9efd508f21dc339f8b21e1"),
"tools/current_runtime/build.py": (18797, "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),
"tools/current_runtime/successor_admission/preflight_original.py": (16124, "9c2aa21e915ae4ff6877d67d8cb25298b7ce97f8deaec42387695d06c6609877"),
}
MANIFEST_PIN = (5433, "683c91fbe89df0f50d072065e098f240ccf95031ebbfbeed34c49e927aaca6a0")
OLD = "2fd795e60486e028423539a06810badbc0049fc55626a31f0e9d8191af1e63b1"
SOURCE = "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
IMAGE = "feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819"

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def constants(tree):
    result = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                result[node.targets[0].id] = ast.literal_eval(node.value)
            except (ValueError, TypeError):
                pass
    return result

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = {}
    for name, (length, digest) in PINS.items():
        path = ROOT / name
        assert path.is_file() and not path.is_symlink()
        data = path.read_bytes()
        assert pin(data) == dict(bytes=length, sha256=digest), name
        raw[name] = data
    manifest_raw = (BASE / "cold-metadata/paired--partition--manifest.json").read_bytes()
    assert pin(manifest_raw) == dict(zip(("bytes", "sha256"), MANIFEST_PIN))
    manifest = json.loads(manifest_raw)
    config = json.loads(raw["tools/current_runtime/successor_admission/run-config.json"])
    actual = json.loads(raw["tools/current_runtime/successor_admission/actual-profile.json"])
    assert config["actual_profile_sha256"] == pin(raw["tools/current_runtime/successor_admission/actual-profile.json"])["sha256"]
    assert config["runtime_implementation_sha256"] == pin(raw["tools/current_runtime/successor_admission/runtime.py"])["sha256"]
    cold_rel = "tools/current_runtime/successor_admission/cold_binding.py"
    new = pin(raw[cold_rel])["sha256"]
    assert config["helper_inputs"][cold_rel] == new
    assert actual["manifest_sha256"] == MANIFEST_PIN[1]
    assert actual["source_sha256"] == SOURCE and actual["native_sha256"] == IMAGE
    binding = raw["tests/current_runtime_generator_binding.py"].decode()
    tree = ast.parse(binding)
    defs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    const = constants(tree)
    assert const["SOURCE"] == SOURCE and const["IMAGE"] == IMAGE
    assert const["BUILDER"] == pin(raw["tools/current_runtime/build.py"])["sha256"]
    current = defs["current_source"]
    reads = [n for n in ast.walk(current) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "read"]
    old_uses = [n for n in reads if len(n.args) == 3 and isinstance(n.args[2], ast.Constant) and n.args[2].value == OLD]
    assert len(old_uses) == 1 and ast.unparse(old_uses[0].args[0]) == "cold_path"
    assert new != OLD
    selected = {name: ast.get_source_segment(binding, defs[name]) for name in ("need", "sha", "read")}
    assert all(selected.values())
    namespace = {"Path": Path, "hashlib": hashlib}
    for name in ("need", "sha", "read"):
        exec(compile(selected[name] + "\n", "<unchanged-original-" + name + ">", "exec", dont_inherit=True, optimize=0), namespace)
    error = None
    try:
        namespace["read"](ROOT / cold_rel, None, OLD)
    except ValueError as exc:
        error = str(exc)
    assert error == "exact source input identity: " + str(ROOT / cold_rel)
    assert namespace["read"](ROOT / cold_rel, None, new) == raw[cold_rel]
    needs = [n for n in current.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
             and isinstance(n.value.func, ast.Name) and n.value.func.id == "need"]
    assert len(needs) == 2
    first = needs[0].value.args[0]
    assert all(isinstance(n.func, ast.Name) and n.func.id in {"len", "set"} for n in ast.walk(first) if isinstance(n, ast.Call))
    names = [r["name"] for r in manifest["units"]]
    expression_env = {"manifest": manifest, "actual": actual, "names": names, "SOURCE": SOURCE, "IMAGE": IMAGE, "len": len, "set": set}
    assert eval(compile(ast.Expression(first), "<unchanged-original-profile-condition>", "eval"), {"__builtins__": {}}, expression_env) is True
    unused = {}
    for rel, name in (("tests/current_runtime_generator_binding.py", "MANIFEST"),
                      ("tests/current_runtime_generator_fixtures.py", "CURRENT_MANIFEST")):
        t = ast.parse(raw[rel])
        uses = [n.lineno for n in ast.walk(t) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id == name]
        assert uses == []
        unused[rel + ":" + name] = dict(value=constants(t)[name], load_sites=uses)
    fixture_raw = raw["tests/current_runtime_generator_fixtures.py"]
    assert b"heptatorch.generator3398-original-qualification-source.v1" in fixture_raw
    assert b"actual_profile['manifest_sha256']" in fixture_raw
    helper_sha = pin(raw["tools/current_runtime/generator131_full35_tools_r151_v1/source.py"])["sha256"]
    assert fixture_raw.count(helper_sha.encode()) == 1
    assert config["helper_inputs"]["tools/current_runtime/generator131_full35_tools_r151_v1/source.py"] == helper_sha
    builder_tree = ast.parse(raw["tools/current_runtime/build.py"])
    builder_fn = next(n for n in builder_tree.body if isinstance(n, ast.FunctionDef) and n.name == "check_sources")
    assert not any(isinstance(n, ast.Constant) and type(n.value) is int and n.value in {800, 3397, 3398}
                   for n in ast.walk(builder_fn))
    report = dict(
        status="CONFIRMED_GENERATOR_CURRENT_SOURCE_STALE_COLD_READER_PIN",
        complete_inputs={name: pin(data) for name, data in sorted(raw.items())},
        manifest=pin(manifest_raw), actual_source_sha256=SOURCE, actual_native_sha256=IMAGE,
        functions=3398, units=29, original_profile_expression_evaluated_true=True,
        blocker=dict(function="current_source", call_line=old_uses[0].lineno,
                     expected_sha256=OLD, actual_sha256=new, actual_bytes=len(raw[cold_rel]),
                     config_agrees_with_actual=True, original_read_rejection=error,
                     same_original_read_accepts_actual_identity=True),
        unchanged_original_functions={name: pin(text.encode()) for name, text in selected.items()},
        unused_historical_manifest_constants=unused,
        fixture_source_helper_exact=True, fixture_schema="heptatorch.generator3398-original-qualification-source.v1",
        old_qualifier740_is_explicit_inverse_input=True,
        original_build_check_sources_has_no_800_or_3397_population_literal=True,
        recommended_change="Only replace the current_source cold reader whole-file pin, record a complete inverse, and regenerate dependent metadata.",
        candidate_modified=False, full_original_stage_executed=False,
        project_runner_imported=False, original_current_source_function_executed=False,
        native_executed=False, Torch_executed=False, process_observer_executed=False,
        full35_qualified=False, universal_family_invariance_proved=False)
    assert all((ROOT / name).read_bytes() == data for name, data in raw.items())
    assert (BASE / "cold-metadata/paired--partition--manifest.json").read_bytes() == manifest_raw
    report["all_complete_inputs_reread_unchanged"] = True
    package = {"schema": "heptatorch.generator-identity-review-inputs.v1",
               "files": {name: dict(**pin(data), text=data.decode()) for name, data in sorted(raw.items())}}
    package["files"]["actual-partition-manifest.json"] = dict(**pin(manifest_raw), text=manifest_raw.decode())
    (OUT / "inputs.json").write_bytes(encoded(package))
    (OUT / "report.json").write_bytes(encoded(report))
    print(json.dumps({k: report[k] for k in ("status", "blocker", "all_complete_inputs_reread_unchanged")}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
