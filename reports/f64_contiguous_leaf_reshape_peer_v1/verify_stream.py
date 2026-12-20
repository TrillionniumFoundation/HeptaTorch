"""Verify the complete archive against existing originals without a second tree."""
import argparse,base64,hashlib,importlib.util,json,os,stat,tarfile,time
from pathlib import Path,PurePosixPath

def save(p,v):
 b=(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phy(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)
 return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),bytes=s.st_size,links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def safe(s):
 p=PurePosixPath(s);assert p.parts and not p.is_absolute() and '..' not in p.parts and p.as_posix()==s;return p

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--package',type=Path,required=True);ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--reader',type=Path,required=True);ap.add_argument('--path-map',type=Path);ap.add_argument('--logical-root',type=Path);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert bool(a.path_map)^bool(a.logical_root);a.output.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 spec=importlib.util.spec_from_file_location('frozen_complete_reader',a.reader);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 mappings=json.loads(a.path_map.read_bytes()) if a.path_map else None
 def actual(row):
  p=safe(row['path'])
  if mappings is not None:assert p.parts[0] in mappings;out=Path(mappings[p.parts[0]]).joinpath(*p.parts[1:])
  else:out=a.logical_root.joinpath(*p.parts)
  assert str(out)==row['original_path'];return out
 meta=json.loads((a.package/'container.json').read_bytes());archive_before=phy(a.archive);h=hashlib.sha256();size=0;parts=[]
 with a.archive.open('rb') as f:
  for row in meta['parts']:
   p=a.package.joinpath(*safe(row['path']).parts);before=phy(p);raw=p.read_bytes();assert before==phy(p);assert len(raw)==row['encoded']['bytes'] and hashlib.sha256(raw).hexdigest()==row['encoded']['sha256'];body=base64.b64decode(raw,validate=True);assert len(body)==row['decoded']['bytes'] and hashlib.sha256(body).hexdigest()==row['decoded']['sha256'];assert f.read(len(body))==body;h.update(body);size+=len(body);parts.append(dict(path=row['path'],physical=before,sha256=row['encoded']['sha256']))
  assert f.read(1)==b''
 assert size==meta['archive']['bytes'] and h.hexdigest()==meta['archive']['sha256'];assert phy(a.archive)==archive_before
 targets={};seen=set();ledger=[]
 with a.archive.open('rb') as f:
  stream=module.XZReader(f)
  with tarfile.open(fileobj=stream,mode='r|') as tf:
   head=tf.next();assert head.isfile() and head.name=='index.json' and head.size==meta['index']['bytes'];raw=tf.extractfile(head).read();assert hashlib.sha256(raw).hexdigest()==meta['index']['sha256'];idx=json.loads(raw);assert idx['members']==meta['members'] and idx['logical_bytes']==meta['logical_bytes'];paths=set()
   for row in idx['files']:
    safe(row['path']);assert row['path'] not in paths;paths.add(row['path']);targets.setdefault(row['sha256'],[]).append(row)
   assert len(paths)==meta['members'] and len(targets)==meta['unique_objects']
   for member in iter(tf.next,None):
    assert member.isfile() and member.name.startswith('objects/') and member.mode==0o444;digest=member.name[8:];assert digest in targets and digest not in seen;seen.add(digest);rows=targets[digest];assert all(r['bytes']==member.size for r in rows)
    first=actual(rows[0]);first_before=phy(first);assert first_before==rows[0]['physical'];ch=hashlib.sha256();n=0
    with tf.extractfile(member) as src,first.open('rb') as original:
     for b in iter(lambda:src.read(65536),b''):assert original.read(len(b))==b;ch.update(b);n+=len(b)
     assert original.read(1)==b''
    assert n==member.size and ch.hexdigest()==digest and phy(first)==first_before
    for row in rows:
     p=actual(row);before=phy(p);assert before==row['physical'] and before['mode']==row['mode'] and before['bytes']==row['bytes'];h2=hashlib.sha256();n2=0
     with first.open('rb') as reference,p.open('rb') as original:
      for b in iter(lambda:original.read(65536),b''):assert reference.read(len(b))==b;h2.update(b);n2+=len(b)
      assert reference.read(1)==b''
     after=phy(p);assert before==after and n2==row['bytes'] and h2.hexdigest()==row['sha256'];ledger.append(dict(path=row['path'],bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'],physical_before=before,physical_after=after))
  while stream.read(65536):pass
  assert stream.end and stream.bytes==meta['raw_tar']['bytes'] and stream.h.hexdigest()==meta['raw_tar']['sha256']
 assert seen==set(targets) and len(ledger)==meta['members'] and sum(r['bytes'] for r in ledger)==meta['logical_bytes']
 for row in parts:assert phy(a.package/row['path'])==row['physical']
 assert phy(a.archive)==archive_before
 lp=save(a.output/'whole-original-readback-ledger.json',ledger);pp=save(a.output/'whole-parts-readback-ledger.json',parts)
 result=dict(status='PASS_COMPLETE_STREAMING_EXISTING_ORIGINALS_VERIFICATION',members=len(ledger),logical_bytes=sum(r['bytes'] for r in ledger),unique_objects=len(seen),archive=meta['archive'],raw_tar=meta['raw_tar'],index=meta['index'],originals_ledger=lp,parts_ledger=pp,all_complete_bytes_modes_and_original_physical_identities_unchanged=True,single_complete_crc64_xz=True,second_restored_tree_created=False,native_executed=False,source33_qualified=False,original35_qualified=False,elapsed_seconds=time.monotonic()-start);save(a.output/'report.json',result);print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
