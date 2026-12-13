#!/usr/bin/env python3
"""Reject damaged integration wrappers and complete numerical snapshot fields."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PRODUCTION = ROOT / "tools/current_runtime/rankn_float_core_v1"


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


def run(parents):
    composer = module(PRODUCTION / "compose.py", "original_core_composer")
    source, admission = composer.compose(parents)
    profile = json.loads((PRODUCTION / "profile.json").read_bytes())
    assert hashlib.sha256(source).hexdigest() == profile["source_sha256"]
    assert admission["complete_parent_inverse"] and admission["complete_secondary_parent_inverse"]
    changes = {
        "missing-f32-div-fallback": ("added/rankn_f32_unary_previous_command.hepta",
                                    b'"value":167', b'"value":166'),
        "wrong-f64-unary-opcode": ("after/command.hepta", b'"value":170', b'"value":169'),
        "wrong-unary-route": ("after/command.hepta", b'"function":"rankn_f64_unary_command"',
                              b'"function":"rankn_f32_unary_command"'),
        "wrong-unary-fallback": ("after/command.hepta", b'"function":"rankn_f64_unary_previous_command"',
                                 b'"function":"rankn_f32_unary_previous_command"'),
        "damaged-original-dispatcher": ("before/command.hepta", b'"value":167', b'"value":171'),
        "wrong-complete-parent-pin": ("parents.json",
                                      b'86e37c61e7fe41bc9b077451033c50aade28ecdd2e79231846ac67ac61f2f261', b'0' * 64),
    }
    refused = {}
    for name, (relative, old, new) in changes.items():
        with tempfile.TemporaryDirectory(prefix=".float-core-source-control-", dir=PRODUCTION.parent) as temporary:
            target = Path(temporary)
            for item in ("compose.py", "parents.json", "before", "after", "added"):
                origin = PRODUCTION / item
                if origin.is_dir():
                    shutil.copytree(origin, target / item)
                else:
                    shutil.copyfile(origin, target / item)
            path = target / relative
            raw = path.read_bytes()
            assert raw.count(old) == 1, name
            path.write_bytes(raw.replace(old, new, 1))
            bad = module(target / "compose.py", "damaged_core_" + name.replace("-", "_"))
            try:
                bad.compose(parents)
            except (ValueError, AssertionError) as error:
                refused[name] = str(error)
            else:
                raise AssertionError("damaged source accepted: " + name)
    reader = module(Path(__file__).resolve().parent / "compare_reference.py", "core_snapshot_reader")
    snapshot = dict(dtype="torch.float32", shape=[2], strides=[1], offset=0, numel=2, width=4,
                    storage_bytes=8, physical_hex="0000803f00000040", logical_hex="0000803f00000040",
                    version=0, is_view=False)
    reader.compare_snapshots(snapshot, dict(snapshot))
    rejected_fields = []
    for key in reader.OUTPUT_FIELDS:
        changed = dict(snapshot)
        value = changed[key]
        changed[key] = (not value if type(value) is bool else value + 1 if type(value) is int
                        else value + [1] if type(value) is list else value + "0")
        try:
            reader.compare_snapshots(changed, snapshot)
        except AssertionError:
            rejected_fields.append(key)
        else:
            raise AssertionError("damaged complete output field accepted: " + key)
    return dict(status="PASS_FLOAT_CORE_SOURCE_AND_SNAPSHOT_CONTROLS", source_sha256=profile["source_sha256"],
                source_mutations_rejected=refused, output_fields_rejected=rejected_fields,
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arithmetic-parent", type=Path)
    parser.add_argument("--unary-parent", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert __debug__ and not args.output.exists()
    report = run({"arithmetic": args.arithmetic_parent, "unary": args.unary_parent})
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
