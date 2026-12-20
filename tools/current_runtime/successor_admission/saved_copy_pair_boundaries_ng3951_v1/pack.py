"""Seal all complete saved-copy source attempts, including failed and killed runs."""
import base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
O=Path(__file__).resolve().parent;B=O.parent;R=B/'owner-descriptor-loop-pairs-v1';PAGE=B/'page-allocation-v1'
NS='tools/current_runtime/successor_admission/saved_copy_pair_boundaries_ng3951_v1';P=O/'repository'/NS
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve()==p;b=p.read_bytes();assert phys(p)==[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns];return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
def main():
 P.mkdir(parents=True,exist_ok=False)
 paths=[('root/'+p.relative_to(R).as_posix(),p)for p in sorted(R.rglob('*'))if p.is_file()]
 paths.extend([('projector/ssa_paths.original.py',PAGE/'retained-upstream/ssa_paths.py'),('projector/ssa-extension-inverse.json',PAGE/'ssa-extension-inverse.json')])
 paths.extend(('packaging/'+n,O/n)for n in('pack.py','verify.py','README.md','whole-tool-observations.json'))
 members=[];objects={}
 for name,p in paths:
  b=read(p);row=dict(path=name,original_path=str(p),mode=stat.S_IMODE(p.lstat().st_mode),physical_at_capture=phys(p),**pin(b));members.append(row);objects.setdefault(row['sha256'],b)
 bykey={}
 for row in members:bykey.setdefault((row['bytes'],row['sha256'],row['mode']),[]).append(row['path'])
 registrations=[]
 for p in sorted(R.rglob('inputs-before.json')):
  ledger='root/'+p.relative_to(R).as_posix()
  for number,row in enumerate(json.loads(read(p))):
   mode=row.get('mode',stat.S_IMODE(row['physical'][2]));key=(row['bytes'],row['sha256'],mode);assert key in bykey
   registrations.append(dict(ledger=ledger,index=number,original_input=row,mode=mode,complete_archived_copies=bykey[key],old_physical_identity_recreated=False))
 assert len(registrations)==335
 producer=json.loads(read(R/'loop-full-v2/report.json'));terminal=json.loads(read(R/'loop-full-v2-control/terminal.json'))
 assert producer['status']=='PASS_CONDITIONAL_COMPLETE_SAVED_COPY_PAIR_BOUNDARIES'and producer['phase']=='full'
 assert terminal['exit_code']==0 and not terminal['timed_out']and terminal['stderr']['bytes']==0
 assert producer['source_inputs']==49 and producer['controls']['count']==16
 assert read(R/'loop-full-v2/inputs-before.json')==read(R/'loop-full-v2/inputs-after.json')
 assert pin(read(R/'loop-full-v2/proof.json'))==producer['proof']and pin(read(R/'loop-full-v2/controls/proof.json'))==producer['controls']['proof']
 old=json.loads(read(R/'loop-full-v1-control/terminal.json'));assert old['exit_code']==-9 and not old['timed_out']
 index=dict(schema='heptatorch.complete-saved-copy-originals.v1',members=members,member_count=len(members),logical_bytes=sum(x['bytes']for x in members),unique_objects=len(objects),registered_inputs=registrations,original_complete_proof=producer['proof'],original_complete_controls=producer['controls']['proof'],native_executed=False,source33_admitted=False)
 indexraw=enc(index);stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode='w',format=tarfile.GNU_FORMAT)as t:
  for name,b in [('index.json',indexraw)]+[('objects/'+k,v)for k,v in sorted(objects.items())]:
   m=tarfile.TarInfo(name);m.size=len(b);m.mode=420;m.uid=m.gid=0;m.uname=m.gname='';m.mtime=0;t.addfile(m,io.BytesIO(b))
 rawtar=stream.getvalue();compressed=lzma.compress(rawtar,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=3);parts=[]
 for i,start in enumerate(range(0,len(compressed),48000)):
  b=compressed[start:start+48000];text=base64.b64encode(b)+b'\n';name='parts/%04d.b64'%i;put(P/name,text);parts.append(dict(path=name,encoded=pin(text),decoded=pin(b)))
 config=dict(schema='heptatorch.saved-copy-complete-container.v1',archive=pin(compressed),raw_tar=pin(rawtar),index=pin(indexraw),members=len(members),logical_bytes=index['logical_bytes'],unique_objects=len(objects),registered_inputs=335,parts=parts)
 put(P/'container.json',enc(config));put(O/'members-index.json',indexraw)
 for p in sorted((R/'source').glob('*.py')):put(P/'source'/p.name,read(p))
 put(P/'run.py',read(R/'run.py'))
 for name in('pack.py','verify.py','README.md'):put(P/name,read(O/name))
 for n,p in paths:
  row=next(x for x in members if x['path']==n);assert pin(read(p))=={k:row[k]for k in('bytes','sha256')}and phys(p)==row['physical_at_capture']
 report=dict(status='PASS_COMPLETE_SAVED_COPY_ALL_ATTEMPTS_PACKET_CREATED',package=str(P),members=len(members),logical_bytes=index['logical_bytes'],unique_objects=len(objects),registered_inputs=335,archive=pin(compressed),parts=len(parts),proof=producer['proof'],controls=producer['controls']['proof'],source33_admitted=False,native_executed=False)
 put(O/'pack-result.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

