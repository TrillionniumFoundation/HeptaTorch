import hashlib,os,pathlib,sys,urllib.request
p=pathlib.Path('/tmp/HeptaTorch-public-tensor-inspection-leaf16-reference-git-H-v1/stage.py');p.parent.mkdir(parents=True,exist_ok=False)
with urllib.request.urlopen("https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/6d7bba340042cca87839893cccaa00923a6d81ea/tests/public_tensor_inspection_v1/evidence/H-leaf-reference-request-v1/stage.py",timeout=60) as h:b=h.read(7777)
assert len(b)==7776 and hashlib.sha256(b).hexdigest()=="1ad004464c24ff432b732b1c07f3b8a7e43cbcbfd0a1ddaa4818b0e71ebe6652"
with p.open('xb') as f:f.write(b)
p.chmod(0o644);assert p.read_bytes()==b
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(p)])
