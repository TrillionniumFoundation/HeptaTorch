"""Complete pure fresh custody for the retained parent88 and explicit successor16 references."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_SHA = "61af65226fd3bb66666c4fc8921ef86d62e8bbf7b316417d8570579b61fc86f7"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise AssertionError("whole fresh-reference common source")
_spec = importlib.util.spec_from_file_location("scope_fresh_reference_common", HERE / "common.py")
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(HERE / "common.py"), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
GUARD_SHA = "9f53b79bd8a2b869fc9abf7af505314ef81cabd311c2688acee64f82aa20bbf2"
SOURCE_NAMES = ("cases.py", "reference.py", "snapshot.py", "recipes.jsonl")
PROFILES = {"parent88": (88, 80, 8), "candidate16": (16, 16, 0)}


def custody_module():
    directory = ROOT / "tests/cross_family_views_v3"
    support_path = directory / "support.py"
    original_support = common.load(support_path, "scope_original_custody_support",
        common.ORIGINAL_PINS[support_path.relative_to(ROOT).as_posix()])
    previous = sys.modules.get("support")
    try:
        sys.modules["support"] = original_support
        path = directory / "custody.py"
        return common.load(path, "scope_original_full_file_custody",
                           common.ORIGINAL_PINS[path.relative_to(ROOT).as_posix()])
    finally:
        sys.modules.pop("support", None)
        if previous is not None:
            sys.modules["support"] = previous


def read(directory, producer, model):
    root = Path(directory).resolve(strict=True)
    producer = Path(producer).resolve(strict=True)
    custody = custody_module()
    inputs = common.Inputs()
    outer = inputs.json(root / "report.json")
    profile = outer["profile"]
    need(profile in PROFILES, "one declared complete reference population")
    total, supported, refused = PROFILES[profile]
    need(outer["schema"] == "heptatorch.scoped-positive64.fresh-reference-collection.v1"
         and outer["status"] == "PASS_COMPLETE_FRESH_PRIVATE_NUMERIC_REFERENCE_WITH_CUSTODY"
         and outer["cases"] == total and outer["supported"] == supported
         and outer["native_domain_refusals"] == refused
         and outer["complete_private_reference_custody"] is True
         and outer["native_executed"] is False
         and outer["torch_executed_by_collector"] is False,
         "complete current actual reference collection")
    original_producer = Path(outer["producer_root"]).resolve(strict=True)
    producer_names = set(outer["producers"])
    need(producer_names == {str(p.relative_to(producer)) for p in producer.rglob("*") if p.is_file()}
         == {str(p.relative_to(original_producer)) for p in original_producer.rglob("*") if p.is_file()},
         "complete executed and receiving producer file census")
    for name, fact in outer["producers"].items():
        inputs.read(producer / name, fact)
        inputs.read(original_producer / name, fact)
    config = inputs.json(producer / "configuration.json")
    need(config == dict(schema="heptatorch.scoped-positive64.controls-configuration.v1",
                        profile=profile, repository_root=str(ROOT)),
         "fixed current repository and explicitly selected control profile")
    need(set(outer["producer_files"]) == set(SOURCE_NAMES)
         and {p.name for p in (root / "source").iterdir()} == set(SOURCE_NAMES),
         "all four actual numerical reference producers")
    for name, fact in outer["producer_files"].items():
        need(custody.record(root / "source" / name) == fact
             and common.identity(root / "source" / name) == common.identity(producer / name),
             "complete copied actual numeric reference source")
        inputs.read(root / "source" / name, {key:fact[key] for key in ("bytes","sha256")})
    prefix = Path(outer["prefix"]).resolve(strict=True)
    python = prefix / "bin/python3.12"
    wheel = prefix / "pytorch-reference-wheel.whl"
    lock = prefix / "strict-oracle.lock"
    manifest = Path(outer["copied_manifest_path"]).resolve(strict=True)
    need(outer["python_path"] == str(python) and outer["wheel_path"] == str(wheel),
         "actual single private Python and original copied wheel")
    expected_inputs = set(map(str, common.producer_paths()))
    expected_inputs.update(str(p) for p in (python, wheel, lock, manifest))
    expected_inputs.update(str(original_producer / name) for name in producer_names)
    need(set(outer["complete_inputs"]) == expected_inputs, "entire fixed external input population")
    for path, fact in outer["complete_inputs"].items():
        relative = Path(path).relative_to(ROOT).as_posix() if Path(path).is_relative_to(ROOT) else None
        if relative in common.ORIGINAL_PINS:
            need(fact["sha256"] == common.ORIGINAL_PINS[relative], "immutable complete original support")
        inputs.read(path, fact)
    need(outer["all_inputs_unchanged"] is True, "all actual collection sources remained unchanged")
    before_raw = inputs.read(root / "private-before.json")
    need(before_raw == inputs.read(root / "private-after.json")
         and custody.record(root / "private-before.json") == outer["private_before"],
         "complete private file records before and after actual reference")
    private = json.loads(before_raw)
    need(private == custody.census(prefix), "every private byte, mode and physical identity remains unchanged")
    install_before = inputs.read(root / "installation-before.json")
    need(install_before == inputs.read(root / "installation-after.json"),
         "whole original private installation verifier receipts equal")
    install = json.loads(install_before)
    checker = ROOT / "tests/rankn_float_copysign_v1/reference_environment.py"
    environment = common.load(checker, "scope_original_private_environment",
                              common.ORIGINAL_PINS[checker.relative_to(ROOT).as_posix()])
    need(environment.verify(prefix, wheel, manifest) == install,
         "whole original private wheel/member/dependency verifier reexecuted")
    need(install["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and install["wheel_members"] == 12567 and install["installation_files"] == len(private)
         and install["complete_wheel_member_bytes_and_modes_verified"]
         and install["all_private_inodes_unique"] and install["all_regular_files"]
         and install["all_single_link"] and install["public_installation_not_reused"]
         and install["copied_manifest_sha256"] == common.identity(manifest)["sha256"]
         and install["wheel"] == dict(path=str(wheel), bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
         and install["prefix"] == str(prefix) and install["python"] == str(python),
         "all original actual private installation predicates with the complete current census")
    stages = ("installation-before", "actual-reference", "installation-after")
    need([row["stage"] for row in outer["processes"]] == list(stages),
         "all three actual supervised reference stages")
    guard_path = HERE / "guarded_reference.py"
    inputs.read(guard_path, dict(sha256=GUARD_SHA))
    actual_receipt = None
    for stage, entry, timeout in zip(stages, outer["processes"], (600,3600,600), strict=True):
        folder = root / "processes" / stage
        receipt = inputs.json(folder / "runner.json")
        need(entry == dict(stage=stage, receipt=str(folder / "runner.json"),
                           receipt_identity=custody.record(folder / "runner.json")),
             "complete actual process authority")
        common.completed(receipt, folder, inputs)
        if stage == "actual-reference":
            argv = [str(python), "-I", "-B", str(guard_path), "--source", str(root / "source/reference.py"),
                    "--prefix", str(prefix), "--wheel", str(wheel), "--copied-manifest", str(manifest),
                    "--lock", str(lock), "--output", str(root / "reference")]
            actual_receipt = receipt
        else:
            argv = [str(python), "-I", "-B", str(checker), "--prefix", str(prefix),
                    "--wheel", str(wheel), "--copied-manifest", str(manifest),
                    "--output", str(root / (stage + ".json"))]
            need(json.loads(inputs.read(folder / "runner.stdout")) == install,
                 "whole actual private verifier stdout")
        need(receipt["argv"] == argv and receipt["timeout_seconds"] == timeout,
             "exact actual command, current source and unchanged declared process deadline")
    guard = inputs.json(root / "guard/report.json")
    actual = inputs.json(root / "reference/report.json")
    expected_status = "PASS_ACTUAL_PRIVATE_TORCH88_CAPTURE" if profile == "parent88" else "PASS_ACTUAL_PRIVATE_TORCH16_CAPTURE"
    need(actual["status"] == expected_status and actual["cases"] == total
         and actual["supported"] == supported and actual["native_domain_refusals"] == refused
         and actual["torch_version"] == "2.15.0+cpu"
         and actual["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and actual["cpu_capability"] == "AVX2" and actual["thread_count"] == 1
         and actual["sys_prefix"] == actual["sys_base_prefix"] == str(prefix)
         and actual["python"] == str(python)
         and all(Path(p).is_relative_to(prefix) for p in actual["initial_sys_path"]),
         "entire actual private Torch numerical reference")
    source_facts = {name:common.identity(root / "source" / name) for name in SOURCE_NAMES}
    need(actual["producer_files"] == guard["source_before"] == guard["source_after"] == source_facts,
         "complete numeric sources actually observed inside the private process")
    need(guard["schema"] == "heptatorch.scoped-positive64.actual-reference-guard.v1"
         and guard["status"] == "PASS_COMPLETE_ACTUAL_REFERENCE_WITH_ORIGINAL_WHEEL_LOCK_AND_MAPS"
         and guard["actual_torch_executed"] is True and guard["native_executed"] is False
         and guard["wheel_before"] == guard["wheel_after"] == {key:install["wheel"][key] for key in ("bytes","sha256")}
         and guard["immutable_installed_members"] == 12567
         and guard["numeric_report"] == common.identity(root / "reference/report.json")
         and guard["observations"] == common.identity(root / "reference/observations.jsonl"),
         "whole guard binds the actual numerical process and complete result files")
    process = guard["process"]
    need(process["pid"] == actual_receipt["pid"]
         and process["argv"] == actual_receipt["argv"]
         and process["executable"] == str(python) and process["prefix"] == str(prefix)
         and process["python"] == common.identity(python)
         and process["script"] == common.identity(guard_path)
         and process["numeric_script"] == source_facts["reference.py"]
         and process["initial_sys_path"] == actual["initial_sys_path"]
         and process["flags"] == dict(isolated=1,ignore_environment=1,no_user_site=1,dont_write_bytecode=1,optimize=0),
         "real outer command, PID, interpreter and inner complete numeric producer are kept distinct")
    lock_stat = lock.stat()
    need(guard["lock"] == dict(path=str(lock), device=lock_stat.st_dev, inode=lock_stat.st_ino,
                              operation="LOCK_EX|LOCK_NB", held_before_torch_import=True),
         "actual exclusive original private lock held before Torch import")
    for path, fact in guard["complete_inputs"].items():
        inputs.read(path, fact)
    anchor = json.loads(inputs.read(ROOT / "compatibility/pytorch-official-wheel-members.json",
                        dict(sha256=common.ORIGINAL_PINS["compatibility/pytorch-official-wheel-members.json"])))
    installed_raw = inputs.read(root / "guard/installed-before.json")
    need(installed_raw == inputs.read(root / "guard/installed-after.json"), "all installed original wheel bytes unchanged")
    installed = json.loads(installed_raw)
    site = prefix / "lib/python3.12/site-packages"
    excluded = anchor["captured_core_members"]["original-wheel-RECORD"]
    members = {name:{key:row[key] for key in ("bytes","sha256")} for name,row in anchor["members"].items()
               if row["kind"] == "file" and name != excluded}
    need(installed == dict(root=str(site), count=12567, members=members),
         "every original immutable member in the actual imported private package")
    for name, fact in members.items():
        inputs.read(site / name, fact)
    for phase in ("before", "after"):
        maps = inputs.read(root / ("guard/maps-" + phase + ".txt")).decode()
        observed = set()
        for line in maps.splitlines():
            parts = line.split(None, 5)
            if len(parts) == 6 and parts[5].startswith(str(prefix) + "/"):
                need(not parts[5].endswith(" (deleted)"), "no deleted actual mapped member")
                observed.add(parts[5])
        mapped = guard["mapped_members_" + phase]
        need(observed == set(mapped) and str(site / "torch/lib/libtorch_cpu.so") in observed,
             "complete actual private map population and original libtorch_cpu")
        for path, fact in mapped.items():
            inputs.read(path, fact)
    need(all(guard["mapped_members_after"].get(path) == fact
             for path,fact in guard["mapped_members_before"].items()), "initial mapped private bytes retained")
    for name, fact in guard["artifacts"].items():
        need(name in ("installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt"),
             "declared complete guard artifact")
        inputs.read(root / "guard" / name, fact)
    need(set(guard["artifacts"]) == {"installed-before.json","installed-after.json","maps-before.txt","maps-after.txt"},
         "every complete wheel and map observation retained")
    raw = inputs.read(root / "reference/observations.jsonl")
    recipes = inputs.read(producer / "recipes.jsonl")
    validation = model.validate(raw, actual, recipes)
    need(validation["cases"] == total and validation["supported"] == supported
         and validation["native_domain_refusals"] == refused,
         "entire pure numeric/reference row population")
    need(json.loads(inputs.read(root / "processes/actual-reference/runner.stdout"))
         == {key:actual[key] for key in ("status","cases","backwards","full17_snapshots","fields")},
         "entire original numerical stdout and denominator")
    need(custody.record(root / "reference/report.json") == outer["reference_report"]
         and custody.record(root / "reference/observations.jsonl") == outer["observations"],
         "all actual observation physical identities")
    files = custody.census(root)
    need(set(files) == set(outer["files"]) | {"report.json"}
         and {name:fact for name,fact in files.items() if name != "report.json"} == outer["files"],
         "entire fresh reference evidence census and unchanged physical facts")
    need(custody.census(prefix) == private, "every original private physical file unchanged after pure read")
    inputs.recheck()
    return dict(report=common.identity(root / "report.json"), profile=profile,
        original_cases=total, implementation_supported=supported, implementation_refusals=refused,
        wheel_members=12567, private_files=len(private), complete_fresh_reference_custody=True,
        complete_reference_validation=validation,
        files={name:{key:fact[key] for key in ("bytes","sha256")} for name,fact in files.items()},
        physical_files=files, delegate=common.identity(checker),
        actual_Torch_backward_and_leaf_grad=True, all_complete_input_images_unchanged=True,
        actual_process=process, whole_private_census=private,
        all_current_original_environment_predicates_reexecuted=True,
        native_or_Torch_executed_by_reader=False)
