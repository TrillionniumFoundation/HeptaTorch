"""Pinned physical original2440 entries for the independent historical refusal route."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE.parent / "typed_triangle_scoped_positive64_v1"
ADMISSION_SHA = "79be4ac9a791f9faa50cd3baa31498c5eb7c1ce4504e72a25b5230645cdf0d2a"
SOURCE_SHA = "24e288e32461a01fa93c2a7b193fd44dc4ce57f7aefb6f8ae74633dea3ab6b81"
NEGATIVE_SHA = "52470dc690f41765dbd93ad114b9046b3652cebb862009c1a75a6b3a26a96aa3"
LAUNCH_SHA = "23aacbb649e60e1b555c1c8b73b0f4b08d192fc283bea8fb471773d43d3fd78b"
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
SOURCE = dict(bytes=7567782, sha256="4218262ea9225cb826701e5bf736248c499c3d7bdab8d1811aa1de465ef6ffb8")
PARENT_SOURCE = dict(bytes=7567779, sha256="56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e")


def need(ok, message):
    if not ok:
        raise AssertionError("original2440 refusal route: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(path, name, expected):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == expected, "complete fixed module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    need(name not in sys.modules, "fresh actual physical module name")
    sys.modules[name] = value
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    except BaseException:
        del sys.modules[name]
        raise
    need(path.read_bytes() == raw, "complete source stable through import")
    return value


admission = load(ORIGINAL / "native_admission.py", __name__ + "_admission", ADMISSION_SHA)
negative = load(ORIGINAL / "negative.py", __name__ + "_negative", NEGATIVE_SHA)
launcher = load(ORIGINAL / "launch.py", __name__ + "_launcher", LAUNCH_SHA)
source = load(ORIGINAL / "source.py", __name__ + "_source", SOURCE_SHA)
supervisor = load(ROOT / "tests/current_runtime_process.py", __name__ + "_supervisor", PROCESS_SHA)
reference = admission.reference
predicates = negative.program.predicates
NATIVE_SUCCESS = negative.NATIVE_SUCCESS
REPLAY_SUCCESS = negative.REPLAY_SUCCESS


def own_module(name):
    path = HERE / (name + ".py")
    ledger = json.loads((HERE / "source-edits.json").read_bytes())
    expected = ledger["files"][path.relative_to(ROOT).as_posix()]
    need(identity(path.read_bytes()) == expected, "entire declared receiving module")
    return load(path, __name__ + "_own_" + name, expected["sha256"])


def census(module):
    return predicates.assert_actual_module(module)


def historical_source():
    proof = source.check()
    need(proof["status"] == "PASS_COMPLETE_TYPED3104_SCOPED_POSITIVE64_RECEIVING_SOURCE_CONTROLS"
         and proof["cases"] == 3104 and proof["native_sessions_required"] == 194
         and proof["committed_backwards_required"] == 24832
         and proof["lifetime_phases_required"] == 49664
         and proof["unsupported_direct_sessions_required"] == 4
         and proof["unsupported_direct_refusals_required"] == 24
         and proof["six_original_stage_deadlines"] == [7200,7200,600,600,1800,1800]
         and proof["native_executed"] is proof["Torch_executed"] is False,
         "whole historical source guard and every declared original obligation")
    return proof


def bind(binary, candidate):
    result = admission.bind(binary, candidate)
    pair = result["complete_paired_build_admission"]
    need(result["functions"] == 2440 and result["profile"] == "scoped-view-positive-depth64-2440-v1"
         and result["source_sha256"] == SOURCE["sha256"]
         and pair["sides"]["candidate"]["source"] == SOURCE
         and pair["sides"]["parent"]["source"] == PARENT_SOURCE
         and pair["complete_objects_read"] == 176
         and pair["native_compile_link_processes"] == 180
         and pair["runtime_qualified"] is pair["old_runtime_qualification_transferred"] is False,
         "complete exact2440 four-cold admission without an inherited runtime verdict")
    return result


def original_plan(binary, candidate, output):
    whole = launcher.stages(binary, candidate, output / "unused-reference", output)
    need([row[0] for row in whole] ==
         ["native","replay","negative-native","negative-replay","resources-native","resources-replay"]
         and [row[3] for row in whole] == [7200,7200,600,600,1800,1800],
         "complete original six-stage registry and deadlines")
    selected = whole[2:4]
    need([row[1] for row in selected] == ["negative.py","negative.py"]
         and all("--reference" not in row[2] for row in selected),
         "two complete original refusal stages require no mathematical reference")
    return whole, selected


def arguments(binary, candidate, output, name, native_root=None):
    need(name in ("negative-native","negative-replay","negative-final-replay"),
         "explicit original physical native or pure entry")
    whole, selected = original_plan(binary, candidate, output)
    row = selected[0 if name == "negative-native" else 1]
    argv = list(row[2])
    if name != "negative-native":
        need(native_root is not None and argv.count("--native") == 1,
             "complete original native evidence")
        argv[argv.index("--native") + 1] = str(native_root)
    if name == "negative-final-replay":
        need(argv.count("--output") == 1, "one original output option")
        argv[argv.index("--output") + 1] = str(output / name)
    return [sys.executable,"-I","-S","-B",str(ORIGINAL / row[1]),*argv]


def report_contract(value, build, native):
    need(value["schema"] == "heptatorch.typed-triangle60011-v2.noncontiguous-refusal.v1"
         and value["status"] == (NATIVE_SUCCESS if native else REPLAY_SUCCESS)
         and value["mode"] == ("native" if native else "replay")
         and value["cases"] == 4 and len(value["outcomes"]) == len(value["sessions"]) == 4
         and value["population"] == negative.population()
         and value["build"] == value["post_execution_build"] == build
         and value["actual_predicates_before"] == value["actual_predicates_after"]
         and value["native_executed"] is native
         and value["native_executed_by_reader"] is value["torch_executed"] is False
         and value["unsupported_domain_refusals"] == 24
         and value["late_rollbacks"] == 12 and value["stale_permission_refusals"] == 8
         and value["rollback_frames"] == 44
         and value["all_original_request_domains_retained"] is True
         and value["all_owned_rows_and_complete_descriptors_reclaimed"] is True,
         "entire original refusal results and historical population/control totals")
    need(all(row["unsupported_domain_refusals"] == 6 and len(row["controls"]) == 11
             and row["all84_words_and_eight_tables_checked"] is True
             for row in value["outcomes"])
         and all(row["rollback_frames"] == 11 for row in value["sessions"]),
         "each leaf has six refusals, three late failures and two stale permissions")
    return value


def run_original(binary, candidate, output, name, native_root=None):
    argv = arguments(binary, candidate, output, name, native_root)
    directory = output / "processes" / name
    directory.mkdir(parents=True, exist_ok=False)
    receipt = supervisor.execute(argv, directory, 600, cwd=ROOT)
    inputs = reference.Inputs()
    complete = reference.completed(receipt, directory, inputs)
    need(receipt["argv"] == argv and receipt["timeout_seconds"] == 600,
         "actual unmodified original script, exact argv and original600-second deadline")
    raw = inputs.read(output / name / "report.json")
    inputs.recheck()
    return dict(name=name, argv=argv, timeout_seconds=600,
                receipt=complete, actual_pid=receipt["pid"], result=identity(raw),
                actual_status=json.loads(raw)["status"])


def stage_receipt(stage, root, inputs, expected_argv):
    directory = root / "processes" / stage["name"]
    receipt = inputs.json(directory / "runner.json")
    fact = reference.completed(receipt, directory, inputs)
    need(fact == stage["receipt"] and receipt["argv"] == stage["argv"] == expected_argv
         and receipt["pid"] == stage["actual_pid"]
         and receipt["timeout_seconds"] == stage["timeout_seconds"] == 600,
         "complete original supervision receipt and both full process streams")
    raw = inputs.read(root / stage["name"] / "report.json", stage["result"])
    need(json.loads(raw)["status"] == stage["actual_status"], "actual complete child result identity")
    return json.loads(raw)


def same_original_results(native, replay):
    need(set(replay) == set(native) | {"original_files"}
         and native["status"] == NATIVE_SUCCESS and replay["status"] == REPLAY_SUCCESS
         and native["mode"] == "native" and replay["mode"] == "replay"
         and native["native_executed"] is True and replay["native_executed"] is False,
         "complete native and pure result key sets differ only by explicit mode and inventory")
    for key in native:
        if key not in {"status", "mode", "native_executed"}:
            need(native[key] == replay[key], "entire original native result reproduced: " + key)
    return True
