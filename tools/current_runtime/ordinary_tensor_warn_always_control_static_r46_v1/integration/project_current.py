#!/usr/bin/env python3
"""Verify and remove only the global-warning increment before existing CI projections."""
import argparse,hashlib,json,pathlib,sys,types
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name,rel):
 p=ROOT/rel;m=types.ModuleType(name);m.__file__=str(p);exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);return m
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser();p.add_argument("--tensor",required=True);p.add_argument("--init",required=True);p.add_argument("--output",required=True);a=p.parse_args()
 out=pathlib.Path(a.output)
 if out.exists():raise ValueError("fresh projection directory required")
 T=load("global_T","code/TRANSFORM.py");V=load("global_V","code/INDEPENDENT_VERIFIER.py")
 at=pathlib.Path(a.tensor).read_bytes();ai=pathlib.Path(a.init).read_bytes();bt,bi=T.inverse(at,ai)
 if T.transform(bt,bi)!=(at,ai):raise ValueError("whole current projection")
 facts=V.verify(bt,at,bi,ai,json.loads((ROOT/"upstream/FIXED_IMPLEMENTATION_CONTRACT.json").read_bytes()))
 out.mkdir(parents=True);(out/"_tensor.py").write_bytes(bt);(out/"__init__.py").write_bytes(bi)
 r=dict(status="PASS_CURRENT_GLOBAL_WARNING_INVERSE",current_tensor=pin(at),prior_tensor=pin(bt),current_init=pin(ai),prior_init=pin(bi),facts=facts,only_global_increment_removed=True)
 (out/"REPORT.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
 print(json.dumps(r,sort_keys=True))
if __name__=="__main__":main()
