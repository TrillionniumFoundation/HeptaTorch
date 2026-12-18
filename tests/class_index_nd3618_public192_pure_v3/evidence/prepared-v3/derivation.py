#!/usr/bin/env python3
"""Preserve every original pure gate after the official future fence of the original producer."""
import ast,gzip,hashlib,json,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path('/tmp/heptatorch-nd3618-public192-v2')
OLD=ROOT/'pure-package-v2'
OUT=ROOT/'pure-package-v3'
META=json.loads((ROOT/'pure-recovery-inputs-v3.json').read_bytes())
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
 return b.decode()
oldmanifest=json.loads(read(OLD/'source/source-manifest.json'))
original={n:read(OLD/'source'/n) for n in [*oldmanifest['files'],'source-manifest.json']}
for n,w in oldmanifest['files'].items():assert pin(original[n])==w,n
files={n:v for n,v in original.items() if n!='source-manifest.json'}
d=META['native_config_derivation'];proof={}
def update(name,record_name,replacements):
 before=files[name];after=before;edits=[]
 for a,b in replacements:
  count=after.count(a);assert count==1,(name,a,count)
  after=after.replace(a,b);edits.append(dict(before=a,after=b,count=count))
 back=after
 for e in reversed(edits):
  assert back.count(e['after'])==e['count'];back=back.replace(e['after'],e['before'])
 assert back==before
 record=json.loads(files[record_name]);entry=record[name] if record_name=='pure-successor-inverses.json' else record
 assert entry['derived']==pin(before)
 entry['intermediate_complete_logmath_v2_predecessor']=pin(before)
 entry['recovery_edits_start']=len(entry['edits'])
 entry['edits'].extend(edits);entry['derived']=pin(after)
 files[name]=after;files[record_name]=js(record)
 proof[name]=dict(basis=pin(before),candidate=pin(after),edits=edits,complete_forward_and_inverse=True)
update('native_admission.py','pure-successor-inverses.json',[
 ('aac07cad3fc1305b9ba816183ad22649699890e79f272fd61587bf42964fcc64',d['derived']['sha256']),
 ('/tmp/HeptaTorch-class-index-nd3618-public192-native-H-v2',d['edits'][1]['after'])])
update('producer-file-dispatch.py','producer-file-dispatch-inverse.json',[(e['old'],e['new']) for e in META['dispatcher_edits']])
assert files['producer-file-dispatch.py']==META['dispatcher']
files['producer-config-derivation.json']=js(d)
for name in ('pure.py','traffic_replay.py','audit_guard.py','traffic-replay-derivation.json','source_check.py','producer-bootstrap.py'):
 assert files[name]==original[name],name
for name in files:
 if name.startswith('execution-source/'):assert files[name]==original[name],name
mf=dict(oldmanifest);mf['files']={n:pin(v) for n,v in sorted(files.items())};files['source-manifest.json']=js(mf)
wrapper={p.relative_to(OLD/'wrapper').as_posix():read(p) for p in (OLD/'wrapper').rglob('*') if p.is_file()}
wm=json.loads(wrapper['wrapper-manifest.json']);assert len(wrapper)==9 and set(wrapper)==set(wm['files'])|{'wrapper-manifest.json'}
for n,w in wm['files'].items():assert pin(wrapper[n])==w
assert len(files)==307
OUT.mkdir(exist_ok=False)
cap={}
for prefix,collection in [('source',files),('wrapper',wrapper)]:
 for n,v in collection.items():
  p=OUT/prefix/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(v);p.chmod(0o644)
  if n.endswith('.py'):ast.parse(v,filename=n)
  cap[prefix+'/'+n]=v
raw=(json.dumps(cap,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
assert len(raw)<4194304
packed=gzip.compress(raw,mtime=0);(ROOT/'pure-capsule-v3.json.gz').write_bytes(packed)
summary=dict(source_files=307,wrapper_files=9,total=316,plain=pin(raw),gzip=pin(packed),source_manifest=pin(files['source-manifest.json']),wrapper_manifest=pin(wrapper['wrapper-manifest.json']),comparison=META['comparison'],new_whole_inverses=proof,all_268_producer_sources_byte_exact=True,all_numeric_comparison_and_frame_replay_code_byte_exact=True)
(ROOT/'pure-package-summary-v3.json').write_text(js(summary))
E=ROOT/'pure-source-preflight-v3';E.mkdir(exist_ok=False)
argv=[sys.executable,'-I','-S','-B',str(OUT/'source/source_check.py'),'--report',str(E/'report.json')]
started=time.monotonic();r=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
(E/'stdout').write_bytes(r.stdout);(E/'stderr').write_bytes(r.stderr)
(E/'request-and-terminal.json').write_text(js(dict(argv=argv,elapsed_seconds=time.monotonic()-started,exit_code=r.returncode,stdout=pin(r.stdout),stderr=pin(r.stderr),stdout_EOF=True,stderr_EOF=True)))
assert r.returncode==0,(r.returncode,r.stdout.decode()[-4000:],r.stderr.decode())
cli=[]
for n in ('source/pure.py','wrapper/run_pure.py'):
 a=[sys.executable,'-I','-S','-B',str(OUT/n),'--help'];z=subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
 assert z.returncode==0,(n,z.stderr)
 cli.append(dict(argv=a,exit_code=z.returncode,stdout=pin(z.stdout),stderr=pin(z.stderr),stdout_text=z.stdout.decode(),stderr_text=z.stderr.decode()))
(E/'cli-checks.json').write_text(js(cli))
print(js(summary))
