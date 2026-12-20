"""Independent whole-journal restoration and unchanged original480/25 frame replay.

Restored file identities are new. Historical physical records are checked only as
records joined to complete stored bytes; they never become new physical admission.
"""
from pathlib import Path, PurePosixPath
import argparse,gzip,hashlib,importlib.util,io,json,os,stat,struct,sys,tarfile,zlib

AUDIT=dict(process_attempts=0,Torch_import_attempts=0,network_attempts=0)
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec'):
  AUDIT['process_attempts']+=1;raise RuntimeError('independent recovery cannot execute a process')
 if event=='import'and str(args[0]).split('.')[0]=='torch':
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('independent recovery cannot import Torch')
 if event in ('socket.connect','socket.getaddrinfo','urllib.Request'):
  AUDIT['network_attempts']+=1;raise RuntimeError('independent recovery cannot use network')
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def clean(name):
 p=PurePosixPath(name);need(type(name)is str and name and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts and p.as_posix()==name,'closed relative member '+repr(name));return name
def whole(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary restored input')
 b=p.read_bytes();need(physical(s)==physical(p.lstat())and len(b)==s.st_size,'stable whole input');return b,s
def save(p,b,mode=0o644):
 need(0<=mode<=0o777,'ordinary stored mode');p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode)
def strict_gzip(b):
 d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(b);raw+=d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail,'one complete gzip member');return raw
