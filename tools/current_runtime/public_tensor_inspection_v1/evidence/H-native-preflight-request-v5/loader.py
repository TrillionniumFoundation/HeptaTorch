import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path('/tmp/HeptaTorch-public-tensor-inspection-v1-native-preflight-git-H-v5/stage.py');p.parent.mkdir(parents=True,exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/2c0b13815c2f95d24c317d7a9aa20dbca7d0a67e/tools/current_runtime/public_tensor_inspection_v1/evidence/H-native-preflight-request-v5/stage.py",timeout=60) as h:b=h.read(10186)
assert len(b)==10185 and hashlib.sha256(b).hexdigest()=="372d2f14c620990e6ef0e3954d1a6d8dddca6d670c0c73e91862f1f8acfefa64"
with p.open('xb') as f:f.write(b)
p.chmod(0o644);assert p.read_bytes()==b
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(p)])
