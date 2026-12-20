#!/usr/bin/env python3
import argparse,hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parent
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-numeric-review-v1')
T=W/'restored'
P=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-numeric-review-publication-v2')
MANIFEST='2a3532574571d6dc37f1656970df59218a2f27d87a8b3816794c3a2b42edf51b'
INDEX='1bdb05ddec7286ed3d62a92500c6dca3c7beb05bc53e1a779f3a0bad9db1eeb4'
def need(c,msg):
 if not c: raise RuntimeError(msg)
def dump(p,x):
 with p.open('x') as f: json.dump(x,f,indent=2,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
def physical(s):
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),full_mode=s.st_mode,links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns,allocated_bytes=s.st_blocks*512)
def observe(p):
 fd=os.open(p,os.O_RDONLY|getattr(os,'O_NOFOLLOW',0))
 try:
  b=physical(os.fstat(fd));need(stat.S_ISREG(b['full_mode']),'not regular '+str(p))
  h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(b['bytes']).encode()+b'\0');count=0
  while True:
   chunk=os.read(fd,1048576)
   if not chunk: break
   h.update(chunk);g.update(chunk);count+=len(chunk)
  a=physical(os.fstat(fd));now=physical(p.lstat())
  need(a==b==now and count==b['bytes'],'unstable complete read '+str(p))
  return dict(path=str(p),bytes=count,sha256=h.hexdigest(),git_blob=g.hexdigest(),physical=b)
 finally: os.close(fd)
def old_physical(o):
 p=o['physical'];return [p['device'],p['inode'],p['full_mode'],p['links'],p['bytes'],p['mtime_ns'],p['ctime_ns']]
def archived_match(o,r):
 need(o['bytes']==r['bytes'] and o['sha256']==r['sha256'] and o['physical']['mode']==r['mode'],'archive bytes/mode mismatch '+o['path'])
 q=o['physical'];p=r['physical']
 need(all(q[k]==p[k] for k in ['device','inode','mode','links','bytes','mtime_ns','ctime_ns']),'archive physical mismatch '+o['path'])
def available():
 s=os.statvfs(R);return s.f_bavail*s.f_frsize
def holders():
 found=[];unreadable=[]
 prefix=str(T)+'/'
 for proc in Path('/proc').iterdir():
  if not proc.name.isdigit(): continue
  for kind in ['cwd','exe']:
   try:
    target=os.readlink(proc/kind)
    if target==str(T) or target.startswith(prefix): found.append(dict(pid=proc.name,kind=kind,target=target))
   except FileNotFoundError: pass
   except OSError as e: unreadable.append(dict(pid=proc.name,kind=kind,error=repr(e)))
  try:
   for fd in (proc/'fd').iterdir():
    try:
     target=os.readlink(fd)
     if target==str(T) or target.startswith(prefix): found.append(dict(pid=proc.name,kind='fd',fd=fd.name,target=target))
    except FileNotFoundError: pass
    except OSError as e: unreadable.append(dict(pid=proc.name,kind='fd',error=repr(e)))
  except FileNotFoundError: pass
  except OSError as e: unreadable.append(dict(pid=proc.name,kind='fd-directory',error=repr(e)))
  try:
   for line in (proc/'maps').read_text().splitlines():
    if prefix in line: found.append(dict(pid=proc.name,kind='maps',line=line))
  except FileNotFoundError: pass
  except OSError as e: unreadable.append(dict(pid=proc.name,kind='maps',error=repr(e)))
 return dict(observed_holders=found,unreadable=unreadable,scope='all_visible_processes_not_a_global_process_claim')
