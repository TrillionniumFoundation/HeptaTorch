"""Read only frozen build/admission files and create an explicit report-only archive."""
import gzip,hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-joint3837-cold-J-originals-readback-H-v1')
COLD=Path('/tmp/HeptaTorch-joint3837-fill-reshape-native-H-v2')
BUILD=COLD/'native-sampled-v1/build'
SOURCE=Path('/tmp/HeptaTorch-joint3837-fill-reshape-source-H-v2/actual/source')
PROJ=Path('/tmp/HeptaTorch-joint3837-projection-preparation-H-v1/actual')
J1=Path('/tmp/HeptaTorch-joint3837-complete-readonly-admission-H-v1/actual/admission.json')
J2=Path('/tmp/HeptaTorch-joint3837-complete-readonly-admission-H-v2/actual/admission.json')
FROZEN=[
 ('cold/outer-report.json',COLD/'native-sampled-v1/report.json',176311,'d5369a1d5f5272c8f9e28ef71233483456a5df50d9614121c3fde5b88ea325a2'),
 ('cold/source-capacity-admission.json',COLD/'native-sampled-v1/source-capacity-admission.json',295051,'c583702d39f699452676c2ca044723c94fa9ae7af1aaedcfa61e6ba4a200743a'),
 ('cold/build/paired.json',BUILD/'paired.json',18203,'e07c125348c9f51d74b57b204d3be40e3b7bf5aaae4e868478b37024f93d6686'),
 ('cold/build/native-first/build.json',BUILD/'native-first/build.json',49209,'b203d0d4f72c249af966b4c82fcf021ceb268f2b1a051aeb6bdf17999c1f4459'),
 ('cold/build/native-second/build.json',BUILD/'native-second/build.json',49213,'bf64b02978e5925655b1f73d91c2d6439d36d4d4d4fa20af72b46eb159f9d254'),
 ('cold/source-check.json',COLD/'source-check.json',1391,'87d63fd86776f3eeb02f28b960e28b6895adc72a339e9a7ac3fbd5ab351cfda0'),
 ('cold/actual-guard-argv.json',COLD/'actual-guard-argv.json',1237,'d3c1750c30987fa16628e96d5f2a5cfbd4b2fc003220a3ecd2604c3c2399516b'),
 ('admission-v1/admission.json',J1,1970697,'4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b'),
 ('admission-v2/admission.json',J2,1970697,'4f681e2c9b31f9c1e5b84b181341480233e07acaa165661c9a7e69a992b95d2b'),
 ('source/source-admission.json',SOURCE/'source-admission.json',267121,'7a98dd737c6620bddcd588383c368c13cc147c4d223719b024c82ec9f0d127ce'),
 ('source/source-request.json',SOURCE.parent/'control/request.json',876,'06fa8d29cd0e95a414f27757690f44ec7a0e9d5dfe0cf441c00f0aced8f549aa'),
 ('preflight/report.json',PROJ/'actual-preflight/preflight/report.json',44784,'5866e471f3f0170a4b983596d872747bc73edd4fe7f01ea02a6f4e06ae3dfb37'),
 ('preflight/supervised-report.json',PROJ/'actual-preflight/report.json',2238,'260ee9fc7364c897e39928471bce67538074c4ef4d48819cfb5a84d5aec8cea0'),
 ('preflight/old-admit-status-proof.json',PROJ/'old-admit-status-proof.json',34346,'02ec09f4480ea7e7d654af1a3262120c36e78342283043b7ad41d9d9a3d49f06')]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 os.umask(0o022);ROOT.mkdir(exist_ok=False);audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith('subprocess')or event in('os.system','os.posix_spawn','os.fork','os.forkpty'):
   audit['process_attempts']+=1;raise RuntimeError('ordinary report archive cannot execute a producer')
  if event=='import'and args and(str(args[0])=='torch'or str(args[0]).startswith('torch.')):
   audit['Torch_import_attempts']+=1;raise RuntimeError('ordinary report archive cannot import Torch')
 sys.addaudithook(hook)
 rows=[];raws={};originals={}
 def add(name,path,wanted=None):
  assert name not in raws and not Path(name).is_absolute()and '..'not in Path(name).parts
  s=path.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and not path.is_symlink()and s.st_size<=8*1024*1024
  raw=path.read_bytes();assert len(raw)==s.st_size and ident(s)==ident(path.lstat())
  if wanted is not None:assert pin(raw)==wanted,(str(path),pin(raw),wanted)
  rows.append(dict(path=name,**pin(raw),mode=0o644,source_path=str(path),source_identity=ident(s)));raws[name]=raw;originals[name]=path
 for name,path,n,h in FROZEN:add(name,path,dict(bytes=n,sha256=h))
 for name in('request-intent.json','runner.json','runner.stdout','runner.stderr'):add('cold/control/'+name,COLD/'native-sampled-v1/control'/name)
 for phase in('project','partition','native-first','native-second'):
  for name in('request.json','terminal.json','stdout.bin','stderr.bin'):add('cold/build/'+phase+'-control/'+name,BUILD/(phase+'-control')/name)
  add('cold/build/phases-through-'+phase+'.json',BUILD/('phases-through-'+phase+'.json'))
 for name in('manifest.json','partition.json'):add('cold/build/partition/'+name,BUILD/'partition'/name)
 for name in('report.json','inverse.json','original-project.stdout','original-project.stderr'):add('cold/build/reachable/'+name,BUILD/'reachable'/name)
 add('cold/build/reachable/original-project/report.json',BUILD/'reachable/original-project/report.json')
 assert sum(len(x)for x in raws.values())<=32*1024*1024
 a=json.loads(raws['admission-v2/admission.json']);pair=json.loads(raws['cold/build/paired.json']);outer=json.loads(raws['cold/outer-report.json'])
 assert raws['admission-v1/admission.json']==raws['admission-v2/admission.json']and a['audit']==audit
 assert a['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and a['source']==pair['source']==outer['source']and a['native']==pair['native']==outer['native']
 assert a['units']==31 and a['products_per_side']==66 and a['processes']==64 and a['external_call_sites']==31560 and pair['all_products_whole_bytes_and_modes_identical']
 for row in rows:
  path=originals[row['path']];assert ident(path.lstat())==row['source_identity']and path.read_bytes()==raws[row['path']]
 manifest=dict(schema='heptatorch.joint3837.complete-selected-cold-and-admission-records.v1',files=rows,scope='Complete selected original report/control/stream files; raw ELF, object and source aggregate bytes are not included.',raw_ELF_and_objects_included=False,numerical_qualification_granted=False,audit=audit)
 raw_manifest=js(manifest);stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT)as tar:
  for name,b in [('archive-manifest.json',raw_manifest),*sorted(raws.items())]:
   item=tarfile.TarInfo(name);item.size=len(b);item.mode=0o644;item.mtime=0;tar.addfile(item,io.BytesIO(b))
 tarbytes=stream.getvalue();gz=gzip.compress(tarbytes,mtime=0)
 archive=ROOT/'complete-original-reports.tar.gz'
 with archive.open('xb')as f:f.write(gz)
 archive.chmod(0o644);assert archive.read_bytes()==gz
 report=dict(status='PASS_COMPLETE_ORIGINAL_REPORT_ARCHIVE_ONLY',members=len(rows)+1,files=len(rows),archive=pin(gz),tar=pin(tarbytes),manifest=pin(raw_manifest),source=a['source'],native=a['native'],complete_admission=pin(raws['admission-v2/admission.json']),original_warning_loader_report_equal_to_clean_entry=True,all_whole_bytes_identity_rechecked=True,raw_ELF_and_objects_included=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,audit=audit)
 with(ROOT/'report.json').open('xb')as f:f.write(js(report))
 (ROOT/'report.json').chmod(0o644);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
