#!/usr/bin/env python3
"""Archive complete, already produced retained96 evidence without executing any tested runtime."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import tarfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def exact_file(path, expected=None):
    path=Path(path)
    before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1, str(path)
    data=path.read_bytes()
    after=path.lstat()
    identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink)
    assert identity(before)==identity(after) and len(data)==after.st_size, str(path)
    pin={"bytes":len(data),"sha256":sha(data)}
    if expected is not None:
        assert pin==expected, (str(path),pin,expected)
    return data,pin,{"device":after.st_dev,"inode":after.st_ino,"bytes":after.st_size,
                     "mtime_ns":after.st_mtime_ns,"ctime_ns":after.st_ctime_ns,
                     "mode":stat.S_IMODE(after.st_mode),"nlink":after.st_nlink}

def enumerate_files(root):
    root=Path(root)
    assert root.is_dir() and not root.is_symlink(), str(root)
    rows=[]
    for parent,dirs,files in os.walk(root,followlinks=False):
        dirs.sort()
        files.sort()
        for name in dirs:
            p=Path(parent)/name
            assert p.is_dir() and not p.is_symlink(), str(p)
        for name in files:
            p=Path(parent)/name
            s=p.lstat()
            assert stat.S_ISREG(s.st_mode) and s.st_nlink==1, str(p)
            rows.append(str(p.relative_to(root)))
    return sorted(rows)

def check_process(value):
    p=value["process"]
    assert value["all_inputs_unchanged"] is True
    assert p["exit_code"]==0 and p["started"] is True
    assert p["stdout_EOF"] is True and p["stderr_EOF"] is True and p["stderr_bytes"]==0
    assert p["forced_cleanup"] is False
    assert not p["cleanup_errors"] and not p["running_descendants_after_cleanup"]
    assert not p["terminated_process_groups"]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--config",required=True)
    a=p.parse_args()
    config_bytes,config_pin,_=exact_file(a.config)
    config=json.loads(config_bytes)
    assert config["schema"]=="heptatorch.retained96.complete-data-archive.r148.v2"
    output=Path(config["output"])
    assert not output.exists(), str(output)
    assert os.statvfs(output.parent).f_bavail*os.statvfs(output.parent).f_frsize >= 2147483648
    checked={}
    for name,row in sorted(config["expected_files"].items()):
        raw,pin,_=exact_file(row["path"],row["pin"])
        checked[name]={"path":row["path"],**pin}
    source=json.loads(exact_file(config["roots"]["source"]+"/report.json")[0])
    assert source["status"]=="PASS_COMPLETE_RETAINED96_NATIVE_SOURCE_AND_REFERENCE_READBACK"
    modes={}
    for mode in ("native","replay"):
        root=Path(config["roots"][mode])
        outer,outer_pin,_=exact_file(root/"report.json")
        value=json.loads(outer)
        check_process(value)
        assert value["mode"]==mode
        expected_status="PASS_96_NATIVE_F64_RETAINED_OPTIMIZER_INTERACTIONS"
        if mode=="replay":
            expected_status+="_FULL_RAW_REPLAY"
        assert value["status"]==expected_status
        raw,inner_pin,_=exact_file(root/"execution"/"report.json",value["report"])
        inner=json.loads(raw)
        assert inner["status"]==value["status"]
        assert inner["mode"]==mode
        assert inner["cases"]==inner["sessions"]==96 and inner["failed_cases"]==0
        assert inner["native_sha256"]==config["native_sha256"]
        assert inner["actual_backward_calls"]==160 and inner["genuine_Saved_errors"]==16
        assert inner["actual_optimizer_constructor_rejections"]==16
        assert inner["actual_forward_calls"]==112 and inner["actual_sgd_calls"]==80
        assert inner["actual_zero_none_calls"]==inner["actual_zero_inplace_calls"]==32
        assert inner["all_frames_and_Owner_bytes_preserved"] is True
        assert inner["all_Saved_retain_and_lifetime_fields_observed"] is True
        assert inner["all_SGD_gradient_zero_and_Version_interactions_observed"] is True
        assert inner["all16_consumer_Saved_refusals_observed"] is True
        assert inner["original_Model84words8tables_unchanged"] is True
        assert inner["full_pytorch_rewrite_complete"] is False
        modes[mode]={"outer":outer_pin,"inner":inner_pin,"cases":inner["cases"],
                     "frames":inner["frames"],"owner_reads":inner["owner_reads"],
                     "native_executed_here":inner["native_executed_here"],
                     "Torch_executed_here":inner["Torch_executed_here"]}
    assert modes["native"]["native_executed_here"] is True
    assert modes["native"]["Torch_executed_here"] is False
    assert modes["replay"]["native_executed_here"] is False
    assert modes["replay"]["Torch_executed_here"] is False
    census={alias:enumerate_files(root) for alias,root in sorted(config["roots"].items())}
    assert sum(map(len,census.values()))<=20000
    total=sum((Path(config["roots"][alias])/relative).stat().st_size
              for alias,paths in census.items() for relative in paths)
    assert total<=2147483648, total
    output.mkdir()
    archive=output/"complete-evidence.tar.gz"
    entries=[]
    with archive.open("xb") as stream:
        with gzip.GzipFile(filename="",mode="wb",fileobj=stream,compresslevel=6,mtime=0) as zipped:
            with tarfile.open(mode="w|",fileobj=zipped,format=tarfile.PAX_FORMAT) as tar:
                for alias,paths in census.items():
                    for relative in paths:
                        original=Path(config["roots"][alias])/relative
                        data,pin,identity=exact_file(original)
                        assert len(data)<=268435456, str(original)
                        name=alias+"/"+relative
                        header=tarfile.TarInfo(name)
                        header.size=len(data)
                        header.mode=identity["mode"]
                        header.mtime=0
                        header.uid=header.gid=0
                        header.uname=header.gname=""
                        tar.addfile(header,io.BytesIO(data))
                        entries.append({"archive_path":name,"original_path":str(original),
                                        **pin,"identity":identity})
                manifest={"schema":"heptatorch.retained96.complete-data-inventory.r148.v2",
                          "config":config_pin,"roots":config["roots"],"entries":entries}
                manifest_bytes=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
                header=tarfile.TarInfo("complete-file-manifest.json")
                header.size=len(manifest_bytes)
                header.mode=420
                header.mtime=0
                tar.addfile(header,io.BytesIO(manifest_bytes))
    assert archive.stat().st_size<=268435456
    for alias,paths in census.items():
        assert enumerate_files(config["roots"][alias])==paths, alias
    for entry in entries:
        _,pin,identity=exact_file(entry["original_path"],
                                 {"bytes":entry["bytes"],"sha256":entry["sha256"]})
        assert identity==entry["identity"], entry["original_path"]
    with (output/"complete-file-manifest.json").open("xb") as stream:
        stream.write(manifest_bytes)
    manifest_gzip=gzip.compress(manifest_bytes,compresslevel=9,mtime=0)
    with (output/"complete-file-manifest.json.gz").open("xb") as stream:
        stream.write(manifest_gzip)
    with tarfile.open(archive,"r:gz") as tar:
        actual=[]
        for member in tar:
            assert member.isfile()
            raw=tar.extractfile(member).read()
            actual.append((member.name,len(raw),sha(raw),member.mode))
    expected=[(row["archive_path"],row["bytes"],row["sha256"],row["identity"]["mode"])
              for row in entries]
    expected.append(("complete-file-manifest.json",len(manifest_bytes),sha(manifest_bytes),420))
    assert actual==expected
    archive_pin=exact_file(archive)[1]
    result={"schema":"heptatorch.retained96.complete-data-archive-result.r148.v2",
            "status":"PASS_COMPLETE_ALREADY_PRODUCED_EVIDENCE_ARCHIVE",
            "archive":{"path":str(archive),**archive_pin},
            "manifest":{"path":str(output/"complete-file-manifest.json"),
                        "bytes":len(manifest_bytes),"sha256":sha(manifest_bytes)},
            "manifest_gzip":{"path":str(output/"complete-file-manifest.json.gz"),
                             "bytes":len(manifest_gzip),"sha256":sha(manifest_gzip)},
            "complete_file_count":len(entries),"complete_logical_bytes":total,
            "root_counts":{alias:len(paths) for alias,paths in census.items()},
            "all_original_files_reread_unchanged":True,
            "archive_all_members_independently_read_back":True,
            "checked_expected_files":checked,"mode_reports":modes,
            "native_executed_here":False,"Torch_executed_here":False,
            "runtime_or_reference_rerun_here":False,
            "global_promotion":False,"full_pytorch_rewrite_complete":False}
    with (output/"report.json").open("x") as stream:
        json.dump(result,stream,sort_keys=True,indent=2)
        stream.write("\n")
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":
    main()
