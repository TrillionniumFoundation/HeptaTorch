"""Restore all366 retain originals; optionally run the same full14 controls."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,s):
 if not v:raise ValueError(s)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'ordinary input');b=p.read_bytes();z=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),'stable complete read');return b
def safe(name):
 q=PurePosixPath(name);need(not q.is_absolute()and name==str(q)and all(x not in('','..','.')for x in q.parts),'safe exact relative member');return q
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);need(read(p)==b and stat.S_IMODE(p.lstat().st_mode)==mode,'complete restored bytes/mode')
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',required=True,type=Path);a.add_argument('--replay',action='store_true');args=a.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 c=json.loads(read(P/'container.json'));chunks=[]
 for row in c['parts']:
  b=read(P/str(safe(row['path'])));need(pin(b)==row['encoded'],'whole encoded part');raw=base64.b64decode(b,validate=True);need(pin(raw)==row['decoded'],'whole decoded part');chunks.append(raw)
 archive=b''.join(chunks);need(pin(archive)==c['archive'],'whole archive');decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(archive);need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64,'single complete CRC64 XZ stream');need(pin(raw)==c['raw_tar'],'whole raw tar')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  members=tar.getmembers();need(len({m.name for m in members})==len(members)and all(m.isfile()for m in members),'unique ordinary tar members');manifest_raw=tar.extractfile('manifest.json').read();need(pin(manifest_raw)==c['manifest'],'whole original index');manifest=json.loads(manifest_raw);expected={'originals/'+r['path']:r for r in manifest['members']};need(len(expected)==manifest['count']==366 and set(expected)|{'manifest.json'}=={m.name for m in members},'complete exact366 originals')
  for m in members:
   name=str(safe(m.name));b=tar.extractfile(m).read()
   if name=='manifest.json':need(b==manifest_raw,'manifest bytes');mode=420
   else:
    row=expected[name];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode'],'whole original bytes/mode');mode=row['mode']
   save(out/name,b,mode)
 original=out/'originals';source=Path(c['source']);registered=[]
 for attempt in('actual-v2','independent-v1/actual'):
  before=json.loads(read(original/attempt/'inputs-before.json'));after=json.loads(read(original/attempt/'inputs-after.json'));need(before==after and len(before)==42,'all42 input identities unchanged in each execution');registered.extend(before)
  for row in before:
   rel=Path(row['path']).relative_to(source);p=original/rel;need(pin(read(p))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(p.lstat().st_mode)==row['mode'],'complete registered original input bytes/mode')
 need(len(registered)==84,'all84 input occurrences in the two complete executions')
 replay=None
 if args.replay:
  dest=out/'fresh-replay';cmd=[sys.executable,'-I','-B','-S',str(original/'run.py'),'--output',str(dest),'--phase','full'];save(out/'replay-request.json',enc(dict(argv=cmd,timeout_seconds=300,old_physical_identity_transferred=False)));t=time.monotonic()
  with(out/'replay-stdout').open('xb')as stdout,(out/'replay-stderr').open('xb')as stderr:proc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=300,check=False)
  terminal=dict(exit_code=proc.returncode,elapsed_seconds=time.monotonic()-t,stdout=pin(read(out/'replay-stdout')),stderr=pin(read(out/'replay-stderr')));save(out/'replay-terminal.json',enc(terminal));need(proc.returncode==0,'actual full replay exit0')
  equal=[]
  for name in('proof.json','controls/proof.json'):
   old=read(original/'actual-v2'/name);new=read(dest/name);need(old==new,'whole stable replay output');equal.append(dict(path=name,**pin(old)))
  old=read(original/'actual-v2/controls/raw-observations.json');new=read(dest/'controls/raw-observations.json');need(old.replace(str(source).encode(),str(original).encode())==new,'complete exact raw path mapping');replay=dict(terminal=terminal,complete_equal_outputs=equal,full_raw_prefix_replacements=old.count(str(source).encode()),old_physical_identity_transferred=False)
 report=dict(status='PASS_COMPLETE366_RETAIN_HISTORY_CUSTODY',members=366,logical_bytes=manifest['logical_bytes'],registered_input_occurrences=84,source_inputs_per_execution=42,archive=c['archive'],raw_tar=c['raw_tar'],all_bytes_modes_verified=True,single_crc64_xz=True,old_physical_identity_transferred=False,source33_admitted=False,native_executed=False,replay=replay,elapsed_seconds=time.monotonic()-start);save(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
