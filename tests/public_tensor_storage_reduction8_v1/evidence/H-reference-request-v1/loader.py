import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path('/tmp/HeptaTorch-public-storage-reduction8-reference-git-H-v1/stage.py');p.parent.mkdir(parents=True,exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/108b23649e68631b8a890dc8b79c1eb8b71c69dc/tests/public_tensor_storage_reduction8_v1/evidence/H-reference-request-v1/stage.py",timeout=60) as h:b=h.read(9574)
assert len(b)==9573 and hashlib.sha256(b).hexdigest()=="6adc4770c6c4b14759588c90100406371ea5551da263060410419bd6aa656a5e"
with p.open('xb') as f:f.write(b)
p.chmod(0o644);assert p.read_bytes()==b
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(p)])
