#!/usr/bin/env python3
"""Recover two complete original truth Owner cases without native reexecution."""
import argparse
import base64
import hashlib
import json
import lzma
import os
from pathlib import Path
import re
import sys
import types

INPUT = {"path":"continuation/truth_owner_original_artifact_readback_v1/input.json","blob_sha":"70286ff04eac4ae3640e612c492f074b5079d956","bytes":2529,"sha256":"235784cd3cec0872e56bba2fd565186e33697bc2754e2b6cd4f8ab18f4f183cb"}
LIMITS = {"max_single_range_bytes":33554432,"max_transferred_bytes":134217728,"max_requests":256,"cache_block_bytes":1048576,"max_cache_bytes":12582912,"max_archive_members":200000,"max_member_bytes":16777216,"max_selected_bytes":67108864,"max_console_stderr_bytes":65536}

def need(value, label):
    if not value:
        raise ValueError(label)

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()}

def check(raw, pin, label):
    got = identity(raw)
    need(got["bytes"] == pin["bytes"] and got["sha256"] == pin["sha256"]
         and ("blob_sha" not in pin or got["blob_sha"] == pin["blob_sha"]), label)

def load_exact(root, pin):
    path = root / pin["path"]
    need(path.resolve(strict=True) == path and not path.is_symlink(), "exact regular program path")
    raw = path.read_bytes()
    need(set(("blob_sha","bytes","sha256")) <= set(pin), "full source identity contract")
    check(raw, pin, "complete original file identity")
    return raw

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False)+"\n").encode("ascii")

def save(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "whole saved readback")
    return {"path":path.name, **identity(raw)}

def selectors_for(case, ordinal):
    prefix = "truth-native/cases/"+case["id"]+"/"
    return [{"role":"c%d-%s"%(ordinal, role),"suffix":prefix+suffix,"json":False} for role,suffix in (
        ("result","result.json"), ("index","native/owners/index.json"),
        ("summary","native/owners/SUMMARY.json"), ("transport","native/transport.json"),
        ("requests","native/requests.frames.bin"), ("responses","native/responses.frames.bin"))]

def read_complete(reader, source, selectors, limits, directory, state):
    need(not directory.exists(), "fresh selection destination")
    directory.mkdir()
    remaining = limits["max_selected_bytes"]-state["attempted"]
    need(remaining >= 0, "whole selection budget")
    selected = reader.selected_members(source, selectors, dict(limits, max_selected_bytes=remaining), directory)
    state["attempted"] += selected["attempted_selected_bytes"]
    state["complete"] += selected["complete_selected_bytes"]
    state["selections"].append(selected)
    save(directory/"complete-selection.json", encode(selected))
    need(all(row["status"] == "COMPLETE_ORIGINAL_MEMBER" for row in selected["members"]),
         "every requested original member must be complete")
    return {row["role"]:directory/row["retained"]["path"] for row in selected["members"]}

def member_json(path):
    return json.loads(path.read_bytes())

def valid_index(value, case, maximum):
    need(type(value) is list and 1 <= len(value) <= maximum, "complete bounded Owner index array")
    labels = set()
    for ordinal,row in enumerate(value):
        need(type(row) is dict and type(row["frame"]) is int and row["frame"] >= 0,
             "original frame ordinal")
        need(type(row["pointer"]) is int and 0 < row["pointer"] < 2**64
             and type(row["length"]) is int and row["length"] > 0, "whole pointer and length")
        need(type(row["label"]) is str and row["label"] not in labels, "unique original snapshot labels")
        labels.add(row["label"])
        need(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is not None
             and row["raw"] == row["sha256"]+".owner.xz", "exact immutable original compressed Owner")
        need(type(row["census"]) is dict and row["census"]["path"] == "census-%04d.json"%ordinal,
             "fixed complete census basename")
    need(set(case["expected_failure_pair"]) <= labels
         and {"root-created","before-five-truth-operations","after-five-truth-operations",
              "all-public-handles-released"} <= labels, "complete original failure and release snapshots")
    need(all(a["frame"] <= b["frame"] for a,b in zip(value,value[1:])), "original snapshot frame order")

