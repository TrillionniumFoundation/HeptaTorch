#!/usr/bin/env python3
"""Read the complete archived 631a inputs and results without executing a gate."""
import argparse, base64, gzip, hashlib, json, stat, sys, types
from pathlib import Path

SOURCE = "e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
REMOTE = "/tmp/heptatorch-noalias-original35-integration-c10d-v2"
PROGRAM = "/tmp/heptatorch-noalias-original35-integration-program-c10d-v2"
PARENT = "/tmp/heptatorch-noalias-original35-integration-c10d-v1"
PYTHON = "/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
JOB = "1a28aa0afc1-774e-631a"
FIXED = {
    "report.json.gz": (574673, "ee9291204d03e97b0694bfd144d15ca412d8c4054bc741def7532e8727b215fb", "0cd63a2579a6bb6927c8f92ecb3555637bef87b0"),
    "deployment.json": (247337, "3230b9d2f70803137a7edee36b5b142b0f164a229f56185206663edd355e7fe8", "abfc1da32816e1d2d91ae92d38dae85e10862db0"),
    "integration-manifest.json": (2289819, "31bf0b0bf9658d5b403181f2bacdf22871769a3715d7ba884a771f4dac1734d8", "2d0fa5b1ab028c4dd6d670c0a226254b9e2c0ce1"),
    "components-manifest.json": (84019, "67dd15bf0a4912ae8b71ec99613e1d4f6f90cac18abdb82eba2b24a17d0c18ea", "f10c1d48ee418ce4d2d2b1bd96c5ef7b978b1a43"),
    "terminal.json": (731, "ae883a0d54caf7d86655a6bb7c212c1cb6c97e2499f7a61b1c35232d47419af1", "b0614c165734b08425517b13bb06b3dc4b5f9683"),
    "stdout": (3244, "51dfae23f9b1179735952abdebb1bbc430cd5355a8c09163cde58928740c35e4", "9a89d324905ecd144fd69aa43dba695dbf92bd5a"),
    "stderr": (0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"),
    "bounded-read-observations.json": (4195207, "4b1712e03e5f78ef86db6619163d3c0e177d9315e152ae9dc11208baee9a9ad2", "a7b7d373dfa1c061325935cf30ecd40912cac675"),
}
PAYLOAD = (980457, "60700e3c12f626d2cf35e9f3d642b59b5eb5b166cfb759c8e72142678f413845", "3ac8705e1cf48a0c18dba4999fa41dadb4ea3052")
PARENT_GZIP = (511862, "7e3ab233f54409b45b6b72891f4680cb2e534bcdb68d766244754f21cabd62ec", "75170a8926d89fce276c27855fca031a7b9fa555")
FIELDS = ("path", "bytes", "sha256", "git_blob_sha1", "mode", "physical_identity")
PIN = ("bytes", "sha256", "git_blob_sha1", "mode")
FALSE = ("compiler_executed", "native_executed", "Torch_executed", "original33_executed",
         "original35_executed", "F64_executed", "source_gates_executed", "profile_admission_executed",
         "numerical_qualification_transferred", "remote_git_operations_requested", "credential_values_read_or_printed")

def need(ok, message):
    if not ok:
        raise ValueError("complete archived 631a read: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def pins(raw):
    return len(raw), sha(raw), git(raw)

def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON member")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)

def module(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def run(args):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, "active isolated original Python assertions")
    archive = args.archive.absolute()
    output = args.output.absolute()
    need(not output.exists() and output.parent.is_dir(), "fresh archive verification output")
    output.mkdir()
    before = {}
    def read(path):
        raw = path.read_bytes()
        before[path] = raw
        return raw
    actual = {name: read(archive / name) for name in FIXED}
    for name, raw in actual.items():
        need(pins(raw) == FIXED[name], "whole fixed original artifact " + name)
    packed = read(args.payload.absolute())
    need(pins(packed) == PAYLOAD, "entire fixed fifteen-file deployment payload")
    envelope = parse(gzip.decompress(packed))
    need(envelope["schema"] == "heptatorch.noalias-acceptance.complete-integration-deployment-payload.v1"
         and len(envelope["files"]) == 15, "complete payload schema and population")
    prepared = output / "fixed-payload"
    payload = {}
    payload_pins = {}
    for row in envelope["files"]:
        name = row["name"]
        p = Path(name)
        need(type(name) is str and not p.is_absolute() and ".." not in p.parts
             and p.as_posix() == name and name not in payload, "unique relative fixed payload member")
        raw = base64.b64decode(row["base64"], validate=True)
        need(base64.b64encode(raw).decode() == row["base64"]
             and pins(raw) == (row["bytes"], row["sha256"], row["git_blob_sha1"])
             and row["mode"] == 0o644, "complete unchanged fixed payload file")
        target = prepared / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(row["mode"])
        payload[name] = raw
        payload_pins[name] = {key: row[key] for key in PIN}
    parent_packed = read(args.parent.absolute())
    need(pins(parent_packed) == PARENT_GZIP, "complete immutable original 610b report archive")
    parent_raw = gzip.decompress(parent_packed)
    need((len(parent_raw), sha(parent_raw)) ==
         (3991427, "e615eb5625b50fbc4ec83a6219a7ee1485616c9454e127c8c2560de4ea8a92d2"),
         "complete original parent raw bytes")
    parent = parse(parent_raw)
    report_raw = gzip.decompress(actual["report.json.gz"])
    need((len(report_raw), sha(report_raw)) ==
         (4903309, "e52d312c2f6c0e72d7e7124488d9d2b2f0f6f0ad1b687535d621628ba5f3d405"),
         "complete actual report CRC EOF bytes and SHA")
    report = parse(report_raw)
    plan = module(prepared / "integration_plan.py", payload["integration_plan.py"], "fixed_integration_plan")
    receipt = module(prepared / "integration_receipts.py", payload["integration_receipts.py"], "fixed_integration_receipts")
    assembler = module(prepared / "basis/assemble.py", payload["basis/assemble.py"], "original_assembly_inventory")
    original_helper, original_data, original_physical = assembler.load_inputs()
    groups, baseline, original_foundation, old_overlaps = assembler.inventory(original_helper, original_data)
    need(all(payload["basis/" + name] == raw for name, raw in original_data.items()),
         "whole original seven-member inventory inputs")
    selected = plan.construct(groups, parent, parse(payload["new-components-manifest.json"]),
                              parse(payload["new-materializer-files.json"]), parse(payload["replacement-files.json"]),
                              parse(payload["update-plan.json"]))
    need(selected["baseline"] == baseline and selected["files_count"] == 2923
         and selected["files_bytes"] == 76056793, "complete unchanged old population and explicit new merge")
    integration = parse(actual["integration-manifest.json"])
    deployment = parse(actual["deployment.json"])
    records = receipt.validate_manifest(integration)
    need(report["schema"] == "heptatorch.noalias-original35.complete-integration-update.v1"
         and report["status"] == "PASS_COMPLETE_INTEGRATION_INPUT_DEPLOYMENT_ONLY"
         and report["repository"] == REMOTE + "/repository" and report["output"] == REMOTE
         and report["source_sha256"] == SOURCE, "actual deployment scope and fixed absolute repository")
    need(set(records) == set(selected["desired"]) and records == report["files"]
         and integration["repository"] == report["repository"], "entire actual manifest and original report equality")
    for name, pin in selected["desired"].items():
        row = records[name]
        need(all(row[key] == pin[key] for key in (*PIN, "origins")), "every whole desired actual file " + name)
    for key in ("files_count", "files_bytes"):
        need(integration[key] == selected[key], "complete manifest total " + key)
    need(report["complete_files"] == len(records) and report["complete_bytes"] == integration["files_bytes"]
         and report["complete_census"] == integration["census"] == {"files":2923, "directories":318},
         "complete new census and byte totals")
    need(report["role_counts"] == {role:len(group) for role, group in selected["groups"].items()}
         == {"foundation":2130, "supplement":83, "components":215, "materializer":512},
         "all four complete source populations")
    for key in ("changed_paths", "added_paths", "overlapping_origins"):
        need(report[key] == selected[key], "complete declared changes and overlaps")
    need(len(report["changed_paths"]) == 4 and len(report["added_paths"]) == 16
         and len(report["overlapping_origins"]) == 17, "exact source update population")
    prior = {row["relative"]:row for row in parent["files"]}
    need(len(prior) == 2907 and report["original_parent_records_preserved"] == prior
         and report["original_parent_report_sha256"] == sha(parent_raw)
         and report["original_parent_repository"] == PARENT + "/repository"
         and report["original_parent_census"] == parent["complete_census"] == {"files":2907,"directories":313},
         "every original parent byte mode and exact physical integer retained")
    old_entities = set()
    for name, row in prior.items():
        physical = {key:row[key] for key in ("path","bytes","sha256","git_blob_sha1","mode")}
        physical["physical_identity"] = row["physical"]
        receipt.file_record(physical)
        old_entities.add((row["physical"]["st_dev"], row["physical"]["st_ino"]))
    entities = {(r["physical_identity"]["st_dev"],r["physical_identity"]["st_ino"]) for r in records.values()}
    need(len(old_entities) == 2907 and len(entities) == 2923 and not old_entities.intersection(entities),
         "all actual new files independent of all original physical entities")
    for filename, key in (("integration-manifest.json","integration_manifest"),
                          ("components-manifest.json","components_manifest"),
                          ("deployment.json","component_subset_deployment")):
        row = report[key]
        receipt.file_record(row)
        need(row["path"] == REMOTE + "/" + filename and row["mode"] == 0o644
             and pins(actual[filename]) == (row["bytes"],row["sha256"],row["git_blob_sha1"]),
             "actual complete receipt and all seven physical integers " + filename)
    subset = receipt.validate_subset(deployment, actual["components-manifest.json"],
                                     actual["integration-manifest.json"], report["integration_manifest"])
    need(actual["components-manifest.json"] == payload["new-components-manifest.json"],
         "actual component copy equals entire fixed original payload")
    need(deployment["actual_deployment_program"] == report["inputs"]["actual-producer.py"]
         and deployment["actual_python"] == report["inputs"]["actual-python"]
         and deployment["deployment_inputs"] == {
             "request":report["inputs"]["deployment-inputs.json"],
             "components_manifest":report["components_manifest"]},
         "actual component subset carries the identical producer and input custody")
    request = parse(payload["deployment-inputs.json"])
    expected_inputs = {key:payload_pins[key] for key in request["files"]}
    expected_inputs["deployment-inputs.json"] = payload_pins["deployment-inputs.json"]
    expected_inputs["actual-producer.py"] = payload_pins["deploy_integration_v2.py"]
    expected_inputs["actual-parent-report.json"] = dict(bytes=len(parent_raw),sha256=sha(parent_raw),git_blob_sha1=git(parent_raw),mode=0o644)
    expected_inputs["actual-python"] = dict(bytes=13363368,sha256="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796",git_blob_sha1="fc1b02c448b9d7b4e425bb1b33437054a674e437",mode=0o755)
    need(set(report["inputs"]) == set(expected_inputs) and len(expected_inputs) == 17,
         "complete seventeen actual physical deployment inputs")
    for name, pin in expected_inputs.items():
        row = report["inputs"][name]
        receipt.file_record(row)
        expected_path = {"actual-python":PYTHON, "actual-producer.py":PROGRAM + "/deploy_integration_v2.py",
                         "actual-parent-report.json":PARENT + "/report.json"}.get(name, PROGRAM + "/" + name)
        need(row["path"] == expected_path and all(row[key] == pin[key] for key in PIN),
             "whole bound actual input " + name)
    need(report["explicit_umask"] == 0o022 and all(report[key] is False for key in FALSE)
         and all(report[key] is True for key in ("original_populations_preserved","git_local_index_exact",
             "independent_files","every_complete_original_and_new_byte_mode_git_physical_and_census_rechecked")),
         "exact original deployment mode and no transferred qualification")
    terminal = parse(actual["terminal.json"])
    need(terminal["job_id"] == JOB and terminal["state"] == "succeeded" and terminal["exit_code"] == 0
         and terminal["output_complete"] is True and terminal["output_durable"] is True
         and terminal["terminal_publication_confirmed"] is True and terminal["timed_out"] is False
         and terminal["cancelled"] is False, "authoritative original terminal")
    for stream in ("stdout","stderr"):
        need(terminal["log_bytes"][stream] == {"seen":len(actual[stream]),"stored":len(actual[stream])}
             and terminal["log_synced"][stream] is True and terminal["log_truncated"][stream] is False
             and terminal["log_errors"][stream] is None, "complete durable original stream " + stream)
    child_records = []
    need(report["git_calls"] == len(report["processes"]) == 3, "three original local Git children")
    for original, label, timeout in zip(report["processes"],
            ("tracking-init","tracking-all-inputs","tracking-entire-index"), (120,300,120), strict=True):
        prefix = archive / "processes" / label
        raw_request = read(prefix / "request.json")
        raw_terminal = read(prefix / "terminal.json")
        child_request, child_terminal = parse(raw_request), parse(raw_terminal)
        need(original == dict(name=label, **child_terminal) and child_terminal["exit_code"] == 0
             and child_terminal["timed_out"] is False and child_terminal["stdout_EOF"] is True
             and child_terminal["stderr_EOF"] is True, "unchanged original child terminal " + label)
        need(child_request == {"argv":child_terminal["argv"],"stdin_bytes":0,"timeout_seconds":timeout},
             "original complete child arguments and time limit " + label)
        for stream in ("stdout","stderr"):
            raw = read(prefix / stream)
            need(child_terminal[stream] == {"bytes":len(raw),"sha256":sha(raw)},
                 "entire original child stream " + label + "/" + stream)
        child_records.append(dict(name=label, request_sha256=sha(raw_request),terminal_sha256=sha(raw_terminal),exit_code=0))
    listing = before[archive / "processes/tracking-entire-index/stdout"]
    need(listing.endswith(b"\0") and len(listing) == 428989, "whole original Git index EOF")
    tracked = {}
    for line in listing.split(b"\0")[:-1]:
        header, name = line.split(b"\t",1)
        mode, oid, stage = header.decode("ascii").split()
        name = name.decode("ascii")
        need(stage == "0" and name not in tracked, "one original ordinary Git index entry")
        tracked[name] = dict(mode=mode,sha=oid)
    need(tracked == {name:dict(mode="100755" if pin["mode"] == 0o755 else "100644",sha=pin["git_blob_sha1"])
                     for name,pin in selected["desired"].items()}, "entire actual Git index equals all 2923 sources")
    need(read(archive / "executed.py") == payload["deploy_integration_v2.py"], "complete actual executed deployer")
    summary = parse(read(archive / "summary.json"))
    need(summary["status"] == report["status"] and summary["report_bytes"] == len(report_raw)
         and summary["report_sha256"] == sha(report_raw) and summary["gzip_bytes"] == len(actual["report.json.gz"])
         and summary["gzip_sha256"] == sha(actual["report.json.gz"]), "original complete result summary")
    for key in ("complete_files","complete_bytes","integration_manifest","components_manifest","component_subset_deployment"):
        need(summary[key] == report[key], "same summary original report field")
    materializer = parse(payload["new-materializer-files.json"])
    need(len(materializer) == 512 and sum(row["bytes"] for row in materializer) == 14537326,
         "entire fixed 71680 materializer closure")
    for pin in materializer:
        row = records[pin["path"]]
        need(all(row[key] == pin[key] for key in PIN), "latest original materializer dependency " + pin["path"])
    reader = [name for name in records if name.startswith("tools/current_runtime/portable_f64_factory3485_noalias_pair_v2/")]
    need(len(reader) == 6, "entire explicit six-file pair reader")
    observations = parse(actual["bounded-read-observations.json"])
    need(len(observations["observations"]) == 58 and observations["deployment_restarted"] is False
         and observations["source_gates_restarted"] is False, "all original read history with no workload replay")
    for path, raw in before.items():
        need(path.read_bytes() == raw, "every local archived input remains byte-identical")
    report_out = dict(schema="heptatorch.noalias3485.complete-archived-integration-read.v1",
        status="PASS_COMPLETE_ARCHIVED_INPUT_AND_RESULT_READ_ONLY", actual_job=JOB,
        archived_original_status=report["status"], scope="Archived complete files and exact integer records; no independent live repository re-read.",
        complete_new_files=len(records),complete_new_bytes=integration["files_bytes"],complete_new_census=integration["census"],
        complete_old_files=len(prior),complete_old_bytes=parent["complete_bytes"],complete_old_census=parent["complete_census"],
        complete_materializer_files=len(materializer),complete_materializer_bytes=14537326,complete_pair_reader_files=len(reader),
        full_component_subset=subset,role_counts=report["role_counts"],changed_paths=report["changed_paths"],added_paths=report["added_paths"],
        overlapping_origins=report["overlapping_origins"],original_children=child_records,
        actual_deployment_inputs=report["inputs"],complete_receipts={key:report[key] for key in
            ("integration_manifest","components_manifest","component_subset_deployment")},
        complete_report=dict(bytes=len(report_raw),sha256=sha(report_raw),git_blob_sha1=git(report_raw)),
        all_seven_physical_integer_fields_preserved=True,all_complete_original_child_streams_read=True,
        all_complete_source_and_parent_file_records_equal=True,gzip_full_crc_eof_and_raw_sha_checked=True,
        full_Git_index_read_and_compared=True,original_terminal_and_both_complete_streams_read=True,
        observed_read_history_records=58,source_gates_executed_here=False,deployment_restarted=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,original33_executed=False,
        original35_executed=False,F64_executed=False,profile_admission_executed=False,numerical_qualification_transferred=False,
        fixed_payload=dict(bytes=PAYLOAD[0],sha256=PAYLOAD[1],git_blob_sha1=PAYLOAD[2]),
        fixed_parent_archive=dict(bytes=PARENT_GZIP[0],sha256=PARENT_GZIP[1],git_blob_sha1=PARENT_GZIP[2]))
    raw_out=(json.dumps(report_out,indent=2,sort_keys=True)+"\n").encode()
    (output / "report.json").write_bytes(raw_out)
    print(json.dumps(dict(status=report_out["status"],files=len(records),bytes=integration["files_bytes"],
                          parent_files=len(prior),materializer_files=len(materializer),report_bytes=len(raw_out),
                          report_sha256=sha(raw_out)),sort_keys=True))
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--archive",type=Path,required=True)
    parser.add_argument("--payload",type=Path,required=True)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    return run(parser.parse_args())

if __name__=="__main__":
    raise SystemExit(main())
