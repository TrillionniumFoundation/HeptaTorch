"""Restore all PAIR versions and optionally replay the repaired source proof."""
from pathlib import Path,PurePosixPath
import argparse,base64,hashlib,json,lzma,os,re,stat,subprocess,sys,tarfile,time
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def safe(name):
 p=PurePosixPath(name);assert name and not p.is_absolute()and '..'not in p.parts and p.as_posix()==name;return p
def compare(a,b):
 h=hashlib.sha256();n=0
 with a.open('rb')as x,b.open('rb')as y:
  while True:
   u=x.read(65536);v=y.read(65536);assert u==v
   if not u:break
   h.update(u);n+=len(u)
 return dict(bytes=n,sha256=h.hexdigest())
def invoke(out,argv):
 request=dict(argv=argv,timeout_seconds=1200,native_executed=False);dump(out/'replay-request.json',request)
 start=time.monotonic();timeout=False
 with(out/'replay.stdout').open('xb')as a,(out/'replay.stderr').open('xb')as b:
  child=subprocess.Popen(argv,cwd='/',stdout=a,stderr=b);dump(out/'replay-started.json',dict(pid=child.pid))
  try:code=child.wait(timeout=1200)
  except subprocess.TimeoutExpired:timeout=True;child.kill();code=child.wait()
 result=dict(exit_code=code,timed_out=timeout,elapsed_seconds=time.monotonic()-start,stdout=pin((out/'replay.stdout').read_bytes()),stderr=pin((out/'replay.stderr').read_bytes()))
 dump(out/'replay-terminal.json',result);assert code==0 and not timeout and result['stderr']['bytes']==0;return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--replay',action='store_true');args=ap.parse_args();assert __debug__
 started=time.monotonic();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
 c=json.loads((HERE/'container.json').read_bytes());assert c['schema']=='heptatorch.pair-v2-complete-container.v1'and not c['source33_qualified']and not c['native_executed']
 archive=out/'complete-originals.tar.xz';h=hashlib.sha256();count=0
 with archive.open('xb')as target:
  for row in c['parts']:
   safe(row['path']);encoded=(HERE/row['path']).read_bytes();assert pin(encoded)==row['encoded'];raw=base64.b64decode(encoded,validate=True);assert pin(raw)==row['decoded'];target.write(raw);h.update(raw);count+=len(raw)
 assert dict(bytes=count,sha256=h.hexdigest())==c['archive']
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);rh=hashlib.sha256();rn=0
 with archive.open('rb')as source:
  while raw:=source.read(65536):
   assert not dec.eof;clear=dec.decompress(raw);assert not dec.unused_data;rh.update(clear);rn+=len(clear)
 assert dec.eof and dec.check==lzma.CHECK_CRC64
 restored=out/'restored';restored.mkdir();index=None;seen=set();total=0
 with tarfile.open(archive,'r|xz')as tar:
  for member in tar:
   assert member.isfile()and member.uid==member.gid==member.mtime==0
   raw=tar.extractfile(member).read()
   if index is None:
    assert member.name=='index.json'and pin(raw)==c['index'];index=json.loads(raw);(out/'index.json').write_bytes(raw)
    assert index['schema']=='heptatorch.pair-v2-complete-originals.v1'and not index['source33_qualified']and not index['native_executed']
    paths=[r['path']for r in index['members']];assert len(paths)==len(set(paths))==c['members'];objects={};members={}
    for row in index['members']:
     safe(row['path']);assert 0<=row['mode']<=511;objects.setdefault(row['sha256'],[]).append(row);members[row['path']]=row
    assert len(objects)==c['unique_objects'];continue
   assert member.name.startswith('objects/');digest=member.name[8:];assert re.fullmatch('[0-9a-f]{64}',digest)and digest in objects and digest not in seen;assert hashlib.sha256(raw).hexdigest()==digest;seen.add(digest)
   for row in objects[digest]:
    assert pin(raw)=={k:row[k]for k in('bytes','sha256')};p=restored/row['path'];p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as target:target.write(raw)
    p.chmod(row['mode']);assert p.read_bytes()==raw and p.stat().st_mode&511==row['mode']and p.stat().st_nlink==1;total+=len(raw)
 assert index is not None and seen==set(objects)and total==index['logical_bytes']==c['logical_bytes']
 assert index['registered_ledger_files']==c['registered_ledger_files']and len(index['input_registrations'])==c['registered_input_occurrences']
 ledger_cache={};registered=[]
 for registration in index['input_registrations']:
  name=registration['ledger'];safe(name)
  if name not in ledger_cache:ledger_cache[name]=json.loads((restored/name).read_bytes())
  row=ledger_cache[name][registration['entry']];physical=row['physical'];assert len(physical)==7 and all(type(v)is int for v in physical)and stat.S_ISREG(physical[2])and physical[3]==1 and physical[4]==row['bytes'];mode=stat.S_IMODE(physical[2])
  if 'mode'in row:assert row['mode']==mode and registration['mode_source']=='explicit_and_physical_st_mode'
  else:
   assert name=='history-v1/discovery-v1/inputs-before.json'and registration['mode_source']=='physical_st_mode_index2_from_complete_discovery_producer'
   producer=(restored/'history-v1/probe.py').read_text();assert 'def phys(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]'in producer
  identity=dict(bytes=row['bytes'],sha256=row['sha256'],mode=mode)
  assert identity=={k:registration[k]for k in identity}and row['path']==registration['original_path']and row['physical']==registration['original_physical']
  member=members[registration['restored_member']];assert identity=={k:member[k]for k in identity}and registration['physical_identity_transferred']is False
  registered.append((name,registration['entry']))
 assert len(registered)==len(set(registered))and set(ledger_cache)==set(index['registered_ledger_files'])
 assert len(registered)==sum(len(v)for v in ledger_cache.values())
 current=restored/'successor-v2'
 for source in sorted((HERE/'source').glob('*.py')):compare(source,current/'source'/source.name)
 for name in('run.py','execute.py','source-capture.json','source-derivation.json'):compare(HERE/name,current/name)
 report=json.loads((current/'pair-proof-v1/report.json').read_bytes());assert report['total_controls']==32 and report['all_inputs_physically_unchanged']and not report['source33_admitted']and not report['native_executed']
 replay=None
 if args.replay:
  replay=invoke(out,[sys.executable,'-I','-B','-S',str(current/'run.py'),'--phase','full','--output',str(out/'replay')])
  actual=out/'replay';old=current/'pair-proof-v1';replay['whole_proof']=compare(actual/'proof.json',old/'proof.json');replay['stable_controls']={}
  for folder in('controls','linked-controls'):
   replay['stable_controls'][folder]=compare(actual/folder/'semantic-proof.json',old/folder/'semantic-proof.json')
   old_raw=(old/folder/'proof.json').read_bytes();new_raw=(actual/folder/'proof.json').read_bytes()
   original_prefix=b'/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/owner-descriptor-pairs-v2';new_prefix=str(current).encode()
   assert old_raw.replace(original_prefix,new_prefix)==new_raw
   dump(out/(folder+'-raw-path-comparison.json'),dict(raw_equal=old_raw==new_raw,old=pin(old_raw),actual=pin(new_raw),fixed_old_prefix=original_prefix.decode(),fixed_new_prefix=new_prefix.decode(),replacements=old_raw.count(original_prefix),only_fixed_path_prefix_changed=True,complete_both_raw_reports_retained=True))
  before=json.loads((actual/'inputs-before.json').read_bytes());after=json.loads((actual/'inputs-after.json').read_bytes());assert before==after and len(before)==report['source_inputs'];replay['all_inputs_physically_unchanged']=True
 result=dict(status='PASS_COMPLETE_HISTORY_AND_REPAIRED_SOURCE_REPLAY'if replay else'PASS_COMPLETE_HISTORY_CUSTODY',members=len(index['members']),logical_bytes=total,unique_objects=len(objects),registered_input_occurrences=len(registered),archive=c['archive'],raw_tar=dict(bytes=rn,sha256=rh.hexdigest()),single_crc64_xz=True,complete_original_modes_restored=True,replay=replay,source33_qualified=False,native_executed=False,elapsed_seconds=time.monotonic()-started)
 dump(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
