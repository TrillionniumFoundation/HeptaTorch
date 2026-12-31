"""Replay the exact actual physical-proof producer and reader, without SOURCE."""
import ast,gc,hashlib,json,os,resource,signal,stat,sys,time,types,zlib
from pathlib import Path
STAGE=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v8')
MANIFEST={'bytes':5128,'sha256':'d6765f28f675ad65a403160e69306dee680e73ef8c2978fd138a1a864b94238b'}
ORIGINAL={'compressed':{'bytes':51618817,'sha256':'49895ec7ba5033a547648c71dd115941683e8e73a239ccbd1bf375024cdcf4e0','path':'/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v7/current-static/COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib'},'decoded':{'bytes':352607283,'sha256':'ea16d754824d7445bbe21fcc6325bbbd93e4f43612e1eef2b5fb63eacb049ce5'}}
OUT=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-physical-transfer-regression-v8')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def entity(s):return {n:getattr(s,n)for n in('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(115)
 start=time.monotonic_ns();cpu=time.process_time_ns();assert not OUT.exists();calls=[];phases=[]
 def read(path,row):
  p=Path(path);before=entity(p.lstat());assert stat.S_ISREG(before['st_mode'])and before['st_nlink']==1
  with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),'rb')as f:
   opened=entity(os.fstat(f.fileno()));assert opened==before
   raw=f.read(row['bytes']+1);after_fd=entity(os.fstat(f.fileno()))
  after=entity(p.lstat());assert before==opened==after_fd==after and pin(raw)=={k:row[k]for k in('bytes','sha256')}
  calls.append(dict(path=str(path),expected=row,whole=pin(raw),entity_before=before,entity_after_fd=after_fd,entity_after=after));return raw
 raw=read(STAGE/'CONTROL_MANIFEST.json',MANIFEST);manifest=json.loads(raw);assert len(manifest['files'])==26
 assert {p.relative_to(STAGE).as_posix()for p in STAGE.rglob('*')if p.is_file()}==set(manifest['files'])|{'CONTROL_MANIFEST.json'}
 stage={n:read(STAGE/n,p)for n,p in manifest['files'].items()}
 H=types.ModuleType('_actual_full_current_helper');H.__file__=str(STAGE/'CURRENT_TARGET_INTEGRATION.py');exec(compile(stage['CURRENT_TARGET_INTEGRATION.py'],H.__file__,'exec'),H.__dict__)
 R=types.ModuleType('_actual_outer_reader_only');R.__file__=str(STAGE/'RUN_SOURCE_CURRENT.py');exec(compile(stage['RUN_SOURCE_CURRENT.py'],R.__file__,'exec'),R.__dict__)
 phases.append(dict(name='all27_actual_stage_whole_bytes',elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu))
 raw=read(ORIGINAL['compressed']['path'],ORIGINAL['compressed']);d=zlib.decompressobj();decoded=d.decompress(raw,ORIGINAL['decoded']['bytes']+1)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==ORIGINAL['decoded']
 value=H.parse(decoded);del decoded,raw,d;gc.collect();OUT.mkdir()
 def put(path,b):
  p=Path(path);assert p.parent==OUT and not p.exists()
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
  row=dict(path=str(p),**pin(b));assert read(p,row)==b;return row
 original=H.pack(put,OUT/'ORIGINAL_COMPLETE_PHYSICAL_GATE.json.zlib',value)
 assert original['decoded']==ORIGINAL['decoded']and {k:original['compressed'][k]for k in('bytes','sha256')}=={k:ORIGINAL['compressed'][k]for k in('bytes','sha256')}
 phases.append(dict(name='unchanged_original_pack_reproduced_all352607283_bytes',elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu))
 try:R.packed(types.SimpleNamespace(read=read),original)
 except AssertionError as error:assert str(error)=='bounded whole packed record'
 else:raise AssertionError('original 128 MiB reader guard unexpectedly changed')
 transfer=H.ci147_pack_complete_physical_transfer(put,OUT/'COMPLETE_CURRENT_PHYSICAL_TRANSFER.json.zlib',value,original['decoded'])
 assert transfer['decoded']['bytes']<=134217728
 graph=R.packed(types.SimpleNamespace(read=read),transfer)
 stats=H.ci147_transfer_validate(graph,ORIGINAL['decoded'])
 phases.append(dict(name='actual_new_producer_and_unchanged_original_bounded_reader',elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu))
 restored=H.ci147_read_complete_physical_transfer(read,original,graph);assert restored==value
 seen=set()
 def independent(v):
  if type(v)in(dict,list):
   assert id(v)not in seen;seen.add(id(v))
   for item in(v.values()if type(v)is dict else v):independent(item)
 independent(restored);assert len(seen)==stats['independent_mutable_containers']==2800325
 del seen,restored,value,graph;gc.collect()
 phases.append(dict(name='complete_actual_original_bytes_and_fresh_mutable_inverse',elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu))
 for n,p in manifest['files'].items():assert read(STAGE/n,p)==stage[n]
 assert read(STAGE/'CONTROL_MANIFEST.json',MANIFEST)==enc(manifest)
 report=dict(schema='heptatorch.source147.actual-full-physical-transfer-regression.v1',status='PASS_ACTUAL_FULL_ORIGINAL_PRODUCER_AND_BOUNDED_READER_WITH_COMPLETE_INVERSE',source=ORIGINAL,original_reproduced=original,transfer=transfer,stats=stats,manifest=MANIFEST,helper=manifest['files']['CURRENT_TARGET_INTEGRATION.py'],outer=manifest['files']['RUN_SOURCE_CURRENT.py'],all27_controls_before_and_after=True,all_original352607283_decoded_bytes_equal=True,original_packed_two_fields_and_128MiB_guard_unchanged=True,all_mutable_occurrences_independent=True,all_full_reads=calls,phases=phases,source_or_model_started=False,full_SOURCE_admission=None,original32_admission=None,cpu_ns=time.process_time_ns()-cpu,elapsed_ns=time.monotonic_ns()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 b=enc(report)
 with(OUT/'REPORT.json').open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert(OUT/'REPORT.json').read_bytes()==b
 signal.alarm(0);print(json.dumps(dict(status=report['status'],report=dict(path=str(OUT/'REPORT.json'),**pin(b)),stats=stats,transfer=transfer,elapsed_ns=report['elapsed_ns'],maxrss_kib=report['maxrss_kib'],source_or_model_started=False),sort_keys=True))
if __name__=='__main__':main()
