#!/usr/bin/env python3
"""Read the complete fixed original33 source archive; optional fresh exact-path restore."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,lzma,os,stat,struct,sys,tarfile,time,zipfile
ZIP_SHA="25eb643790375d4a5285fc247fdc623727e40658bf0d59a44a5f86f28afe420c"
ORIGINAL_ROOT=Path("/home/runner/work/_temp/original33-actual-50133186540-1")
def need(v,m):
    if not v:raise ValueError("complete original33 archive: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+"\n")
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,"independent ordinary file")
    return {k:getattr(s,k)for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}
def selected(name):
    return (name in {"report.json","custody.json","complete-external-input-copies.json",
       "source33/original33/report.json","source33/complete-report.json.gz",
       "source33/complete-public192-context.json.gz",
       "source33/candidate/tests/half_logical/native.py",
       "source33/candidate/tests/pytorch_oracle.py",
       "source33/candidate/compatibility/pytorch-oracle-lock.json",
       "source33/candidate/compatibility/upstream-lock.json",
       "source33/candidate/compatibility/pytorch-reference-requirements.txt"}
       or name.endswith("/admission.json")
       or (name.startswith("source33/candidate/tools/current_runtime/successor_admission/")
           and name.endswith((".py",".json")))
       or (name.startswith(("source33/candidate/tests/f64_view/","source33/candidate/tests/f64_half_controls/"))
           and name.endswith((".py",".json"))))
def read_all(artifact,output,restore=False):
    artifact,output=Path(artifact).absolute(),Path(output).absolute()
    need(not output.exists(),"fresh result");output.mkdir(parents=True)
    before=physical(artifact);need(before["st_size"]==431847313,"whole official ZIP size")
    with artifact.open("rb")as f:need(hashlib.file_digest(f,"sha256").hexdigest()==ZIP_SHA,"whole official ZIP SHA256")
    with artifact.open("rb")as f:
        f.seek(-22,2);end=f.read()
    need(end[:4]==b"PK\x05\x06" and struct.unpack_from("<H",end,20)[0]==0,"complete no-comment ZIP EOF")
    disk,cd_disk,per_disk,count,cd_size,cd_offset=struct.unpack_from("<4H2I",end,4)
    need(disk==cd_disk==0 and per_disk==count==3 and cd_offset+cd_size+22==before["st_size"],"complete ZIP directory")
    with zipfile.ZipFile(artifact)as z:
        entries=z.infolist()
        need([i.filename for i in entries]==["complete-originals.tar.xz","manifest.json","verification.json"]
             and entries[0].header_offset==0 and all(not i.is_dir() and not(i.flag_bits&1)for i in entries),"exact original ZIP members")
        manifest_raw=z.read("manifest.json");verification_raw=z.read("verification.json")
        compressed=z.read("complete-originals.tar.xz")
    need(len(manifest_raw)==723801 and sha(manifest_raw)=="7a180100970c67b80f47a54b2525d3bb76ff5d6e3e588cefc6253b51b701e9d9","entire original manifest")
    need(len(compressed)==431122016 and sha(compressed)=="d8475bc4d5c6c31057b4666474b74b4ff7ba1e3c06d960414aa78d8d78a1abeb","entire original XZ")
    manifest=json.loads(manifest_raw);verification=json.loads(verification_raw)
    need(len(manifest)==3463 and verification["status"]=="PASS_ALL_ORIGINAL_FILES_AND_COMPLETE_ARCHIVE"
         and verification["source_directory"]==str(ORIGINAL_ROOT) and verification["entries"]==3463
         and verification["files"]==2954 and verification["original_bytes"]==777091222
         and verification["original_execution_status"]=="PASS_COMPLETE_FRESH2831_ORIGINAL33_AND_PUBLIC192_SOURCE_ONLY"
         and verification["all_originals_unchanged"]is True and verification["exclusions"]==[],"unchanged original producer qualification")
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=128*(1<<20))
    tar_raw=decoder.decompress(compressed,max_length=780216321)
    need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64
         and len(tar_raw)==780216320 and sha(tar_raw)=="f5eb223f79260e41c2cae57b08c000b38b02f87bf931eb642579e75949b51177","single whole XZ CRC64 and original TAR identity")
    del compressed
    if restore:
        need(ORIGINAL_ROOT.resolve()==ORIGINAL_ROOT and not ORIGINAL_ROOT.exists(),"fresh exact original hosted path")
        ORIGINAL_ROOT.mkdir(parents=True)
    observed={};selected_rows={};restored={};total=0;last=0
    with tarfile.open(fileobj=io.BytesIO(tar_raw),mode="r:")as t:
        for m in t:
            path=PurePosixPath(m.name)
            need(str(path)==m.name and not path.is_absolute() and ".."not in path.parts and "\\"not in m.name
                 and m.name not in observed and m.name in manifest,"complete confined unique original member")
            expected=manifest[m.name];need(m.mode==expected["mode"],"every original mode")
            last=max(last,m.offset_data+((m.size+511)//512)*512)
            if m.isdir():
                row=dict(kind="directory",mode=m.mode);need(expected==row,"original directory")
                if restore:
                    dest=ORIGINAL_ROOT/m.name;dest.mkdir(exist_ok=False);dest.chmod(m.mode)
            else:
                need(m.isfile() and expected["kind"]=="file" and m.size==expected["bytes"],"original regular-file type and size")
                f=t.extractfile(m);need(f is not None,"original payload");raw=f.read()
                row=dict(kind="file",mode=m.mode,bytes=len(raw),sha256=sha(raw));need(row==expected,"every complete original payload")
                total+=len(raw)
                if selected(m.name):
                    dest=output/"selected"/m.name;dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(raw);dest.chmod(m.mode);need(dest.read_bytes()==raw,"complete selected input")
                    selected_rows[m.name]=row
                if restore:
                    dest=ORIGINAL_ROOT/m.name
                    with dest.open("xb")as stream:stream.write(raw)
                    dest.chmod(m.mode);current=physical(dest)
                    need(dest.read_bytes()==raw and stat.S_IMODE(current["st_mode"])==m.mode,"independent restored exact file")
                    restored[m.name]=dict(**row,physical=current)
            observed[m.name]=row
    need(observed==manifest and total==777091222 and sum(r["kind"]=="file"for r in observed.values())==2954,"complete original population")
    need(len(tar_raw)-last>=1024 and not any(tar_raw[last:]),"whole TAR EOF and padding")
    need(physical(artifact)==before,"whole official ZIP remains physically unchanged")
    (output/"original-manifest.json").write_bytes(manifest_raw);(output/"original-verification.json").write_bytes(verification_raw)
    if restore:save(output/"fresh-restored-physical-identities.json",restored)
    result=dict(schema="heptatorch.original33.complete-artifact-consumption.v1",
        status="PASS_ALL_3463_ORIGINAL_MEMBERS",official_zip=dict(bytes=431847313,sha256=ZIP_SHA,physical=before),
        original_source_root=str(ORIGINAL_ROOT),entries=3463,files=2954,original_bytes=total,
        original_archive_sha256=verification["archive"]["sha256"],original_tar_sha256=verification["tar"]["sha256"],
        original_manifest_sha256=sha(manifest_raw),all_modes_SHA256_CRC64_EOF_verified=True,
        selected_complete_inputs=selected_rows,fresh_absolute_path_restore=restore,
        restored_files=len(restored),old_physical_identity_transferred=False,
        Torch_executed=False,native_executed=False,new_numerical_cases=0,full_pytorch_rewrite_complete=False)
    save(output/"report.json",result);return result
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--artifact",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--restore-exact-hosted-root",action="store_true");a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
    t=time.monotonic();result=read_all(a.artifact,a.output,a.restore_exact_hosted_root)
    print(json.dumps({k:v for k,v in result.items()if k!="selected_complete_inputs"}|{"elapsed_seconds":time.monotonic()-t,"selected_inputs":len(result["selected_complete_inputs"])}),flush=True)
if __name__=="__main__":main()
