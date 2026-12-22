"""Restore pinned frontend qualification evidence; report text is never executed."""
import argparse,base64,gzip,hashlib,io,json,os,stat
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def read(path):
    need(not any(p.is_symlink() for p in (path,*path.parents)),"symlink refused")
    with path.open("rb") as f:
        a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input")
        raw=f.read();z=os.fstat(f.fileno())
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable bytes")
    return raw
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    os.umask(0o077);parser=argparse.ArgumentParser()
    parser.add_argument("--inputs-sha256",required=True);parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args();root=Path(__file__).resolve().parent
    out=args.output;need(out.is_absolute() and out.parent.is_dir() and not out.exists(),"new output beneath existing parent")
    need(not any(p.is_symlink() for p in (out,*out.parents)),"output symlink refused")
    raw_index=read(root/"EVIDENCE_INPUTS.json");need(sha(raw_index)==args.inputs_sha256,"evidence index pin")
    index=json.loads(raw_index);need(index["schema"]=="heptatorch.gradfn-node12-frontend.evidence-inputs.r40.v1","schema")
    restored={}
    for name,row in index["files"].items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"relative member")
        encoded=read(root/rel);need(len(encoded)==row["encoded"]["bytes"] and sha(encoded)==row["encoded"]["sha256"],"encoded pin")
        with gzip.GzipFile(fileobj=io.BytesIO(base64.b64decode(encoded,validate=True))) as stream:
            raw=stream.read(row["decoded"]["bytes"]+1)
        need(len(raw)==row["decoded"]["bytes"] and sha(raw)==row["decoded"]["sha256"],"complete decoded pin")
        target=Path(row["restored_name"]);need(target.name==str(target) and str(target) not in (".","..") and str(target) not in restored,"unique flat member")
        restored[str(target)]=raw
    out.mkdir(mode=0o700)
    for name,raw in restored.items():
        target=out/name
        with target.open("xb") as f:need(f.write(raw)==len(raw),"full write");f.flush();os.fsync(f.fileno())
        need(read(target)==raw,"complete readback")
    print(json.dumps({"status":"PASS","restored":len(restored),"native_executions":0,"torch_executions":0},sort_keys=True))
if __name__=="__main__":main()
