import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path('/tmp/HeptaTorch-public-tensor-inspection-v1-native-preflight-git-H-v4/stage.py');p.parent.mkdir(parents=True,exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/2d0d8d108701f756c0fa5a9f206ee8ce595c28e0/tools/current_runtime/public_tensor_inspection_v1/evidence/H-native-preflight-request-v4/stage.py",timeout=60) as h:b=h.read(10186)
assert len(b)==10185 and hashlib.sha256(b).hexdigest()=="a5988a65b46631801462d30951f9d0fa4a7143f4cd105a9901f4d2bb37e551d4"
with p.open('xb') as f:f.write(b)
p.chmod(0o644);assert p.read_bytes()==b
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(p)])
