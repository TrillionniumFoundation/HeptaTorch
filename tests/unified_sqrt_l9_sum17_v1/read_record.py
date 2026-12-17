#!/usr/bin/env python3
"""Re-execute the original F32 qualifier and consume complete recorded streams."""
import sys
_process_attempts=[]
def audit(event,arguments):
    if event in ('subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'):
        _process_attempts.append(event);raise RuntimeError('no process in independent full Sum17 readback')
    if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):raise RuntimeError('no Torch in full Sum17 readback')
if __name__=='__main__':sys.addaudithook(audit)
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adapter as A
P = A.load(HERE / "profile.py", "sumf32_current2662_read_profile")


def dump(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def inputs():
    common = A.load(A.ROOT / "tests/sum_f32_review/common.py", "sumf32_frozen_inputs",
        "7784ea8a57ea02adac975a69f0aeccb825b87a51989608dfac710e97e223f2c7")
    return common.Inputs()


def qualify_fusion(record, custody):
    record = Path(record).resolve(strict=True)
    arguments = json.loads(custody.bind(record / "arguments.json"))
    A.need(arguments["producer_files"] == A.inventory(), "same complete independent source census")
    args = arguments["arguments"]
    A.need(Path(args["repository"]) == A.ROOT and Path(args["output"]) == record
           and args["prepare_only"] is False, "actual selected full runtime request")
    directory = record / "fusion"
    report = json.loads(custody.bind(directory / "report.json"))
    original, original_proof = A.load_qualifier()
    counts = original.qualify_f32(report, A.ROOT, Path(args["build_report"]).parent,
        args["expected_build_sha256"], directory, custody)
    A.need(counts["cases"] == 17 and counts["native_sessions"] == 33
           and counts["axis_controls"] == 4 and counts["dtype_controls"] == 7
           and counts["entry_controls"] == 10 and counts["allocation_controls"] == 2
           and counts["original_dtype_failures_retained"] is True
           and counts["independently_observed_Bool_extensions"] == 2,
           "every original denominator and both original historical FAIL records")
    worker_path = directory / "worker.json"
    worker_raw = custody.bind(worker_path)
    worker = json.loads(worker_raw)
    expected = dict(args, output=str(directory / "original"),
                    extension_output=str(directory / "extension"))
    A.need(worker == expected, "complete exact internal worker request")
    receipt = json.loads(custody.bind(directory / "runner.json"))
    A.need(receipt == report["original_runner"], "actual complete runner record equality")
    expected_argv = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
                     "--internal-worker", str(worker_path), A.sha(worker_raw)]
    A.need(receipt["argv"] == expected_argv, "complete actual worker argv")
    A.need(receipt["timeout_seconds"] == 10800 and receipt["running_descendants_after_cleanup"] == [],
           "original exact worker timeout and no surviving owned process")
    original.complete_runner(receipt, expected_exit=1)
    captures = json.loads(custody.bind(directory / "current-source-captures.json"))
    A.need(captures["schema"] == "heptatorch.common2662.sumf32.observed-source-domain.v1"
           and captures["status"] == "PASS_OBSERVED_SOURCE_DOMAIN_ONLY"
           and captures["original_worker_exit"] == 1 and captures["error"] is None
           and captures["producer_files"] == A.inventory()
           and captures["request_sha256"] == A.sha(worker_raw)
           and captures["captures"], "all actual source-domain observations and exact request")
    _, support, binding, _ = A.load_fusion()
    _, _, owner_adapter = support.load_reader(Path(args["reader_directory"]))
    _, owner, _ = owner_adapter.make_observer(A.ROOT, custody, P.SOURCE, P.IMAGE)
    owner_cache, seen_owner_paths = {}, set()
    for index, row in enumerate(captures["captures"]):
        A.need(row["index"] == index and row["raw_bytes"] >= 0
               and len(row["raw_sha256"]) == 64
               and row["domain"]["original_full_owner_read_retained"] is True
               and row["domain"]["original_snapshot_mutated"] is False,
               "each complete original Owner observation retains its applicability check")
        A.need((row["raw_bytes"] == 0) is row["domain"]["empty_owner"],
               "original zero-length initial Owner is preserved explicitly")
        observed = row["owner_reference"]
        A.need(set(observed) == {"label", "frame", "pointer", "length", "sha256", "verified_summary"}
               and observed["label"] == row["label"] and observed["length"] == row["raw_bytes"]
               and observed["sha256"] == row["raw_sha256"], "entire original Owner reference")
        session = Path(row["record_directory"])
        relative = session.relative_to(directory)
        A.need(len(relative.parts) == 2 and relative.parts[0] in ("original", "extension"),
               "exact recorded native session directory")
        raw_path = session / "complete-owner" / (row["raw_sha256"] + ".bin.xz")
        seen_owner_paths.add(raw_path)
        cache_key = (raw_path, observed["pointer"])
        if cache_key not in owner_cache:
            packed = custody.bind(raw_path)
            decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
            raw = decoder.decompress(packed)
            A.need(decoder.eof and not decoder.unused_data and len(raw) == row["raw_bytes"]
                   and A.sha(raw) == row["raw_sha256"], "whole original Owner bytes, CRC and exact EOF")
            snapshot = owner.decode_owner(raw, observed["pointer"])
            owner_cache[cache_key] = (owner.verify_snapshot(snapshot), binding.verify_observed_domain(snapshot))
        summary, domain = owner_cache[cache_key]
        A.need(summary == observed["verified_summary"] and domain == row["domain"],
               "original full Owner verifier and current bounded-source domain independently recomputed")
    A.need(seen_owner_paths == set(directory.glob("*/*/complete-owner/*.bin.xz")),
           "every complete original native Owner blob consumed without omission")
    census = {}
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        A.need(not path.is_symlink(), "no substituted raw file")
        raw = custody.bind(path)
        census[str(path.relative_to(directory))] = dict(bytes=len(raw), sha256=A.sha(raw))
    return dict(schema="heptatorch.common2662.sumf32.original-qualification.v1",
        status="PASS_ORIGINAL_F32_QUALIFIER_AND_ALL_RAW_TRANSPORTS", counts=counts,
        original_qualifier=original_proof, producer_files=A.inventory(),
        current_source_observations=len(captures["captures"]), complete_raw_files=census,
        complete_unique_Owner_blobs_redecoded=len(seen_owner_paths),
        native_executed=False, Torch_executed=False,
        original_full_transition_recomputed_claim_changed=False,
        original_two_dtype_FAIL_records_retained=True,
        historical_observed_reference_used=True, fresh_Torch_reference_claimed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    A.need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
           and sys.dont_write_bytecode, "isolated assertion-enabled reader")
    args.output.mkdir(parents=True, exist_ok=False)
    custody = inputs()
    result = dict(status="FAIL", native_executed=False, Torch_executed=False)
    code = 1
    try:
        outer = json.loads(custody.bind(args.record / "report.json"))
        A.need(outer["status"] == "PASS_CURRENT2662_ORIGINAL_SUM17_AND_BOOL2"
               and outer["native_executed"] is True, "actual full producer qualification required")
        request = json.loads(custody.bind(args.record / "arguments.json"))["arguments"]
        _, before = P.complete_binding(Path(request["build_report"]).parent, custody.bind,
                                       request["expected_build_sha256"])
        result = qualify_fusion(args.record, custody)
        _, after = P.complete_binding(Path(request["build_report"]).parent, custody.bind,
                                      request["expected_build_sha256"])
        A.need(before == after, "complete320 paired products and full20 ancestry unchanged around pure read")
        result.update(build_before=before, build_after=after,
                      inputs_unchanged=custody.unchanged(), inputs=custody.rows)
        A.need(result["inputs_unchanged"] is True, "all original proof and raw inputs unchanged")
        code = 0
    except BaseException as failure:
        result.update(status="FAIL", error=dict(type=type(failure).__name__, message=str(failure),
                                                traceback=traceback.format_exc()))
    A.need(not _process_attempts and "torch" not in sys.modules,"no process or Torch during complete independent pure replay")
    result["process_launch_attempts"]=_process_attempts
    dump(args.output / "report.json", result)
    print(json.dumps({key: result.get(key) for key in ("status", "counts", "error")}))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
