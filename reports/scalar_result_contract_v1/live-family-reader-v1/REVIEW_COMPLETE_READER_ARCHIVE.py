#!/usr/bin/env python3
"""Read every frozen reader-attempt member and every complete proof row."""
import argparse
import collections
import hashlib
import io
import json
import re
import resource
import signal
import sys
import time
import zipfile
import zlib
from pathlib import Path, PurePosixPath

ARCHIVE = {"bytes": 2364831, "sha256": "4239232845edd45309e01c372221ea8b2a0ae85bd31b08339038aa4ada3731f5"}
CENSUS = {"bytes": 18073, "sha256": "1c9bdb818e0fb6918885e9059fe2baae0f9c3cfaaf5c16e1ba28bdfe421ef3ed"}
SOURCE = {"bytes": 15710801, "sha256": "647d8692ce816fc8dba2bb034b53ee0387850ac30bb86c25db75dabe2c270451"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def gitsha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def document(raw):
    def pairs(rows):
        result = {}
        for name, value in rows:
            need(name not in result, "no duplicate JSON key")
            result[name] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("archive", "census", "source", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    args = p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled readback")
    need(not args.output.exists(), "new root readback output")
    started = time.monotonic()
    archive, census_raw, source = args.archive.read_bytes(), args.census.read_bytes(), args.source.read_bytes()
    need(pin(archive) == ARCHIVE and pin(census_raw) == CENSUS and pin(source) == SOURCE, "three entire fixed inputs")
    census = document(census_raw)
    wanted = {r["path"]: r for r in census["members"]}
    need(len(wanted) == census["member_count"] == 54 and census["archive"] == ARCHIVE, "complete54 member census")
    functions = {m[1].decode(): m[0] for m in re.finditer(
        rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n[\s\S]*?^end\n", source, re.M)}
    need(len(functions) == 4482, "whole fixed4482 source")
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        members = {}
        for info in z.infolist():
            path = PurePosixPath(info.filename)
            need(not path.is_absolute() and ".." not in path.parts and str(path) == info.filename and info.filename not in members,
                 "contained unique complete archive member")
            raw = z.read(info)
            want = wanted[info.filename]
            need(pin(raw) == {k: want[k] for k in ("bytes", "sha256")} and len(raw) == info.file_size and
                 gitsha(raw) == want["git_blob_sha"] and info.CRC == want["CRC32"] and info.compress_size == want["compressed_bytes"],
                 "every complete member CRC/SHA/Git/extent")
            members[info.filename] = raw
        need(set(members) == set(wanted) and sum(map(len, members.values())) == census["decoded_bytes"] == 3257122,
             "every entire member and decoded byte accounted")
    attempts = []
    for name, exit_code, proof_rows in [("historical-attempt-v1", 0, 52145), ("historical-full-admission-refusal-v1", 1, 1)]:
        base = "actual/" + name + "/"
        report = document(members[base + "reader-output/REPORT.json"])
        terminal = document(members[base + "TERMINAL.json"])
        request = document(members[base + "REQUEST.json"])
        inputs = document(members[base + "reader-output/READER_INPUTS.json"])
        need(terminal["returncode"] == exit_code and terminal["reaped"] and terminal["EOF"] == {"stdout": True, "stderr": True}
             and terminal["failure"] is None and terminal["termination_actions"] == [], "actual whole exit/reap/EOF")
        need(terminal["formal_aggregate_MemoryMax_gate_observed"] is False, "local reader never relabeled formal aggregate gate")
        for stream in ("stdout", "stderr"):
            raw = members[base + stream + ".bin"]
            need(pin(raw) == terminal["stream_pins"][stream] and len(raw) == terminal["stream_bytes"][stream], "whole actual raw stream")
            if stream == "stdout":
                need(document(raw) == report, "entire actual stdout equals complete report")
            else:
                need(not raw, "actual complete empty stderr")
        need(report["sources"] == inputs and request["inner_seconds"] == 1500 and request["outer_seconds"] == 1800,
             "original diagnostic bounds and entire inner input map")
        outer = {r["path"]: {k: r[k] for k in ("bytes", "sha256")} for r in request["source"]}
        need(outer == inputs, "all actual parent/child source identities")
        for path, expected in inputs.items():
            need(pin(members[base + "source/" + path]) == expected, "every complete actual source snapshot")
        need(set(inputs) == {n[len(base + "source/"):] for n in members if n.startswith(base + "source/")}, "no missing or extra actual source")
        packed = members[base + "reader-output/COMPLETE_PROOF.jsonl.gz"]
        expected = report["complete_proof"]
        need(pin(packed) == expected["gzip"], "whole original complete proof gzip")
        decoder = zlib.decompressobj(31)
        raw = decoder.decompress(packed, 85000001)
        need(len(raw) <= 85000000 and not decoder.unconsumed_tail, "bounded complete proof read")
        raw += decoder.flush()
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and
             pin(raw) == {"bytes": expected["decoded_bytes"], "sha256": expected["decoded_sha256"]}, "strict single gzip CRC/EOF and full proof bytes")
        kinds = collections.Counter()
        for line in io.BytesIO(raw):
            row = document(line)
            need(set(row) == {"kind", "value"}, "entire proof row schema")
            kinds[row["kind"]] += 1
        need(sum(kinds.values()) == expected["rows"] == proof_rows and expected["all_rows_full_readback"] is True,
             "every complete proof JSON row parsed independently")
        closure_results = []
        for path, count in [("COMPLETE_VALUE_CLOSURE.hepta", 16), ("COMPLETE_ORIGINAL_PURETYPE_VALUE_CLOSURE.hepta", 11)]:
            body = members[base + "source/basis/" + path]
            parsed = {m[1].decode(): m[0] for m in re.finditer(
                rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n[\s\S]*?^end\n", body, re.M)}
            need(len(parsed) == count and all(functions.get(n) == b for n, b in parsed.items()), "each complete value body equals actual fixed f16 source")
            closure_results.append({"name": path, "functions": count, "full_equal_to_fixed_f16": True})
        inverse = document(members[base + "source/ORIGINAL_COMPLETE_C10_JOIN_INVERSE.json"])
        original = members[base + "source/basis/ORIGINAL_INDEPENDENT_READER.py"].decode()
        derived = members[base + "source/ORIGINAL_COMPLETE_C10_JOIN.py"].decode()
        need(inverse["before"] == {"pin": pin(original.encode()), "whole_utf8": original}
             and inverse["after"] == {"pin": pin(derived.encode()), "whole_utf8": derived}, "entire C10 extraction endpoints")
        h0, h1 = inverse["ranges"]["helpers"]
        e0, e1 = inverse["ranges"]["enum_header"]
        b0, b1 = inverse["ranges"]["complete_join"]
        joined = "import collections,re\nfrom common import need\n" + original[h0:h1] + "def original_complete_C10_join(n,cases,oracle,cpp,enum):\n " + original[e0:e1] + original[b0:b1] + " return join,dict(counts)\n"
        need(joined == derived, "complete original C10 helpers/enum/join reconstructed exactly")
        if exit_code == 0:
            need(report["status"] == "PASS_HISTORICAL_COMPLETE_POPULATION_PREFIX_ONLY" and report["error"] is None
                 and report["result"]["complete_live_family_gate"] is False and len(report["result"]["unclassified_historical_frames"]) == 65,
                 "historical partial fixture scope retained")
        else:
            need(report["status"] == "FAIL_COMPLETE_INDEPENDENT_LIVE_READER" and "original formal1500/1800/aggregate4GiB/nice19 producer request" in report["error"],
                 "whole actual formal-admission refusal retained")
        need(report["runtime_qualified"] is False and report["native_executed"] is False and report["Torch_executed"] is False
             and report["production_registry_changed"] is False, "no native execution or promotion by readback")
        attempts.append({"name": name, "actual_terminal": terminal, "proof": expected, "all_complete_proof_row_kinds": dict(kinds),
                         "whole_source_snapshots": len(inputs), "value_closures_bound_to_fixed_runtime": closure_results,
                         "entire_C10_extraction_inverse_verified": True, "source_supervisor": inputs["RUN_READER_DIAGNOSTIC.py"]})
    need(args.archive.read_bytes() == archive and args.census.read_bytes() == census_raw and args.source.read_bytes() == source, "all fixed inputs unchanged")
    report = {"schema": "heptatorch.root.complete-independent-reader-attempt-readback.v1", "status": "PASS_ALL54_MEMBERS_AND_ALL52146_PROOF_ROWS",
              "archive": ARCHIVE, "census": CENSUS, "source": SOURCE, "members": 54, "decoded_archive_bytes": 3257122,
              "attempts": attempts, "elapsed_seconds": time.monotonic() - started, "native_executed": False, "source_model_reexecuted": False,
              "runtime_qualified": False, "all_fixed_inputs_unchanged": True}
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(raw)
    need(args.output.read_bytes() == raw, "entire root readback report")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("90-second complete readback bound")))
    signal.alarm(90)
    main()
