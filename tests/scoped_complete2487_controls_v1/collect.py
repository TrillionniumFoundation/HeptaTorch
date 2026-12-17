"""Collect one full fresh parent88 or successor16 reference with unchanged private installation gates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_SHA = "65c3fe435843cbb473a29314442b1aaa050da969dbc19b164bc98737700804d0"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise AssertionError("whole fresh collection common source")
_spec = importlib.util.spec_from_file_location("scope_collection_common", HERE / "common.py")
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(HERE / "common.py"), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
GUARD_SHA = "7fa260f21655b8f71cf36ddc2f03def6056169e9a72aee48abf7b305a0a769e6"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("producer", "prefix", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "host Python -I -S -B")
    producer = args.producer.resolve(strict=True)
    prefix = args.prefix.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve(), "one canonical fresh output")
    output.mkdir(parents=True, exist_ok=False)
    config = json.loads((producer / "configuration.json").read_bytes())
    profile = config["profile"]
    profiles = {"parent88": (88,80,8), "candidate16": (16,16,0)}
    need(profile in profiles and config == dict(schema="heptatorch.scoped-positive64.controls-configuration.v1",
         profile=profile, repository_root=str(ROOT)), "one current complete producer profile")
    total, supported, refused = profiles[profile]
    reference_reader = common.load(HERE / "reference_custody.py", "scope_collection_pure_custody",
        "74e126cd93cb1feaa1518245ede7344e9e1414d34208c8efdee25c9bc4f7e4c3")
    custody = reference_reader.custody_module()
    inputs = common.Inputs()
    python, wheel, lock = prefix / "bin/python3.12", prefix / "pytorch-reference-wheel.whl", prefix / "strict-oracle.lock"
    for path in common.producer_paths():
        expected = common.ORIGINAL_PINS.get(path.relative_to(ROOT).as_posix())
        inputs.read(path, None if expected is None else dict(sha256=expected))
    for path in (python, wheel, lock, manifest):
        inputs.read(path)
    need(common.identity(wheel) == dict(bytes=209530490,
         sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"),
         "entire original private wheel")
    producers = {str(path.relative_to(producer)): common.byte_identity(inputs.read(path))
                 for path in sorted(producer.rglob("*")) if path.is_file()}
    source = output / "source"
    source.mkdir()
    for name in ("cases.py", "reference.py", "snapshot.py", "recipes.jsonl"):
        with (source / name).open("xb") as stream:
            stream.write(inputs.read(producer / name, producers[name]))
    processes = []
    report = dict(schema="heptatorch.scoped-positive64.fresh-reference-collection.v1",
        status="FAIL", profile=profile, cases=total, supported=supported, native_domain_refusals=refused,
        producer_root=str(producer), producers=producers,
        producer_files={path.name:custody.record(path) for path in sorted(source.iterdir())},
        prefix=str(prefix), python_path=str(python), wheel_path=str(wheel),
        copied_manifest_path=str(manifest), processes=processes,
        native_executed=False, torch_executed_by_collector=False,
        full_pytorch_rewrite_complete=False)
    process_path = ROOT / "tests/current_runtime_process.py"
    process = common.load(process_path, "scope_unchanged_private_process",
                          common.ORIGINAL_PINS[process_path.relative_to(ROOT).as_posix()])
    checker = ROOT / "tests/rankn_float_copysign_v1/reference_environment.py"
    guard = HERE / "guarded_reference.py"
    inputs.read(guard, dict(sha256=GUARD_SHA))

    def child(stage, argv, timeout):
        folder = output / "processes" / stage
        folder.mkdir(parents=True, exist_ok=False)
        receipt = process.execute(argv, folder, timeout, cwd=ROOT)
        processes.append(dict(stage=stage, receipt=str(folder / "runner.json"),
                              receipt_identity=custody.record(folder / "runner.json")))
        common.completed(receipt, folder, common.Inputs())
        return receipt

    try:
        private_before = custody.census(prefix)
        common.dump(output / "private-before.json", private_before)
        report["private_before"] = custody.record(output / "private-before.json")
        for stage in ("installation-before", "actual-reference", "installation-after"):
            if stage == "actual-reference":
                argv = [str(python), "-I", "-B", str(guard), "--source", str(source / "reference.py"),
                        "--prefix", str(prefix), "--wheel", str(wheel), "--copied-manifest", str(manifest),
                        "--lock", str(lock), "--output", str(output / "reference")]
                receipt = child(stage, argv, 3600)
                guarded = json.loads((output / "guard/report.json").read_bytes())
                need(guarded["status"] == "PASS_COMPLETE_ACTUAL_REFERENCE_WITH_ORIGINAL_WHEEL_LOCK_AND_MAPS"
                     and guarded["process"]["pid"] == receipt["pid"]
                     and guarded["process"]["argv"] == argv, "complete actual guarded private process")
            else:
                argv = [str(python), "-I", "-B", str(checker), "--prefix", str(prefix),
                        "--wheel", str(wheel), "--copied-manifest", str(manifest),
                        "--output", str(output / (stage + ".json"))]
                child(stage, argv, 600)
        private_after = custody.census(prefix)
        common.dump(output / "private-after.json", private_after)
        need(private_before == private_after, "every whole private file unchanged before and after actual Torch")
        need((output / "installation-before.json").read_bytes() == (output / "installation-after.json").read_bytes(),
             "entire original environment verifier report unchanged")
        actual = json.loads((output / "reference/report.json").read_bytes())
        need(actual["cases"] == total and actual["supported"] == supported
             and actual["native_domain_refusals"] == refused,
             "all declared actual rows, no selected prefix")
        need(producers == {str(path.relative_to(producer)):common.identity(path)
                           for path in sorted(producer.rglob("*")) if path.is_file()},
             "all complete current producer bytes unchanged")
        report.update(status="PASS_COMPLETE_FRESH_PRIVATE_NUMERIC_REFERENCE_WITH_CUSTODY",
            complete_private_reference_custody=True, whole_private_unchanged=True,
            private_files=len(private_before), reference_report=custody.record(output / "reference/report.json"),
            observations=custody.record(output / "reference/observations.jsonl"),
            complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
            files=custody.census(output))
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        common.dump(output / "report.json", report)
    print(json.dumps({key:report[key] for key in ("status","profile","cases","supported","native_domain_refusals","private_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
