#!/usr/bin/env python3
"""Read whole original decoded Owners and their actual backing headers."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
POLICY_PIN={"bytes":12293,"sha256":"70e6e2d24b8298f780934238aea6f46909de4b288bcaca5176c87406d7c60b12"}
READER_PIN={"bytes":34679,"sha256":"c1c804510ec2c9cd79f2da633efe608e2377e3a04493767a901dcc609c61c820"}


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def capacities():
    current=131072
    values=[]
    while True:
        values.append(current)
        if current==1073741824:
            return values
        extra=current if current<=131072 else current//2
        extra=min(extra,1073741824-current)
        extra=(extra+15)&~15
        need(extra>0 and extra<=1073741824-current,"bounded monotone whole native pool recurrence")
        current+=extra


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    evidence=args.evidence.resolve(strict=True)
    output=args.output.absolute()
    need(output==output.resolve() and not output.exists(),"fresh physical-backing observation")
    policy_raw=(HERE/"pool-source-projection.json").read_bytes()
    need(identity(policy_raw)==POLICY_PIN,"complete original native pool source projection")
    policy=json.loads(policy_raw)
    need(identity((HERE/"recover.py").read_bytes())==READER_PIN,"the complete original recovery implementation remains unchanged")
    for row in policy["unchanged_allocator_functions"]:
        need(identity(row["source"].encode("utf-8"))=={key:row[key] for key in ("bytes","sha256")},
             "every complete actual allocator/header function")
    complete_raw=(evidence/"recovery-result.json").read_bytes()
    complete=json.loads(complete_raw)
    need(complete["status"]=="PASS_COMPLETE_ORIGINAL95_FAILURE_EVIDENCE_RECOVERY"
         and complete["original_run"]==49920845865
         and complete["original_job"]==153858762598
         and complete["original_run_conclusion"]=="failure"
         and complete["original_failure_reclassified"] is False
         and complete["zip"]=={"bytes":2414050541,"sha256":"a3e79658ef4fd90a27b9777e360d8ab98903b59ddf92ed852fb71d7618408760"}
         and complete["archive"]["archive"]=={"bytes":5255628800,"sha256":"efe0b6290e106796fbf48f2e5b68f0ff7038a01a5d7a30bff77b1dc60b54922f"},
         "complete original failed ZIP/TAR recovery remains mandatory")
    sequence=capacities()
    selected=[]
    for session in complete["sessions"]:
        for row in session["complete_decoded_owner_payloads"]:
            member=Path(row["path"])
            path=evidence/"decoded-original-owners"/member.with_suffix("")
            raw=path.read_bytes()
            need(identity(raw)=={key:row[key] for key in ("bytes","sha256")},
                 "every complete decoded original Owner remains unchanged")
            observation=dict(original_member=row["path"],complete_identity=identity(raw),
                source_session=session["original_session"],empty=not raw)
            if raw:
                need(len(raw)>=139264+128,"complete native runtime and backing prefixes")
                words=struct.unpack_from("<16Q",raw,139264)
                observation.update(backing_offset=139264,complete_backing_header_hex=raw[139264:139392].hex(),
                    complete_backing_header_words=[dict(byte_offset=139264+8*i,unsigned_decimal=str(value))
                        for i,value in enumerate(words)],
                    backing_tag_hex=raw[139264:139272].hex(),backing_version=words[1],
                    actual_slots=words[2],actual_pool=words[3],free_extent_count=words[4],
                    resize_epoch=words[5],full_size_formula=139264+144+552*words[2]+words[3],
                    complete_size_matches=(len(raw)==139264+144+552*words[2]+words[3]),
                    legacy_pool_power_of_two=(words[3]>0 and words[3]&(words[3]-1)==0),
                    current_native_pool_alignment_and_bound=(16<=words[3]<=1073741824 and words[3]%16==0),
                    exact_current_planner_reachable_pool=words[3] in sequence)
            selected.append(observation)
    need(len(selected)==12 and len({row["original_member"] for row in selected})==12,
         "all nine numeric00 and three numeric01 whole original Owners")
    failed=[row for row in selected if row["complete_identity"]["sha256"]==
            "baa2b2d6ffabf45d1853367396a7ab969399ed0f4075ad023dde1460e20924ac"]
    need(len(failed)==1,"the exact original failed typed-factory Owner is present")
    result=dict(schema="heptatorch.canonical95.original-backing-observation.v1",
        status="PASS_COMPLETE_ORIGINAL_OWNER_BACKING_BYTES_OBSERVED",
        qualification="original-failure-physical-observation-only",source_projection=identity(policy_raw),
        original_complete_recovery=identity(complete_raw),all_original_Owners=selected,
        exact_native_planner_capacity_sequence=sequence,failed_original_Owner=failed[0],
        archived_source_executed=False,native_or_Torch_executed=False,
        original_failure_reclassified=False,original95_qualified=False,public_acceptance="HOLD")
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x") as stream:
        stream.write(canonical(result)+"\n")
    print(canonical(result),flush=True)


if __name__=="__main__":
    main()
