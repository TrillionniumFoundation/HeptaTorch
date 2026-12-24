#!/usr/bin/env python3
"""Restore the exact frozen factory evidence capsule. No runtime or VM execution."""
import argparse,base64,hashlib,json,lzma,os,pathlib,stat,sys,tarfile,tempfile
def digest(b):return hashlib.sha256(b).hexdigest()
def require(test,why):
    if not test:raise AssertionError(why)
def read_pin(p,pin):
    b=p.read_bytes()
    require(len(b)==pin["bytes"] and digest(b)==pin["sha256"],"complete file mismatch: "+str(p))
    return b
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--output",required=True,type=pathlib.Path)
    args=a.parse_args()
    here=pathlib.Path(__file__).resolve().parent
    repo=here.parents[2]
    desc=json.loads((here/"ARCHIVES.json").read_bytes())
    manifest_bytes=read_pin(here/"FILES.json",desc["manifest"])
    manifest=json.loads(manifest_bytes)
    out=args.output.absolute()
    require(not out.exists(),"fresh absent output is required")
    out.mkdir(parents=True)
    archive=out/"_TRANSPORT.tar.xz"
    ha=hashlib.sha256();na=0
    with archive.open("xb") as f:
        for chunk in desc["chunks"]:
            enc=read_pin(repo/chunk["path"],chunk["encoded"])
            require(enc.endswith(b"\n"),"base64 framing")
            raw=base64.b64decode(enc[:-1],validate=True)
            require(len(raw)==chunk["raw"]["bytes"] and digest(raw)==chunk["raw"]["sha256"],"raw chunk")
            f.write(raw);ha.update(raw);na+=len(raw)
    require(na==desc["archive"]["bytes"] and ha.hexdigest()==desc["archive"]["sha256"],"archive mismatch")
    targets={}
    for rel,pin in manifest["files"].items():
        q=pathlib.PurePosixPath(rel)
        require(not q.is_absolute() and ".." not in q.parts and "." not in q.parts,"unsafe path")
        require(rel not in {"_TRANSPORT.tar.xz","_MATERIALIZATION.json"},"reserved path")
        targets.setdefault(pin["sha256"],[]).append((rel,pin))
    seen=set()
    with tarfile.open(archive,"r:xz") as tf:
        for member in tf:
            require(member.isfile() and member.name.startswith("blobs/"),"nonregular archive member")
            key=member.name[6:]
            require(key in targets and key not in seen and len(key)==64,"unexpected/duplicate blob")
            stream=tf.extractfile(member)
            require(stream is not None,"missing blob stream")
            b=stream.read();require(len(b)==member.size and digest(b)==key,"complete blob")
            for rel,pin in targets[key]:
                require(len(b)==pin["bytes"],"target length")
                dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True)
                with dst.open("xb") as f:f.write(b)
                os.chmod(dst,pin["mode"])
            seen.add(key)
    require(seen==set(targets),"complete unique blob population")
    archive.unlink()
    actual={p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    require(actual==set(manifest["files"]),"exact restored file membership")
    total=0
    for rel,pin in manifest["files"].items():
        dst=out/rel;b=read_pin(dst,pin)
        require(stat.S_IMODE(dst.stat().st_mode)==pin["mode"],"restored mode")
        total+=len(b)
    scope=json.loads(read_pin(out/"SCOPE.json",manifest["files"]["SCOPE.json"]))
    require(scope["source13_admission_pass"] is False and scope["full35_pass"] is False,"scope declarations")
    report={"schema":"heptatorch.factory13.evidence-materialization.r46.v1",
      "status":"PASS_COMPLETE_BYTES_AND_MODES","files":len(actual),"payload_bytes":total,
      "unique_blobs":len(targets),"archive":desc["archive"],"manifest":desc["manifest"],
      "runtime_reexecuted":False,"source_domain_proof_reexecuted":False,
      "source13_admission_pass":False,"full35_pass":False,
      "source_reports_and_original_failures_unchanged":True,
      "no_production_source_or_git_ref_written":True}
    (out/"_MATERIALIZATION.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
