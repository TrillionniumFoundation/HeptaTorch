import ast
import hashlib
import json
from pathlib import Path
import runpy
import time
root = Path("/tmp/heptatorch-root-cp145-H-validation")
start = time.monotonic()
module = runpy.run_path(str(root / "RUN_H_STAGE.py"), run_name="validation_module")
manifest = json.loads((root / "COMPLETE_DERIVATIONS.json").read_text())
assert module["pin"]((root / "COMPLETE_DERIVATIONS.json").read_bytes()) == {"bytes": module["MANIFEST_PIN"][0], "sha256": module["MANIFEST_PIN"][1]}
rows = []
for row in manifest["files"]:
    before = (root / (row["role"] + ".original.py")).read_bytes()
    after = (root / (row["role"] + ".derived.py")).read_bytes()
    rows.append(module["replay"](before, after, row))
driver = (root / "driver.derived.py").read_text()
driver_ast = ast.parse(driver)
constants = {}
for item in driver_ast.body:
    if isinstance(item, ast.Assign) and len(item.targets) == 1 and isinstance(item.targets[0], ast.Name):
        try:
            constants[item.targets[0].id] = ast.literal_eval(item.value)
        except (ValueError, TypeError):
            pass
assert constants["MEMORY_MAX"] == module["MEMORY_MAX"] == 4294967296
assert constants["WALL_SECONDS"] == module["WALL_SECONDS"] == 600
assert constants["MACHINE"] == "tools/current_runtime/current110_final_scalar_bulk_shared_v1_h_machine64.py"
assert constants["MACHINE_PIN"] == (42203, "542157129db228d2613c7225de23609699956bb4778c7be8fc0e6103f776f5e2")
actual_statuses = set()
for item in ast.walk(driver_ast):
    if isinstance(item, ast.Assign) and isinstance(item.value, ast.Constant) and isinstance(item.value.value, str):
        for target in item.targets:
            if isinstance(target, ast.Subscript) and isinstance(target.value, ast.Name) and target.value.id == "report" and isinstance(target.slice, ast.Constant) and target.slice.value == "status":
                actual_statuses.add(item.value.value)
assert set(module["EXPECTED"].values()) <= actual_statuses
assert sum(row["edits"] for row in rows) == 45
launcher_bytes = (root / "RUN_H_STAGE.py").read_bytes()
compile(launcher_bytes, "RUN_H_STAGE.py", "exec", dont_inherit=True, optimize=0)
report = {
    "schema": "heptatorch.independent-H-controller.actual-python-validation.v1",
    "status": "PASS_EXACT_45_EDITS_FULL_FORWARD_INVERSE_AND_PYTHON_COMPILATION",
    "controllers": rows,
    "launcher": module["pin"](launcher_bytes),
    "manifest": module["pin"]((root / "COMPLETE_DERIVATIONS.json").read_bytes()),
    "original_memory_max_bytes": 4294967296,
    "original_stage_wall_seconds": 600,
    "four_original_success_statuses_bound_to_actual_driver": module["EXPECTED"],
    "native_executed": False,
    "systemd_resource_observation_executed": False,
    "full_runtime_qualification": None,
    "elapsed_seconds": time.monotonic() - start,
}
raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
(root / "REPORT.json").write_bytes(raw)
print(raw.decode(), end="")
