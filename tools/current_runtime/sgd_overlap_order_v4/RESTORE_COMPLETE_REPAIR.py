#!/usr/bin/env python3
"""Restore the complete verified repair ZIP and optional source/image products."""
import argparse,base64,hashlib,json,os,stat,zipfile
from pathlib import Path,PurePosixPath
ARCHIVE_SHA="17ab13661f2d67a37a99279192276834b2f50f97ca959f181ead995c00abf313"
INDEX_SHA="c992da17c1fd1b0c4942adba1504101d93e93e93888613025e4e1539d5aa5d91"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def require(ok,message):
    if not ok:raise ValueError(message)
def regular(p):
    require(not any(x.is_symlink() for x in [p,*p.parents]),"ordinary file path")
    require(stat.S_ISREG(p.stat().st_mode),"regular file")
def same(raw,w):return all(pin(raw)[k]==w[k] for k in ("bytes","sha256","git_blob_sha"))
def local(root,name):
    p=PurePosixPath(name);require(not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"normalized relative path");return root.joinpath(*p.parts)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--capsule-dir",type=Path,required=True);ap.add_argument("--output-zip",type=Path,required=True);ap.add_argument("--source-package",type=Path);ap.add_argument("--native-image",type=Path);a=ap.parse_args()
    cp=a.capsule_dir/"CAPSULE.json";ip=a.capsule_dir/"COMPLETE_CAPTURE_INDEX.json";regular(cp);regular(ip)
    capsule_raw=cp.read_bytes();index_raw=ip.read_bytes();c=json.loads(capsule_raw);index=json.loads(index_raw)
    require(c["archive"]["sha256"]==ARCHIVE_SHA and index["archive"]==c["archive"],"frozen complete archive")
    require(pin(index_raw)["sha256"]==INDEX_SHA and same(index_raw,c["index"]),"frozen full index")
    require(c["file_count"]==index["file_count"]==len(index["files"])==982,"complete original member population")
    require(not a.output_zip.exists(),"new ZIP output identity")
    if a.source_package:require(not a.source_package.exists(),"new source output identity")
    if a.native_image:require(not a.native_image.exists(),"new native image output identity")
    a.output_zip.parent.mkdir(parents=True,exist_ok=True)
    offset=0;sh=hashlib.sha256();gh=hashlib.sha1(b"blob "+str(c["archive"]["bytes"]).encode()+b"\0")
    with a.output_zip.open("xb") as out:
        for number,row in enumerate(c["parts"]):
            require(row["path"]=="ARCHIVE_PART_%03d.json"%number and row["offset"]==offset,"complete ordered part identity")
            p=local(a.capsule_dir,row["path"]);regular(p);carrier_raw=p.read_bytes();require(same(carrier_raw,row),"entire carrier identity")
            carrier=json.loads(carrier_raw);raw=base64.b64decode(carrier["base64"],validate=True)
            require(carrier["archive_sha256"]==ARCHIVE_SHA and carrier["offset"]==offset and carrier["decoded"]==row["decoded"] and same(raw,row["decoded"]),"entire decoded part")
            out.write(raw);sh.update(raw);gh.update(raw);offset+=len(raw)
        out.flush();os.fsync(out.fileno())
    require(dict(bytes=offset,sha256=sh.hexdigest(),git_blob_sha=gh.hexdigest())==c["archive"],"complete reconstructed ZIP")
    source_rows=[r for r in index["files"] if r["path"].startswith("source-v3/package/")]
    require(len(source_rows)==113,"all source package files")
    image_name="native9177c5fb-overlap-order-local-v1/cold/heptatorch"
    written=0;decoded=0
    with zipfile.ZipFile(a.output_zip) as z:
        require(z.namelist()==[r["path"] for r in index["files"]],"complete ZIP order and population")
        for row in index["files"]:
            name=row["path"];raw=z.read(name);require(same(raw,row) and z.getinfo(name).CRC==row["CRC32"],"whole member CRC/SHA/Git identity")
            decoded+=len(raw);target=None
            if a.source_package and name.startswith("source-v3/package/"):
                target=local(a.source_package,name[len("source-v3/package/"):]);written+=1
            elif a.native_image and name==image_name:target=a.native_image
            if target:
                require(not any(p.is_symlink() for p in [target,*target.parents]),"no output symlink")
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open("xb") as out:out.write(raw);out.flush();os.fsync(out.fileno())
                require(target.read_bytes()==raw,"whole restored output")
                os.chmod(target,row["original_physical"]["mode"]&0o777)
    require(decoded==c["decoded_bytes"]==index["decoded_bytes"],"complete decoded extent")
    require(cp.read_bytes()==capsule_raw and ip.read_bytes()==index_raw,"capsule and index unchanged")
    if a.source_package:require(written==113,"complete113 restored source")
    print(json.dumps(dict(status="PASS_COMPLETE982_ARCHIVE_AND_REQUESTED_PRODUCTS",archive=c["archive"],all_members=982,decoded_bytes=decoded,source_files=written,native_image_exported=a.native_image is not None,no_native_or_Torch_execution=True,full_PyTorch=False),sort_keys=True))
if __name__=="__main__":main()