def load_module(name,path,read):
 raw=read(path);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m;exec(compile(raw,str(path),'exec'),m.__dict__);return m

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--journal',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--reports',required=True,type=Path);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated interpreter');os.umask(0o022)
 a.output.mkdir(parents=True,exist_ok=False);a.reports.mkdir(parents=True,exist_ok=False);F=a.output/'files';F.mkdir();B=a.output/'input-blobs';B.mkdir();I=a.output/'inputs';I.mkdir()
 save(a.reports/'source.executed.py',Path(__file__).read_bytes())
 journal_before=a.journal.lstat();need(stat.S_ISREG(journal_before.st_mode)and not a.journal.is_symlink()and journal_before.st_nlink==1,'ordinary original journal')
 records=[];data={};notes=[];done=None;digest=hashlib.sha256();originals={};restored={}
 def register(original,path,row):
  need(type(original)is str and Path(original).is_absolute()and str(Path(original))==original,'canonical historical absolute path')
  item=dict(path=path,bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'],physical=row['physical'])
  s=row['physical'];need(len(s)==7 and s[3]==1 and s[4]==row['bytes']and stat.S_ISREG(s[2])and stat.S_IMODE(s[2])==row['mode'],'complete historical file record')
  if original in originals:
   old=originals[original];need({k:v for k,v in old.items()if k!='path'}=={k:v for k,v in item.items()if k!='path'},'duplicate historical record equality')
   need(whole(old['path'])[0]==whole(path)[0],'duplicate whole restored bytes')
  else:originals[original]=item
 def read(path,want=None):
  path=Path(path);raw,s=whole(path);row=dict(**pin(raw),mode=stat.S_IMODE(s.st_mode),physical=physical(s));key=str(path.resolve())
  if want is not None:
   need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole recovered pin '+str(path))
   if 'mode'in want:need(row['mode']==want['mode'],'whole recovered mode')
  need(key not in restored or restored[key]==row,'immutable restored bytes and new identity');restored[key]=row;return raw
 def original(path,want=None):
  key=str(path);need(key in originals,'complete archived original input '+key);row=originals[key]
  if want is not None:
   need({k:row[k]for k in('bytes','sha256')}=={k:want[k]for k in('bytes','sha256')},'whole historical pin '+key)
   if 'mode'in want:need(row['mode']==want['mode'],'whole historical mode')
   for field in('identity','physical'):
    if field in want:need(row['physical']==want[field],'whole historical identity record')
  return read(row['path'],row)
 with a.journal.open('rb')as stream:
  def get(n):
   raw=stream.read(n);need(len(raw)==n,'whole journal bytes');digest.update(raw);return raw
  header=get(16);need(header[:8]==b'HTCUST01','journal format');capacity=struct.unpack('<Q',header[8:])[0];need(capacity==64*1024*1024 and journal_before.st_size<=capacity,'reserved capacity')
  while stream.tell()<journal_before.st_size:
   start=stream.tell();head=get(20);kind=head[:4];ml,pl=struct.unpack('<QQ',head[4:]);need(kind in(b'DATA',b'NOTE',b'DONE')and ml<=2*1024*1024 and pl<=capacity and start+20+ml+pl+40<=journal_before.st_size,'bounded complete record')
   meta_raw=get(ml);stored=get(pl);checksum=get(32);trailer=get(8);need(checksum==hashlib.sha256(head+meta_raw+stored).digest()and trailer==b'HCEND001','whole journal record checksum and trailer')
   meta=json.loads(meta_raw);need(enc(meta)==meta_raw,'complete canonical record metadata');raw=strict_gzip(stored)
   row=dict(kind=kind.decode(),offset=start,bytes=stream.tell()-start,sha256=hashlib.sha256(head+meta_raw+stored+checksum+trailer).hexdigest());records.append(row)
   need(done is None,'no records after terminal')
   if kind==b'DATA':
    name=clean(meta['path']);need(name not in data and meta['encoding']=='gzip'and pin(raw)==meta['raw'],'unique exact data payload');target=F/name;save(target,raw,meta['mode']);need(read(target)==raw,'whole restored data readback')
    data[name]=meta;register(meta['original_path'],target,dict(**meta['raw'],mode=meta['mode'],physical=meta['physical']))
   elif kind==b'NOTE':need(not raw,'empty note payload');notes.append(meta)
   else:
    need(not raw,'empty terminal payload');done=meta;need(done['record_count_before_terminal']==len(records)-1 and done['used_bytes_before_terminal']==start,'whole terminal record census')
 need(physical(a.journal.lstat())==physical(journal_before),'original journal unchanged')
 need(done is not None and done['exit_code']==0 and done['collection_error']is None and done['durable_cases']==done['expected_cases']==480 and done['input_custody_durable'],'actual complete producer collection')
 need(done['files']==len(data)and done['file_paths']==sorted(data),'entire final data census')
 need(done['phase_timeout_seconds']==1200 and done['additional_outer_timeout_seconds']is None and done['original_case_files_modified']is False and done['original35_qualified']is False,'actual original collection limits and scope')
 starts=[n for n in notes if n.get('schema')=='public61ee.complete-durable-journal.v1'];need(len(starts)==1,'one collection start');start=starts[0];root=Path(start['root'])
 commits=[n for n in notes if n.get('stage')=='COMPLETE_ORIGINAL_CASE_DURABLE'];need([n['index']for n in commits]==list(range(480)),'all480 durable case records in original order')
 case_names=('result.json','transport.json','frames.json','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-eof.bin')
 for index,note in enumerate(commits):
  expected=[('native-actual-v1/native/case-%03d/'%index)+name for name in case_names];need(note['files']==expected and all(name in data for name in expected),'all seven complete raw files for each case')
 need(len([n for n in notes if n.get('stage')=='STARTED'])==1 and start['phase_timeouts_seconds']==[1200,1200]and start['additional_outer_timeout_seconds']is None,'one original serial producer and budgets')
 for name,row in data.items():
  if not name.startswith('external-source/'):need(row['original_path']==str(root/name),'complete original-root relationship')
 custody=F/'native-actual-v1/input-custody';manifest_raw=read(custody/'manifest.json');manifest=json.loads(manifest_raw);custody_report=json.loads(read(custody/'report.json'));archive_raw=read(custody/'complete-inputs.tar.gz')
 need(custody_report['status']=='PASS_ALL_CURRENT_INPUT_BYTES_DURABLE_BEFORE_NATIVE'and custody_report['manifest']==pin(manifest_raw)and custody_report['archive']==pin(archive_raw)and custody_report['all_member_bytes_reread'],'whole pre-native input custody')
 need(manifest['physical_qualification_transferred']is False and not custody_report['physical_qualification_transferred'],'no historical physical transfer')
 rows=manifest['files'];need(len({r['path']for r in rows})==len(rows)==custody_report['files'],'complete unique input manifest')
 blobs={}
 for row in rows:
  item={k:row[k]for k in('bytes','sha256')};need(row['sha256']not in blobs or blobs[row['sha256']]==item,'complete duplicate input-blob record');blobs[row['sha256']]=item
 need(len(blobs)==custody_report['unique_blobs']and sum(r['bytes']for r in rows)==custody_report['logical_bytes'],'complete input byte census');seen=set()
 with gzip.GzipFile(fileobj=io.BytesIO(archive_raw),mode='rb')as gz:
  with tarfile.open(fileobj=gz,mode='r|')as tar:
   for t in tar:
    need(t.isfile()and not t.issym()and not t.islnk()and t.name not in seen and t.mode==0o644 and t.mtime==0,'ordinary unique original input member');clean(t.name);seen.add(t.name);raw=tar.extractfile(t).read();need(len(raw)==t.size,'whole original input member size')
    if t.name=='manifest.json':need(raw==manifest_raw,'whole embedded manifest');continue
    need(t.name.startswith('blobs/')and t.name[6:]in blobs,'closed original input blob');d=t.name[6:];need(pin(raw)==blobs[d],'all whole original input blob bytes');save(B/d,raw);need(read(B/d)==raw,'whole original input blob restore')
  while gz.read(1024*1024):pass
 need(seen=={'manifest.json'}|{'blobs/'+d for d in blobs},'complete original input archive census')
 for index,row in enumerate(rows):
  path=I/('%06d'%index)/Path(row['path']).name;raw=read(B/row['sha256'],{k:row[k]for k in('bytes','sha256')});save(path,raw,row['mode']);register(row['path'],path,dict(**{k:row[k]for k in('bytes','sha256','mode')},physical=row['identity']));need(read(path,row)==raw,'every complete input restored with its own original mode')
 inputs_notes=[n for n in notes if n.get('stage')=='COMPLETE_INPUT_CUSTODY_DURABLE'];need(len(inputs_notes)==1 and inputs_notes[0]['input_custody']==custody_report,'actual input custody commit')
 admission=json.loads(read(F/'native-actual-v1/current-physical-admission.json'));need(admission['input_custody']==custody_report and admission['status']=='PASS_CURRENT_SUCCESSOR_COMPLETE_PHYSICAL_ADMISSION'and admission['explicit_successor_admission'],'original explicit successor admission')
 need(not admission['legacy_c0_seven_report_physical_admission_executed']and not admission['old_physical_qualification_transferred']and not admission['original35_qualified'],'original explicit qualification boundaries')
 for path,want in admission['inputs'].items():original(path,want)
 for folder,count in(('controller',33),('observer',19),('pure',7)):
  package=F/folder;lock=json.loads(read(package/'source-lock.json'));names={r['path']for r in lock['files']}|{'source-lock.json'};need(len(names)==count and {p.relative_to(package).as_posix()for p in package.rglob('*')if p.is_file()}==names,'complete closed original source package')
  for row in lock['files']:read(package/row['path'],row)
 gate=load_module('recovery_complete_source_gate',F/'controller/source_check.py',read).check(F/'controller');need(gate==json.loads(read(F/'preparation.json'))['source_gate'],'whole original closed33 source gate replay')
 binding=json.loads(read(F/'controller/binding.json'));A=Path(binding['current_pair_root']);public={name:json.loads(original(A/name,want))for name,want in binding['reports'].items()}
 entry=public['report.json'];pair=public['paired-readback.json'];source=public['source/source-report.json'];first=public['native-first/report.json'];second=public['native-second/report.json']
 need(entry['status']=='PASS_SOURCE_AND_NATIVE_COLD_PAIR_ONLY'and pair['status']=='PASS_IDENTICAL_NATIVE_COLD_PAIR'and source['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION','complete historical public-source/cold reports')
 for report in public.values():
  if 'inputs'in report:
   for path,want in report['inputs'].items():original(path,want)
 need(admission['current_units']==pair['units_per_build']==31 and admission['current_actual_tools']==pair['tool_processes']==64 and admission['current_paired_products']==pair['compared_native_products']==34,'all original31/34/64 counts')
 for side,build in(('native-first',first),('native-second',second)):
  base=A/side;need(build['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and build['units']==31 and len(build['processes'])==32 and build['tool_processes']==32 and not build['object_reuse'],'complete original cold tools');m=json.loads(original(base/'manifest.json'));need(len(m['units'])==31,'all original module records');objects=[]
  for unit,t in zip(m['units'],build['processes'][:-1]):
   need(unit['name']==t['name']and t['input']['sha256']==unit['sha256'],'complete source-to-tool join');original(t['input_path'],t['input']);obj=original(base/'objects'/(t['name']+'.o'),t['stdout']);objects.append(obj)
  for t in build['processes']:
   need(t['exit_code']==0 and not t['timed_out']and t['stdout_eof']and t['stderr_eof']and t['process_stopped']and 0<=t['elapsed_seconds']<=120,'all64 original tool terminals');need(not original(base/'processes'/t['name']/'stderr',t['stderr']),'all64 whole stderr streams')
  link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(raw))+raw for raw in objects);last=build['processes'][-1];need(last['name']=='heptatorch'and original(base/'link.request.bin',last['input'])==link,'whole original link request reconstructed');need(pin(original(base/'heptatorch',last['stdout']))==build['native'],'whole original image')
 need(len(pair['products'])==len({r['path']for r in pair['products']})==34,'all34 unique products')
 for row in pair['products']:
  clean(row['path']);need(original(A/'native-first'/row['path'],row)==original(A/'native-second'/row['path'],row),'all34 paired product bytes and original modes equal')
 receipts=json.loads(read(F/'actual-phase-receipts-v1.json'))
 for name in('native','pure'):
  directory=F/(name+'-process-v1');r=receipts[name];need(json.loads(read(directory/'runner.json'))==json.loads(read(directory/'terminal.json'))==r,'whole original phase terminal receipts')
  need(r['started']and r['exit_code']==0 and r['stdout_EOF']and r['stderr_EOF']and r['stderr_bytes']==0 and r['timeout_seconds']==1200 and 0<=r['elapsed_seconds']<=1200,'original full phase success and1200 budget')
  need(not r['forced_cleanup']and not r['cleanup_errors']and not r['running_descendants_after_cleanup']and not r['terminated_process_groups'],'original natural phase terminal')
  q=json.loads(read(directory/'request.json'));need(q['timeout_seconds']==1200 and q['cwd']==str(root)and q['supervisor']==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'unchanged original phase supervisor')
  for stream in('stdout','stderr'):read(directory/('runner.'+stream),dict(bytes=r[stream+'_bytes'],sha256=r[stream+'_sha256']))
 outer_raw=read(F/'native-actual-v1/report.json');outer=json.loads(outer_raw);nr=read(F/'native-actual-v1/native/report.json');native=json.loads(nr);pr=read(F/'pure-actual-v1/report.json');pure=json.loads(pr);request=json.loads(read(F/'pure-request-v1.json'))
 need(outer['status']==native['status']==pure['status']=='PASS'and outer['native_report']==pin(nr)and outer['native']==native['native']==pair['native'],'complete original functional reports and image joins')
 need(outer['host_scope']=='PRIMARY_PUBLIC_LIFECYCLE3940_CURRENT_PAIRED_IMAGE'and outer['explicit_successor_admission']and not outer['legacy_c0_seven_report_physical_admission_executed']and not outer['production_native_qualified']and not outer['original35_qualified'],'complete original functional scope')
 need(pure['native']==pin(nr)and pure['outer']==pin(outer_raw)and pure['image']==pair['native']and pure['audit']==dict(process_attempts=0,Torch_import_attempts=0),'whole original pure report joins')
 for report in(outer,pure):
  for path,want in report['inputs'].items():original(path,want)
 reference_raw=original(request['reference']['path'],request['reference']);need(pin(reference_raw)==dict(bytes=10241724,sha256='a24c69bc9b314a47cc655850cad27720e889ae708cbcba270a1df08ee731aef2'),'whole original fixed reference');reference=json.loads(reference_raw)
 image_raw=original(request['image']['path'],request['image']);need(pin(image_raw)==pair['native'],'whole actual public image archived');image=originals[request['image']['path']]['path']
 C=load_module('recovery_original_compare480',F/'pure/compare.py',read);R=load_module('recovery_original_replay480',F/'pure/replay.py',read);S=load_module('recovery_original_observer_source',F/'observer/source_check.py',read);observer_gate=S.validate(F/'observer')
 load_module('expand',F/'observer/expand.py',read);load_module('wire',F/'observer/wire.py',read);O=load_module('observe',F/'observer/observe.py',read);cases=O.expand(json.loads(read(F/'observer/cases.json')))
 need(len(cases)==len(native['observations'])==native['cases']==outer['cases']==480,'all original480 cases');replays=[];native_root=F/'native-actual-v1/native'
 for index,(spec,result)in enumerate(zip(cases,native['observations'])):
  need(spec==result['case']and spec['index']==result['index']==index,'complete fixed case ordering');folder=native_root/('case-%03d'%index);need(json.loads(read(folder/'result.json'))==result and result['transport']['native']==pair['native'],'whole original per-case result join');replays.append(R.replay_case(O,image,folder,spec,result,read))
  if(index+1)%64==0:print(json.dumps(dict(restored_replayed_cases=index+1,total=480),sort_keys=True),flush=True)
 comparison=C.compare(reference,native);controls=load_module('recovery_original_controls480',F/'pure/controls.py',read).check(C,reference,native,R,O,image,native_root,cases,read)
 need(comparison==pure['comparison']and comparison['status']=='PASS'and comparison['compared_snapshots']==5976 and comparison['compared_fields']==83664 and comparison['difference_fields']==0,'whole original exact14 comparison reproduced')
 need(controls==pure['negative_controls']and controls['status']=='PASS'and controls['count']==25,'all original25 controls reproduced unchanged')
 need(replays==pure['replay_rows']and len(replays)==pure['replayed_cases']==480 and sum(r['frames']for r in replays)==pure['replayed_frames']==native['frames']==outer['frames'],'every original frame and complete replay ledger regenerated')
 need(not pure['replay_failures']and not pure['reference_reexecuted']and not pure['native_reexecuted']and not pure['original35_qualified'],'original pure scope unchanged')
 for path,row in list(restored.items()):read(path,row)
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0,network_attempts=0),'no process/Torch/network during independent recovery')
 ledger=dict(schema='public61ee.complete-journal-independent-ledger.v1',journal=dict(bytes=journal_before.st_size,sha256=digest.hexdigest()),records=records,originals={k:dict(v,path=str(v['path']))for k,v in sorted(originals.items())},restored=restored)
 save(a.reports/'restored-ledger.json',enc(ledger));save(a.reports/'replay-rows.json',enc(replays));save(a.reports/'original-terminal.json',enc(done));save(a.reports/'comparison.json',enc(comparison));save(a.reports/'controls.json',enc(controls))
 report=dict(schema='public61ee.complete-independent-journal-recovery.v3',status='PASS_COMPLETE_CUSTODY_AND_ORIGINAL480_PURE25_REPLAY',scope='INDEPENDENT_RECOVERY_OF_CURRENT_PUBLIC61EE_ORIGINALS',journal=ledger['journal'],records=len(records),data_files=len(data),historical_input_records=len(rows),historical_input_blobs=len(blobs),historical_input_logical_bytes=custody_report['logical_bytes'],all_historical_input_records_verified=True,all_recorded_modes_preserved=True,restored_inputs_reread=len(restored),current_physical_qualification_transferred=False,historical_physical_records_reused_as_new_identity=False,source_gate=gate,observer_source=observer_gate,original_public_source=source['source'],original_public_native=pair['native'],original_tool_processes=64,original_units_each_side=31,original_paired_products=34,complete_link_requests_reconstructed=2,original_phase_receipts=receipts,cases=480,frames=sum(r['frames']for r in replays),snapshots=5976,fields=83664,comparison=comparison,negative_controls=controls,reference=pin(reference_raw),native_report=pin(nr),pure_report=pin(pr),outer_report=pin(outer_raw),audit=AUDIT,native_executed=False,Torch_executed=False,network_used=False,original35_qualified=False,production_qualification_granted=False,full_pytorch_rewrite_complete=False,files={n:pin((a.reports/n).read_bytes())for n in('source.executed.py','restored-ledger.json','replay-rows.json','original-terminal.json','comparison.json','controls.json')})
 save(a.reports/'report.json',enc(report));summary={k:report[k]for k in('status','journal','records','data_files','historical_input_records','historical_input_blobs','cases','frames','snapshots','fields','audit','scope')};summary['report']=pin(enc(report));save(a.reports/'summary.json',enc(summary));print(json.dumps(summary,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
