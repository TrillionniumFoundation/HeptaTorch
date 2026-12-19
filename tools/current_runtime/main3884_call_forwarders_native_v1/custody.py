"""Preserve original attempted-input snapshots at the three actual current tool-build paths."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3884_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

def custody(output, root, report):
    helper = module(relative("tools/current_runtime/linker_image16_v1/build.py"),
                    "common2778_original_input_snapshot")
    rows, missing = {}, []
    for name in ("streamed-linker/toolchain", "streamed-linker/cold-a", "streamed-linker/cold-b"):
        source = root / name / "build.json"
        if not source.exists():
            missing.append(str(source))
            continue
        original, fact = read(source)
        document = decode(original)
        need(isinstance(document.get("inputs"), dict), "complete original attempted input table")
        destination = output / name
        destination.mkdir(parents=True)
        (destination / "build.json").write_bytes(original)
        helper.snapshot_inputs(destination)
        copied = decode(read(destination / "build.json")[0])
        need(set(copied) == set(document) | {"complete_input_snapshots"},
             "derived custody adds only whole input snapshots")
        for key, value in document.items():
            if key != "complete_input_snapshots":
                need(copied[key] == value, "original attempted build report preserved")
        snapshots = copied["complete_input_snapshots"]
        need(set(snapshots) == set(document["inputs"]), "every attempted native-tool input retained")
        for path, expected in snapshots.items():
            raw, actual = read(destination / expected["path"])
            need(identity(raw) == dict(bytes=expected["bytes"], sha256=expected["sha256"])
                 and actual["mode"] == 0o400, "whole readonly snapshot payload")
        need(read(source) == (original, fact), "original build report never modified")
        rows[name] = dict(original=identity(original), source=str(source),
                          attempted_inputs=len(snapshots), copied_report=identity(read(destination / "build.json")[0]))
    report.update(status="PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY",
                  original_reports=rows, missing_original_reports=missing,
                  earlier_failure_conclusions_changed=False, qualification="transport-only")



def execute(output, root, base, contract, report):
    global module, relative, read, decode, identity, need
    inputs = common.bind_inputs(base, contract)
    source = inputs.module(HERE / "source.py", "main3884_custody_original_interfaces",
                           contract["local_inputs"]["source.py"])
    old, _ = source.originals(inputs, base, contract)
    module, relative = old.module, old.relative
    read, decode, identity, need = old.read, old.decode, old.identity, old.need
    custody(output, root, report)
    inputs.finish()
    return report
