"""Restore all original84/36 evidence and run its unchanged pure readers, without producers."""
from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,importlib.util,json,os,stat,sys,tarfile
EVENTS=[]
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec','socket.connect','ctypes.dlopen')or(event=='import'and args and str(args[0]).split('.')[0]=='torch'):
  EVENTS.append(event);raise RuntimeError('complete pure recovery forbids producer/native/network execution')
sys.addaudithook(audit)
SCOPE='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(p,w=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),'regular unique file '+str(p));b=p.read_bytes();need(identity(s)==identity(p.lstat()),'stable whole bytes')
 if w is not None:need(pin(b)=={k:w[k]for k in('bytes','sha256')},'whole pinned bytes '+str(p))
 return b,s
def save(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(mode);got,s=whole(p);need(got==b and stat.S_IMODE(s.st_mode)==mode,'whole fresh file')
def relative(name):
 p=PurePosixPath(name);need(name and not p.is_absolute()and '..'not in p.parts and p.as_posix()==name and name!='.'and '\\'not in name,'closed relative path');return p
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class HashReader:
 def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
 def read(self,n=-1):
  b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in('archive-root','shared-originals','shared-report-root','output','report-root'):ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();os.umask(0o022);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked interpreter');need(not a.output.exists()and not a.report_root.exists(),'fresh complete recovery');a.output.mkdir(parents=True);a.report_root.mkdir(parents=True)
 iraw,_=whole(a.archive_root/'transport-index.json',dict(bytes=62587,sha256='3465a513b85a1cb85fea0c87f2b2e2845bf7ae9fded9f1ea4aafcd94746a79fc'));index=json.loads(iraw);need(len(index['parts'])==164,'all164 parts');archive=a.output/'reconstructed.tar.gz';h=hashlib.sha256();offset=0;inputs=[]
 with archive.open('xb')as f:
  for row in index['parts']:
   p=a.archive_root/relative(row['path']);b,s=whole(p,row);need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'complete transport Git identity');c=base64.b64decode(b,validate=True);need(base64.b64encode(c)==b and pin(c)==row['decoded']and row['offset']==offset,'complete canonical sequential transport');f.write(c);offset+=len(c);h.update(c);inputs.append(dict(path=str(p),physical=identity(s),**pin(b)))
 archive.chmod(420);need(dict(bytes=offset,sha256=h.hexdigest())==index['archive']==dict(bytes=8016914,sha256='c2444e6070e6039237e48b330d3a7cc50c0f8c4ce716f7d2610da168476baebd'),'whole gzip')
 mb,_=whole(a.archive_root/'manifest.json',index['manifest']);need(pin(mb)==dict(bytes=1190514,sha256='e50cc074ca4b0e9059dcb9b30109b5106032c0270ab608972127c36abde8d4a9'),'fixed complete manifest');manifest=json.loads(mb);records=manifest['files'];need(len(records)==1345 and sum(r['bytes']for r in records)==69310871 and len({r['path']for r in records})==1345,'all1345 originals');need(manifest['scope']==SCOPE and not manifest['paired_qualification_granted']and not manifest['public_entry_qualification_granted'],'original finite scope')
 byhash={}
 for row in records:
  relative(row['path']);need(type(row['mode'])is int and row['mode']in(256,320,384,420,493),'ordinary original mode');byhash.setdefault(row['sha256'],[]).append(row)
 need(len(byhash)==792,'all792 content blobs');seen=set();restored=[]
 with gzip.open(archive,'rb')as gz:
  reader=HashReader(gz)
  with tarfile.open(fileobj=reader,mode='r|')as tar:
   for m in tar:
    need(m.isfile()and m.name not in seen and m.mode==420 and m.mtime==0 and not m.linkname,'unique canonical ordinary member');seen.add(m.name);b=tar.extractfile(m).read();need(len(b)==m.size,'complete member')
    if m.name=='manifest.json':need(b==mb,'complete manifest join');continue
    need(m.name.startswith('blobs/')and m.name[6:]in byhash,'declared content member');d=m.name[6:];need(pin(b)['sha256']==d,'whole content blob')
    for row in byhash[d]:
     need(len(b)==row['bytes'],'whole original size');p=a.output/'originals'/relative(row['path']);save(p,b,row['mode']);restored.append(dict(path=row['path'],mode=row['mode'],physical=identity(p.lstat()),**pin(b)))
  while reader.read(1048576):pass
  need(dict(bytes=reader.n,sha256=reader.h.hexdigest())==index['raw_tar']==dict(bytes=27381760,sha256='cf15a5cd513b46b1a94ba3ec2a27eb45cdcee49277d39f6f53ccbd4a6ad02e1e'),'whole raw tar and gzip EOF')
 need(seen=={'manifest.json'}|{'blobs/'+d for d in byhash},'all and only archive members');root=a.output/'originals';need(not any(p.is_symlink()for p in root.rglob('*'))and{p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}=={r['path']for r in records},'closed complete restored originals')
 dep=manifest['shared_input_dependency'];base_raw,_=whole(a.shared_report_root/'manifest.json',dep['manifest']);base=json.loads(base_raw);base_rows={r['path']:r for r in base['files']};need(len(base_rows)==1138,'complete shared manifest');shared_report=json.loads(whole(a.shared_report_root/'report.json')[0]);need(shared_report['status']=='PASS_COMPLETE_INDEPENDENT_FAILED_ENTRY_RECOVERY'and shared_report['archive']==dep['archive']and shared_report['manifest']==dep['manifest']and shared_report['original_entry_outcome']=='FAIL'and not shared_report['paired_qualification_granted'],'complete shared independent recovery remains failed entry')
 ledger_raw,_=whole(a.shared_report_root/'restored-files.json',shared_report['restored_files']);shared_ledger=json.loads(ledger_raw);need(len(shared_ledger['files'])==1138 and shared_ledger['source_manifest']==dep['manifest'],'entire shared recovered ledger')
 for row in shared_ledger['files']:
  original=base_rows[row['path']];need({k:row[k]for k in('bytes','sha256','mode')}=={k:original[k]for k in('bytes','sha256','mode')},'shared original and restored record');b,s=whole(a.shared_originals/relative(row['path']),row);need(stat.S_IMODE(s.st_mode)==row['mode']and identity(s)==row['physical'],'whole current independent shared restoration')
 joins=manifest['all_witness_inputs_joined_to_complete_shared_custody'];need(len(joins)==792,'all792 original witness inputs')
 for row in joins:
  original=base_rows[row['archive_path']];need(original['original_path']==row['original_path']and original['physical']==row['physical']and all(original[k]==row[k]for k in('bytes','sha256','mode')),'every original witness input byte/mode/physical join');whole(a.shared_originals/relative(row['archive_path']),row)
 actual=root/'actual-functional-v2';package=actual/'package';lockraw,_=whole(package/'source-lock.json',manifest['source_index']);lock=json.loads(lockraw);need(pin(lockraw)==dict(bytes=29991,sha256='57e979ed000b37f649566f83a893554f7fd7004646f357fdcec3564d94c9faea'),'whole unchanged source index');need({p.relative_to(package).as_posix()for p in package.rglob('*')if p.is_file()}=={'source-lock.json'}|{r['path']for r in lock['files']},'whole original150 source files')
 for row in lock['files']:b,s=whole(package/relative(row['path']),row);need(stat.S_IMODE(s.st_mode)==420,'original source mode')
 binding=json.loads(whole(package/'binding.json')[0]);need(binding['scope']==SCOPE and not binding['paired_qualification_granted']and not binding['public_entry_qualification_granted'],'unchanged single-cold binding');whole(a.shared_originals/'actual/paired-native/native-first/heptatorch',binding['image']);results={}
 for kind,n,frames,snapshots,fields,controls_count in [('ad84',84,3198,504,7056,18),('reshape36',36,942,179,2240,21)]:
  target=a.output/'independent-pure'/kind;target.mkdir(parents=True);folder=package/('comparison84'if n==84 else'comparison36');observer=package/('observer84'if n==84 else'observer36');C=module(folder/'compare.py','recovered_original_strict_'+kind);C.source();sys.addaudithook(C.audit)
  R=C.module(folder/'reference_recover.py','recovered_original_reference_'+kind);reference_archive=root/'reference'/(kind+'-originals.tar.gz');whole(reference_archive,binding['references'][kind]);refproof=R.recover(reference_archive,target/'reference-originals');refname='leaf-view-ad-report.json'if n==84 else'reshape113-report.json';refraw,_=whole(target/'reference-originals/actual-provenance'/refname,C.REFERENCE)
  native=actual/(kind+'-native');araw,_=whole(native/'report.json',manifest['results'][kind]['native_report']);need(whole(native/'observation/report.json')[0]==araw,'whole closed observation report');observed=json.loads(araw);need(observed['scope']==SCOPE and observed['native_executed']and not observed['Torch_executed']and not observed['paired_qualification_granted']and not observed['public_entry_qualification_granted'],'original finite actual scope');before,_=whole(native/'single-cold-before.json',observed['single_cold_before']);after,_=whole(native/'single-cold-after.json',observed['single_cold_after']);need(before==after and json.loads(before)['image']==binding['image'],'whole before/after original witness')
  RP=C.module(folder/'raw_replay.py','recovered_original_raw_replay_'+kind);RP.run(observer,native/'observation',target/'raw-replay',pin(araw));rr,_=whole(target/'raw-replay/report.json');replay=json.loads(rr);need(replay['cases']==n and replay['frames']==frames and replay['snapshots']==snapshots and not replay['native_executed']and not replay['Torch_executed'],'entire original raw replay')
  cases=json.loads(whole(folder/'cases.json')[0])['cases'];strict=C.compare(observed,json.loads(refraw),cases,binding['image']);controls=C.negative_controls(observed,json.loads(refraw),cases,binding['image']);need(strict['passed']==n and strict['failed']==0 and strict['difference_count']==0 and strict['expected_snapshots']==snapshots and strict['fields']==fields and len(controls)==controls_count,'all exact unchanged comparisons and controls');oldstrict=json.loads(whole(actual/(kind+'-compare')/'original-strict-result.json',manifest['results'][kind]['strict_report'])[0]);need(controls==oldstrict['negative_controls'],'all original controls equal');need(not C.EVENTS and not EVENTS,'no producer/native/network/Torch execution');C.source()
  save(target/'strict-result.json',enc(strict));save(target/'negative-controls.json',enc(controls));save(target/'reference-admission.json',enc(refproof));result=dict(status='PASS_INDEPENDENT_RESTORED_ORIGINAL_PURE_FUNCTIONS',cases=n,passed=n,failed=0,differences=0,frames=frames,snapshots=snapshots,fields=fields,negative_controls=controls_count,actual=pin(araw),reference=C.REFERENCE,image=binding['image'],raw_replay=pin(rr),strict_result=pin(enc(strict)),negative_control_result=pin(enc(controls)),original_reader_functions_unchanged=True,original_paired_admission_main_not_executed=True,scope=SCOPE,paired_qualification_granted=False,public_entry_qualification_granted=False,native_executed=False,Torch_executed=False)
  save(a.report_root/(kind+'-report.json'),enc(result));results[kind]=result
 for row in restored:
  b,s=whole(root/relative(row['path']),row);need(identity(s)==row['physical']and stat.S_IMODE(s.st_mode)==row['mode'],'every restored input unchanged after pure replay')
 need({p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}=={r['path']for r in records},'complete original census unchanged after replay');need(not EVENTS,'no forbidden execution')
 restored_raw=enc(dict(schema='original84-reshape36.independent-restored-files.v1',source_manifest=pin(mb),transport_inputs=inputs,files=sorted(restored,key=lambda r:r['path'])));save(a.report_root/'restored-files.json',restored_raw);save(a.report_root/'manifest.json',mb)
 report=dict(status='PASS_COMPLETE_ORIGINAL84_RESHAPE36_RECOVERY_AND_PURE_REPLAY',scope=SCOPE,files=len(records),unique_blobs=len(byhash),original_bytes=sum(r['bytes']for r in records),transport_parts=164,archive=index['archive'],manifest=pin(mb),raw_tar=index['raw_tar'],restored_files=pin(restored_raw),shared_original_files=1138,whole_shared_witness_joins=len(joins),shared_original_entry_status='FAIL',results=results,forbidden_execution_events=EVENTS,native_executed=False,Torch_executed=False,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False)
 save(a.report_root/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
