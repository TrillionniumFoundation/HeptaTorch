"""Restore full published reader observations and verify their primary input closure."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile,time
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,s):
 if not v:raise ValueError(s)
def physical(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=physical(p);need(stat.S_ISREG(a[2])and a[3]==1,'ordinary whole file');b=p.read_bytes();need(a==physical(p),'stable whole read');return b
def safe(name):
 q=PurePosixPath(name);need(not q.is_absolute()and str(q)==name and all(x not in('','..','.')for x in q.parts),'safe exact member');return q
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);need(read(p)==b and stat.S_IMODE(p.stat().st_mode)==mode,'whole restored byte/mode')
def decode(base,out=None):
 c=json.loads(read(base/'container.json'));chunks=[]
 for part in c['parts']:
  b=read(base/str(safe(part['path'])));need(pin(b)==part['encoded'],'whole encoded part');d=base64.b64decode(b,validate=True);need(pin(d)==part['decoded'],'whole decoded part');chunks.append(d)
 archive=b''.join(chunks);need(pin(archive)==c['archive'],'whole XZ');dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=dec.decompress(archive)
 need(dec.eof and not dec.unused_data and dec.check==lzma.CHECK_CRC64 and pin(raw)==c['raw_tar'],'one complete CRC64 XZ and raw tar')
 data={};ledger=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  mm=tar.getmembers();need(all(m.isfile()for m in mm)and len({m.name for m in mm})==len(mm),'unique ordinary members')
  mr=tar.extractfile('manifest.json').read();need(pin(mr)==c['manifest']and mr==read(base/'originals-manifest.json'),'complete index');manifest=json.loads(mr)
  expected={'originals/'+r['path']:r for r in manifest['members']};need(len(expected)==manifest['count']==c['members']and set(expected)|{'manifest.json'}=={m.name for m in mm},'complete indexed population')
  for m in mm:
   name=str(safe(m.name));b=tar.extractfile(m).read()
   if name=='manifest.json':need(b==mr and m.mode==420,'complete index member');continue
   row=expected[name];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and m.mode==row['mode'],'complete member byte/mode');data[row['path']]=(b,row)
   if out is not None:
    save(out/name,b,m.mode);ledger.append(dict(path=name,physical=physical(out/name),mode=m.mode,**pin(b)))
 if out is not None:save(out/'manifest.json',mr);save(out/'restoration-ledger.json',enc(dict(members=ledger,old_physical_identity_transferred=False)))
 return c,manifest,data
def main():
 a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 primary,pm,pd=decode(P);c,m,d=decode(P/'reader-evidence',out)
 need(c['primary_archive']==primary['archive']and c['primary_manifest']==primary['manifest']and primary['members']==584,'exact primary584 dependency')
 def text(name):return d[name][0]
 def obj(name):return json.loads(text(name))
 ledger=obj('reader-v1/restoration-ledger.json');need(ledger['old_physical_identity_transferred']is False and len(ledger['members'])==584,'complete original fresh restoration ledger')
 for row in ledger['members']:
  name=str(safe(row['path']));need(name.startswith('originals/'),'restored population prefix');b,want=pd[name[len('originals/'):]]
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and row['mode']==want['mode'],'complete recorded restored input byte/mode')
 before=obj('reader-v1/fresh-replay/inputs-before.json');after=obj('reader-v1/fresh-replay/inputs-after.json');need(before==after and len(before)==153,'all153 physically unchanged fresh inputs')
 relations=[]
 for row in before:
  rel=Path(row['path']).relative_to(Path(c['executed_current_root']));name='current/'+str(rel);b,want=pd[name]
  need(pin(b)=={k:row[k]for k in('bytes','sha256')}and row['mode']==want['mode'],'fresh registered input complete in primary')
  relations.append(dict(recorded_input=row,primary_member=name,whole_original_bytes_verified=True,old_physical_identity_transferred=False))
 report=obj('reader-v1/report.json');need(report['members']==584 and report['registered_input_occurrences']==305 and report['replay']['all20_controls_replayed']and report['replay']['terminal']['exit_code']==0,'recorded full reader success')
 for name in ('proof.json','controls/proof.json'):
  old=pd['current/full-v1/'+name][0];new=text('reader-v1/fresh-replay/'+name);need(old==new,'whole stable actual output equality')
 rawold=pd['current/full-v1/controls/raw-observations.json'][0];rawnew=text('reader-v1/fresh-replay/controls/raw-observations.json')
 need(rawold.replace(c['original_current_root'].encode(),c['executed_current_root'].encode())==rawnew,'whole exact raw path mapping')
 save(out/'fresh-input-primary-closure.json',enc(relations))
 result=dict(status='PASS_COMPLETE_READER_OBSERVATIONS_AND_PRIMARY_INPUT_CLOSURE',observation_members=c['members'],observation_bytes=m['logical_bytes'],primary_members=584,fresh_registered_inputs=153,all20_complete_observations_verified=True,recorded_replay_exit_code=0,source_reexecuted=False,native_executed=False,source33_admitted=False,old_physical_identity_transferred=False,elapsed_seconds=time.monotonic()-start)
 save(out/'report.json',enc(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
