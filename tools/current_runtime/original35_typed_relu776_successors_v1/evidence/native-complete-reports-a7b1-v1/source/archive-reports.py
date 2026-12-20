"""Capture every original TypedReLU776 top-level report byte without executing native or Torch."""
from pathlib import Path
import argparse,hashlib,io,json,os,stat,tarfile,time
HERE=Path(__file__).resolve().parent
ROOT=Path('/var/tmp/HeptaTorch-original-typedrelu776-b689-native-v1/actual-v1')
EXPECTED_OUTER=dict(bytes=12463512,sha256='e09b071778f670396bd24a3aba18283f9dd6f471bb5ed06a63b3fe4cbdb0737c')
NAMES=('report.json','native/report.json','native/physical-qualification.json','execution/runner.json','execution/process.json','execution/runner.stdout','execution/runner.stderr')
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary original input '+str(p));b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,'whole stable original read '+str(p));return b,s
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 lock=(HERE/'source-lock.json').read_bytes();index=json.loads(lock);need(set(index)=={'schema','files'}and index['schema']=='heptatorch.original-typedrelu776.complete-report-capture-source.v1','closed source schema')
 need({p.name for p in HERE.iterdir()}==set(index['files'])|{'source-lock.json'},'exact closed source package')
 for n,w in index['files'].items():need(pin(read(HERE/n)[0])==w,'whole source file '+n)
 saved={};rows=[]
 for n in NAMES:
  b,s=read(ROOT/n);saved[n]=b;rows.append(dict(path='original/'+n,source=str(ROOT/n),**pin(b),mode=stat.S_IMODE(s.st_mode),physical=ident(s)))
 need(pin(saved['report.json'])==EXPECTED_OUTER,'whole pinned actual a6ce outer report')
 outer=json.loads(saved['report.json']);native=json.loads(saved['native/report.json']);pure=json.loads(saved['native/physical-qualification.json']);receipt=json.loads(saved['execution/process.json'])
 need(outer['status']=='PASS_ALL_ORIGINAL_TYPED_RELU776_WITH_EXPLICIT_CONTROLS7'and outer['native_executed']is True and outer['Torch_executed_here']is False and outer['all_inputs_unchanged']is True,'complete original776 outer result')
 need(native['status']=='PASS'and native['cases']==native['expected_cases']==len(native['results'])==776 and native['failures']==[] and native['native_sha256']=='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'and native['source_sha256']=='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2','complete original776 native result')
 need(all(r['status']=='PASS'and r['name']=='case-%03d'%i for i,r in enumerate(native['results'])),'all literal776 original outcomes')
 need((native['frames'],native['checks'],native['owner_reads'],native['mapping_reads'])==(22104,76215,5753,8),'whole observed result census')
 need(pure['cases']==pure['native_sessions']==776 and pure['protocol_controls']==90 and pure['actual_allocation_refusals']==4 and pure['identical_request_recoveries']==4 and pure['physical_replay']is True,'all original776/90/4 and physical replay')
 need(pure['frames']==22104 and pure['assertions']==76215 and pure['owner_snapshots']==5753 and pure['mapping_reads']==8,'whole original replay census')
 need(pure['explicit_unary_factory_control_successors']['unary_cases']==4 and pure['explicit_unary_factory_control_successors']['factory_cases']==3,'seven explicitly named successors')
 need(outer['physical_qualification']==pure and outer['receipt']==receipt,'complete nested original report equality')
 need(saved['execution/process.json']==saved['execution/runner.json'],'complete original supervisor record preserved twice')
 need(receipt['started']is True and receipt['exit_code']==0 and receipt['timeout_seconds']==1200 and receipt['stdout_EOF']and receipt['stderr_EOF']and receipt['stderr_bytes']==0,'actual original1200 supervised completion')
 need(not any(receipt.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup','terminated_process_groups')),'complete original normal termination')
 for ch in ('stdout','stderr'):
  need(pin(saved['execution/runner.'+ch])==dict(bytes=receipt[ch+'_bytes'],sha256=receipt[ch+'_sha256']),'whole original '+ch)
 archive=out/'complete-reports.tar.xz'
 with tarfile.open(archive,'x:xz',preset=6)as tar:
  for r in rows:
   b=saved[r['path'][len('original/'):]];i=tarfile.TarInfo(r['path']);i.size=len(b);i.mode=r['mode'];i.mtime=r['physical'][5]//1000000000;i.uid=0;i.gid=0;tar.addfile(i,io.BytesIO(b))
 raw=archive.read_bytes();archive.chmod(0o644)
 with tarfile.open(archive,'r:xz')as tar:
  ms=tar.getmembers();need(len(ms)==len(rows),'every original report member exactly once')
  for m,r in zip(ms,rows):need(m.isfile()and m.name==r['path']and m.mode==r['mode']and pin(tar.extractfile(m).read())=={k:r[k]for k in('bytes','sha256')},'whole archive member readback')
 for r in rows:
  b,s=read(Path(r['source']));need(pin(b)=={k:r[k]for k in('bytes','sha256')}and ident(s)==r['physical'],'entire original input unchanged')
 report=dict(schema='heptatorch.original-typedrelu776.complete-report-capture.v1',status='PASS_ALL_SEVEN_ORIGINAL_REPORT_PROCESS_FILES',original_job='1a291021ae9-774e-a6ce',original_host='ai395',original_outer=EXPECTED_OUTER,archive=pin(raw),original_files=rows,total_original_bytes=sum(r['bytes']for r in rows),files=len(rows),cases=776,frames=22104,assertions=76215,owner_snapshots=5753,mapping_reads=8,bitwise_elements=pure['bitwise_elements'],protocol_controls=90,actual_allocation_refusals=4,explicit_unary_successors=4,explicit_factory_successors=3,native_sha256=native['native_sha256'],source_sha256=native['source_sha256'],original_source_lock=pin(lock),native_or_Torch_executed_here=False,reference_resampled=False,full_raw_frame_and_bound_input_archive_pending=True,whole35_status='OPEN',full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-start)
 (out/'index.json').write_bytes(js(report));print(json.dumps({k:v for k,v in report.items()if k!='original_files'},sort_keys=True),flush=True)
if __name__=='__main__':main()
