"""Restore the complete release task and optionally replay its unchanged full20."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,s):
 if not v:raise ValueError(s)
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);need(stat.S_ISREG(a[2])and a[3]==1,'ordinary complete input');b=p.read_bytes();need(a==physical(p),'stable complete read');return b
def safe(name):
 q=PurePosixPath(name);need(not q.is_absolute()and str(q)==name and all(x not in('','..','.')for x in q.parts),'safe exact relative member');return q
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);need(read(p)==b and stat.S_IMODE(p.lstat().st_mode)==mode,'complete restored bytes and mode')
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);a.add_argument('--replay',action='store_true');args=a.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 c=json.loads(read(P/'container.json'));pieces=[]
 for row in c['parts']:
  b=read(P/str(safe(row['path'])));need(pin(b)==row['encoded'],'whole encoded part');decoded=base64.b64decode(b,validate=True);need(pin(decoded)==row['decoded'],'whole decoded part');pieces.append(decoded)
 archive=b''.join(pieces);need(pin(archive)==c['archive'],'whole XZ');decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(archive)
 need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64,'single complete CRC64 XZ stream');need(pin(raw)==c['raw_tar'],'whole raw tar');restored=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  members=tar.getmembers();need(all(m.isfile()for m in members)and len({m.name for m in members})==len(members),'unique ordinary archive members')
  mr=tar.extractfile('manifest.json').read();need(pin(mr)==c['manifest']and mr==read(P/'originals-manifest.json'),'whole immutable original index');manifest=json.loads(mr)
  expected={'originals/'+r['path']:r for r in manifest['members']};need(len(expected)==manifest['count']==c['members']==584 and set(expected)|{'manifest.json'}=={m.name for m in members},'complete exact584 original population')
  for m in members:
   name=str(safe(m.name));b=tar.extractfile(m).read()
   if name=='manifest.json':need(b==mr and m.mode==420,'whole index member');mode=420
   else:
    row=expected[name];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode'],'complete original bytes and mode');mode=row['mode']
   save(out/name,b,mode)
   if name!='manifest.json':restored.append(dict(path=name,physical=physical(out/name),mode=mode,**pin(b)))
 save(out/'restoration-ledger.json',enc(dict(members=restored,old_physical_identity_transferred=False)))
 current=out/'originals/current';source=Path(c['source_roots']['current']);registered=[]
 for attempt in c['original_executions']:
  before=json.loads(read(current/attempt['path']/'inputs-before.json'));after=json.loads(read(current/attempt['path']/'inputs-after.json'))
  need(before==after and len(before)==attempt['registered_inputs'],'complete original before/after input ledgers')
  for row in before:
   rel=Path(row['path']).relative_to(source);candidates=[current/rel,current/attempt['path']/'executed-source'/rel];matches=[]
   for candidate in candidates:
    if candidate.is_file()and pin(read(candidate))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(candidate.lstat().st_mode)==row['mode']:matches.append(str(candidate.relative_to(out)))
   need(matches,'complete registered input material, including exact historical executed-source version')
   registered.append(dict(attempt=attempt['path'],original_input=row,complete_matching_members=matches,old_physical_identity_transferred=False))
 need(len(registered)==305,'complete152+153 registered input occurrences');save(out/'registered-input-custody.json',enc(registered));replay=None
 if args.replay:
  dest=out/'fresh-replay';cmd=[sys.executable,'-I','-B','-S',str(current/'run.py'),'--output',str(dest),'--phase','full']
  save(out/'replay-request.json',enc(dict(argv=cmd,timeout_seconds=300,old_physical_identity_transferred=False)));t=time.monotonic()
  with(out/'replay-stdout').open('xb')as stdout,(out/'replay-stderr').open('xb')as stderr:proc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=300,check=False)
  terminal=dict(exit_code=proc.returncode,elapsed_seconds=time.monotonic()-t,stdout=pin(read(out/'replay-stdout')),stderr=pin(read(out/'replay-stderr')));save(out/'replay-terminal.json',enc(terminal));need(proc.returncode==0,'actual complete full20 replay exit0')
  equal=[]
  for name in('proof.json','controls/proof.json'):
   old=read(current/'full-v1'/name);new=read(dest/name);need(old==new,'whole stable complete replay output');equal.append(dict(path=name,**pin(old)))
  old=read(current/'full-v1/controls/raw-observations.json');new=read(dest/'controls/raw-observations.json');need(old.replace(str(source).encode(),str(current).encode())==new,'complete fixed raw traceback path mapping')
  replay=dict(terminal=terminal,complete_equal_outputs=equal,full_raw_prefix_replacements=old.count(str(source).encode()),all20_controls_replayed=True,old_physical_identity_transferred=False)
 report=dict(status='PASS_COMPLETE584_RELEASE_HISTORY_CUSTODY',members=584,logical_bytes=manifest['logical_bytes'],registered_input_occurrences=305,archive=c['archive'],raw_tar=c['raw_tar'],all_bytes_modes_verified=True,single_crc64_xz=True,old_physical_identity_transferred=False,source33_admitted=False,native_executed=False,replay=replay,elapsed_seconds=time.monotonic()-start)
 save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
