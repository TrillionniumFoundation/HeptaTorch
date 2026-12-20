"""Restore complete functional-shape originals and optionally replay native90 on the pinned clone candidate."""
import argparse,base64,hashlib,io,json,os,stat,struct,subprocess,sys,tarfile,tempfile,time,zlib
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def need(v,s):
 if not v:raise ValueError(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phy(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phy(p);need(stat.S_ISREG(a[2])and a[3]==1,'ordinary input');b=p.read_bytes();need(phy(p)==a,'stable input');return b
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(read(p)==b,'complete saved bytes')
def safe(n):
 p=PurePosixPath(n);need(not p.is_absolute()and str(p)==n and all(v not in('','..','.')for v in p.parts),'safe exact member');return str(p)
def snapshot(paths):return[dict(path=str(p),physical=phy(p),**pin(read(p)))for p in paths]
def verify_frames(root):
 sessions=frames=0
 for d in sorted([*(root/'cases').iterdir(),*(root/'probes').iterdir()]):
  t=json.loads(read(d/'transport.json'));need(t['exit_code']==0 and t['clean_eof']and t['process_stopped']and not t['cleanup_errors'],'clean native termination')
  for field,name in(('frames.jsonl','frames.jsonl'),('requests.frames.bin','requests.frames.bin'),('responses.frames.bin','responses.frames.bin'),('stderr','stderr.bin'),('stdout_after_responses','stdout-after-responses.bin')):
   need(pin(read(d/name))==t[field],'whole saved stream identity')
  rows=[json.loads(x)for x in read(d/'frames.jsonl').splitlines()]
  need(len(rows)==t['attempted_frames']==t['completed_frames']and [x['frame']for x in rows]==list(range(1,len(rows)+1)),'complete ordered frame population')
  for name,key,magic in(('requests.frames.bin','request',b'HTOWNR01'),('responses.frames.bin','response',b'HTOWNS01')):
   data=read(d/name);offset=0
   for row in rows:
    body=data[offset:offset+row[key]['bytes']];need(pin(body)==row[key]and len(body)>=16 and body[:8]==magic and struct.unpack_from('<Q',body,8)[0]==len(body)-16,'complete original frame body')
    offset+=len(body)
   need(offset==len(data),'no omitted stream bytes')
  sessions+=1;frames+=len(rows)
 need(sessions==90 and frames==776,'unchanged final90 process/frame population');return dict(sessions=sessions,frames=frames)
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);a.add_argument('--replay',action='store_true');a.add_argument('--binary',type=Path);args=a.parse_args();out=args.output.resolve()
 need(out!=P and P not in out.parents,'output outside publication');out.mkdir(parents=True,exist_ok=False);at=time.monotonic()
 public=sorted(p for p in P.rglob('*')if p.is_file());pb=snapshot(public);save(out/'public-before.json',enc(pb))
 container=json.loads(read(P/'container.json'));compressed=bytearray()
 for row in container['parts']:
  b=read(P/safe(row['path']));need(pin(b)==row['encoded'],'whole encoded part');d=base64.b64decode(b,validate=True);need(pin(d)==row['decoded'],'whole decoded part');compressed.extend(d)
 need(pin(compressed)==container['gzip'],'whole compressed archive')
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS);rawhash=hashlib.sha256();rawsize=0
 restored=[]
 with tempfile.TemporaryFile(dir=out)as raw:
  for offset in range(0,len(compressed),4096):
   pending=bytes(compressed[offset:offset+4096])
   while pending:
    b=decoder.decompress(pending,65536);pending=decoder.unconsumed_tail
    need(not decoder.unused_data,'one gzip stream without trailing bytes');raw.write(b);rawhash.update(b);rawsize+=len(b)
  b=decoder.flush();raw.write(b);rawhash.update(b);rawsize+=len(b)
  need(decoder.eof and not decoder.unused_data and dict(bytes=rawsize,sha256=rawhash.hexdigest())==container['raw_tar'],'complete gzip CRC and exact raw tar');raw.seek(0)
  with tarfile.open(fileobj=raw,mode='r:')as tar:
   members=tar.getmembers();need(all(m.isfile()for m in members)and len({m.name for m in members})==len(members),'unique ordinary members')
   mr=tar.extractfile('manifest.json').read();need(pin(mr)==container['manifest']and mr==read(P/'originals-manifest.json'),'complete manifest');manifest=json.loads(mr)
   expected={'originals/'+r['path']:r for r in manifest['members']}
   need(len(expected)==manifest['count']==container['members']and set(expected)|{'manifest.json'}=={m.name for m in members},'complete exact original population')
   for member in members:
    name=safe(member.name)
    if name=='manifest.json':
     need(member.mode==420,'manifest mode');save(out/name,mr);continue
    row=expected[name];need(member.mode==row['mode'],'original mode');path=out/name;path.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();size=0
    with tar.extractfile(member)as source,path.open('xb')as target:
     while True:
      block=source.read(65536)
      if not block:break
      target.write(block);h.update(block);size+=len(block)
     target.flush();os.fsync(target.fileno())
    path.chmod(member.mode);need(dict(bytes=size,sha256=h.hexdigest())=={k:row[k]for k in('bytes','sha256')},'whole original bytes')
    need(pin(read(path))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(path.lstat().st_mode)==row['mode'],'complete restored byte/mode')
    restored.append(dict(path=name,physical=phy(path),mode=row['mode'],bytes=size,sha256=h.hexdigest()))
 save(out/'restored-before.json',enc(restored));root=out/'originals'
 reference=json.loads(read(root/'reference/cases-result.json'));final=json.loads(read(root/'actual-native/cases-result.json'));need(reference==final and len(final)==72,'all72 exact actual reference comparisons')
 rp=json.loads(read(root/'reference/probes-result.json'));np=json.loads(read(root/'actual-native/probes-result.json'));need(len(rp)==len(np)==18,'all18 argument probes')
 for x,y in zip(rp,np):need({k:v for k,v in x.items()if k!='message'}=={k:v for k,v in y.items()if k!='message'},'complete argument outcome or exception type')
 need(read(root/'reference/inputs-before.json')==read(root/'reference/inputs-after.json'),'complete recorded reference input stability')
 original_frames=verify_frames(root/'actual-native');replay=None
 if args.replay:
  need(args.binary is not None,'--replay requires the native image restored from the published clone-release package');binary=args.binary.resolve();image_before=snapshot([binary]);need(pin(read(binary))==dict(bytes=13815808,sha256='b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933'),'exact published clone candidate')
  bindings=out/'replay-bindings';sources=sorted((root/'actual-native/executed-source/bindings').glob('*.py'));need({p.name for p in sources}=={'__init__.py','_functional.py','_native.py','_rankn.py','_tensor.py','nn.py','optim.py'},'all seven executed binding sources')
  for path in sources:save(bindings/'heptatorch'/path.name,read(path))
  dest=out/'fresh-native';cmd=[sys.executable,'-I','-S','-B',str(root/'run_native.py'),'--binary',str(binary),'--bindings',str(bindings),'--output',str(dest)]
  save(out/'replay-request.json',enc(dict(argv=cmd,timeout_seconds=120)));t=time.monotonic()
  with(out/'replay-stdout').open('xb')as stdout,(out/'replay-stderr').open('xb')as stderr:
   process=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=120,check=False)
  terminal=dict(exit_code=process.returncode,elapsed_seconds=time.monotonic()-t,stdout=pin(read(out/'replay-stdout')),stderr=pin(read(out/'replay-stderr')),stdout_EOF=True,stderr_EOF=True)
  save(out/'replay-terminal.json',enc(terminal));need(process.returncode==0 and terminal['stderr']['bytes']==0,'fresh actual native runner exit0 and empty stderr')
  for name in('cases-result.json','probes-result.json'):need(read(root/'actual-native'/name)==read(dest/name),'whole final result bytes reproduced')
  need(snapshot([binary])==image_before,'external native image physically unchanged')
  replay=dict(terminal=terminal,complete_frames=verify_frames(dest),both_whole_final_results_identical=True)
 for row in restored:
  p=out/row['path'];need(phy(p)==row['physical']and pin(read(p))=={k:row[k]for k in('bytes','sha256')},'all restored inputs unchanged')
 need(snapshot(public)==pb,'all publication inputs unchanged');save(out/'restored-after.json',enc(restored))
 result=dict(status='PASS_COMPLETE_FUNCTIONAL_SHAPES_CLONE_INTEGRATION',members=manifest['count'],logical_bytes=manifest['logical_bytes'],actual_reference_cases=72,argument_probes=18,original_frames=original_frames,replay=replay,all_public_and_restored_inputs_unchanged=True,oracle_authoritative_terminal_confirmed=False,source33_admitted=False,original35_qualified=False,default_promoted=False,old_physical_identity_transferred=False,elapsed_seconds=time.monotonic()-at)
 save(out/'report.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()

