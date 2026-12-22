"""Verify and restore fixed callback-control originals without execution."""
import argparse,base64,gzip,hashlib,io,json,tarfile
from pathlib import Path
INDEX_SHA256 = "3275d33aa0680733d2d8403557f0cdf709a4d3ea8ac7e4ac91fd147c6b7f44a4"
def digest(raw):return hashlib.sha256(raw).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args()
    out=Path(a.output)
    if out.exists():raise SystemExit("output already exists")
    here=Path(__file__).resolve().parent
    raw=(here/"index.json").read_bytes()
    if digest(raw)!=INDEX_SHA256:raise SystemExit("index digest mismatch")
    index=json.loads(raw);pieces=[]
    for row in index["parts"]:
        data=(here/row["path"]).read_bytes()
        if len(data)!=row["bytes"] or digest(data)!=row["sha256"]:raise SystemExit("part mismatch")
        pieces.append(data)
    packed=base64.b64decode(b"".join(pieces),validate=True)
    if len(packed)!=index["archive"]["bytes"] or digest(packed)!=index["archive"]["sha256"]:
        raise SystemExit("archive mismatch")
    decoded=gzip.decompress(packed)
    if len(decoded)!=index["tar"]["bytes"] or digest(decoded)!=index["tar"]["sha256"]:
        raise SystemExit("tar mismatch")
    expected={r["name"]:r for r in index["members"]};entries=[]
    with tarfile.open(fileobj=io.BytesIO(decoded),mode="r:") as archive:
        members=archive.getmembers()
        if len(members)!=len(expected) or {m.name for m in members}!=set(expected):
            raise SystemExit("member set mismatch")
        for member in members:
            path=Path(member.name)
            if not member.isfile() or path.is_absolute() or ".." in path.parts:
                raise SystemExit("unsafe member")
            data=archive.extractfile(member).read();row=expected[member.name]
            if len(data)!=row["bytes"] or digest(data)!=row["sha256"]:raise SystemExit("member mismatch")
            entries.append((path,data))
    out.mkdir(parents=True,exist_ok=False)
    for path,data in entries:
        target=out/path;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(data)
    print(json.dumps({"status":"PASS","members":len(entries),"output":str(out),
                      "native_executed":False,"Torch_executed":False},sort_keys=True))
if __name__=="__main__":
    if not __debug__:raise SystemExit("optimized Python is unsupported")
    main()
