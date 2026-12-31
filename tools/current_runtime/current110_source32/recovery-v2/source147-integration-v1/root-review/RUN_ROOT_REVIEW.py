import base64,hashlib,json,os,subprocess,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-root-source147-install-review-v1")
EXPECTED=json.loads("[{\"path\":\"prepared/MATERIALIZATION_REQUEST.json\",\"sha\":\"516ff2e83fc8c90614d391e5cb7460543364e61f\"},{\"path\":\"prepared/MATERIALIZE_SOURCE147.py\",\"sha\":\"92fb1d8fc748de27631b9c9fc4abca241d03583d\"},{\"path\":\"prepared/SOURCE_EXECUTION_ARGS.json\",\"sha\":\"46ef17508a83919569ad862a4f7a2fa17088b32a\"},{\"path\":\"prepared/MATERIALIZATION_LAUNCH.json\",\"sha\":\"8ae0d7f3160cbb6c80e51f6e3807212341debb2f\"},{\"path\":\"transport/BUNDLE.part000.bin.envelope.json\",\"sha\":\"b1a97563534bf1abb95b15181a8dd02702f0c436\"},{\"path\":\"transport/BUNDLE.part001.bin.envelope.json\",\"sha\":\"aea96ad2d5431596b4278edec29bf1153088eb86\"},{\"path\":\"transport/BUNDLE.part002.bin.envelope.json\",\"sha\":\"dd02786b00b4acec43509751c58323389af34fe5\"},{\"path\":\"transport/BUNDLE.part003.bin.envelope.json\",\"sha\":\"56f91dea8eaaf94ca0cd2e93730e1c6ba7e3a788\"},{\"path\":\"transport/BUNDLE.part004.bin.envelope.json\",\"sha\":\"0ced74c86d8f713e79259171039ee5299d7b02e1\"},{\"path\":\"transport/BUNDLE.part005.bin.envelope.json\",\"sha\":\"2941def82b1032a7f2f31d050905d89e5eabc496\"},{\"path\":\"transport/BUNDLE.part006.bin.envelope.json\",\"sha\":\"2242e81482a7f36ffde79b58ec5feac47c622121\"},{\"path\":\"transport/BUNDLE.part007.bin.envelope.json\",\"sha\":\"8a69c574d2a40181626c18902af5bddabdff5fc7\"},{\"path\":\"transport/BUNDLE.part008.bin.envelope.json\",\"sha\":\"8eea18dbe994d4dff69451e2ea8c66b9a00dab09\"},{\"path\":\"transport/BUNDLE.part009.bin.envelope.json\",\"sha\":\"1984bf8e2097bcd0a2dbc0d1aa505533b61477e5\"},{\"path\":\"transport/BUNDLE.part010.bin.envelope.json\",\"sha\":\"df5ca9941ba59066fe6801563177be4d9f1f3e22\"},{\"path\":\"transport/BUNDLE.part011.bin.envelope.json\",\"sha\":\"8ba8908a2d28f21d5c6ac09a55c2c71a1935b931\"},{\"path\":\"transport/BUNDLE.part012.bin.envelope.json\",\"sha\":\"5098cdbb49c437ab365721c76f73f4101e20c171\"},{\"path\":\"CHECK_ACTUAL_MATERIALIZATION147.py\",\"sha\":\"96e3e25e36fa3022ae82398993bb66713306f1db\"},{\"path\":\"actual-materialization/REPORT.json\",\"sha\":\"dcdcd305d4cccfa23acd44eb8cac145bc820663a\"},{\"path\":\"actual-materialization/REPORT.json.zlib.exact-envelope.json\",\"sha\":\"b623c7c1f6156752e27ac9bca49f98e186f7ff25\"},{\"path\":\"actual-materialization/HANDOFF.json\",\"sha\":\"fd4b8c171c8ace029c8d0b77eed6c17061bbd267\"},{\"path\":\"actual-materialization/SOURCE_EXECUTION_ARGS.json\",\"sha\":\"46ef17508a83919569ad862a4f7a2fa17088b32a\"},{\"path\":\"actual-materialization/H_STATUS.raw.json\",\"sha\":\"f9c95b5c4e99698bb46d9efd656dc5a4bcc2e922\"},{\"path\":\"actual-materialization/H_STREAMS.raw.json\",\"sha\":\"78f95f05ea48f67c37b98abe87656a512e765133\"},{\"path\":\"actual-materialization/H_START.raw.json\",\"sha\":\"00abe97a73bb45b916a62254de0b42ef064e6836\"}]")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
before={}
for row in EXPECTED:
 p=ROOT/row['path'];raw=p.read_bytes();assert git(raw)==row['sha'];before[row['path']]=pin(raw)
for p in sorted((ROOT/'transport').glob('BUNDLE.part*.bin.envelope.json')):
 e=json.loads(p.read_bytes());raw=base64.b64decode(e['data_base64'],validate=True);assert pin(raw)=={k:e['source'][k]for k in('bytes','sha256')}
 target=p.with_name(p.name.removesuffix('.envelope.json'))
 with target.open('xb')as f:f.write(raw)
e=json.loads((ROOT/'actual-materialization/REPORT.json.zlib.exact-envelope.json').read_bytes());packed=base64.b64decode(e['data_base64'],validate=True);assert pin(packed)=={k:e['compressed'][k]for k in('bytes','sha256')}
with (ROOT/'actual-materialization/REPORT.json.zlib').open('xb')as f:f.write(packed)
os.nice(19);start=time.monotonic();cmd=['python3','-I','-S','-B',str(ROOT/'CHECK_ACTUAL_MATERIALIZATION147.py')]
try:
 p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35);rc=p.returncode;out=p.stdout;err=p.stderr;timeout=False
except subprocess.TimeoutExpired as e:
 rc=None;out=e.stdout or b'';err=e.stderr or b'';timeout=True
for name,raw in [('root-review.stdout.log',out),('root-review.stderr.log',err)]:
 with (ROOT/name).open('xb')as f:f.write(raw)
report=dict(schema='heptatorch.source147.root-actual-complete-install-reader.v1',command=cmd,exit_code=rc,timed_out=timeout,elapsed_seconds=time.monotonic()-start,stdout=pin(out),stderr=pin(err),all25_original_input_files_unchanged=all(pin((ROOT/n).read_bytes())==v for n,v in before.items()),inputs=before,original_inner_CPU_seconds=15,original_inner_wall_seconds=30,outer_wall_seconds=35,original_memory_bytes=268435456,nice=19,new_H_workload_launched=False,full_SOURCE_qualification=None,original32_qualification=None)
with (ROOT/'ROOT_REPLAY_PROCESS.json').open('xb')as f:f.write(enc(report))
print(json.dumps(report,sort_keys=True))
assert rc==0 and not timeout and not err and report['all25_original_input_files_unchanged']
