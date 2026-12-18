#!/usr/bin/env python3
"""Recover every original binary96 report byte and rerun its unchanged predicates.

This is a data-only reader. It never starts native code, Torch or a reference
collector. Python integers and Decimal retain all original JSON number tokens.
"""
import argparse, ast, base64, decimal, hashlib, json, stat, sys, textwrap, zlib
from pathlib import Path

BOUND = {}
EMPTY = hashlib.sha256(b"").hexdigest()
JOB = "1a287c7ba1e-774e-4704"
SOURCE = dict(bytes=11126583, sha256="dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a")
IMAGE = dict(bytes=12533760, sha256="e60c66ed129c5d8b5ed6956af5c8ea4343a1461491ca8591158f1bf06e043d98")
STAGES = ["source-and-full-physical-reference", "help-run", "help-gate_stage",
          "complete96-native", "complete96-replay"]

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def stable(path):
    path = Path(path)
    a = path.lstat()
    need(path.is_absolute() and path.resolve() == path and not path.is_symlink()
         and stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "ordinary complete input " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable whole read " + str(path))
    return raw

def bind(path, wanted=None):
    path = Path(path).absolute()
    raw = stable(path)
    got = pin(raw)
    need(wanted is None or got == wanted, "complete fixed bytes " + str(path))
    need(str(path) not in BOUND or BOUND[str(path)] == got, "input identity changed " + str(path))
    BOUND[str(path)] = got
    return raw

def reject_constant(value):
    raise ValueError("non-finite JSON token " + value)

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object member " + key)
        result[key] = value
    return result

def parse(raw, exact_numbers=False):
    return json.loads(raw, parse_int=int,
                      parse_float=decimal.Decimal if exact_numbers else float,
                      parse_constant=reject_constant, object_pairs_hook=unique_pairs)

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(raw)
    need(stable(path) == raw, "complete output readback " + str(path))

def save_json(path, value):
    save(path, (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode())

def process_ok(receipt, label):
    need(receipt.get("started") is True and receipt.get("exit_code") == 0
         and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
         and receipt.get("stderr_bytes") == 0 and receipt.get("stderr_sha256") == EMPTY,
         "complete original successful process " + label)
    need(not any(receipt.get(k) for k in ("timed_out", "forced_cleanup", "execution_error",
         "resource_violation", "cleanup_errors", "terminated_process_groups",
         "running_descendants_after_cleanup")), "original process limits and cleanup " + label)

def stream_ok(raw, receipt, stream, label):
    need(pin(raw) == dict(bytes=receipt[stream + "_bytes"], sha256=receipt[stream + "_sha256"]),
         "entire original process " + stream + " " + label)

def unwrap_response(raw):
    response = parse(raw)
    need(not response.get("isError"), "successful original tool response")
    if isinstance(response.get("structuredContent"), dict):
        return response["structuredContent"]
    values = [x["text"] for x in response["content"] if x["type"] == "text"]
    need(len(values) == 1, "one complete original response payload")
    return parse(values[0])

def function(raw, name):
    source = raw.decode()
    nodes = [node for node in ast.parse(source).body
             if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete original function " + name)
    return ast.get_source_segment(source, nodes[0]).encode()

def big_integer_count(value):
    count = 0
    pending = [value]
    while pending:
        current = pending.pop()
        if type(current) is int:
            count += abs(current) > (1 << 53)
        elif isinstance(current, dict):
            pending.extend(current.values())
        elif isinstance(current, list):
            pending.extend(current)
    return count

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unoptimized isolated standard-library-only lossless reader")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--config-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config_raw = bind(args.config)
    need(pin(config_raw)["sha256"] == args.config_sha256, "whole immutable readback configuration")
    config = parse(config_raw)
    bind(Path(__file__).resolve(), config["reader"])
    root = Path(config["input_root"])
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    need(config["schema"] == "heptatorch.original-binary96.lossless-complete-readback.r151.v1"
         and config["job_id"] == JOB and config["source"] == SOURCE and config["native"] == IMAGE,
         "one original baseline3397 execution scope")
    chunks = config["entries"]
    need(len(chunks) == 43 and len({entry["name"] for entry in chunks}) == 43,
         "all43 distinct complete transport chunks")
    input_raw = {}
    for entry in chunks + config["auxiliary"]:
        name = entry["name"]
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,
             "bounded input member " + name)
        input_raw[name] = bind(root / name, {k: entry[k] for k in ("bytes", "sha256")})
    restored = {}
    transport_records = []
    for i, definition in enumerate(config["transports"]):
        pieces = sorted((entry for entry in chunks if entry["name"].startswith("chunks/" + str(i) + "/")),
                        key=lambda entry: entry["name"])
        offset = 0
        data = bytearray()
        for entry in pieces:
            piece = parse(input_raw[entry["name"]])
            raw = base64.b64decode(piece["data_base64"], validate=True)
            need(piece["path"] == definition["path"] and piece["version"] == definition["version"]
                 and piece["size"] == definition["gzip"]["bytes"] and piece["offset"] == offset
                 and piece["next_offset"] == offset + len(raw)
                 and len(raw) == min(65536, definition["gzip"]["bytes"] - offset)
                 and hashlib.sha256(raw).hexdigest() == piece["chunk_sha256"]
                 and piece["eof"] is (piece["next_offset"] == definition["gzip"]["bytes"]),
                 "complete contiguous fixed-version independent chunk " + entry["name"])
            data.extend(raw)
            offset = piece["next_offset"]
        gzip = bytes(data)
        need(definition["next"] == offset == definition["gzip"]["bytes"]
             and pin(gzip) == definition["gzip"], "whole original gzip " + definition["name"])
        need(0 < definition["raw"]["bytes"] < 128 * 1024 * 1024, "bounded whole original report")
        decoder = zlib.decompressobj(31)
        raw = decoder.decompress(gzip, definition["raw"]["bytes"] + 1)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
             and decoder.flush() == b"" and pin(raw) == definition["raw"],
             "single complete gzip EOF, CRC and whole source bytes " + definition["name"])
        save(out / "gzip" / (str(i) + ".json.gz"), gzip)
        save(out / "restored" / definition["name"], raw)
        restored[definition["name"]] = raw
        transport_records.append(dict(name=definition["name"], chunks=len(pieces),
                                      raw=pin(raw), gzip=pin(gzip), complete_version=definition["version"]))
    need(len(restored) == 3, "exactly all original transports")
    outer = parse(input_raw["actual-outer.json"])
    need(outer["status"] == "PASS_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_NATIVE_AND_REPLAY"
         and outer["source"] == SOURCE and outer["native"] == IMAGE
         and outer["cases"] == 96 and outer["numeric_cases"] == 85 and outer["refusal_controls"] == 11
         and outer["actual_backward_calls"] == 237 and outer["genuine_Saved_errors"] == 12
         and outer["all_complete_inputs_unchanged"] is True and outer["complete_results_equal"] is True
         and outer["complete_original_controller_resource_and_numeric_predicates_unchanged"] is True
         and outer["native_execution_requested"] is True and outer["Torch_executed"] is False
         and outer["new_cold_build_executed"] is False and outer["original_reference_rerun"] is False,
         "complete original execution admission and exact population")
    for record, definition in zip(outer["transports"], config["transports"]):
        need(record["name"] == definition["name"] and record["raw"] == definition["raw"]
             and record["transport"]["path"] == definition["path"]
             and record["transport"]["gzip"] == definition["gzip"], "outer whole original transport binding")
    process_ok(outer["process"], "outer")
    members = parse(restored["source-controller-and-streams.json"])
    need(len(members) == 57 and len({member["name"] for member in members}) == 57,
         "all57 complete original source/controller/stream members")
    files = {}
    for member in members:
        name = member["name"]
        need(not Path(name).is_absolute() and ".." not in Path(name).parts, "bounded original bundle member")
        raw = member["text"].encode()
        need(pin(raw) == member["pin"], "whole original bundled file " + name)
        save(out / "bundle" / name, raw)
        files[name] = raw
    controller = parse(files["runtime/report.json"])
    source = parse(files["runtime/source-check/report.json"])
    need(pin(files["runtime/report.json"]) == outer["source_controller"]
         and pin(files["runtime/source-check/report.json"]) == outer["source_check"],
         "outer binds complete source proof and runtime controller")
    need(controller["status"] == "PASS_COMPLETE_COMBINED3397_ORIGINAL_BINARY96_NATIVE_AND_FULL_RAW_REPLAY"
         and controller["source"] == SOURCE and controller["native_image"] == IMAGE
         and controller["complete_results_equal"] is True
         and controller["all_complete_source_inputs_unchanged"] is True
         and controller["Torch_executed"] is False and controller["new_cold_build_executed"] is False,
         "whole original successful controller")
    need(source["status"] == "PASS_COMPLETE_SOURCE_ONLY" and source["actual_cases"] == 96
         and len(source["source_inputs"]) == 402 and len(source["actual_reference_corruptions"]) == 12
         and source["all_inputs_unchanged"] is True
         and source["all84_descriptor_words_and8_tables_retained"] is True
         and source["original_resource_thresholds_unchanged"] is True
         and source["native_executed"] is False and source["Torch_executed"] is False
         and source["numerical_qualification"] is False, "whole original source and custody gates")
    bridge = source["actual_complete_protocol_bridge"]
    old3368 = bridge["complete_original3368_protocol_proof"]
    old3271 = old3368["complete_original3271_protocol_proof"]
    for value, status, key in ((bridge, "PASS_COMPLETE_CURRENT_PROTOCOL_SOURCE_BRIDGE", "new_corruption_controls"),
                               (old3368, "PASS_COMPLETE_CURRENT_PROTOCOL_SOURCE_BRIDGE", "new_corruption_controls"),
                               (old3271, "PASS_COMPLETE_PROTOCOL_SOURCE_BRIDGE", "corruption_controls")):
        need(value["status"] == status and len(value[key]) == 6
             and value["all_inputs_unchanged"] is True
             and value["original_numeric_Owner_reference_and_resource_predicates_unchanged"] is True
             and value["native_executed"] is False and value["Torch_executed"] is False
             and value["numerical_qualification"] is False, "all complete original protocol proofs and controls")
    need(len(bridge["complete_protocol_closures"]["current3397"]) == 472
         and len(bridge["changed_inherited_closure"]) == 7
         and bridge["added_inherited_closure"] == [], "entire current protocol closure")
    cold = bridge["complete_current_cold_source_admission"]
    need(cold["source"] == SOURCE and cold["native"] == IMAGE and cold["units_per_build"] == 29
         and cold["products_per_build"] == 94 and cold["cold_builds_repeated"] is False,
         "exact original same-image complete paired cold admission")
    need([stage["label"] for stage in controller["stages"]] == STAGES, "all five original actual stages")
    stage_records = []
    for stage in controller["stages"]:
        label, receipt = stage["label"], stage["process"]
        process_ok(receipt, label)
        prefix = "runtime/controls/" + label + "/"
        need(parse(files[prefix + "runner.json"]) == receipt
             and parse(files[prefix + "complete-process.json"]) == receipt,
             "complete original stage receipt equality " + label)
        for stream in ("stdout", "stderr"):
            stream_ok(files[prefix + "runner." + stream], receipt, stream, label)
        stage_records.append(dict(label=label, process=pin(files[prefix + "runner.json"]),
                                  stdout=pin(files[prefix + "runner.stdout"]),
                                  stderr=pin(files[prefix + "runner.stderr"]), exit_code=receipt["exit_code"]))
    need(parse(files["launcher/process/runner.json"]) == outer["process"]
         and parse(files["launcher/process/terminal.json"]) == outer["process"],
         "whole launcher process receipt equality")
    for stream in ("stdout", "stderr"):
        stream_ok(files["launcher/process/runner." + stream], outer["process"], stream, "launcher")
    before, after = input_raw["basis-controller3368.py"], input_raw["current-controller3397.py"]
    inverse = parse(input_raw["controller-inverse.json"])
    need(files["runtime/whole-controller-inverse.json"] == input_raw["controller-inverse.json"]
         and pin(before) == inverse["original"] and pin(after) == inverse["effective"]
         and inverse["whole_original_source_inverse"] is True, "whole exact original controller inverse")
    restored_controller = after.decode()
    for edit in reversed(inverse["edits"]):
        need(restored_controller.count(edit["after"]) == edit["count"], "whole inverse edit cardinality")
        restored_controller = restored_controller.replace(edit["after"], edit["before"])
    need(restored_controller.encode() == before, "every original10684 controller byte restored")
    need(len(inverse["unchanged_functions"]) == 10, "all ten original controller/resource functions")
    for name, wanted in inverse["unchanged_functions"].items():
        left, right = function(before, name), function(after, name)
        need(left == right and pin(right) == wanted, "unchanged whole original resource function " + name)
    start = before.index(b" for mode in ('native','replay'):")
    end = before.index(b" for root,inventory in ", start)
    block = before[start:end]
    need(block in after and pin(block) == inverse["complete_original_native_and_replay_block"],
         "whole original native and replay comparison block unchanged")
    start = block.index(b"  expected='PASS_96_F64_BINARY_BOUNDED_GATE'")
    end = block.index(b"  reports[mode]=report;", start)
    original_predicates = textwrap.dedent(block[start:end].decode())
    save(out / "unchanged-original-report-predicates.py", original_predicates.encode())
    reports = {}
    counts = {}
    for mode in ("native", "replay"):
        raw = restored[mode + "/report.json"]
        report = parse(raw, exact_numbers=True)
        need(pin(raw) == controller[mode]["report"], "whole original " + mode + " report identity")
        exec(compile(original_predicates, "<unchanged-original96-report-predicates>", "exec",
                     dont_inherit=True, optimize=0), {"need": need, "mode": mode, "report": report})
        need(report["source_sha256"] == SOURCE["sha256"] and report["native_sha256"] == IMAGE["sha256"]
             and report["Torch_executed_here"] is False and report["full_pytorch_rewrite_complete"] is False
             and report["source_reference_and_cold_inputs_unchanged"] is True
             and report["all_Saved_retain_and_lifetime_fields_observed"] is True
             and report["all_frames_and_Owner_bytes_preserved"] is True
             and report["no_broader_rank_layout_or_resource_contract_qualification_claimed"] is True,
             "complete original " + mode + " image, lifetime and scope")
        rows = report["results"]
        need(len(rows) == 96 and [row["result"]["id"] for row in rows] == list(range(96)),
             "every original ordered case wrapper")
        need(sum(row["result"]["numerical_PyTorch_equivalence"] is True for row in rows) == 85
             and sum(row["result"]["numerical_PyTorch_equivalence"] is False for row in rows) == 11
             and sum(row["result"]["actual_backward_calls"] for row in rows) == 237
             and sum(row["result"]["genuine_saved_errors"] for row in rows) == 12,
             "unchanged85 numerical11 refusals237 backwards12 Saved errors")
        frames = sum(row["transport"]["frames"] for row in rows)
        owners = sum(row["transport"]["owner_reads"] for row in rows)
        need(frames == report["frames"] == controller[mode]["frames"] == outer[mode + "_frames"] == 16295
             and owners == report["owner_reads"] == controller[mode]["owner_reads"]
             == outer[mode + "_Owner_reads"] == 45183, "all original frames and complete Owner reads")
        big = big_integer_count(report)
        need(big > 0, "actual wide integer observations parsed without binary64 conversion")
        reports[mode] = report
        counts[mode] = dict(cases=96, frames=frames, Owner_reads=owners,
                            complete_report=pin(raw), integers_above_binary64_exact_range=big)
    need(reports["native"]["results"] == reports["replay"]["results"],
         "entire96 independently reconstructed results and all original raw streams")
    tree_raw = files["launcher/complete-output-tree.json"]
    tree = parse(tree_raw)
    need(len(tree) == outer["complete_output_tree"]["files"] == 7743
         and pin(tree_raw) == outer["complete_output_tree"]["identity"], "complete original7743-file census")
    for name, raw in files.items():
        if name.startswith("runtime/"):
            wanted = tree[name[len("runtime/"):]]
            need(pin(raw) == {k: wanted[k] for k in ("bytes", "sha256")}, "whole member in output census " + name)
    for mode in ("native", "replay"):
        wanted = tree[mode + "/execution/report.json"]
        need(pin(restored[mode + "/report.json"]) == {k: wanted[k] for k in ("bytes", "sha256")},
             "entire numerical report in original output census")
    terminal = unwrap_response(input_raw["terminal-response.json"])
    need(terminal["job_id"] == JOB and terminal["state"] == "succeeded" and terminal["exit_code"] == 0
         and terminal["output_complete"] is True and terminal["output_durable"] is True
         and terminal["terminal_publication_confirmed"] is True
         and terminal["automatic_retry"] is False and terminal["cancelled"] is False
         and terminal["timed_out"] is False, "authoritative original durable terminal")
    streams = unwrap_response(input_raw["process-read-response.json"])
    need(streams["job_id"] == JOB, "same actual original stdout/stderr job")
    for stream, size in (("stdout", 4754), ("stderr", 0)):
        need(terminal["log_bytes"][stream] == dict(seen=size, stored=size)
             and terminal["log_synced"][stream] is True and terminal["log_truncated"][stream] is False
             and terminal["log_errors"][stream] is None, "complete durable " + stream)
        value = streams[stream]
        raw = bytes.fromhex(value["bytes_hex"])
        need(value["offset"] == 0 and value["next_offset"] == value["size"] == len(raw) == size
             and value["eof"] is True and raw == value["text"].encode(), "lossless whole durable " + stream)
        save(out / "durable" / stream, raw)
    for path, wanted in BOUND.items():
        need(pin(stable(Path(path))) == wanted, "every full reader input unchanged " + path)
    result = dict(schema="heptatorch.original-binary96.lossless-complete-readback.r151.v1",
        status="PASS_COMPLETE_ORIGINAL_BINARY96_LOSSLESS_NATIVE_AND_REPLAY_READBACK",
        job_id=JOB, source=SOURCE, native=IMAGE, cases=96, numeric_cases=85, refusal_controls=11,
        actual_backward_calls=237, genuine_Saved_errors=12, counts=counts, stages=stage_records,
        full_transports=transport_records, source_controller_and_stream_members=57,
        whole_original_source_check=pin(files["runtime/source-check/report.json"]),
        full_source_inputs=402, current_protocol_closure_functions=472,
        original_protocol_corruption_controls=18, original_reference_corruption_controls=12,
        original_controller_inverse=pin(input_raw["controller-inverse.json"]),
        whole_original_report_comparison_block=pin(block), original_predicates_executed_unmodified=True,
        entire_results_equal_with_arbitrary_precision_integers_and_decimal=True,
        complete_original_output_tree=pin(tree_raw), original_output_tree_files=7743,
        original_remote_execution_succeeded=True, terminal=terminal,
        all_complete_inputs_unchanged=True, inputs=BOUND,
        native_executed_by_this_reader=False, Torch_executed_by_this_reader=False,
        original_reference_rerun=False, new_cold_build_executed=False,
        all_individual_remote_raw_tree_bytes_downloaded=False,
        complete_remote_raw_tree=outer["group"], default_runtime_promoted=False,
        full_pytorch_rewrite_complete=False, earlier_unknown_jobs_replayed=False)
    save_json(out / "report.json", result)
    files_out = {p.relative_to(out).as_posix(): pin(stable(p))
                 for p in sorted(out.rglob("*")) if p.is_file()}
    save_json(out / "complete-output-index.json", files_out)
    print(json.dumps({k: result[k] for k in ("status", "cases", "numeric_cases", "refusal_controls",
                      "actual_backward_calls", "genuine_Saved_errors", "counts")}), flush=True)

if __name__ == "__main__":
    main()
