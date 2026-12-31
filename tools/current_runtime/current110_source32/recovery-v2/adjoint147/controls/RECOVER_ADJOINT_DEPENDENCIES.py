"""Restore historical Adjoint inputs using complete frozen source inverses."""
import base64,copy,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return{k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def read(p,w):
 a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns)and pin(b)==w,'whole fixed input '+str(p));reads.append(dict(path=str(p),**w));return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'preexisting exact recovery output')
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback');return dict(path=str(p),**pin(b))
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
started=time.monotonic();cpu=time.process_time();reads=[];steps=[]
R=Path('/tmp/heptatorch-source32-ci-recovery-v2');S=Path('/tmp/heptatorch-source32-restored147-v1/original-outputs');A=Path('/tmp/heptatorch-source32-adjoint147-ready-v1')
raw=read(R/'COMPLETE_CURRENT_STATIC_CONSTRUCTION.git09ac4c6f.zlib.base64',dict(bytes=1610469,sha256='b7998710894e049d50bb25d198d841ca3c8e06a6f52fd45d90bde6451894d6a9'))
z=base64.b64decode(raw);d=zlib.decompressobj();b=d.decompress(z,7223140)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==dict(bytes=7223139,sha256='59639eedd2e441852ae4a4d6d49db2b61a12857ef9c8f42e075e2275572a441c'),'whole original position proof');fact=json.loads(b)
semantic=read(S/'CURRENT_SEMANTIC_VIEW.hepta',dict(bytes=15713632,sha256='45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c'))
union=json.loads(read(S/'OWNER147_UNION_SPEC.json',dict(bytes=5745332,sha256='e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181')))
proof=json.loads(read(S/'COMPLETE_SOURCE_RELATION.json',dict(bytes=5854320,sha256='9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f')))
body=semantic;relation=proof['complete_current147_positioned_inverse'];need(len(relation['steps'])==161 and pin(body)==relation['whole_after'],'all161 current inverse')
for e in relation['steps']:
 need(pin(body)==e['before'],'positioned preimage');at=e['offset'];name=e['name']
 if e['kind']=='helper':a=union['new_helpers'][name]['text'].encode();b=b''
 else:
  need(e['kind']=='function','known full inverse kind');a,b=(union['functions'][name][k]['text'].encode()for k in('after','before'))
 need(pin(a)==e['removed']and (e['kind']=='helper' and b==b'' or pin(b)==e['inserted'])and body[at:at+len(a)]==a,'whole positioned original bytes');body=body[:at]+b+body[at+len(a):];need(pin(body)==e['after'],'positioned postimage')
need(pin(body)==relation['whole_before']==dict(bytes=15614669,sha256='b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a'),'entire original4456 baseline')
baseline=body
for e in reversed(relation['steps']):
 at=e['offset'];name=e['name'];need(pin(body)==e['after'],'reverse preimage')
 if e['kind']=='helper':a=b'';b=union['new_helpers'][name]['text'].encode()
 else:a,b=(union['functions'][name][k]['text'].encode()for k in('before','after'))
 need(body[at:at+len(a)]==a,'reverse complete body');body=body[:at]+b+body[at+len(a):];need(pin(body)==e['before'],'reverse postimage')
need(body==semantic,'full161 inverse replay equals current source')
body=baseline;old_union=fact['complete70_plus5_union'];need(len(old_union['functions'])==70 and len(old_union['new_helpers'])==5,'whole original70+5')
for e in reversed(fact['full_helper_removal_and_insertion_positions']):
 raw=e['whole_utf8'].encode();at=e['offset_after_prior_removals'];need(pin(raw)==ident(e)and raw==old_union['new_helpers'][e['function']]['text'].encode(),'exact original helper');before=pin(body);body=body[:at]+raw+body[at:];steps.append(dict(kind='helper',name=e['function'],offset=at,before=before,after=pin(body)))
for name,row in old_union['functions'].items():
 a,b=(row[k]['text'].encode()for k in('before','after'));need(pin(a)==ident(row['before'])and pin(b)==ident(row['after'])and body.count(a)==1,'one whole original70 before');at=body.index(a);before=pin(body);body=body[:at]+b+body[at+len(a):];steps.append(dict(kind='function',name=name,offset=at,before=before,after=pin(body)))
need(pin(body)==fact['semantic_runtime']==dict(bytes=15708918,sha256='d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c'),'entire original semantic70')
out=[put(R/'owner-chain-recovered-v1/SEMANTIC70.original.hepta',body)]
envelope=json.loads(read(A/'CURRENT47_ADJOINT_RESULT.envelope.json',dict(bytes=240880,sha256='3abaf23c5d9b37dae2e538c98ee4aaaaefd8b3bd84f923788e57e3953f8b17a8')))
packed=base64.b64decode(envelope['data_base64'],validate=True);need(pin(packed)==ident(envelope['source']),'original compressed result');d=zlib.decompressobj();decoded=d.decompress(packed,envelope['decoded']['bytes']+1)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==ident(envelope['decoded']),'original whole result stream');o=json.loads(decoded)
prior=enc(dict(current=o['prior_e09_current'],original=o['historical_original'],only_source_identities_changed=o['prior_only_source_identities_changed']));need(pin(prior)==dict(bytes=905979,sha256='2869885f3995bbdf86b6ac7b0fd95e92f19503efa8da58b3c62d0b0cb118197b'),'whole actual prior result')
spec=json.loads((A/'CURRENT47_ADJOINT_SPEC.json').read_bytes());spec['parent_runtime']=o['prior_e09_current']['runtime'];spec_raw=enc(spec);need(pin(spec_raw)==dict(bytes=24829,sha256='aafa9e42ef96715ef63bf733fbbdbb7b653481fe1eb5158210adc9d267698b25'),'exact entire prior composed spec')
out.extend([put(R/'adjoint147-originals/PRIOR_COMPLETE_RESULT.original.json',prior),put(R/'adjoint147-originals/PRIOR_COMPOSED_SPEC.original.json',spec_raw)])
report=dict(schema='heptatorch.source32.adjoint-input-recovery-after-reconnect.v1',status='PASS_EXACT_ORIGINAL_INPUT_BYTES_RECOVERED',inputs=reads,complete_current161_inverse_and_reverse=True,original70_functions=70,original_helpers=5,original70_recovery_steps=steps,outputs=out,model_executed=False,full_SOURCE_admission=None,original32_admission=None,resource=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
put(A/'RECOVERY_REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],outputs=len(out),cpu_seconds=report['cpu_seconds'])))
