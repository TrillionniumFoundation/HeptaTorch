"""Independent whole-journal restoration and unchanged original84/36 frame replay.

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
 need(done is not None and done['exit_code']==0 and done['collection_error']is None and done['durable_cases']==done['expected_cases']==120 and done['input_custody_durable'],'actual complete C120 producer collection')
 need(done['files']==len(data)==1342 and done['file_paths']==sorted(data)and len(records)==1466,'entire C journal census')
 need(done['original_phase_timeout_seconds']==1200 and done['additional_outer_timeout_seconds']is None and not done['original_case_files_modified']and not done['paired_qualification_granted']and not done['public_entry_qualification_granted']and not done['old_physical_qualification_transferred']and not done['original35_qualified'],'original finite single-cold scope and unchanged limits')
 SCOPE='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED';need(done['scope']==SCOPE,'complete original scope')
 starts=[n for n in notes if n.get('schema')=='f64strided3949.original84-36.durable-journal.v1'];need(len(starts)==1,'one journal start');root=Path(starts[0]['root'])
 commits=[n for n in notes if n.get('stage')=='COMPLETE_ORIGINAL_CASE_DURABLE'];need([(n['population'],n['index'])for n in commits]==[('84',i)for i in range(84)]+[('36',i)for i in range(36)],'all120 original durable cases in order')
 names=('result.json','transport.json','frames.json','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-eof.bin')
 for note in commits:
  expected=[('native%s-v1/observation/case-%03d/'%(note['population'],note['index']))+n for n in names];need(note['files']==expected and all(n in data for n in expected),'all seven whole original case files')
 for name,row in data.items():need(row['original_path']==str(root/name),'exact original journal path relationship')
 custody=F/'input-custody';manifest_raw=read(custody/'manifest.json');manifest=json.loads(manifest_raw);custody_report=json.loads(read(custody/'report.json'));archive_raw=read(custody/'complete-inputs.tar.gz')
 need(custody_report['status']=='PASS_ALL_CURRENT_INPUT_BYTES_PRESERVED_BEFORE_NATIVE'and custody_report['manifest']==pin(manifest_raw)and custody_report['archive']==pin(archive_raw)and custody_report['all_members_whole_bytes_reread'],'complete pre-native current input custody')
 need(manifest['scope']==custody_report['scope']==SCOPE and not manifest['old_physical_qualification_transferred']and not manifest['native_executed']and not manifest['Torch_executed'],'actual input custody scope')
 rows=manifest['files'];need(len(rows)==custody_report['files']==555 and len({r['path']for r in rows})==555,'all555 input records');blobs={}
 for row in rows:
  item={k:row[k]for k in('bytes','sha256')};need(row['sha256']not in blobs or blobs[row['sha256']]==item,'consistent duplicate input');blobs[row['sha256']]=item
 need(len(blobs)==custody_report['unique_blobs']==304 and sum(r['bytes']for r in rows)==custody_report['logical_bytes']==162089319,'complete input byte census');seen=set()
 with gzip.GzipFile(fileobj=io.BytesIO(archive_raw),mode='rb')as gz:
  with tarfile.open(fileobj=gz,mode='r|')as tar:
   for t in tar:
    need(t.isfile()and not t.issym()and not t.islnk()and t.name not in seen and t.mode==0o644 and t.mtime==0,'ordinary unique original input member');clean(t.name);seen.add(t.name);raw=tar.extractfile(t).read();need(len(raw)==t.size,'whole member size')
    if t.name=='manifest.json':need(raw==manifest_raw,'whole embedded input manifest');continue
    need(t.name.startswith('blobs/')and t.name[6:]in blobs,'closed input blob name');d=t.name[6:];need(pin(raw)==blobs[d],'every complete input blob');save(B/d,raw);need(read(B/d)==raw,'whole input blob restored')
  while gz.read(1024*1024):pass
 need(seen=={'manifest.json'}|{'blobs/'+d for d in blobs},'complete input-archive census')
 for index,row in enumerate(rows):
  target=I/('%06d'%index)/Path(row['path']).name;raw=read(B/row['sha256'],{k:row[k]for k in('bytes','sha256')});save(target,raw,row['mode']);register(row['path'],target,dict(**{k:row[k]for k in('bytes','sha256','mode')},physical=row['physical']));need(read(target,row)==raw,'every original input restored with its own mode')
 prepared=json.loads(read(F/'preparation.json'));need(prepared['input_custody']==custody_report and prepared['status']=='PASS_C_SINGLE_COLD_WITNESS_AND_FROZEN_SOURCE_ONLY'and prepared['package_files']==297,'complete original preparation')
 marker=json.loads(read(F/'custody-ready.json'));need(marker['input_custody']==custody_report and marker['preparation']==pin(read(F/'preparation.json'))and marker['status']=='COMPLETE_INPUT_CUSTODY_DURABLE','full input durability handoff')
 package=F/'package';lockraw=read(package/'source-lock.json',prepared['source_lock']);lock=json.loads(lockraw);source_names={r['path']for r in lock['files']}|{'source-lock.json'};need(len(source_names)==297 and {p.relative_to(package).as_posix()for p in package.rglob('*')if p.is_file()}==source_names,'whole closed297 source package')
 for row in lock['files']:read(package/row['path'],row)
 binding=json.loads(read(package/'binding.json'));need(binding['scope']==SCOPE and not binding['paired_qualification_granted']and not binding['public_entry_qualification_granted']and not binding['old_physical_qualification_transferred'],'current C single-cold source binding')
 checker_raw=read(package/'source_check.py');old_expression="pin(Path(row['path']).read_bytes())";new_expression="pin(mapped_reference(row['path']))";need(checker_raw.decode().count(old_expression)==1,'one reference IO relocation');mapped=checker_raw.decode().replace(old_expression,new_expression,1);need(mapped.count(new_expression)==1 and mapped.replace(new_expression,old_expression,1).encode()==checker_raw,'whole source-check reference IO inverse')
 module=importlib.util.module_from_spec(importlib.util.spec_from_file_location('C_recovery_original_source_provenance',package/'source_check.py'));module.mapped_reference=original;exec(compile(mapped,str(package/'source_check.py'),'exec'),module.__dict__);gate=module.check(package);need(gate==prepared['source_gate']==json.loads(read(F/'preflight-source-check.json')),'whole original source provenance result regenerated')
 relocation=dict(original=pin(checker_raw),relocated=pin(mapped.encode()),before=old_expression,after=new_expression,count=1,whole_inverse=True,only_reference_read_location_changed=True);save(a.reports/'source-reference-IO-inverse.json',enc(relocation))
 witness_raw=read(F/'preflight-current-witness.json',prepared['current_witness']);witness=json.loads(witness_raw);need(witness['status']=='PASS_SINGLE_COLD_CURRENT_BYTES_AND_COMPLETED_SOURCE_WITNESS'and witness['scope']==SCOPE and witness['actual_units']==31 and witness['actual_tools']==32 and witness['whole_link_requests_reconstructed']==1,'complete original C witness')
 need(not witness['paired_qualification_granted']and not witness['public_entry_qualification_granted']and not witness['old_physical_qualification_transferred']and not witness['original35_qualified'],'original C qualification boundary')
 for path,want in witness['inputs'].items():original(path,want)
 source_root=Path(binding['source_root']);build_root=Path(binding['build_root']);source_raw=original(source_root/'source-report.json',binding['source_report']);source=json.loads(source_raw);build_raw=original(build_root/'report.json',binding['first_build']);build=json.loads(build_raw);request_raw=original(build_root/'request.json',binding['build_request']);request=json.loads(request_raw)
 need(source['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'and source['schema']=='heptatorch.f64-native-strided-view.source.v1'and source['full_functions']==3949 and source['projected_functions']==3745 and source['external_calls']==32334,'whole actual C source proof')
 need(source['source']==build['source']==request['source']==binding['projected']and source['full_source']==build['full_source']==binding['source']and build['native']==binding['image'],'all actual C source/image joins')
 need(build['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and build['units']==31 and build['tool_processes']==len(build['processes'])==32 and not build['object_reuse']and build['all_inputs_unchanged'],'complete single cold')
 for report in(source,build):
  for path,want in report['inputs'].items():original(path,want)
 m=json.loads(original(build_root/'manifest.json',request['manifest']));need(len(m['units'])==31,'all31 source modules');objects=[]
 for unit,t in zip(m['units'],build['processes'][:-1]):
  need(unit['name']==t['name']and unit['sha256']==t['input']['sha256'],'complete module/tool join');original(t['input_path'],t['input']);objects.append(original(build_root/'objects'/(t['name']+'.o'),t['stdout']))
 for t in build['processes']:
  need(t['exit_code']==0 and not t['timed_out']and t['stdout_eof']and t['stderr_eof']and t['process_stopped']and 0<=t['elapsed_seconds']<=120,'all32 original actual terminals');need(not original(build_root/'processes'/t['name']/'stderr',t['stderr']),'all32 original empty stderr streams');original(build_root/'processes'/t['name']/'request.json')
 link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects);need(original(build_root/'link.request.bin',build['processes'][-1]['input'])==link,'one full original link reconstructed');need(pin(original(binding['image_path'],binding['image']))==build['processes'][-1]['stdout'],'whole actual C image')
 terminal=json.loads(read(F/'actual-phase-receipts.json'));need(terminal['status']=='PASS_C_SINGLE_COLD_ORIGINAL84_AND_RESHAPE36'and terminal['scope']==SCOPE and terminal['original_phase_timeout_seconds']==1200 and terminal['additional_outer_timeout_seconds']is None,'whole original actual result')
 need([r['name']for r in terminal['receipts']]==['preparation','source','native84','compare84','native36','compare36'],'all original executed phases')
 for phase in terminal['receipts']:
  directory=F/(phase['name']+'-control');r=phase['receipt'];need(json.loads(read(directory/'runner.json'))==json.loads(read(directory/'terminal.json'))==r,'complete original control receipt equality')
  need(r['started']and r['exit_code']==0 and r['stdout_EOF']and r['stderr_EOF']and r['stderr_bytes']==0 and r['timeout_seconds']==1200 and 0<=r['elapsed_seconds']<=1200 and not r['forced_cleanup']and not r['cleanup_errors']and not r['running_descendants_after_cleanup']and not r['terminated_process_groups'],'whole natural original phase completion')
  q=json.loads(read(directory/'request.json'));need(q['timeout_seconds']==1200 and q['supervisor']==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'),'original supervisor and limit')
  for stream in('stdout','stderr'):read(directory/('runner.'+stream),dict(bytes=r[stream+'_bytes'],sha256=r[stream+'_sha256']))
 source_actual=json.loads(read(F/'source-actual-v1/report.json'));need(source_actual['status']=='PASS_ORIGINAL_SOURCE_GATES_AND_SINGLE_COLD_WITNESS_ONLY'and source_actual['current_witness']==witness and source_actual['legacy_source_gate']['source_files']==78 and source_actual['legacy_source_gate']['complete_original3838_source_gate']['source_files']==38 and source_actual['legacy_source_gate']['all_original14_limits_preserved'],'whole actual original78/38 source gates')
 results={}
 for kind,short,n,frames,snapshots,fields,controls_count in [('ad84','84',84,3198,504,7056,18),('reshape36','36',36,942,179,2240,21)]:
  target=a.output/'independent-pure'/kind;target.mkdir(parents=True,exist_ok=False);folder=package/('comparison'+short);observer=package/('observer'+short);C=load_module('C_recovered_original_strict_'+kind,folder/'compare.py',read);C.source();sys.addaudithook(C.audit)
  RR=C.module(folder/'reference_recover.py','C_recovered_original_reference_'+kind);refrow=binding['references'][kind];reference_archive=originals[refrow['path']]['path'];original(refrow['path'],refrow);refproof=RR.recover(reference_archive,target/'reference-originals');refname='leaf-view-ad-report.json'if n==84 else'reshape113-report.json';refraw=read(target/'reference-originals/actual-provenance'/refname,C.REFERENCE)
  native=F/('native'+short+'-v1');araw=read(native/'report.json');need(read(native/'observation/report.json')==araw,'whole closed original observation report');observed=json.loads(araw);need(observed['scope']==SCOPE and observed['native_executed']and not observed['Torch_executed']and not observed['paired_qualification_granted']and not observed['public_entry_qualification_granted'],'whole original single cold observations')
  before=read(native/'single-cold-before.json',observed['single_cold_before']);after=read(native/'single-cold-after.json',observed['single_cold_after']);need(before==after==witness_raw,'whole current C witness before and after')
  RP=C.module(folder/'raw_replay.py','C_recovered_original_raw_replay_'+kind);RP.run(observer,native/'observation',target/'raw-replay',pin(araw));rr=read(target/'raw-replay/report.json');replay=json.loads(rr);need(replay['cases']==n and replay['frames']==frames and replay['snapshots']==snapshots and not replay['native_executed']and not replay['Torch_executed'],'all original frames independently replayed')
  cases=json.loads(read(folder/'cases.json'))['cases'];strict=C.compare(observed,json.loads(refraw),cases,binding['image']);controls=C.negative_controls(observed,json.loads(refraw),cases,binding['image']);need(strict['passed']==n and strict['failed']==0 and strict['difference_count']==0 and strict['expected_snapshots']==snapshots and strict['fields']==fields and len(controls)==controls_count,'all original comparisons and controls')
  stored=json.loads(read(F/('compare'+short+'-v1/original-strict-result.json')));need(all(stored[k]==v for k,v in strict.items())and controls==stored['negative_controls'],'complete original numeric result and controls reproduced');need(not C.EVENTS and AUDIT==dict(process_attempts=0,Torch_import_attempts=0,network_attempts=0),'no native/Torch/network execution');C.source()
  actual_summary=json.loads(read(F/('compare'+short+'-v1/report.json')));need(actual_summary==terminal['results'][short]and actual_summary['status']=='PASS_SINGLE_COLD_ORIGINAL_NUMERICAL_FUNCTIONS'and actual_summary['cases']==n and actual_summary['failed']==actual_summary['differences']==0,'whole actual summary joins')
  save(target/'strict-result.json',enc(strict));save(target/'negative-controls.json',enc(controls));save(target/'reference-admission.json',enc(refproof));result=dict(status='PASS_INDEPENDENT_RESTORED_ORIGINAL_PURE_FUNCTIONS',cases=n,passed=n,failed=0,differences=0,frames=frames,snapshots=snapshots,fields=fields,negative_controls=controls_count,actual=pin(araw),reference=C.REFERENCE,image=binding['image'],raw_replay=pin(rr),strict_result=pin(enc(strict)),negative_control_result=pin(enc(controls)),original_reader_functions_unchanged=True,original_paired_admission_main_not_executed=True,scope=SCOPE,paired_qualification_granted=False,public_entry_qualification_granted=False,native_executed=False,Torch_executed=False)
  save(a.reports/(kind+'-report.json'),enc(result));results[kind]=result;print(json.dumps(result,sort_keys=True),flush=True)
 for path,row in list(restored.items()):read(path,row)
 need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0,network_attempts=0),'complete pure recovery audit')
 ledger=dict(schema='f64strided3949.complete-journal-independent-ledger.v1',journal=dict(bytes=journal_before.st_size,sha256=digest.hexdigest()),records=records,originals={k:dict(v,path=str(v['path']))for k,v in sorted(originals.items())},restored=restored)
 save(a.reports/'restored-ledger.json',enc(ledger));save(a.reports/'original-terminal.json',enc(done));report=dict(schema='f64strided3949.original84-36.independent-recovery.v1',status='PASS_COMPLETE_C_ORIGINAL84_RESHAPE36_RECOVERY_AND_PURE_REPLAY',scope=SCOPE,journal=ledger['journal'],records=len(records),data_files=len(data),historical_input_records=555,historical_input_blobs=304,historical_input_logical_bytes=162089319,all_recorded_input_bytes_and_modes_restored=True,current_physical_qualification_transferred=False,historical_physical_records_reused_as_new_identity=False,original_current_tools=32,original_current_units=31,whole_original_link_requests_reconstructed=1,source_gate=gate,source_check_reference_IO_inverse=relocation,results=results,audit=AUDIT,native_executed=False,Torch_executed=False,network_used=False,paired_qualification_granted=False,public_entry_qualification_granted=False,original35_qualified=False,production_qualification_granted=False,full_pytorch_rewrite_complete=False,files={n:pin((a.reports/n).read_bytes())for n in('source.executed.py','restored-ledger.json','original-terminal.json','source-reference-IO-inverse.json','ad84-report.json','reshape36-report.json')})
 save(a.reports/'report.json',enc(report));summary={k:report[k]for k in('status','journal','records','data_files','historical_input_records','historical_input_blobs','results','audit','scope')};summary['report']=pin(enc(report));save(a.reports/'summary.json',enc(summary));print(json.dumps(summary,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
