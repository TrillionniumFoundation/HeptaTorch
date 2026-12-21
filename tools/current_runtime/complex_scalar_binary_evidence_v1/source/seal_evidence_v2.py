#!/usr/bin/env python3
"""Capture the explicitly frozen complex-scalar execution roots without running code."""
import argparse, gzip, hashlib, io, json, lzma, os, stat, tarfile, time
from pathlib import Path

ROOTS = [
    ("numeric_complex", "/var/tmp/HeptaTorch-numeric-complex-binary-v1"),
    ("root_forward32", "/var/tmp/HeptaTorch-complex-binary-frontend-root-v2"),
    ("root_reverse32", "/var/tmp/HeptaTorch-complex-reverse32-root-v1"),
    ("root_client_selection", "/var/tmp/HeptaTorch-complex-client-selection-root-v1"),
    ("root_legacy_binary", "/var/tmp/HeptaTorch-complex-legacy-binary-root-v1"),
    ("root_torch_forward", "/var/tmp/HeptaTorch-complex-binary-root-v1"),
    ("root_python_publication", "/var/tmp/HeptaTorch-complex-python-publication-root-v1"),
    ("root_source87_review", "/var/tmp/HeptaTorch-complex-source87-root-review-v1"),
    ("peer_candidate9_review", "/var/tmp/HeptaTorch-compat-complex-native-boundary-review-v1/candidate9-review-v1"),
]
NAMESPACE = "tools/current_runtime/complex_scalar_binary_evidence_v1"
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
def physical(s):
    return {"dev":str(s.st_dev),"ino":str(s.st_ino),"mode":s.st_mode,
            "nlink":s.st_nlink,"bytes":s.st_size,"mtime_ns":str(s.st_mtime_ns),
            "ctime_ns":str(s.st_ctime_ns),"uid":s.st_uid,"gid":s.st_gid}
def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
def read_regular(path, expected=None):
    fd=os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    with os.fdopen(fd,"rb") as f:
        before=physical(os.fstat(f.fileno()))
        assert stat.S_ISREG(before["mode"]) and before["nlink"]==1, str(path)
        if expected is not None: assert before==expected, str(path)
        raw=f.read()
        after=physical(os.fstat(f.fileno()))
    assert before==after==physical(path.lstat()) and len(raw)==before["bytes"], str(path)
    return raw,before
def inventory():
    files=[]; dirs=[]
    for label, root_s in ROOTS:
        root=Path(root_s)
        assert root.is_dir() and not root.is_symlink(), root_s
        for dp,dns,fns in os.walk(root, followlinks=False):
            dns.sort(); fns.sort()
            parent=Path(dp)
            for n in dns: assert not (parent/n).is_symlink(), str(parent/n)
            ds=parent.lstat()
            assert stat.S_ISDIR(ds.st_mode), str(parent)
            dirs.append({"root_label":label,"relative":parent.relative_to(root).as_posix(),
                         "absolute_path":str(parent),"mode":stat.S_IMODE(ds.st_mode)})
            for n in fns:
                p=parent/n; s=p.lstat()
                assert stat.S_ISREG(s.st_mode) and s.st_nlink==1, str(p)
                assert not (stat.S_IMODE(s.st_mode) & 0o7000), str(p)
                rel=p.relative_to(root).as_posix()
                files.append({"root_label":label,"relative_path":rel,"absolute_path":str(p),
                              "member":"originals/"+label+"/"+rel,"mode":stat.S_IMODE(s.st_mode),
                              "physical":physical(s)})
    files.sort(key=lambda r:r["member"])
    assert len({r["member"] for r in files})==len(files)
    return files,dirs

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    started=time.monotonic(); out=args.output
    out.mkdir(parents=True,exist_ok=False)
    public=out/"repository"/NAMESPACE; public.mkdir(parents=True)
    (public/"parts").mkdir()
    selected,dirs=inventory()
    write(out/"selection-before.json",json_bytes({"roots":ROOTS,"files":selected,"directories":dirs}))
    archive=out/"originals.tar.xz"
    captured=[]
    with archive.open("xb") as raw_out:
        with lzma.LZMAFile(raw_out,"wb",format=lzma.FORMAT_XZ,preset=1) as compressed:
            with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tf:
                for row in selected:
                    raw,phys=read_regular(Path(row["absolute_path"]),row["physical"])
                    record=dict(row,bytes=len(raw),sha256=sha(raw),physical_after=phys)
                    info=tarfile.TarInfo(row["member"]);info.size=len(raw);info.mode=row["mode"]
                    info.mtime=0;info.uid=0;info.gid=0;info.uname="";info.gname=""
                    tf.addfile(info,io.BytesIO(raw))
                    captured.append(record)
        raw_out.flush();os.fsync(raw_out.fileno())
    final,final_dirs=inventory()
    assert selected==final and dirs==final_dirs,"selected source tree changed during capture"
    manifest={"schema":"heptatorch.complex.complete-originals.v1","roots":[{"label":l,"path":p}for l,p in ROOTS],
              "files":captured,"directories":dirs,"files_count":len(captured),
              "bytes":sum(r["bytes"]for r in captured),"physical_inputs_unchanged":True,
              "restoration_recreates_bytes_and_modes_not_original_physical_identity":True}
    manifest_raw=json_bytes(manifest);manifest_gz=gzip.compress(manifest_raw,compresslevel=1,mtime=0)
    write(public/"originals.json.gz",manifest_gz)
    archive_hash=hashlib.sha256();parts=[];size=0
    with archive.open("rb")as f:
        while True:
            block=f.read(65536)
            if not block:break
            name="parts/"+str(len(parts)).zfill(5)+".xz.part"
            write(public/name,block)
            parts.append({"path":name,"bytes":len(block),"sha256":sha(block)})
            archive_hash.update(block);size+=len(block)
    root_counts=[]
    for label,root in ROOTS:
        rr=[r for r in captured if r["root_label"]==label]
        root_counts.append({"label":label,"root":root,"files":len(rr),"bytes":sum(r["bytes"]for r in rr)})
    meta={"schema":"heptatorch.complex.complete-archive.v1","namespace":NAMESPACE,
          "archive":{"format":"tar.xz","xz_preset":1,"bytes":size,"sha256":archive_hash.hexdigest(),"parts":parts},
          "originals_manifest":{"path":"originals.json.gz","bytes":len(manifest_gz),"sha256":sha(manifest_gz),
                                "decoded_bytes":len(manifest_raw),"decoded_sha256":sha(manifest_raw)},
          "originals":len(captured),"original_bytes":manifest["bytes"],"roots":root_counts,
          "source_commit":"14c974505cbfc7a6bf8464c2fc9f47dcbebe4f83",
          "source_namespace":"tools/current_runtime/complex_scalar_binary_source_v1",
          "source_sha256":"35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88",
          "image_sha256":"2150572e4ce3d3daeb1cba162a2156373e93edba5e12889580b35672d4c056bc",
          "default_promoted":False,"source33_qualified":False,"original35_qualified":False,
          "global_ownership_qualified":False,"full_rewrite_complete":False}
    write(public/"archive.json",json_bytes(meta))
    report={"status":"PASS_FROZEN_ORIGINALS_STREAM_CAPTURE","elapsed_seconds":time.monotonic()-started,
            "originals":len(captured),"original_bytes":manifest["bytes"],"archive_bytes":size,
            "archive_sha256":archive_hash.hexdigest(),"parts":len(parts),"roots":root_counts,
            "all_original_physical_identities_unchanged":True,"no_native_compiler_or_torch_execution":True}
    write(out/"seal-report.json",json_bytes(report))
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
    raise SystemExit(main())
