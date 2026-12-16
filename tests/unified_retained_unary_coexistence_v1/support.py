"""Strict current-image, reference-process and producer custody for the focused gate."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.stat()
    count, digest = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            count += len(block)
            digest.update(block)
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_mode)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_mode)
         and count == before.st_size, "entire input unchanged while read: " + str(path))
    return dict(bytes=count, sha256=digest.hexdigest())


s = load(ROOT / "tests/rankn_index_views/support.py", "retained_unary_complete_original_transport")
need, save = s.need, s.save
binding = load(ROOT / "tests/unified_isfinite_logical_not_v1/binding.py", "retained_unary_complete_common_binding")
workspace = load(ROOT / "tests/unified_isfinite_logical_not_v1/finite_run.py", "retained_unary_explicit_workspace_profile")
cases = load(HERE / "cases.py", "retained_unary_fixed_focused_cases")
owner = load(HERE / "observer.py", "retained_unary_complete_joint_owner")
pin = load(ROOT / "tests/rankn_float_unary_v1/reference_identity.py", "retained_unary_exact_actual_reference_members")


def source_paths():
    own = [HERE / name for name in ("cases.py", "source-lock.json", "inputs-lock.json", "observer.py", "reference.py",
            "collect_reference.py", "support.py", "engine.py", "run.py", "replay.py",
            "original/observer.py", "original/basis-owner.py", "original/profile.py")]
    dependencies = [ROOT / name for name in s.PINS]
    dependencies += [ROOT / name for name in json.loads((HERE / "inputs-lock.json").read_bytes())["inherited_sources"]]
    dependencies += [ROOT / "tests/rankn_strided_autograd_v1/native.py", Path(s.__file__), Path(pin.__file__)]
    pure_path = ROOT / "tests/rankn_views/controls_replay.py"
    need(sha(pure_path.read_bytes()) == "e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd",
         "entire original independent physical replay source")
    pure = load(pure_path, "retained_unary_pure_source_census")
    dependencies.append(pure_path)
    for name, digest in pure.PINS.items():
        need(sha((ROOT / name).read_bytes()) == digest, "every declared fixed independent replay source")
        dependencies.append(ROOT / name)
    return sorted(set(own + dependencies + binding.source_paths() + workspace.source_paths()))


def bind(args):
    return binding.bind(args.build_report, args.binary, binding.SOURCE_SHA256,
                        args.parent_source, args.donor_parent_source)


def configure(args, output):
    workspace.configure_workspace(args.temporary_root, output)


def resources(output, initial=False):
    value = workspace.check_resources(output)
    need(not initial or value["output_free_bytes"] >= 464*(1<<20), "whole explicit workspace startup budget")
    return value


def read_reference(directory):
    directory = Path(directory)
    names = ["report.json", "observations.jsonl.gz", "process.json", "process.stdout", "process.stderr",
             "maps-before.txt", "maps-after.txt"]
    paths = [directory / name for name in names]
    initial = {str(p): identity(p) for p in paths}
    report = json.loads((directory / "report.json").read_bytes())
    process = json.loads((directory / "process.json").read_bytes())
    fixed = json.loads((HERE / "inputs-lock.json").read_bytes())
    rows = cases.cases()
    need(report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
         and report["schema"] == "heptatorch.common2671.retained-coexistence.reference.v1"
         and report["cases"] == fixed["cases"] == len(rows) == 8
         and report["calls"] == report["success_calls"] == fixed["calls"] == 40
         and report["error_calls"] == fixed["error_calls"] == 0
         and report["cases_sha256"] == fixed["cases_sha256"] == cases.digest(rows), "entire actual focused population")
    need(report["torch_version"] == pin.TORCH_VERSION and report["torch_git"] == pin.TORCH_GIT
         and report["cpu_capability"] == "AVX2" and report["threads"] == report["interop_threads"] == 1
         and report["torch_executed"] is True and report["native_executed"] is False,
         "actual exact Torch AVX2 single-thread process")
    need(report["loaded_members_before"] == report["loaded_members_after"]
         and set(report["loaded_members_before"]) == set(pin.MEMBERS), "entire actual before/after loaded member census")
    loaded = {}
    for name, record in report["loaded_members_before"].items():
        actual = identity(Path(record["path"]))
        need((actual["bytes"], actual["sha256"]) == pin.MEMBERS[name]
             and actual == {key: record[key] for key in ("bytes", "sha256")}, "full current loaded reference member: " + name)
        loaded[name] = actual
    expected_sources = {str((HERE / name).relative_to(ROOT)) for name in ("cases.py", "reference.py", "collect_reference.py", "inputs-lock.json")}
    expected_sources.update(fixed["inherited_sources"])
    need(set(report["source_files"]) == expected_sources, "entire exact original reference producer census")
    for name, digest in report["source_files"].items():
        current = (ROOT / name).read_bytes()
        need(sha(current) == digest and (directory / "producer" / name).read_bytes() == current,
             "complete actual captured and current reference source: " + name)
    need(process["exit_code"] == 0 and process["timed_out"] is False
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["stderr_bytes"] == 0 and process["collector_sha256"] == sha((HERE / "collect_reference.py").read_bytes()),
         "whole original actual reference process terminated with two EOFs and empty stderr")
    argv = process["argv"]
    need(len(argv) == 6 and argv[1:3] == ["-I", "-B"]
         and Path(argv[3]).resolve() == (HERE / "reference.py").resolve()
         and argv[4] == "--output" and Path(argv[5]).resolve() == directory.resolve()
         and Path(argv[0]).resolve() == Path(report["interpreter"]).resolve(),
         "exact actual isolated reference interpreter, complete collector and output arguments")
    for channel in ("stdout", "stderr"):
        need(initial[str(directory / ("process." + channel))] == dict(bytes=process[channel + "_bytes"], sha256=process[channel + "_sha256"]),
             "complete actual process stream: " + channel)
    terminal = json.loads((directory / "process.stdout").read_bytes().splitlines()[-1])
    need(all(report[key] == value for key, value in terminal.items()), "actual process terminal equals complete report")
    need(initial[str(directory / "observations.jsonl.gz")]["sha256"] == report["observations_sha256"], "whole actual observation stream identity")
    with gzip.open(directory / "observations.jsonl.gz", "rt") as stream:
        observed = [json.loads(line) for line in stream]
    need(len(observed) == len(rows) and len({row["id"] for row in observed}) == 8, "complete gzip EOF and unique actual row census")
    for sample, actual in zip(rows, observed):
        need(actual["id"] == sample["id"] and actual["input_sha256"] == cases.digest(sample)
             and actual["actual_torch_executed"] is True and actual["calls"] == len(actual["results"]) == 5
             and [row["action"] for row in actual["results"]] == sample["actions"]
             and len(actual["retention"]) == 4 and len(actual["backwards"]) == 2
             and actual["seeds_before"] == actual["seeds_after"]
             and actual["outputs_after_inputs_release"] == [row["output"] for row in actual["results"]],
             "every actual focused event, order and lifetime result")
        need(all(row["before"] == row["after"] and row["status"] == "success" for row in actual["results"]),
             "actual logical_not leaves every retained source and gradient byte unchanged")
    need(initial == {str(p): identity(p) for p in paths}, "all original reference files unchanged after full read")
    return rows, observed, dict(inputs=initial, actual_cases=8, actual_logical_not_calls=40,
                                actual_backward_calls=16, actual_retention_calls=32,
                                entire_loaded_members_rehashed=loaded, complete_gzip_EOF=True,
                                original_process_and_all_source_custody_checked=True,
                                full_wheel_and_installation_custody=False, torch_executed_here=False)
