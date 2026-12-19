import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path("/tmp/HeptaTorch-mse-sum-order3697-source-git-stage-H-v1");p.mkdir(exist_ok=False)
u="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/6d068ff02cc585bd5f927a8e3c0bc097164f7003/tools/current_runtime/mse_sum_order3697_v1/evidence/H-source-request-v1/bootstrap.py"
with urllib.request.urlopen(u,timeout=60) as r:b=r.read(93438)
assert len(b)==93437 and hashlib.sha256(b).hexdigest()=="f576bdc7b4954a443a88dadc927b77e81ecb99d3b3c1d227893501b7af635076"
f=p/"bootstrap.py"
with f.open("xb") as out:out.write(b)
assert f.read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(f)])
