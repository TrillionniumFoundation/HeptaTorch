import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path("/tmp/HeptaTorch-combined-core3700-source-git-stage-H-v3");p.mkdir(exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/e4478453925329a22b03460adc0aac419a9975c2/tools/current_runtime/combined_core3700_v2/evidence/H-preflight-request-v2/bootstrap.py",timeout=60) as r:b=r.read(57361)
assert len(b)==57360 and hashlib.sha256(b).hexdigest()=="0a5ea549b709841c3b9102a524b51412a49c7848f87a44e43c691896b6685956"
f=p/"bootstrap.py"
with f.open("xb") as out:out.write(b)
assert f.read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(f)])
