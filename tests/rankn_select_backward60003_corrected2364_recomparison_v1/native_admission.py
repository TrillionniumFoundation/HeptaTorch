"""Admit retained corrected2364 records; no compiler, native, pure replay or Torch launch."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat

HERE = Path(__file__).resolve().parent
COUNTS = dict(recipes=72, lifecycles=144, frames=3288, owners=5424, snapshots=1152, fields=19584)
SOURCE = dict(bytes=7358521, sha256="ed53cd57c3806cf24de54abe94ca9caeebca480fac75ccd4458dd2824ceec9fb",
              git_blob_sha1="8ac3c4438697bec8e94ac1fa8210996486c9d041")
NATIVE = dict(bytes=8978432, sha256="01acaf40512cfbd8bdcfcde6938aa1aaca4a1f5e1b327d799f560db58c2675ca",
              git_blob_sha1="c5593da0f9d0d573d6416c94e0f14febc61bd831")
STAGES = {
    "cold": (226, 80593146, dict(bytes=102690, sha256="1bd16adba3ca08b56b7eda1fb13b5574b769081bd4e1c9d3860b9432baddd564")),
    "select144-execution-v1": (2082, 41690974, dict(bytes=905380, sha256="1bd6d2d439a44b3f26412e8bb90c47f8c97d00e275a561b41725aa04c6a2888d")),
    "select144-pure-v1": (71, 35792129, dict(bytes=32466, sha256="18d35e83cb2ff1b601c21b581708145fe0795a7cee7e05d3d10f28628b204c21")),
}

def admit(root, inp, support, fixtures):
    root = Path(root).resolve(strict=True)
    facts, manifests = {}, {}
    for stage, (count, size, pin) in STAGES.items():
        manifest = json.loads(inp.read(HERE / "evidence" / (stage + ".complete-manifest.json"), pin))
        manifests[stage] = manifest
        members = manifest["members"]
        support.need(manifest["files"] == len(members) == count
                     and manifest["bytes"] == sum(r["bytes"] for r in members.values()) == size
                     and manifest["original_files_unchanged"] is True
                     and manifest["complete_archive_reopened_every_member" if stage == "cold" else "whole_archive_member_reread"] is True,
                     "complete original archive member inventory")
        expected = {}
        for name, row in members.items():
            relative = PurePosixPath(name)
            support.need(not relative.is_absolute() and str(relative) == name and ".." not in relative.parts
                         and all("fault_fixture" not in p for p in relative.parts),
                         "ordinary retained archive member")
            path = root / "stages" / stage / name
            raw = inp.read(path, row)
            git = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
            support.need(git == row["git_blob_sha1"]
                         and stat.S_IMODE(path.stat().st_mode) == row["mode"],
                         "complete retained bytes, canonical Git identity and original mode")
            facts[stage + "/" + name] = row
            expected[name] = {k: row[k] for k in ("bytes", "sha256", "mode")}
        support.need(support.census(root / "stages" / stage) == expected,
                     "every retained archive member and no extra current file")

    def read(relative):
        support.need(relative in facts, "input is covered by complete original manifest")
        return inp.read(root / "stages" / relative, facts[relative])

    def document(relative):
        return json.loads(read(relative))

    def pin(relative):
        return {k: facts[relative][k] for k in ("bytes", "sha256", "git_blob_sha1")}

    def process(stage, relative):
        receipt = document(stage + "/" + relative + "/runner.json")
        out = read(stage + "/" + relative + "/runner.stdout")
        err = read(stage + "/" + relative + "/runner.stderr")
        support.need(receipt["started"] and receipt["exit_code"] == 0
                     and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                     and receipt["stdout_bytes"] == len(out) and receipt["stdout_sha256"] == support.sha(out)
                     and receipt["stderr_bytes"] == len(err) == 0 and receipt["stderr_sha256"] == support.sha(err)
                     and not any(receipt.get(k) for k in
                         ("timed_out", "forced_cleanup", "execution_error", "cleanup_errors", "running_descendants_after_cleanup")),
                     "original completed process and both complete raw streams")
        if "original_process" in manifests[stage]:
            support.need(manifests[stage]["original_process"] == receipt,
                         "original archive and complete process receipt agree")
        return receipt

    native_stage, pure_stage = "select144-execution-v1", "select144-pure-v1"
    original_native_process = process(native_stage, "process")
    original_pure_process = process(pure_stage, "process")
    process("cold", "cold-process-v1")
    cold = document("cold/own-cold-v1/report.json")
    build = document("cold/own-cold-v1/native/build.json")
    support.need(cold["status"] == "PASS_OWN_CORRECTED2364_COLD_ONLY"
                 and cold["source_functions"] == 2364 and cold["source_units"] == 42
                 and cold["tool_processes"] == 43 and cold["complete_artifacts"] == 132
                 and cold["all_inputs_unchanged"] is True and cold["qualification_transferred"] is False
                 and cold["result_executable_executed"] is False and cold["torch_executed"] is False
                 and cold["source"] == SOURCE and cold["native"] == NATIVE
                 and pin("cold/own-cold-v1/complete-inputs/aggregate.hepta") == SOURCE
                 and pin("cold/own-cold-v1/native/heptatorch") == NATIVE,
                 "same completed own42 cold, complete HIA source and actual ELF")
    support.need(build["status"] == "PASS_NATIVE_BUILD_ONLY"
                 and build["functions"] == 2364 and build["blocks"] == 25149 and build["instructions"] == 102339
                 and build["units_planned"] == len(build["units"]) == 42
                 and build["objects_reused"] is False and build["link_exit"] == 0
                 and len(build["processes"]) == 43 and build["all_inputs_unchanged"] is True
                 and build["source_sha256"] == SOURCE["sha256"]
                 and build["native_sha256"] == NATIVE["sha256"] and build["native_bytes"] == NATIVE["bytes"]
                 and all(p["started"] and p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                         and p["stderr_bytes"] == 0 for p in build["processes"]),
                 "retained successful original 42 fresh objects and one link")
    for name, expected in cold["actual_artifact_binding"]["artifacts"].items():
        actual = facts["cold/own-cold-v1/native/" + name]
        support.need(all(actual[k] == expected[k] for k in ("bytes", "sha256")),
                     "entire original owncold artifact body population")
    base = root / "stages" / native_stage / "execution-source"
    lock_raw = read(native_stage + "/execution-source/qualification/source-lock.json")
    support.need(support.sha(lock_raw) == "3773eb31dc26b57c57522b78f3f7cf5ad1f1aa7eb944a350d001ea5d5850bf7f",
                 "new exact qualification source lock")
    lock = json.loads(lock_raw)
    for group, local in (("qualification", "qualification"), ("repository", "repository"), ("source_package", "source-package")):
        for name, expected in lock[group].items():
            inp.read(base / local / name, expected)
    support.need(pin(native_stage + "/execution-source/source-package/aggregate.hepta") == SOURCE,
                 "finite source package is the same corrected2364 whole source")
    native_name = native_stage + "/native"
    native = root / "stages" / native_name
    nr = document(native_name + "/report.json")
    pure_name = pure_stage + "/native/report.json"
    pure = document(pure_name)
    native_record = document(native_name + "/records.json")
    support.need(native_record["schema"] == "heptatorch.complete-native-output-inventory.v1",
                 "original complete finite-result inventory")
    actual = support.census(native)
    actual.pop("records.json")
    support.need(native_record["files"] == actual and len(actual) + 1 == pure["output_files"] == 2012,
                 "every retained native record and byte, with no extra or missing record")
    support.need(nr["status"] == "PASS_FINITE_NATIVE_MODEL"
                 and pure["status"] == "PASS_COMPLETE_RETAINED_NATIVE_REPLAY"
                 and all(nr[k] == pure[k] == value for k, value in COUNTS.items())
                 and pure["original_report"] == {k: facts[native_name + "/report.json"][k] for k in ("bytes", "sha256")}
                 and pure["all_owner_blocks_consumed"] is True
                 and pure["official_comparison_performed"] is False
                 and nr["official_comparison_performed"] is False,
                 "original successful finite/model and independent pure records only")
    support.need(nr["plan_sha256"] == fixtures.digest(fixtures.cases())
                 == "c1ddb519623ab073d01c3b41fb5c8f26de3175312b50c204a0b1baa7963446fa",
                 "identical fixed72 plan")
    support.need(nr["build"]["source_sha256"] == SOURCE["sha256"]
                 and nr["build"]["native_sha256"] == NATIVE["sha256"]
                 and nr["build"]["objects"] == 42 and nr["build"]["functions"] == 2364
                 and nr["build"]["report_sha256"] == facts["cold/own-cold-v1/native/build.json"]["sha256"]
                 and nr["build"]["source_bound_build_bytes_verified"] is True
                 and nr["build"]["new_compilation_performed_by_reader"] is False,
                 "finite native results retain their same own42 original build binding")
    rows = [json.loads(line) for line in inp.read(native / "cases.jsonl").decode().splitlines()]
    support.need(len(rows) == len(nr["sessions"]) == 144, "every original native lifecycle")
    public_frames = []
    frames = snapshots = fields = 0
    samples = fixtures.cases()
    for index, row in enumerate(rows):
        sample = samples[index // 2]
        order = fixtures.RELEASE_ORDERS[index % 2]
        session = f"case-{index // 2:03d}-{order}"
        support.need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
                     and row["release_order"] == order and row["session"] == session
                     and row["status"] == "PASS_LITERAL_NATIVE_MODEL_ONLY",
                     "complete original finite row order and recipe")
        observed_frames = [json.loads(line) for line in inp.read(native / session / "frames.jsonl").decode().splitlines()]
        support.need(len(observed_frames) == fixtures.counts(sample)["frames"], "complete original frame denominator")
        public_frames.append({r["label"]: r for r in observed_frames if r["label"].startswith("refuse-")})
        frames += len(observed_frames)
        for event in row["observations"]:
            for value in event["snapshots"].values():
                support.need(set(value) == set(fixtures.FIELDS), "every native17 field retained")
                snapshots += 1
                fields += len(value)
    support.need((frames, snapshots, fields) == (3288, 1152, 19584), "all original native denominators recomputed")
    return rows, public_frames, dict(
        schema="heptatorch.select60003.corrected2364-retained-native-admission.v1",
        status="PASS_COMPLETE_RETAINED_CORRECTED2364_NATIVE_AND_COLD_BYTES",
        files=len(facts), original_manifest_files=sum(v[0] for v in STAGES.values()),
        production_source=SOURCE, production_native=NATIVE,
        native_report=pin(native_name + "/report.json"), original_pure_report=pin(pure_name),
        original_cold_report=pin("cold/own-cold-v1/report.json"),
        original_build_report=pin("cold/own-cold-v1/native/build.json"), counts=COUNTS,
        old_noad_qualification_transferred=False, old2314_results_transferred=False,
        native_process_launched=False, original_process_rerun=False, original_pure_process_rerun=False,
        compiler_executed=False, Torch_executed=False, official_reference_compared=False,
        automatic_AD_qualified=False, whole2364_declaration_qualified=False)
