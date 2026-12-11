#!/usr/bin/env python3
"""Restore every archived source and raw qualification file with full SHA256 checks."""
import argparse,hashlib,io,json,lzma,tarfile
from pathlib import Path,PurePosixPath
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    if not __debug__:
        raise RuntimeError("Archive recovery requires enabled verification; optimization is refused")
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    here=Path(__file__).resolve().parent
    m=json.loads((here/"manifest.json").read_bytes())
    assert m["schema"]=="heptatorch.softmax-reduction.recoverable-publication.v1"
    archive=(here/"complete-evidence.tar.xz").read_bytes()
    assert len(archive)==m["archive_bytes"] and sha(archive)==m["archive_sha256"]
    raw_tar=lzma.decompress(archive)
    assert len(raw_tar)==m["tar_bytes"] and sha(raw_tar)==m["tar_sha256"]
    files={}
    with tarfile.open(fileobj=io.BytesIO(raw_tar),mode="r:") as archive_file:
        for member in archive_file.getmembers():
            path=PurePosixPath(member.name)
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
            assert str(path)==member.name and member.name not in files and member.name in m["members"]
            raw=archive_file.extractfile(member).read()
            pin=m["members"][member.name]
            assert len(raw)==pin["bytes"] and sha(raw)==pin["sha256"]
            assert member.mode==pin["mode"],"complete archived member mode"
            files[member.name]=(raw,member.mode)
    assert files.keys()==m["members"].keys()
    assert sha(files["parent/aggregate.hepta"][0])==m["parent_source_sha256"]
    assert sha(files["candidate/aggregate.hepta"][0])==m["candidate_source_sha256"]
    a.output.mkdir(parents=True,exist_ok=False)
    for name,(raw,mode) in files.items():
        path=a.output.joinpath(*PurePosixPath(name).parts);path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:f.write(raw)
        path.chmod(mode&0o777)
    report=dict(status="PASS_ALL_ARCHIVED_BYTES_RECOVERED",files=len(files),
                parent_source_sha256=m["parent_source_sha256"],candidate_source_sha256=m["candidate_source_sha256"],
                full_original800_inverse_rerun=False,full_pytorch_rewrite_complete=False)
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
