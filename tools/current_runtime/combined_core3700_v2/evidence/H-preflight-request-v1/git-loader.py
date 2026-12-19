import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path("/tmp/HeptaTorch-combined-core3700-source-git-stage-H-v2");p.mkdir(exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/6622d47fecd4cbfed5ff04703bd0f4bb90ca83c1/tools/current_runtime/combined_core3700_v2/evidence/H-preflight-request-v1/bootstrap.py",timeout=60) as r:b=r.read(55100)
assert len(b)==55099 and hashlib.sha256(b).hexdigest()=="0a5c34f4bc03a40fdace5548cefc100c85f983bf3868841dcc0728299a4925af"
f=p/"bootstrap.py"
with f.open("xb") as out:out.write(b)
assert f.read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(f)])