def admit():
 start=time.monotonic()
 approvals=json.loads((R/'confirmations.json').read_text())
 need(approvals['only_retirement_root']==str(T) and approvals['numeric_progress'] and approvals['scan480_resume'],'missing coordination')
 raw=(W/'public/reports/f64_contiguous_leaf_reshape_v1/complete-native-originals-v1/manifest.json').read_bytes()
 need(hashlib.sha256(raw).hexdigest()==MANIFEST,'upstream manifest SHA')
 for name in ['upstream-cd13-manifest-sdk.json','upstream-main-manifest-sdk.json']:
  sdk=json.loads((R/name).read_text())['structuredContent']
  need(sdk['content'].encode()==raw and sdk['sha']=='1ab2aee3717b80f9c5e2bd7829ef33e5b0016e81','whole remote manifest mismatch')
 m=json.loads(raw);need(len(m['members'])==1205 and m['original_bytes']==188273116,'original population')
 idxraw=(P/'sealed-v2/index.json').read_bytes();need(hashlib.sha256(idxraw).hexdigest()==INDEX,'complete backup index SHA')
 ix=json.loads(idxraw);imap={r['original_path']:r for r in ix['files']}
 before=json.loads((W/'verification/restored-before.json').read_text());after=json.loads((W/'verification/restored-after.json').read_text())
 need(before==after and len(before)==1205,'original before/after ledger mismatch')
 bm={r['path']:r for r in before}
 targets=[];seen=set()
 for r in m['members']:
  rel=Path(r['path']);need(not rel.is_absolute() and '..' not in rel.parts,'invalid relative path')
  p=T/rel;need(str(p) not in seen,'duplicate manifest path');seen.add(str(p))
  o=observe(p);archived_match(o,imap[str(p)])
  need(o['bytes']==r['bytes'] and o['sha256']==r['sha256'] and o['physical']['mode']==r['mode'],'upstream member mismatch '+str(p))
  need(str(p) in bm and old_physical(o)==bm[str(p)]['physical'],'old restored physical mismatch '+str(p))
  need(o['physical']['links']==1,'non-unique file link '+str(p));targets.append(o)
 need(seen==set(bm) and sum(x['bytes'] for x in targets)==188273116,'retirement population mismatch')
 actual={str(p) for p in T.rglob('*') if p.is_file() or p.is_symlink()}
 extras=[observe(Path(p)) for p in sorted(actual-seen)]
 retained=[]
 for r in ix['files']:
  if r['original_path'] in seen: continue
  o=observe(Path(r['original_path']));archived_match(o,r);retained.append(o)
 need(len(retained)==1084,'new independent originals population')
 public=[]
 for r in json.loads((P/'prepared-rows.json').read_text()):
  o=observe(Path(r['source']))
  need(o['bytes']==r['bytes'] and o['sha256']==r['sha256'] and o['git_blob']==r['git_blob'] and o['physical']['mode']==(int(r['mode'],8)&511),'published member mismatch '+r['path'])
  public.append(o)
 need(len(public)==630,'complete publication population')
 backups=[]
 for rel,size,sha in [
  ('sealed-v2/complete-review.tar.xz',27731996,'a1012fa75fbc54661b77f0c9c5b99b5c3f7e9115bb1e2290a23176cff284b7e0'),
  ('observations-sealed-v1/complete-review.tar.xz',413380,'aeafe83edf9d7d757f20c5972d0505e744d49ae93c521fd7e0492563aa2c1ffc')]:
  o=observe(P/rel);need(o['bytes']==size and o['sha256']==sha,'complete backup changed');backups.append(o)
 active=holders();need(not active['observed_holders'],'visible process still references retirement tree '+repr(active['observed_holders']))
 out=dict(schema='verified-upstream-duplicate-retirement-admission-v1',status='PASS_BEFORE_RETIREMENT',targets=targets,extras_preserved=extras,retained_independent_originals=retained,public_files=public,complete_backups=backups,process_observation=active,logical_retirement_bytes=188273116,target_count=1205,source33_qualified=False,original35_qualified=False,native_executed=False,available_bytes=available(),elapsed_seconds=time.monotonic()-start)
 dump(R/'admission.json',out)
 print(json.dumps(dict(status=out['status'],targets=len(targets),bytes=188273116,extras=len(extras),retained=len(retained),public=len(public),backups=len(backups),observed_holders=len(active['observed_holders']),unreadable_process_entries=len(active['unreadable']),elapsed_seconds=out['elapsed_seconds'])))
def retire():
 start=time.monotonic();a=json.loads((R/'admission.json').read_text())
 need(a['status']=='PASS_BEFORE_RETIREMENT' and len(a['targets'])==1205,'admission unavailable')
 active=holders();dump(R/'process-observation-before-retirement.json',active);need(not active['observed_holders'],'visible process acquired old input')
 before_available=available();deleted=[];allocated=0
 with (R/'retirement-journal.jsonl').open('x') as journal:
  for expected in a['targets']:
   p=Path(expected['path']);need(p.is_relative_to(T),'outside retirement root')
   current=observe(p);need(current==expected,'changed before retirement '+str(p))
   entry=dict(event='verified_before_unlink',file=current);journal.write(json.dumps(entry,sort_keys=True)+'\n');journal.flush();os.fsync(journal.fileno())
   need(physical(p.lstat())==current['physical'],'changed at unlink '+str(p));p.unlink()
   need(not p.exists() and not p.is_symlink(),'unlink not observed '+str(p))
   entry=dict(event='unlinked_and_absence_observed',path=str(p),bytes=current['bytes'],sha256=current['sha256']);journal.write(json.dumps(entry,sort_keys=True)+'\n');journal.flush();os.fsync(journal.fileno())
   deleted.append(entry);allocated+=current['physical']['allocated_bytes']
 expected_extras={x['path'] for x in a['extras_preserved']}
 actual={str(p) for p in T.rglob('*') if p.is_file() or p.is_symlink()}
 need(actual==expected_extras,'unregistered file population changed')
 preserved=[]
 for group in ['extras_preserved','retained_independent_originals','public_files','complete_backups']:
  entries=[]
  for expected in a[group]:
   current=observe(Path(expected['path']));need(current==expected,'preserved file changed '+expected['path']);entries.append(current)
  preserved.append(dict(group=group,files=entries))
 dump(R/'preserved-after.json',preserved)
 journal=observe(R/'retirement-journal.jsonl')
 out=dict(schema='verified-upstream-duplicate-retirement-result-v1',status='PASS_ONLY_PUBLISHED_UPSTREAM_DUPLICATE_RETIRED',target_root=str(T),deleted_files=len(deleted),deleted_logical_bytes=sum(x['bytes'] for x in deleted),previous_allocated_bytes=allocated,available_bytes_before=before_available,available_bytes_after=available(),concurrent_workspace_use_possible=True,unregistered_files_preserved=len(expected_extras),retained_independent_originals=1084,public_files_preserved=630,complete_xz_containers_preserved=2,journal=journal,native_executed=False,source33_qualified=False,original35_qualified=False,elapsed_seconds=time.monotonic()-start)
 need(out['deleted_files']==1205 and out['deleted_logical_bytes']==188273116,'retirement completeness')
 dump(R/'result.json',out);print(json.dumps(out))
if __name__=='__main__':
 phase=argparse.ArgumentParser();phase.add_argument('phase',choices=['admit','retire']);args=phase.parse_args()
 {'admit':admit,'retire':retire}[args.phase]()
