#!/usr/bin/env python3
"""Verify every member of the independently materialized official 876-case archive."""
from pathlib import Path,PurePosixPath
import argparse,collections,gzip,hashlib,io,json,os,stat,struct,sys,tarfile,time,zipfile
STEM="HeptaTorch_FourAxis2904_Complete876_CI_Originals_v1.tar.gz"
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
def identity(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,"ordinary independent input")
    return {k:getattr(s,k)for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--artifact",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
    need(not a.output.exists(),"fresh output");a.output.mkdir(parents=True)
    started=time.monotonic();before=identity(a.artifact);raw=a.artifact.read_bytes()
    need(len(raw)==293205372 and sha(raw)=="0d5be0cd46bdd40cafe3891bd6cb41d546ff3816ef371df6a43aec87354e1d19","whole official Library ZIP identity")
    end=raw.rfind(b"PK\x05\x06")
    need(end>=0 and end+22+struct.unpack_from("<H",raw,end+20)[0]==len(raw),"complete ZIP EOF")
    disk,cd_disk,per_disk,count,cd_size,cd_offset=struct.unpack_from("<4H2I",raw,end+4)
    need(disk==cd_disk==0 and per_disk==count==3 and cd_offset+cd_size==end,"unspanned complete ZIP directory")
    names=[STEM,STEM+".manifest.jsonl.gz",STEM+".verification.json"]
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        entries=z.infolist();need([x.filename for x in entries]==names and entries[0].header_offset==0,"exact ZIP namespace")
        need(all(not x.is_dir() and not(x.flag_bits&1)for x in entries),"ordinary unencrypted ZIP entries")
        payload={n:z.read(n)for n in names}
    archive=payload[STEM];compressed=payload[names[1]];verified=json.loads(payload[names[2]])
    need(len(archive)==290466852 and sha(archive)=="2df58891c7c425de57047cfff4c41c280139c66c63a672a8706d132449e754f3","whole original gzip")
    need(len(compressed)==2736891 and sha(compressed)=="6a07617fe7fb18b1e56709ce490a907efe036038278047953bde53415217e867","whole original manifest")
    need(verified["status"]=="PASS_COMPLETE_EVIDENCE_TAR_READBACK" and verified["entries"]==38120 and verified["files"]==35972 and verified["original_bytes"]==813752038 and verified["exclusions"]==[] and verified["all_original_paths_bytes_modes_and_links_retained"]is True and verified["full_gzip_crc_read"]is True and verified["original_inputs_unchanged"]is True,"unchanged original archive predicates")
    manifest_raw=gzip.decompress(compressed)
    need(len(manifest_raw)==9884713 and manifest_raw.endswith(b"\n"),"complete original manifest")
    rows=[json.loads(x)for x in manifest_raw.splitlines()];manifest={r["path"]:r for r in rows}
    need(len(rows)==len(manifest)==38120 and collections.Counter(r["type"]for r in rows)=={"file":35972,"directory":2148},"all original entry types")
    tar_raw=gzip.decompress(archive);observed=[];selected={};total=0;last=0;seen=set()
    selected_names={"execution/qualification.json","execution/build/report.json","execution/complete-source-inverses.json","execution/four-native/qualification.json","execution/four-reference/qualification.json","execution/original56/qualification.json","execution/original816/qualification.json","execution/complete-build-binding-before-all-populations.json","execution/complete-build-binding-after-all-populations.json"}
    with tarfile.open(fileobj=io.BytesIO(tar_raw),mode="r:")as t:
        members=t.getmembers();need(len(members)==len(manifest),"whole original TAR namespace")
        for m in members:
            name=m.name;path=PurePosixPath(name)
            need(name not in seen and name in manifest and not path.is_absolute() and ".."not in path.parts,"unique confined original member")
            seen.add(name);expected=manifest[name];need(m.mode==expected["mode"],"every original mode")
            last=max(last,m.offset_data+((m.size+511)//512)*512)
            if m.isdir():
                need(expected["type"]=="directory","original directory type");row=dict(path=name,type="directory",mode=m.mode)
            else:
                need(m.isfile() and expected["type"]=="file" and m.size==expected["bytes"],"original regular file type/size")
                f=t.extractfile(m);need(f is not None,"present full payload");data=f.read()
                need(len(data)==m.size and sha(data)==expected["sha256"],"complete original file SHA256")
                total+=len(data);row=dict(path=name,type="file",bytes=len(data),mode=m.mode,sha256=sha(data))
                if name in selected_names:selected[name]=data
            observed.append(row)
    need(seen==set(manifest) and total==813752038 and set(selected)==selected_names,"every original member read")
    need(len(tar_raw)%10240==0 and len(tar_raw)-last>=1024 and not any(tar_raw[last:]),"complete TAR EOF and zero padding")
    need(identity(a.artifact)==before,"whole physical ZIP unchanged")
    need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"pure reader")
    observed_raw=b"".join((json.dumps(r,sort_keys=True)+"\n").encode()for r in observed);packed=gzip.compress(observed_raw,compresslevel=9,mtime=0)
    (a.output/"complete-member-readback.jsonl.gz").write_bytes(packed);(a.output/"original-verification.json").write_bytes(payload[names[2]])
    for name,data in selected.items():
        dest=a.output/"original-reports"/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    report=dict(schema="heptatorch.four-axis876.complete-library-readback.v1",status="PASS_ALL_38120_ORIGINAL_MEMBERS_FROM_LIBRARY",
        actual_reader=dict(pid=os.getpid(),ppid=os.getppid(),argv=list(sys.orig_argv),python_sha256=sha(Path(sys.executable).resolve().read_bytes())),
        original_run_id=50126712442,original_artifact_id=17155105344,
        library_file_id="libfile_fde3_f-ca04972015bc81919aaf6e76721ad2d2_8da960a3c0b48191a74898256d846263",file_id="file_000000000004821288bb36349e9293d2",
        official_zip=dict(bytes=len(raw),sha256=sha(raw),physical=before),original_gzip=dict(bytes=len(archive),sha256=sha(archive)),
        original_manifest=dict(bytes=len(compressed),sha256=sha(compressed),expanded_bytes=len(manifest_raw)),
        complete_tar=dict(bytes=len(tar_raw),sha256=sha(tar_raw)),entries=len(observed),files=35972,directories=2148,original_bytes=total,
        complete_member_readback=dict(path="complete-member-readback.jsonl.gz",bytes=len(packed),sha256=sha(packed),expanded_bytes=len(observed_raw),expanded_sha256=sha(observed_raw)),
        complete_original_reports={name:dict(bytes=len(data),sha256=sha(data))for name,data in selected.items()},
        all_member_SHA256_modes_CRC_EOF_verified=True,all_original_names_verified=True,all_original_archive_predicates_preserved=True,
        Torch_executed_by_this_reader=False,native_executed_by_this_reader=False,new_numerical_cases=0,full_pytorch_rewrite_complete=False,
        elapsed_seconds=time.monotonic()-started)
    save(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