def compare_pair(left, right, restored):
    a,b = restored[left["raw"]],restored[right["raw"]]
    equal = a == b
    first = next((i for i,(x,y) in enumerate(zip(a,b)) if x != y), None)
    if first is None and len(a) != len(b):
        first = min(len(a),len(b))
    count = sum(x != y for x,y in zip(a,b)) + abs(len(a)-len(b))
    return {"before_label":left["label"],"after_label":right["label"],
            "before_frame":left["frame"],"after_frame":right["frame"],
            "before_pointer":left["pointer"],"after_pointer":right["pointer"],
            "before_length":left["length"],"after_length":right["length"],
            "before_identity":identity(a),"after_identity":identity(b),
            "whole_bytes_equal":equal,"pointer_equal":left["pointer"] == right["pointer"],
            "length_equal":left["length"] == right["length"],
            "complete_differing_byte_count":count,"first_differing_byte_offset":first,
            "original_unchanged_owner_predicate":equal and left["pointer"] == right["pointer"]
                and left["length"] == right["length"]}

def metadata_admission(reader, config, token, directory):
    outputs = {}
    for role,relative in (
        ("original-run","/actions/runs/"+str(config["original_run"])),
        ("original-job","/actions/jobs/"+str(config["original_job"])),
        ("original-artifact","/actions/artifacts/"+str(config["original_artifact"]))):
        raw,value = reader.api_json(config["repository"],relative,token)
        save(directory/(role+".json"),raw)
        outputs[role] = value
    run,job,artifact = (outputs[k] for k in ("original-run","original-job","original-artifact"))
    need(run["id"] == config["original_run"] and run["head_sha"] == config["original_head"]
         and run["path"] == config["original_workflow"] and run["run_attempt"] == 1
         and run["status"] == "completed" and run["conclusion"] == config["original_conclusion"]
         and run["event"] == "push" and run["head_branch"] == "hia/continuation-20261215"
         and run["repository"]["full_name"] == config["repository"]
         and run["head_repository"]["full_name"] == config["repository"], "exact original completed failure run")
    need(job["id"] == config["original_job"] and job["run_id"] == config["original_run"]
         and job["head_sha"] == config["original_head"] and job["run_attempt"] == 1
         and job["status"] == "completed" and job["conclusion"] == config["original_conclusion"],
         "exact original completed failure job")
    need(artifact["id"] == config["original_artifact"] and artifact["name"] == config["original_artifact_name"]
         and artifact["size_in_bytes"] == config["original_artifact_bytes"] and artifact["expired"] is False
         and artifact["digest"] == config["original_artifact_declared_digest"]
         and artifact["workflow_run"]["id"] == config["original_run"]
         and artifact["workflow_run"]["head_sha"] == config["original_head"],
         "exact original unexpired artifact metadata")
    return {"metadata_GETs":3,"original_run":run["id"],"original_job":job["id"],
            "original_artifact":artifact["id"],"original_head":run["head_sha"]}

