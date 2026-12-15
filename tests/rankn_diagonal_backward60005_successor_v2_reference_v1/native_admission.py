"""Admit retained successor2379 records; no compiler, native, pure replay or Torch launch."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat

HERE = Path(__file__).resolve().parent
COUNTS = dict(recipes=132, lifecycles=264, frames=4788, owners=7464, snapshots=2112, fields=35904)
SOURCE = {'bytes': 7403374, 'sha256': '1200a71398286aad743ab10b0c73f5d845669a1ccb7f92c9c317c5d06ac3d62f', 'git_blob_sha1': '23b79aa21208882ad4c31f6707b385f0969a31a4'}
NATIVE = {'bytes': 9023488, 'sha256': '5358740accc60463131bb624da41ea75785551cf2e3547aa47bb452585586e81', 'git_blob_sha1': 'fecc80b92a4bb0de7692f5a4d581def3084397b9'}
STAGES = {'cold': (308, 95710630, {'bytes': 237614, 'sha256': 'd4d24b2ad4b331188251421d54e6ca5f36121bd3ba058c54790a2a82ef889a18', 'git_blob_sha1': '89b10ffeb0a150b397eb060c60e0c593270a9d14'}), 'finite-native-v2': (3478, 26346942, {'bytes': 1526758, 'sha256': '470a255cec78f2bc95e25cdaa74f5c9a75914570a113daecd447fb30cbdd200c', 'git_blob_sha1': 'c5bc47a2673136aa6247a999b3e6056382475e19'}), 'finite-pure-v2': (94, 17679670, {'bytes': 42657, 'sha256': 'eefe3836b436b32fc15189a7e4a376c5c120a90ed83a51bd3b7b1b5e082b2edd', 'git_blob_sha1': '0fa1c9ad05ba0daf7beae8f9a081caf21c501070'})}
ORIGINAL_COLD_REQUEST = {'host': 'desktop', 'executable': '/usr/bin/python3', 'args': ['-I', '-S', '-B', '/tmp/heptatorch_diagonal_successor_v941/cold-source-v2/build.py', '--source-report-sha256', 'e3da162eb13c6d4617480444e11b1ab9a9d758384b32cc5373112fc3a8f792a0', '--cold-source-lock-sha256', 'f1bf614e7259e717860283291dd0bd7f237af318d84252f62570359540cd6f25'], 'cwd': '/tmp/heptatorch_diagonal_successor_v941', 'env': {}, 'idempotency_key': 'runtime-diagonal60005-successor-v941-owncold-v2', 'timeout_seconds': 3600, 'cpu_quota_percent': 100, 'memory_max_bytes': 4294967296}

def verify_original_cold_h(raw, support, cold):
    document = json.loads(raw)
    def sdk(value):
        support.need(value.get("isError") is not True, "successful original MCP response")
        return json.loads(value["content"][0]["text"])
    request = document["request"]
    support.need(request == ORIGINAL_COLD_REQUEST, "entire original exact cold request")
    first = sdk(document["first"])
    job = first["job"]
    support.need(first["reused"] is False and job["id"] == "1a27b3b3fd5-10ced-1e60c"
                 and job["args"] == request["args"] and job["executable"] == request["executable"]
                 and job["cwd"] == request["cwd"] and job["idempotency_key"] == request["idempotency_key"]
                 and job["launch_state"] == "launched" and job["launch_error"] is None,
                 "one original launched cold identity")
    terminal = sdk(document["statuses"][-1])
    support.need(terminal["job_id"] == job["id"] and terminal["state"] == "succeeded"
                 and terminal["exit_code"] == 0 and terminal["output_complete"] is True
                 and terminal["output_durable"] is True and terminal["terminal_publication_confirmed"] is True
                 and not terminal["timed_out"] and not terminal["cancelled"],
                 "original cold terminal and durable output")
    streams = {"stdout":bytearray(),"stderr":bytearray()}
    eof = {}
    for response in document["reads"]:
        page = sdk(response)
        support.need(page["job_id"] == job["id"], "original stream identity")
        for name in streams:
            item = page[name];body=bytes.fromhex(item["bytes_hex"])
            support.need(item["offset"] == len(streams[name])
                         and item["next_offset"] == item["offset"]+len(body)
                         and item["text"].encode()==body, "complete raw original stream bytes and offsets")
            streams[name].extend(body);eof[name]=item["eof"]
    support.need(len(streams["stdout"])==966 and not streams["stderr"] and all(eof.values()),
                 "entire original cold stdout966/stderr0 and final dual EOF")
    for name,body in streams.items():
        support.need(terminal["log_bytes"][name]["stored"] == terminal["log_bytes"][name]["seen"] == len(body)
                     and terminal["log_synced"][name] is True and terminal["log_truncated"][name] is False
                     and terminal["log_errors"][name] is None, "original complete untruncated logs")
    projection={key:cold[key] for key in ("status","source","source_units","native","tool_processes","complete_artifacts","runtime_qualified")}
    support.need(json.loads(bytes(streams["stdout"]).splitlines()[-1])==projection,
                 "literal complete cold final stdout projection")
    return {"job_id":job["id"],"request":request,"terminal":terminal,
            "stdout_bytes":966,"stderr_bytes":0,"both_EOF":True}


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

    native_stage, pure_stage = "finite-native-v2", "finite-pure-v2"
    original_native_process = process(native_stage, "process")
    original_pure_process = process(pure_stage, "process")
    process("cold", "own-cold-v2/processes/partition")
    process("cold", "own-cold-v2/processes/native")
    cold = document("cold/own-cold-v2/report.json")
    build = document("cold/own-cold-v2/native/build.json")
    support.need(cold["status"] == "PASS_OWN_DIAGONAL60005_COLD_ONLY"
                 and cold["source_functions"] == 2379 and cold["source_units"] == 43
                 and cold["tool_processes"] == 44 and cold["complete_artifacts"] == 135
                 and cold["all_inputs_unchanged"] is True and cold["qualification_transferred"] is False
                 and cold["result_executable_executed"] is False and cold["torch_executed"] is False
                 and cold["source"] == SOURCE and cold["native"] == NATIVE
                 and pin("cold/own-cold-v2/complete-inputs/aggregate.hepta") == SOURCE
                 and pin("cold/own-cold-v2/native/heptatorch") == NATIVE,
                 "same completed own43 cold, complete HIA source and actual ELF")
    support.need(build["status"] == "PASS_NATIVE_BUILD_ONLY"
                 and build["functions"] == 2379 and build["blocks"] == 25247 and build["instructions"] == 102837
                 and build["units_planned"] == len(build["units"]) == 43
                 and build["objects_reused"] is False and build["link_exit"] == 0
                 and len(build["processes"]) == 44 and build["all_inputs_unchanged"] is True
                 and build["source_sha256"] == SOURCE["sha256"]
                 and build["native_sha256"] == NATIVE["sha256"] and build["native_bytes"] == NATIVE["bytes"]
                 and all(p["started"] and p["exit_code"] == 0 and p["stdout_EOF"] and p["stderr_EOF"]
                         and p["stderr_bytes"] == 0 for p in build["processes"]),
                 "retained successful original 43 fresh objects and one link")
    support.need(len(cold["actual_artifact_binding"]["artifacts"]) == 135,
                 "exact complete135 original cold population")
    original_cold_h = verify_original_cold_h(
        inp.read(HERE/"evidence/cold-authority.original.json"), support, cold)
    source_report_name = "cold/own-cold-v2/complete-inputs/source-execution-v2/report.json"
    source_report = document(source_report_name)
    support.need(pin(source_report_name) == cold["actual_SOURCE"]
                 and cold["actual_SOURCE"]["sha256"] == "e3da162eb13c6d4617480444e11b1ab9a9d758384b32cc5373112fc3a8f792a0",
                 "entire actual original SOURCE report identity")
    for name, expected in cold["actual_artifact_binding"]["artifacts"].items():
        actual = facts["cold/own-cold-v2/native/" + name]
        support.need(all(actual[k] == expected[k] for k in ("bytes", "sha256")),
                     "entire original owncold artifact body population")
    base = root / "stages" / native_stage / "execution-source"
    lock_raw = read(native_stage + "/execution-source/qualification/source-lock.json")
    support.need(support.sha(lock_raw) == "164013bc9ca543bfe4514733ab693c42968ab415537fb23966ae9266df652c19",
                 "new exact qualification source lock")
    lock = json.loads(lock_raw)
    for group, local in (("qualification", "qualification"), ("repository", "repository"), ("source_package", "source-package")):
        for name, expected in lock[group].items():
            inp.read(base / local / name, expected)
    support.need(pin(native_stage + "/execution-source/source-package/aggregate.hepta") == SOURCE,
                 "finite source package is the same successor2379 whole source")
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
    support.need(native_record["files"] == actual and len(actual) + 1 == pure["output_files"] == 3385,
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
                 == "730982400d5e95a1b8dfd2f66d7ab9d27c263b67502428d73a93b0527191d029",
                 "identical fixed132 plan")
    support.need(nr["build"]["source_sha256"] == SOURCE["sha256"]
                 and nr["build"]["native_sha256"] == NATIVE["sha256"]
                 and nr["build"]["objects"] == 43 and nr["build"]["functions"] == 2379
                 and nr["build"]["report_sha256"] == facts["cold/own-cold-v2/native/build.json"]["sha256"]
                 and nr["build"]["source_bound_build_bytes_verified"] is True
                 and nr["build"]["new_compilation_performed_by_reader"] is False,
                 "finite native results retain their same own43 original build binding")
    rows = [json.loads(line) for line in inp.read(native / "cases.jsonl").decode().splitlines()]
    support.need(len(rows) == len(nr["sessions"]) == 264, "every original native lifecycle")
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
    support.need((frames, snapshots, fields) == (4788, 2112, 35904), "all original native denominators recomputed")
    return rows, public_frames, dict(
        schema="heptatorch.diagonal60005.successor2379-retained-native-admission.v1",
        status="PASS_COMPLETE_RETAINED_DIAGONAL2379_NATIVE_AND_COLD_BYTES",
        files=len(facts), original_manifest_files=sum(v[0] for v in STAGES.values()),
        production_source=SOURCE, production_native=NATIVE,
        native_report=pin(native_name + "/report.json"), original_pure_report=pin(pure_name),
        original_cold_report=pin("cold/own-cold-v2/report.json"), original_cold_H=original_cold_h,
        original_build_report=pin("cold/own-cold-v2/native/build.json"), counts=COUNTS,
        old_noad_qualification_transferred=False, old2314_results_transferred=False,
        native_process_launched=False, original_process_rerun=False, original_pure_process_rerun=False,
        compiler_executed=False, Torch_executed=False, official_reference_compared=False,
        automatic_AD_qualified=False, whole2379_declaration_qualified=False)
