from pathlib import Path
import hashlib,os,sys,urllib.request
r=Path("/tmp/HeptaTorch-mse63-rank-pure-git-stage-H-v1")
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/bd648a8c9e7871ae2fb31a558c4789f87cb28c97/tests/mse_same_parent3619_rank_v1/evidence/H-pure-request-v1/controller.py",timeout=60) as f:b=f.read(5932)
if len(b)!=5931 or hashlib.sha256(b).hexdigest()!="5532d8343c11c91de186397ac1404805bba301f9a37ccbd8f11288f936cebde2":raise SystemExit("whole immutable pure source")
r.mkdir(exist_ok=False);p=r/"controller.py"
with p.open("xb") as f:f.write(b)
if p.read_bytes()!=b:raise SystemExit("complete pure source readback")
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(p)])