def run(config, reader, output, report):
    controls = reader.selftest(config["limits"])
    need(controls["status"] == "PASS" and len(controls["checks"]) == 12
         and controls["actual_HTTP"] is False, "all twelve original bounded range controls")
    save(output/"original-range-controls.json",encode(controls))
    report["actual_range_controls"] = controls
    token = os.environ.get("GH_TOKEN","")
    need(bool(token), "available read-only Actions token")
    report["admission"] = metadata_admission(reader,config,token,output)
    url = reader.signed_artifact_url(config["repository"],config["original_artifact"],token)
    report["artifact_redirect_requests"] = 1
    source = reader.RangeFile(config["original_artifact_bytes"],
                             reader.actual_fetch(url,config["original_artifact_bytes"]),config["limits"])
    state = {"attempted":0,"complete":0,"selections":[]}
    report["selection"] = state
    try:
        initial_selectors = sum((selectors_for(case,i) for i,case in enumerate(config["cases"])),[])
        initial = read_complete(reader,source,initial_selectors,config["limits"],output/"initial",state)
        index_rows = []
        dynamic = []
        for i,case in enumerate(config["cases"]):
            result_raw = initial["c%d-result"%i].read_bytes()
            check(result_raw,case["result"],"whole case report anchored in original native79 report")
            result = json.loads(result_raw)
            need(result["id"] == case["id"] and result["status"] == "FAIL_NATIVE_TRUTH_PRESERVED"
                 and result["native_execution_performed"] is True and not result["retention"]
                 and result["primary"]["message"] == "truth conversion preserves every original Owner byte and pointer",
                 "original Owner failure preserved")
            rows = member_json(initial["c%d-index"%i])
            valid_index(rows,case,config["owner_limits"]["records_per_case"])
            check(initial["c%d-index"%i].read_bytes(), result["complete_release"]["index"],
                  "complete Owner index anchored in whole original result")
            summary = member_json(initial["c%d-summary"%i])
            need(summary == result["complete_release"] and summary["full_owner_reads"] == len(rows)
                 and summary["only_descriptor_pages_remain"] is True
                 and summary["all_eight_tables_checked"] is True, "complete original release summary")
            transport = member_json(initial["c%d-transport"%i])
            need(transport["exit_code"] == 0 and transport["process_stopped"] is True
                 and transport["clean_eof"] is True and not transport["cleanup_errors"]
                 and transport["attempted_frames"] == transport["completed_frames"]
                 and transport["stderr"]["bytes"] == transport["stdout_after_responses"]["bytes"] == 0,
                 "original native process completed and stopped")
            prefix = "truth-native/cases/"+case["id"]+"/native/owners/"
            for n,row in enumerate(rows):
                dynamic.append({"role":"c%d-census-%04d"%(i,n),"suffix":prefix+row["census"]["path"],"json":False})
            for name in sorted({row["raw"] for row in rows}):
                dynamic.append({"role":"c%d-owner-%s"%(i,name[:-9]),"suffix":prefix+name,"json":False})
            index_rows.append(rows)
        originals = read_complete(reader,source,dynamic,config["limits"],output/"owners",state)
        raw_total = 0
        report["cases"] = []
        for i,(case,rows) in enumerate(zip(config["cases"],index_rows)):
            restored = {}
            compressed = []
            for n,row in enumerate(rows):
                census_raw = originals["c%d-census-%04d"%(i,n)].read_bytes()
                check(census_raw,row["census"],"whole original census identity")
                census = json.loads(census_raw)
                need(census["label"] == row["label"] and census["frame"] == row["frame"]
                     and set(census["all_eight_live_tables"]) == {str(k) for k in range(1,9)},
                     "whole original census frame and all eight tables")
                if row["raw"] not in restored:
                    length = row["length"]
                    need(length <= config["owner_limits"]["max_raw_owner_bytes"]
                         and raw_total+length <= config["owner_limits"]["max_total_raw_owner_bytes"],
                         "bounded complete Owner decompression")
                    raw_total += length
                    packed = originals["c%d-owner-%s"%(i,row["raw"][:-9])].read_bytes()
                    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ,
                        memlimit=config["owner_limits"]["lzma_memory_bytes"])
                    raw = decoder.decompress(packed,max_length=length+1)
                    need(decoder.eof and not decoder.unused_data and len(raw) == length
                         and hashlib.sha256(raw).hexdigest() == row["sha256"],
                         "complete original Owner XZ EOF length and SHA256")
                    restored[row["raw"]] = raw
                    compressed.append({"name":row["raw"],"compressed_identity":identity(packed),
                                       "complete_raw_identity":identity(raw)})
                need(len(restored[row["raw"]]) == row["length"],"every original snapshot length")
            labels = {row["label"]:row for row in rows}
            pairs = [("before-five-truth-operations","after-five-truth-operations")]
            if "after-independent-item-control" in labels:
                pairs.append(("after-five-truth-operations","after-independent-item-control"))
            comparisons = [compare_pair(labels[a],labels[b],restored) for a,b in pairs]
            expected_pair = tuple(case["expected_failure_pair"])
            failed = next(value for pair,value in zip(pairs,comparisons) if pair == expected_pair)
            need(failed["original_unchanged_owner_predicate"] is False,
                 "whole originals reproduce the exact recorded failure")
            report["cases"].append({"id":case["id"],"original_status":"FAIL_NATIVE_TRUTH_PRESERVED",
                "original_result_identity":case["result"],"complete_index":rows,
                "complete_compressed_Owners":compressed,"comparisons":comparisons,
                "original_failure_pair":list(expected_pair),"actual_original_bytes_recovered":True})
        report["complete_raw_owner_bytes"] = raw_total
        report["status"] = "PASS_COMPLETE_TWO_ORIGINAL_OWNER_CASES"
    finally:
        report["range_transport"] = {"transferred":source.transferred,
            "requested_bytes":source.requested_bytes,"reserved_body_bytes":source.reserved_body_bytes,
            "complete_attempts":source.attempts,"complete_ranges":source.ranges}

