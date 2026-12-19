#!/usr/bin/env python3
"""Recover every original profile file without changing any historical identity record."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import stat
import zlib

def need(ok, message):
    if not ok:
        raise ValueError(message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
def read(path):
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and path.resolve(strict=True)==path,
         "complete canonical single-link recovery input")
    raw=path.read_bytes();b=path.lstat()
    need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==
         (b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),
         "recovery source unchanged")
    return raw
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    source=a.source.resolve(strict=True)
    descriptor=json.loads(read(source/"reassembly.json"))
    result_raw=read(source/"archive-report.json")
    need(pin(result_raw)==descriptor["original_report"],"entire original archive producer report")
    result=json.loads(result_raw)
    need(result["status"]=="PASS_COMPLETE_ORIGINAL_PROFILE_FILES_ARCHIVED"
         and result["records"]==111 and result["actual_v3_files"]==95 and result["failed_v2_files"]==16,
         "complete original source/profile file populations")
    need(all(result[k] is False for k in ("native_executed","Torch_executed","process_memory_accessed",
         "original_fourteen_field_qualification","original35_numerically_qualified")),
         "preserve original source/file-only scope")
    need(descriptor["gzip"]==result["gzip"]==dict(bytes=2254062,sha256="6c992c8f3f486ac06386cc079d55f148fa58fd7f2f9e3901d5859b0571c2aa10")
         and descriptor["raw"]==result["raw"]==dict(bytes=8398982,sha256="934c8cb5c076003fbd659a49691d9e9055d4b0179aad93b00d6561846988d205")
         and descriptor["index"]==result["index"]==dict(bytes=78078,sha256="df196febecb4d373d571711a867cb7dc58148f3151ac0686f7c106c54e58916f"),
         "whole archive, original JSON and complete index pins")
    blocks=[];at=0;source_records={}
    for part in descriptor["parts"]:
        relative=Path(part["path"])
        need(not relative.is_absolute() and ".." not in relative.parts and part["offset"]==at,
             "complete ordered nonoverlapping recovery segments")
        encoded=read(source/relative)
        need(encoded.endswith(b"\n") and b"\n" not in encoded[:-1],"one canonical base64 line")
        block=base64.b64decode(encoded[:-1],validate=True)
        need(base64.b64encode(block)+b"\n"==encoded
             and pin(block)==dict(bytes=part["bytes"],sha256=part["sha256"]),
             "every complete original segment hash")
        blocks.append(block);at+=len(block);source_records[part["path"]]=pin(encoded)
    packed=b"".join(blocks)
    need(pin(packed)==descriptor["gzip"] and at==2254062,"complete gzip bytes and SHA256")
    need(packed[:4]==b"\x1f\x8b\x08\x00","the fixed single-member no-option gzip header")
    decoder=zlib.decompressobj(wbits=31)
    raw=decoder.decompress(packed,8398983)
    need(decoder.eof and decoder.unused_data==b"" and decoder.unconsumed_tail==b"",
         "complete single gzip member with original CRC32/ISIZE and exact EOF")
    raw+=decoder.flush()
    need(pin(raw)==descriptor["raw"],"all original JSON bytes and SHA256")
    document=json.loads(raw)
    need(document["schema"]=="heptatorch.original35.profile-complete-originals.v1"
         and len(document["records"])==111
         and document["original_75_source_files_retained"] is True
         and document["no_original_file_changed"] is True,"whole original archive schema")
    need(not a.output.exists() and a.output.parent.resolve(strict=True)==a.output.parent,
         "new independent recovery directory")
    a.output.mkdir()
    def write(path,data,mode=0o644):
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as stream:stream.write(data)
        path.chmod(mode)
        need(read(path)==data and stat.S_IMODE(path.lstat().st_mode)==mode,
             "complete recovery bytes and original mode")
    write(a.output/"complete-profile-originals.json.gz",packed)
    write(a.output/"complete-profile-originals.json",raw)
    members={};records={}
    roots={"actual-v3":"/tmp/HeptaTorch-original35-common3700-full-profile-H-v3",
           "failed-v2":"/tmp/HeptaTorch-original35-common3700-full-profile-H-v2"}
    for record in document["records"]:
        relative=Path(record["relative_scope"])
        need(not relative.is_absolute() and ".." not in relative.parts
             and relative.parts[0] in roots and relative.as_posix() not in members,
             "every unique original archive path")
        need(record["path"]==str(Path(roots[relative.parts[0]]).joinpath(*relative.parts[1:])),
             "every member names its original physical file")
        content=base64.b64decode(record["content_base64"],validate=True)
        need(pin(content)==dict(bytes=record["bytes"],sha256=record["sha256"]),
             "complete original member bytes and digest")
        physical=record["physical_identity"]
        need(all(type(physical[k]) is int for k in ("device","inode","mode","links","bytes","mtime_ns","ctime_ns"))
             and physical["mode"]==record["mode"] and physical["links"]==1
             and physical["bytes"]==len(content),"all original integer physical identity fields preserved")
        need(0<=record["mode"]<=0o777,"original regular-file mode")
        write(a.output/"restored"/relative,content,record["mode"])
        members[relative.as_posix()]=content
        records[relative.as_posix()]={k:v for k,v in record.items() if k!="content_base64"}
    need(sum(n.startswith("actual-v3/") for n in members)==95
         and sum(n.startswith("failed-v2/") for n in members)==16,"all95 successful and16 failed original files")
    index=enc(dict(schema="heptatorch.original35.profile-complete-index.v1",files=records))
    need(pin(index)==descriptor["index"],"whole original index reconstructed byte exact from all original records")
    write(a.output/"index.json",index)
    phase_summary={}
    for scope in ("actual-v3","failed-v2"):
        outer=json.loads(members[scope+"/report.json"])
        expected_status=("PASS_COMPLETE_CURRENT3700_ORIGINAL35_SOURCE_PROFILE_ONLY" if scope=="actual-v3"
                         else "FAIL_COMPLETE_CURRENT3700_SOURCE_PROFILE_ONLY")
        need(outer["status"]==expected_status and len(outer["processes"])==3,
             "the complete original successful or failed outer report")
        need(outer["native_executed"] is False and outer["Torch_executed"] is False
             and outer["process_memory_accessed"] is False
             and outer["original_fourteen_field_qualification"] is False
             and outer["original35_numerically_qualified"] is False,
             "no original numerical scope promotion")
        status=[]
        for phase in outer["processes"]:
            prefix=scope+"/"+phase["name"]+"-process/"
            request=members[prefix+"request.json"]
            terminal=json.loads(members[prefix+"terminal.json"])
            stdout,stderr=members[prefix+"runner.stdout"],members[prefix+"runner.stderr"]
            need(terminal==phase and phase["request"]==pin(request)
                 and phase["stdout"]==pin(stdout) and phase["stderr"]==pin(stderr)
                 and phase["stdout_EOF"] is True and phase["stderr_EOF"] is True
                 and phase["started"] is True and phase["timed_out"] is False
                 and phase["timeout_seconds"]==1200,"every original request, terminal and complete stream joins")
            req=json.loads(request)
            need(req["timeout_seconds"]==1200 and req["argv"][:4]==["/usr/bin/python3","-I","-S","-B"],
                 "original isolated child invocation and time budget")
            status.append(phase["exit_code"])
        need(status==([0,0,0] if scope=="actual-v3" else [0,0,1]),
             "all original source/failed-path execution results preserved")
        phase_summary[scope]=status
    outer=json.loads(members["actual-v3/report.json"])
    profile_raw=members["actual-v3/actual-profile/profile.json"]
    admit_raw=members["actual-v3/actual-profile/admission.json"]
    need(pin(profile_raw)==result["profile"]==outer["profile"]
         and pin(admit_raw)==result["admission"]==outer["admission"],
         "the complete5312 profile and954135 admission match the actual outer receipt")
    profile,admit=json.loads(profile_raw),json.loads(admit_raw)
    need(admit["profile"]==profile and admit["profile_sha256"]==pin(profile_raw)["sha256"]
         and admit["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and admit["original35_numerically_qualified"] is False
         and admit["numerical_qualification_transferred"] is False
         and profile["numerical_qualification_granted"] is False
         and profile["functions"]==3700 and profile["units"]==32,"complete actual source/file admission scope")
    payload=json.loads(members["actual-v3/exact-payload.json"])
    need(len(payload["source"])==51 and len(payload["copy"])==24
         and set(outer["source_members"])==set(payload["source"])
         and set(outer["physical_copy_sources"])==set(payload["copy"]),
         "all original51 plus24 frozen source roles")
    for name,row in payload["source"].items():
        content=members["actual-v3/repository/"+name]
        need(content==row["content"].encode() and pin(content)==row["pin"]==outer["source_members"][name],
             "all complete staged producer source bytes")
    for name,row in payload["copy"].items():
        content=members["actual-v3/repository/"+name]
        need(pin(content)==outer["physical_copy_sources"][name]["pin"]
             and pin(content)["sha256"]==row["pin"]["sha256"],
             "all original copied source bytes and recorded origin pins")
    need(b"FileNotFoundError" in members["failed-v2/complete-profile-admission-process/runner.stderr"]
         and b"partition/rng03.hepta" in members["failed-v2/complete-profile-admission-process/runner.stderr"],
         "the complete earlier physical-path failure remains")
    for name,content in members.items():
        need(read(a.output/"restored"/name)==content,"all111 recovered originals completely reread")
    summary=dict(schema="heptatorch.original35.profile-independent-complete-readback.v1",
        status="PASS_COMPLETE111_ORIGINAL_FILES_AND_PROCESS_JOIN",
        gzip=pin(packed),raw=pin(raw),index=pin(index),records=111,actual_v3_files=95,failed_v2_files=16,
        original_phase_results=phase_summary,source_files=75,profile=pin(profile_raw),admission=pin(admit_raw),
        complete_member_pins={name:dict(bytes=row["bytes"],sha256=row["sha256"],mode=row["mode"])
                              for name,row in records.items()},
        complete_original_integer_identity_records_preserved=True,
        recovery_copy_not_original_inode=True,recovered_original_inodes_fabricated=False,
        all_source_members_and_original_process_streams_joined=True,
        complete_gzip_CRC_ISIZE_EOF=True,all_members_completely_reread=True,
        original_fourteen_field_qualification=False,original35_numerically_qualified=False,
        compiler_native_Torch_or_Owner_capture_executed=False)
    write(a.output/"readback-report.json",enc(summary))
    print(json.dumps({k:summary[k] for k in ("status","records","gzip","raw","index",
        "original_phase_results","profile","admission","original35_numerically_qualified")},sort_keys=True))
if __name__=="__main__":main()
