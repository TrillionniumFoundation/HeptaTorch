import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path("/tmp/HeptaTorch-combined-core3700-native-git-stage-H-v1");p.mkdir(exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/b144288381f0b0d862bf64b96945fbf7a4f12e20/tools/current_runtime/combined_core3700_v2/evidence/H-native-request-v1/stage-and-build.py",timeout=60) as r:b=r.read(8273)
assert len(b)==8272 and hashlib.sha256(b).hexdigest()=="7644d110a68dadd0ef9514438abaafef818a7d2c349174ac1073cca2eef87014"
f=p/"stage-and-build.py"
with f.open("xb") as out:out.write(b)
assert f.read_bytes()==b
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(f)])
