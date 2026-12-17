#!/usr/bin/env python3
"""Materialize the complete typed matmul94 reference and enter the fixed custody coordinator."""
import ast,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-root-typed-matmul94-reference-v1")
PACKET=Path("/data/heptatorch-root-typed-matmul94-reference-v1-source.json")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated materialization")
    raw=PACKET.read_bytes()
    need(pin(raw)["sha256"]=="6bc24b0ca9c47a0aa54c7f50db2f77d3f6bfb3639e178582eb3dd09fba8a7760","complete fixed reference packet")
    packet=json.loads(raw);need(len(packet["files"])==7,"all reference source files")
    ROOT.mkdir(parents=True,exist_ok=False);source=ROOT/"source";source.mkdir();identities={}
    for name,row in packet["files"].items():
        need(Path(name).name==name and name not in (".",".."),"contained source")
        b=row["text"].encode();need(pin(b)=={k:row[k] for k in ("bytes","sha256","blob")},"whole supplied source")
        if name.endswith(".py"):ast.parse(b,filename=name)
        p=source/name;p.write_bytes(b);p.chmod(row["mode"])
        need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==row["mode"],"all original source bytes and modes")
        identities[name]={**pin(b),"mode":row["mode"]}
    proof=json.loads((source/"whole-source-inverse.json").read_bytes())
    for name,basis in (("worker","basis-worker28.py"),("run","basis-run28.py")):
        body=(source/(name+".py")).read_text()
        for e in reversed(proof["proofs"][name]["edits"]):
            need(body.count(e["after"])==e["count"],"whole reference inverse occurrences")
            body=body.replace(e["after"],e["before"])
        need(body.encode()==(source/basis).read_bytes(),"entire original reference body restored")
    (ROOT/"materialization.json").write_text(json.dumps(dict(status="PASS_COMPLETE_REFERENCE94_SOURCE_ONLY",files=identities,packet=pin(raw)),sort_keys=True,indent=2)+"\n")
    argv=[sys.executable,"-I","-S","-B",str(source/"run.py"),
          "--environment","/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json",
          "--environment-sha256","0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0",
          "--source-manifest-sha256","4faff12db4562565736c3c69f4da4a869e2f12c605b5a139cd608e5f8b2ce5bf",
          "--output",str(ROOT/"actual94")]
    (ROOT/"coordinator-request.json").write_text(json.dumps(argv,indent=2)+"\n")
    os.execv(sys.executable,argv)
if __name__=="__main__":main()
