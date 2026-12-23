import base64,gzip,hashlib,json,os
from pathlib import Path
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch');P=R/'tools/current_runtime/rankn_seed_axes_r41_v1';O=R/'build/v22-original-torch-reference'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
raw=(O/'reference.json').read_bytes();report=(O/'report.json').read_bytes();plan=(P/'cases.json').read_bytes();driver=(P/'torch_reference.py').read_bytes()
assert pin(raw)=={'bytes':772651,'sha256':'c8478bd1d594e4af0c06885b8796cd97568eceb858f18b7f7453fbd01177d63e'}
assert pin(report)=={'bytes':3344,'sha256':'2f89a16da4f13781129123afd45e5cef8e5f03261523f2d679d800972fd7403c'}
assert pin(plan)=={'bytes':108131,'sha256':'493b078d2fe7bde67628c929042d8ee5d3dc03bd657bb99f43312f448a3f38f2'}
q=json.loads(raw);assert len(q['cases'])==14 and all(x['status']=='PASS'for x in q['cases'])
packed=base64.encodebytes(gzip.compress(raw,mtime=0));assert gzip.decompress(base64.b64decode(packed))==raw
manifest={'schema':'heptatorch.rankn-seed-axes.frozen-reference.r41.v1','reference':pin(raw),'compressed':pin(packed),'capture_report':pin(report),'capture_driver':pin(driver),'plan':pin(plan),'native_results_used':False,'actual_torch_version':'2.15.0+cpu','actual_torch_git_version':'d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','cases':14}
files={'torch-reference.json.gz.b64':packed,'torch-reference-capture.json':report,'REFERENCE.json':(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()}
for n,b in files.items():
 with(P/n).open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
print(json.dumps({'reference_files':{n:pin(b)for n,b in files.items()}},sort_keys=True))
