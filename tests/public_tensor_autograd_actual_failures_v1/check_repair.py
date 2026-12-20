"""Regression checks for the two observed Autograd workflow failures."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import types


class Check:
    def __init__(self):
        self.rows = []

    def need(self, condition, label):
        if not condition:
            raise AssertionError(label)
        self.rows.append(label)

    @staticmethod
    def identity(raw):
        return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def step_script(raw, name):
    blocks = re.split(r"(?=^ {6}-(?: name: .*)?$)", raw, flags=re.M)
    selected = [block for block in blocks if block.startswith("      - name: " + name + "\n")]
    if len(selected) != 1:
        raise AssertionError("one complete workflow step: " + name)
    body = selected[0].split("        run: |\n", 1)[1]
    lines = body.splitlines()
    if any(line and not line.startswith("          ") for line in lines):
        raise AssertionError("complete literal run indentation: " + name)
    script = "\n".join(line[10:] if line else "" for line in lines) + "\n"
    syntax = subprocess.run(["bash", "-n"], input=script, text=True,
                            capture_output=True, timeout=20, check=False)
    if syntax.returncode:
        raise AssertionError(syntax.stderr)
    return script


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, required=True)
    root = parser.parse_args().repository.resolve(strict=True)
    check = Check()
    ns = root / "tools/public_tensor_autograd_main3908_frontend_v1"
    lineage_path = "tests/public_tensor_autograd_main3908_frontend_v1/source_lineage.py"
    lineage_raw = (root / lineage_path).read_bytes()
    contract = json.loads((ns / "contract.json").read_bytes())
    core_raw = (ns / "package-derivations.json").read_bytes()
    current_raw = (ns / "current-ABI.json").read_bytes()
    check.need(check.identity(lineage_raw) == contract["production_files"][lineage_path],
               "complete actual repaired production source")
    check.need(check.identity(core_raw) == contract["production_files"][
        "tools/public_tensor_autograd_main3908_frontend_v1/package-derivations.json"],
        "whole fixed package before-images")
    check.need(check.identity(current_raw) == contract["production_files"][
        "tools/public_tensor_autograd_main3908_frontend_v1/current-ABI.json"],
        "whole fixed current ABI")
    original = json.loads(json.loads(core_raw)["complete_parent_ABI"])
    current = json.loads(current_raw)
    old_rows = {row["name"]: row for row in original["complete_selected_functions"]}
    new_rows = {row["name"]: row for row in current["complete_selected_functions"]}
    try:
        all(new_rows[name]["ABI"] == row["ABI"] for name, row in old_rows.items())
    except KeyError as error:
        check.need(error.args == ("ABI",), "original field access reproduces the actual missing-ABI failure")
    else:
        raise AssertionError("the actual historical failure was not reproduced")
    module = types.ModuleType("actual_repaired_autograd_source_lineage")
    exec(compile(lineage_raw, str(root / lineage_path), "exec", dont_inherit=True), module.__dict__)
    old, new, interfaces = module.historical_interfaces(check, original, current)
    check.need(len(old) == len(interfaces) == 204 and len(new) == 221,
               "the actual helper retains every original interface")
    controls = []
    def reject(label, mutate):
        before, after = copy.deepcopy(original), copy.deepcopy(current)
        mutate(before, after)
        try:
            module.historical_interfaces(Check(), before, after)
        except AssertionError as error:
            controls.append(dict(control=label, rejected_by=str(error)))
        else:
            raise AssertionError("corrupted interface accepted: " + label)

    def row(abi, name):
        return next(item for item in abi["complete_selected_functions"] if item["name"] == name)

    reject("unexpected old ABI absence",
           lambda before, after: row(before, "command").pop("ABI"))
    reject("missing current Owner ABI",
           lambda before, after: row(after, "step").pop("ABI"))
    reject("duplicate original name",
           lambda before, after: before["complete_selected_functions"].append(
               copy.deepcopy(before["complete_selected_functions"][0])))
    reject("changed Owner typed header",
           lambda before, after: row(before, "step").update(
               body=row(before, "step")["body"].replace("s0:readbuf", "s0:mutbuf", 1)))
    reject("wrong original Owner offset",
           lambda before, after: row(before, "step").update(offset=row(before, "step")["offset"] + 1))
    reject("changed current Owner typed interface",
           lambda before, after: row(after, "step")["ABI"][0].__setitem__(0, "mutbuf"))
    reject("changed non-Owner typed interface",
           lambda before, after: row(after, "command")["ABI"][0].__setitem__(0, "buffer"))
    reject("changed complete Owner module",
           lambda before, after: after.update(complete_support_module=after["complete_support_module"] + "\n"))
    reject("wrong original body identity",
           lambda before, after: row(before, "close").update(bytes=row(before, "close")["bytes"] + 1))
    def changed_body(before, after):
        body = row(before, "close")["body"] + "\n"
        for abi in (before, after):
            row(abi, "close").update(body=body, **Check.identity(body.encode("ascii")))
    reject("equal but non-original complete Owner bodies", changed_body)

    snapshot_name = "Prepare the complete original installed-wheel snapshot for the reference process"
    stage_name = "Bind the entire existing private wheel and stage the exact reference sources"
    execute_name = "Execute the complete fixture in the original supervised pinned Torch process"
    workflows = {}
    for suffix, stem in [("", "hia-public-tensor-autograd"),
                         ("-main3908", "hia-public-tensor-autograd-main3908")]:
        path = root / (".github/workflows/hia-public-tensor-autograd" + suffix + "-frontend.yml")
        raw = path.read_text(encoding="utf-8")
        workflows[stem] = raw
        stage = step_script(raw, stage_name)
        snapshot = step_script(raw, snapshot_name)
        execute = step_script(raw, execute_name)
        check.need(raw.index("      - name: " + stage_name) <
                   raw.index("      - name: " + snapshot_name) <
                   raw.index("      - name: " + execute_name),
                   "complete installed snapshot precedes actual reference: " + stem)
        expected_root = '"$RUNNER_TEMP/' + stem + '/reference-source"'
        check.need("--output " + expected_root in stage
                   and "reference_root=" + expected_root in snapshot
                   and 'root="$RUNNER_TEMP/' + stem + '"' in execute,
                   "stager snapshot and supervised reference use one directory: " + stem)
        check.need('private-reference/bin/python3.12" -I -B' in snapshot
                   and "--prepare-installed" in snapshot and "--repository " in snapshot
                   and "--wheel " in snapshot and " | " not in snapshot.replace("| tee ", ""),
                   "existing private interpreter runs the fixed snapshot CLI: " + stem)

    archive = step_script(workflows["hia-public-tensor-autograd-main3908"],
                          "Archive every attempted original3908 build and complete report window")
    archive_observations = []
    with tempfile.TemporaryDirectory(prefix="autograd-actual-failure-regression-") as temporary:
        for kind in ("absent", "regular-file"):
            runner = Path(temporary) / kind
            runner.mkdir()
            native = runner / "hia-public-tensor-autograd-main3908-native"
            output = runner / "hia-public-tensor-autograd-main3908-native-artifact"
            if kind == "regular-file":
                native.write_bytes(b"unexpected native output kind\n")
            environment = dict(os.environ, RUNNER_TEMP=str(runner), GITHUB_WORKSPACE=str(root))
            executed = subprocess.run(["bash", "-euo", "pipefail", "-c", archive],
                cwd=root, env=environment, capture_output=True, text=True, timeout=20, check=False)
            if kind == "absent":
                check.need(executed.returncode == 0, "actual absence archive command completes")
                report = json.loads((output / "early-native-absence.json").read_bytes())
                check.need(report["status"] == "NATIVE_OUTPUT_DIRECTORY_ABSENT"
                           and report["source_commit"] == os.environ["GITHUB_SHA"]
                           and report["full_native_qualified"] is False
                           and report["full_Tensor_qualified"] is False
                           and report["failed_computation_reclassified"] is False
                           and not native.exists(),
                           "real absent-output command preserves failure and creates no native output")
            else:
                check.need(executed.returncode != 0 and not output.exists()
                           and "not an archiveable directory" in executed.stderr,
                           "unexpected existing native file remains a failure")
            archive_observations.append(dict(kind=kind, returncode=executed.returncode,
                complete_stdout=executed.stdout, complete_stderr=executed.stderr))
    result = dict(schema="heptatorch.public.autograd.actual-failure-repair-regression.v1",
        status="PASS_SOURCE_REPAIR_REGRESSIONS", checks=check.rows, controls=controls,
        original_interfaces=204, current_interfaces=221, original_missing_ABI_reproduced=True,
        archive_observations=archive_observations,
        native_execution_performed=False, Torch_reference_performed=False,
        full_frontend_qualified=False)
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
