import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path('/tmp/HeptaTorch-public-tensor-inspection-v1-native-git-H-v1/stage.py');p.parent.mkdir(parents=True,exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/01b916f41d3dcbbeb638cd095f20dc432e73823e/tools/current_runtime/public_tensor_inspection_v1/evidence/H-paired-native-request-v1/stage.py",timeout=60) as h:b=h.read(8461)
assert len(b)==8460 and hashlib.sha256(b).hexdigest()=="c41da02d499a560579475a06470ede1f4d1e7c282921c57b2f3475fb54280f97"
with p.open('xb') as f:f.write(b)
p.chmod(0o644);assert p.read_bytes()==b
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(p)])