def bundle_originals(output):
    files = []
    for path in sorted(output.rglob("*")):
        if not path.is_file() or path.name in ("complete-original-members.json","report.json","console-summary.json"):
            continue
        need(not path.is_symlink() and path.resolve(strict=True) == path, "regular retained original")
        raw = path.read_bytes()
        files.append({"path":path.relative_to(output).as_posix(),"identity":identity(raw),
                      "base64":base64.b64encode(raw).decode("ascii")})
    return {"schema":"heptatorch.truth-owner.complete-original-members.v1",
            "whole_files":files,"whole_file_count":len(files),
            "selected_members_not_truncated":True,"native_reexecution":False}

def emit(output,limit):
    tag = "TRUTH-OWNER-ORIGINAL"
    used = 0
    records = []
    for role,name in (("report","report.json"),("complete-originals","complete-original-members.json"),
                      ("range-controls","original-range-controls.json")):
        path = output/name
        if not path.is_file():
            packets = [(tag+"-MISSING "+json.dumps({"role":role,"path":name},sort_keys=True)+"\n").encode("ascii")]
        else:
            raw = path.read_bytes()
            parts = [raw[i:i+24576] for i in range(0,len(raw),24576)] or [b""]
            head = {"role":role,"identity":identity(raw),"parts":len(parts)}
            packets = [(tag+"-COMPLETE "+json.dumps(head,sort_keys=True)+"\n").encode("ascii")]
            for i,part in enumerate(parts):
                packets.append((tag+"-PART "+json.dumps({"role":role,"index":i,
                    "bytes":len(part),"sha256":hashlib.sha256(part).hexdigest(),
                    "base64":base64.b64encode(part).decode("ascii")},sort_keys=True)+"\n").encode("ascii"))
            size = sum(map(len,packets))
            if used+size > limit-73728:
                packets = [(tag+"-INDEX_ONLY "+json.dumps({"role":role,"identity":identity(raw),
                    "path":name,"reason":"complete file retained in always-uploaded artifact; fixed console budget"},
                    sort_keys=True)+"\n").encode("ascii")]
        size = sum(map(len,packets))
        need(used+size <= limit-73728,"single fixed console budget")
        used += size
        for packet in packets:
            sys.stdout.buffer.write(packet)
        records.append({"role":role,"console_bytes":size})
    sys.stdout.buffer.flush()
    save(output/"console-summary.json",encode({"total_bytes":used,"limit":limit,"roles":records}))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output",required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve(strict=True).parents[2]
    config = json.loads(load_exact(root,INPUT))
    need(config["limits"] == LIMITS and config["console_limit"] == 2097152
         and [c["id"] for c in config["cases"]] ==
            ["float32-scalar-positive_zero","complex128-multi-transposed"],"fixed source contract")
    module_raw = load_exact(root,config["reader"])
    reader = types.ModuleType("truth_owner_original_range_reader")
    reader.__file__ = str(root/config["reader"]["path"])
    sys.modules[reader.__name__] = reader
    exec(compile(module_raw,reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
    output = Path(args.output).absolute()
    need(output.resolve() == output and not output.exists(),"fresh bounded original recovery destination")
    output.mkdir(parents=True)
    report = {"schema":"heptatorch.truth-owner.original-artifact-readback.v1","status":"FAIL_RETAINED",
              "input":INPUT,"original_run":config["original_run"],"original_job":config["original_job"],
              "original_head":config["original_head"],"actual_CPython":True,"actual_native":False,
              "actual_Torch":False,"native_qualification_granted":False,"full_PyTorch_qualification":False,
              "whole_archive_digest_verified":False,"original_statuses_reclassified":False,
              "limits":config["limits"],"owner_limits":config["owner_limits"],"primary":None}
    try:
        run(config,reader,output,report)
    except BaseException as error:
        report["primary"] = {"type":type(error).__name__,"message":str(error)}
    finally:
        save(output/"report.json",encode(report))
        save(output/"complete-original-members.json",encode(bundle_originals(output)))
        emit(output,config["console_limit"])
    return 0 if report["status"] == "PASS_COMPLETE_TWO_ORIGINAL_OWNER_CASES" else 1

if __name__ == "__main__":
    sys.exit(main())
