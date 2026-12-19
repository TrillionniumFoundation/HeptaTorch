#!/usr/bin/env python3
import base64,gzip,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/HeptaTorch-combined-core3692-v6-native-H-v1')
PACKAGE=ROOT/'package'
ORIGINAL=PACKAGE/'source-package/basis-core3692/basis-core3675/basis-core3670'
PARTS=[{"path":"/tmp/HeptaTorch-core3692-v6-native-payload-d47c58-part0.json","offset":0,"bytes":900000,"sha256":"fedb2d518c9300ab04598c86ff6a3cd32babcc934bc00807859854962e2249a3"},{"path":"/tmp/HeptaTorch-core3692-v6-native-payload-d47c58-part1.json","offset":900000,"bytes":900000,"sha256":"ad568bb3ec9f30d4f10d50f37934047a610f8c3b47a39fd2f7db88cb82cd8bb2"},{"path":"/tmp/HeptaTorch-core3692-v6-native-payload-d47c58-part2.json","offset":1800000,"bytes":900000,"sha256":"cb5def352644af6abd128572823377ec1f2f331f54bce0a0bb36701f16e21fc7"},{"path":"/tmp/HeptaTorch-core3692-v6-native-payload-d47c58-part3.json","offset":2700000,"bytes":900000,"sha256":"f6fb45baf19dcf2cbdec8eea9d3b216ea4c9d4ec11b2840b21fbcfc536d285df"},{"path":"/tmp/HeptaTorch-core3692-v6-native-payload-d47c58-part4.json","offset":3600000,"bytes":803536,"sha256":"a125a5e1b71fc88a76c41a71b975979f37b96cb3761a620d90c8d8ee41e9d50f"}]
PAYLOAD={"bytes":4403536,"sha256":"d47c58acf3c9b8b6f0f828196dc3c57f64591dab39a2f84ce45912bae2cbbb7f"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary full input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input');return b
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated stage')
need(not Path('/tmp/HeptaTorch-combined-core3675-native-H-v1').exists(),'original future-fenced UNKNOWN output remains absent')
need(not ROOT.exists(),'fresh complete3692 stage root');ROOT.mkdir();PACKAGE.mkdir()
chunks=[]
for row in PARTS:
 b=read(Path(row['path']));need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'complete frozen transport part');chunks.append(b)
payload_raw=b''.join(chunks);need(pin(payload_raw)==PAYLOAD,'complete frozen transport payload')
payload=json.loads(payload_raw);need(payload['schema']=='heptatorch.common3692.native-package-transport.v1','complete transport schema')
transport_index=json.loads(payload['files']['native-source-manifest.json'])['files']
transport_index['native-source-manifest.json']={"bytes":73023,"sha256":"52c2653f9a0b229ffa70a743cb84e9cd812085bd5c0c6b2ba1c3852761bd5a10"}
need(set(transport_index)==set(payload['files']),'exact complete transport inventory')
rows=[dict(path=n,content=text,**transport_index[n]) for n,text in payload['files'].items()]
need(len(rows)==364,'all frozen source files')
for row in rows:
 n=PurePosixPath(row['path']);need(not n.is_absolute() and '..' not in n.parts and str(n)==row['path'],'canonical relative source path')
 b=row['content'].encode();need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'full source payload')
 q=PACKAGE/str(n);q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('xb') as f:f.write(b)
 q.chmod(0o644);need(read(q)==b,'whole written source')
mraw=read(PACKAGE/'native-source-manifest.json');need(pin(mraw)==dict(bytes=73023,sha256='52c2653f9a0b229ffa70a743cb84e9cd812085bd5c0c6b2ba1c3852761bd5a10'),'frozen entire manifest');m=json.loads(mraw)
need(set(m['files'])=={str(q.relative_to(PACKAGE)) for q in PACKAGE.rglob('*') if q.is_file()}-{'native-source-manifest.json'},'complete source population')
for n,w in m['files'].items():need(pin(read(PACKAGE/n))==w,'every full frozen source')
for filename,target_override in [('basis-core3646-verify-build-inverse.json','basis-core3646-verify_build.py'),('verify-build-inverse.json',None)]:
 row=json.loads(read(ORIGINAL/filename));before=read(ORIGINAL/row['basis']);after=read(ORIGINAL/(target_override or row['target']));need(pin(before)==row['original'] and pin(after)==row['derived'],'whole original verifier endpoints');v=before.decode()
 for change in row['changes']:need(v.count(change['before'])==change['count'],'full verifier forward count');v=v.replace(change['before'],change['after'])
 need(v.encode()==after,'full verifier forward')
 for change in reversed(row['changes']):need(v.count(change['after'])==change['count'],'full verifier reverse count');v=v.replace(change['after'],change['before'])
 need(v.encode()==before,'full original verifier inverse')
spec=importlib.util.spec_from_file_location('core3692_full_build_inverse',PACKAGE/'verify_build.py');value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);value.main()
lock=json.loads(read(PACKAGE/'native-builder-lock.json'));need(len(lock['builder_pins'])==8,'all original builders')
for n,w in lock['builder_pins'].items():need(pin(read(ORIGINAL/'frozen-builder'/n))==w,'full original frozen builder')
parent=Path('/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta');need(pin(read(parent))==m['production_parent'],'full exact parent')
compiler=Path(lock['compiler']);linker=Path(lock['linker'])
for name,path in [('compiler',compiler),('linker',linker)]:need(pin(read(path))==lock['tool_pins'][name],'exact complete tool')
proof=dict(status='PASS_COMPLETE_364_SOURCE_STAGE_AND_ORIGINAL_INVERSES',files=364,manifest=pin(mraw),source=m['source'],frozen_builders=8,complete_verifier_chain=True,all_inputs_unchanged=True,native_executed=False)
with (ROOT/'stage-source-admission.json').open('x') as f:f.write(json.dumps(proof,sort_keys=True,indent=2)+'\n')
print(json.dumps(proof,sort_keys=True),flush=True)
argv=[sys.executable,'-I','-S','-B',str(PACKAGE/'resource_build.py'),'--parent',str(parent),'--builder',str(ORIGINAL/'frozen-builder'),'--compiler',str(compiler),'--linker',str(linker),'--supervisor',str(PACKAGE/'native-basis-process.py'),'--repository','/tmp/HeptaTorch-joint-training3471-H-v1/repository','--output',str(ROOT/'native-sampled-v1')]
with (ROOT/'resource-launch-intent.json').open('x') as f:f.write(json.dumps(dict(argv=argv,original_resource_controller_timeout_seconds=3600,original_phase_timeout_seconds=1200),sort_keys=True,indent=2)+'\n')
os.execv(sys.executable,argv)
