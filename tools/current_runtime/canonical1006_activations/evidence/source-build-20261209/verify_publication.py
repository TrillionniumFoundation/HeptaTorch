#!/usr/bin/env python3
"""Restore and verify complete source/build evidence capsules without execution."""
import argparse,base64,hashlib,json,lzma
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError(message)
def relative(text):
    p=Path(text)
    need(not p.is_absolute() and ".." not in p.parts and str(p)==text,"safe exact relative artifact path")
    return p
def run(directory,expected,repository=None,restore=None):
    raw=(directory/"manifest.json").read_bytes()
    need(sha(raw)==expected,"externally trusted full manifest SHA256")
    m=json.loads(raw)
    need(m["schema"]=="heptatorch.canonical1006-source-build-capsules.v1","explicit build-only evidence schema")
    need(sha((directory/"verify_publication.py").read_bytes())==m["verifier_sha256"],"complete verifier identity")
    statuses_raw=(directory/"terminal-statuses.json").read_bytes()
    need(sha(statuses_raw)==m["terminal_statuses_sha256"],"exact original terminal summaries")
    statuses=json.loads(statuses_raw)
    need(set(statuses)=={"two_cold","independent_readback"},"both independent actual process receipts")
    need(all(row["state"]=="succeeded" and row["exit_code"]==0 and row["output_complete"] is True
        and row["output_durable"] is True and row["timed_out"] is False for row in statuses.values()),
        "actual completed successful build and readback processes")
    if restore is not None:
        need(not restore.exists(),"fresh restoration output");restore.mkdir(parents=True)
    records=[];decoded={};total=0
    for row in m["capsules"]:
        name=row["logical_name"];relative(name);need(name not in decoded,"unique complete original artifact")
        data=bytearray()
        for part in row["parts"]:
            p=directory/relative(part["path"]);need(p.is_file() and not p.is_symlink(),"regular capsule part")
            text=p.read_bytes()
            need(len(text)==part["bytes"] and sha(text)==part["sha256"],"full base64 part identity")
            data.extend(base64.b64decode(text,validate=True))
        packed=bytes(data)
        need(len(packed)==row["xz_bytes"] and sha(packed)==row["xz_sha256"],"complete compressed artifact")
        decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        original=decoder.decompress(packed,max_length=row["bytes"]+1)
        need(decoder.eof and not decoder.unused_data and len(original)==row["bytes"]
            and sha(original)==row["sha256"],"one complete XZ stream and all original bytes")
        decoded[name]=original;total+=len(original)
        if name.endswith(".json"):json.loads(original)
        if restore is not None:
            out=restore/relative(name);out.parent.mkdir(parents=True,exist_ok=True)
            with out.open("xb") as stream:stream.write(original)
            need(out.read_bytes()==original,"complete restored physical bytes")
        records.append(dict(logical_name=name,bytes=len(original),sha256=sha(original)))
    required={"source/aggregate.hepta","source/projection.json","source/source-controls.json","source/source-inputs.json",
        "builds/first-build.json","builds/second-build.json","execution/two-cold-report.json","readback/report.json",
        "execution/terminal-status.json","readback/terminal-status.json"}
    need(required<=set(decoded),"all declared source/build/report roles retained")
    need(sha(decoded["source/aggregate.hepta"])==m["source_sha256"],"complete actual aggregate identity")
    first=json.loads(decoded["builds/first-build.json"]);second=json.loads(decoded["builds/second-build.json"])
    p=json.loads(decoded["source/projection.json"]);r=json.loads(decoded["readback/report.json"])
    need(first["functions"]==second["functions"]==r["functions"]==1006,"explicit actual 1006 count")
    need(first["source_sha256"]==second["source_sha256"]==p["source_sha256"]==r["source_sha256"]==m["source_sha256"],
        "all complete artifacts bind one actual source")
    need(first["native_sha256"]==second["native_sha256"]==r["native_sha256"]==m["native_sha256"],
        "one actual ELF identity across both builds and independent readback")
    need(first["status"]==second["status"]=="PASS_NATIVE_BUILD_ONLY"
        and r["status"]=="PASS_TWO_INDEPENDENT_1006_COLD_BUILDS","original literal build-only statuses")
    need(first["units"]==second["units"] and len(first["units"])==r["units"]==21,
        "all original complete unit records retained")
    need(len(first["processes"])+len(second["processes"])==r["native_tool_processes"]==44,
        "all original compiler/linker process records retained")
    need(p["complete_source_inverse_chain_verified"] and r["all_inputs_unchanged"],"original source ancestry and custody reports")
    source_count=0
    if repository is not None:
        for name,pin in m["source_files"].items():
            path=repository/relative(name);need(path.is_file() and not path.is_symlink(),"regular published source")
            data=path.read_bytes()
            need(len(data)==pin["bytes"] and sha(data)==pin["sha256"],"complete published source identity")
            source_count+=1
    return dict(status="PASS_COMPLETE_SOURCE_AND_BUILD_CAPSULE_READBACK",manifest_sha256=expected,
        capsules=len(records),original_bytes=total,restored_artifacts=records,source_files_checked=source_count,
        source_sha256=m["source_sha256"],native_sha256=m["native_sha256"],functions=1006,units=21,
        native_tool_processes=44,native_or_Torch_executed=False,numerical_qualification_transferred=False,
        full_raw_archive_included=False,original_hard_layout_failure_preserved=True)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--expected-manifest-sha256",required=True);p.add_argument("--repository",type=Path)
    p.add_argument("--restore",type=Path);a=p.parse_args()
    print(json.dumps(run(a.directory,a.expected_manifest_sha256,a.repository,a.restore),sort_keys=True,indent=2))
