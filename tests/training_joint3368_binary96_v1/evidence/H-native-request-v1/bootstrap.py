import hashlib,pathlib,runpy,urllib.request
R=pathlib.Path('/tmp/HeptaTorch-training-joint3368-binary96-controller-v1')
R.mkdir(parents=True,exist_ok=False)
FILES={"H-joint-binary-controller-v1.py":{"bytes":10684,"sha256":"5b958a55c846c1d34d48500bb85256bb2600a7e55d90fc1b05d7bcf65da68225"},"H-joint-binary-spec-v1.json":{"bytes":56604,"sha256":"71829dbfebcd62d95692b2a7c91c4390880bf75fc3852f59bf114a99cedbf9b3"}}
for name,expected in FILES.items():
 url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/328cefe8a483940ee632fe6ce60a7be7a6d9b432/tests/training_joint3368_binary96_v1/evidence/H-native-request-v1/'+name
 with urllib.request.urlopen(url,timeout=90) as response:raw=response.read(expected['bytes']+1)
 if len(raw)!=expected['bytes'] or hashlib.sha256(raw).hexdigest()!=expected['sha256']:raise ValueError('complete frozen controller '+name)
 with (R/name).open('xb') as f:f.write(raw)
 (R/name).chmod(0o600)
runpy.run_path(str(R/'H-joint-binary-controller-v1.py'),run_name='__main__')
