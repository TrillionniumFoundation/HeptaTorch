#!/usr/bin/env python3
"""Export whole freshly validated 3204/3205 sources with the original byte codec."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import zlib
HERE = Path(__file__).resolve().parent
PHYSICAL = ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")

def need(ok, reason):
    if not ok:
        raise AssertionError("original boundary failure recovery: " + reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "no duplicate JSON keys")
        result[key] = value
    return result

def parse_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_keys,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def binary_chunks(member, raw, role):
    """Transmit every original byte as one complete zlib stream, never as parsed numerical results."""
    compressed = zlib.compress(raw, 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed, len(raw) + 1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError("whole original report zlib EOF")
    restored += decoder.flush()
    if restored != raw:
        raise ValueError("whole original report roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    count = (len(encoded) + 16383) // 16384
    return [dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member,
        role=role, complete_identity=identity(raw), compressed_identity=identity(compressed),
        encoding="base64-zlib", chunk_index=index, chunk_count=count, text_offset=offset,
        chunk_text_sha256=identity(encoded[offset:offset + 16384].encode("ascii"))["sha256"],
        complete_zlib_EOF_and_byte_roundtrip=True,
        encoded=encoded[offset:offset + 16384])
        for index, offset in enumerate(range(0, len(encoded), 16384))]

def encoded_bound(raw_bytes):
    """Conservative zlib-without-dictionary and base64 extent for a complete source."""
    need(type(raw_bytes) is int and raw_bytes >= 0, "nonnegative complete source byte count")
    fixed = raw_bytes + (raw_bytes >> 3) + (raw_bytes >> 8) + (raw_bytes >> 9) + 4
    stored = raw_bytes + (raw_bytes >> 5) + (raw_bytes >> 7) + (raw_bytes >> 11) + 7
    compressed = max(fixed, stored) + 6
    return dict(raw_bytes=raw_bytes, zlib_bytes=compressed,
                base64_bytes=4 * ((compressed + 2) // 3))


def read(path):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path == path.resolve(strict=True) and not path.is_symlink()
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary exact source export input")
    raw = path.read_bytes()
    after = path.lstat()
    physical = {key: str(getattr(before,key)) for key in PHYSICAL}
    need(len(raw) == before.st_size and physical == {key: str(getattr(after,key)) for key in PHYSICAL},
         "whole stable source export input")
    return raw, physical


def dump(path, value):
    raw = (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete source export receipt")
    need(read(path)[0] == raw, "whole source export receipt readback")
    return identity(raw)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "exact isolated source-only CPython")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    source, output = args.source.resolve(strict=True), args.output.resolve()
    need(source.is_dir() and not output.exists() and not output.is_relative_to(source),
         "fresh separate complete source export receipts")
    output.mkdir(parents=True,exist_ok=False)
    contract_raw, contract_physical = read(HERE/"contract.json")
    own_raw, own_physical = read(Path(__file__).resolve(strict=True))
    c = parse_json(contract_raw)
    need(c["schema"] == "heptatorch.current-f32-small-reduce.whole-source-export-contract.v1"
         and c["qualification"] == "HOLD" and c["source_only"] is True
         and c["export_members"] == ["current3204/aggregate.hepta","candidate3205/aggregate.hepta"],
         "fixed source-only export contract")
    result = dict(schema="heptatorch.current-f32-small-reduce.whole-source-export.v1",
        status="FAIL_COMPLETE_SOURCE_EXPORT",qualification="HOLD",source_only=True,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        numerical_qualified=False,runtime_qualified=False,full_pytorch_rewrite_complete=False,
        source_contract=identity(contract_raw),source_module=identity(own_raw),
        source_root=str(source),files={},exports=[],actual_run=None)
    retained = {}
    try:
        bounds = {name: encoded_bound(c["files"][name]["bytes"]) for name in c["export_members"]}
        need(c["encoded_bounds"] == bounds
             and c["maximum_encoded_bytes_per_file"] == max(row["base64_bytes"] for row in bounds.values())
             and c["maximum_encoded_bytes_total"] == sum(row["base64_bytes"] for row in bounds.values()),
             "complete exact zlib/base64 capacity derived from fixed whole source lengths")
        result["encoded_bounds"] = bounds
        for relative in c["files"]:
            path = Path(relative)
            need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == relative,
                 "exact canonical full source role")
            raw, physical = read(source/path)
            expected = c["files"][relative]
            if expected is not None:
                need(identity(raw) == expected, "whole fixed actual source identity")
            retained[relative] = (raw,physical)
            result["files"][relative] = dict(identity=identity(raw),physical=physical)
        parent = retained["current3204/aggregate.hepta"][0]
        candidate = retained["candidate3205/aggregate.hepta"][0]
        parent_copy = read(source/"candidate3205/parent3204.hepta")
        need(parent_copy[0] == parent, "entire parent copy retained by the actual producer")
        validation = parse_json(retained["validation.json"][0])
        original = parse_json(retained["current3204/report.json"][0])
        successor = parse_json(retained["candidate3205/source-admission.json"][0])
        need(validation["schema"] == "heptatorch.current-f32-small-reduce.fresh-source-validation.v1"
             and validation["status"] == "PASS_FRESH_EXACT3204_AND_BOUNDED3205_SOURCE_ONLY"
             and validation["baseline_commit"] == c["baseline_commit"]
             and validation["parent3204"] == original["source"] == identity(parent)
             and validation["source"] == successor["source"] == identity(candidate)
             and validation["complete_original3204_admission"] == original
             and validation["complete_bounded3205_admission"] == successor
             and validation["complete_original_source_stages_reexecuted"] is True
             and validation["qualification"] == "HOLD"
             and all(validation[key] is False for key in
                 ("compiler_executed","native_executed","Torch_executed","runtime_qualified",
                  "numerical_qualified","previous_qualification_transferred","full_pytorch_rewrite_complete")),
             "whole same-execution complete original source validation")
        need(original["status"] == "PASS_COMPLETE_SOURCE_SSA_DAG_ARITY_AND_INVERSE_ONLY"
             and original["functions"] == 3204 and original["whole_parent_inverse"] is True
             and original["all_new_and_changed_SSA_blocks_checked"] is True
             and original["all_call_arities_and_DAG_checked"] is True
             and original["native_built"] is original["native_executed"] is original["numerical_qualified"] is False
             and successor["status"] == "PASS_COMPLETE_BOUNDED_SOURCE_STRUCTURE_ONLY"
             and successor["parent"] == identity(parent) and successor["functions"] == 3205
             and successor["unchanged_original_functions"] == 3202
             and successor["whole_parent_global_inverse"] is successor["whole_parent_positional_inverse"] is True
             and successor["complete_call_DAG_and_arities"] is True,
             "all actual parent and bounded successor source conditions")
        run, attempt, head = os.environ["GITHUB_RUN_ID"],os.environ["GITHUB_RUN_ATTEMPT"],os.environ["GITHUB_SHA"]
        need(run.isdecimal() and attempt.isdecimal() and int(run) > 0 and int(attempt) > 0
             and len(head) == 40 and all(ch in "0123456789abcdef" for ch in head),
             "actual source export run identity")
        result["actual_run"] = dict(id=int(run),attempt=int(attempt),head=head)
        rows, encoded_total = [], 0
        for relative,(raw,physical) in retained.items():
            if relative not in c["export_members"]:
                continue
            chunks = binary_chunks(relative,raw,c["role"])
            encoded = sum(len(row["encoded"]) for row in chunks)
            compressed = chunks[0]["compressed_identity"]["bytes"]
            need(compressed <= bounds[relative]["zlib_bytes"]
                 and encoded == 4 * ((compressed + 2) // 3)
                 and encoded <= bounds[relative]["base64_bytes"] <= c["maximum_encoded_bytes_per_file"],
                 "whole compressed and base64 source fits its mathematically derived capacity")
            encoded_total += encoded
            need(encoded_total <= c["maximum_encoded_bytes_total"], "whole bounded source export without truncation")
            rows.extend(chunks)
            result["exports"].append(dict(path=relative,identity=identity(raw),chunks=len(chunks),
                                          encoded_bytes=encoded,safe_bound=bounds[relative],
                                          complete_bytes_retained=True))
        for relative,(raw,physical) in retained.items():
            need(read(source/relative) == (raw,physical), "all complete input bytes and physical receipts unchanged")
        need(read(source/"candidate3205/parent3204.hepta") == parent_copy,
             "complete original parent copy unchanged")
        need(read(HERE/"contract.json") == (contract_raw,contract_physical)
             and read(Path(__file__).resolve(strict=True)) == (own_raw,own_physical),
             "whole export source and contract unchanged")
        result.update(status="PASS_COMPLETE_ACTUAL3204_AND3205_SOURCE_BYTES_EXPORTED",
                      encoded_bytes=encoded_total,complete_files=len(c["export_members"]),complete_input_files=len(retained),
                      whole_validation_inputs_read_and_retained_in_original_source_tree=True)
        for row in rows:
            print(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    except BaseException as error:
        result.update(status="FAIL_COMPLETE_SOURCE_EXPORT",
                      failure=dict(type=type(error).__name__,message=str(error)))
        raise
    finally:
        result["receipt"] = "report.json"
        dump(output/"report.json",result)
        print(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)


if __name__ == "__main__":
    main()
