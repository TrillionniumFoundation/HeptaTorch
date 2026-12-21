"""Restore complete unary-default API records and reproduce all three populations."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,time,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def safe(n):
 q=PurePosixPath(n);assert str(q)==n and not q.is_absolute()and '..'not in q.parts
 return n
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 package=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 stable={}
 def read(p):
  before=physical(p);b=p.read_bytes();assert physical(p)==before
  row={**pin(b),'physical':before};assert str(p)not in stable or stable[str(p)]==row
  stable[str(p)]=row;return b
 public=json.loads(read(package/'manifest.json'))
 for row in public['files']:
  f=package/safe(row['path']);assert pin(read(f))=={k:row[k]for k in('bytes','sha256')}
  assert f.stat().st_mode&0o777==row['mode']
 idx=json.loads(read(package/'archive-index.json'));parts=[]
 for row in idx['parts']:
  b=read(package/safe(row['path']));assert pin(b)==row['encoded']and b.endswith(b'\n')
  q=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(q)+b'\n'==b and pin(q)==row['decoded'];parts.append(q)
 z=b''.join(parts);assert pin(z)==idx['archive'];write(out/'complete-originals.tar.xz',z)
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);plain=decoder.decompress(z)
 assert decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64
 assert pin(plain)==idx['tar']
 root=out/'originals';root.mkdir();restored=[];groups={}
 with tarfile.open(fileobj=io.BytesIO(plain),mode='r:')as t:
  members=t.getmembers();assert all(m.isfile()and m.mode==0o644 for m in members)
  by={m.name:m for m in members};assert len(by)==len(members)
  mr=t.extractfile('manifest.json').read();assert pin(mr)==idx['manifest'];m=json.loads(mr)
  assert len(m['files'])==m['logical_files']==idx['logical_files']
  assert sum(r['bytes']for r in m['files'])==m['logical_bytes']==idx['logical_bytes']
  names=set()
  for row in m['files']:
   safe(row['path']);assert row['path']not in names;names.add(row['path']);groups.setdefault(row['sha256'],[]).append(row)
  assert len(groups)==idx['unique_blobs']and set(by)=={'manifest.json'}|{'blobs/'+h for h in groups}
  for h,rows in groups.items():
   b=t.extractfile('blobs/'+h).read();assert pin(b)=={'bytes':rows[0]['bytes'],'sha256':h}
   for row in rows:
    assert row['bytes']==len(b);f=root/row['path'];write(f,b,row['mode'])
    assert read(f)==b and f.stat().st_mode&0o777==row['mode']
    restored.append({'path':row['path'],'mode':row['mode'],**pin(b),'new_physical':physical(f)})
 assert sum(rows[0]['bytes']for rows in groups.values())==idx['unique_bytes']
 write(out/'original-manifest.json',mr);write(out/'restoration.json',enc({'files':len(restored),'bytes':idx['logical_bytes'],'rows':restored}))
 code=root/'code';source=code/'source';reference=root/'reference'
 fixture=code/'plans/frozen-plan.json';plan=json.loads(read(fixture))
 assert pin(read(fixture))=={'bytes':23535,'sha256':'639ecab8b1d6260b59ae00fc4a55a662df1a27359bcd9b214363a63048468827'}
 assert len(plan['cases'])==len({r['id']for r in plan['cases']})==90
 assert read(fixture)==read(source/'frozen-plan.json')
 for name in('observer.py','oracle.py','record_process_v1.py','frozen-plan.json'):
  assert read(source/name)==read(reference/'source'/name)
 frozen=json.loads(read(code/'frozen-inputs.json'))
 assert frozen['status']=='FROZEN_BEFORE_ANY_NATIVE_OR_REFERENCE_CAPTURE'
 for row in frozen['files']:
  assert pin(read(code/safe(row['path'])))=={k:row[k]for k in('bytes','sha256')}
 ref_terminal=json.loads(read(code/'reference-v1/terminal.json'))
 assert ref_terminal['state']=='succeeded'and ref_terminal['exit_code']==0 and not ref_terminal['timed_out']
 assert ref_terminal['output_complete']and ref_terminal['output_durable']and ref_terminal['terminal_publication_confirmed']
 assert ref_terminal['stdout_eof']and ref_terminal['stderr_eof']
 assert read(code/'reference-v1/stdout.bin')==bytes.fromhex(ref_terminal['stdout_hex'])
 assert read(code/'reference-v1/stderr.bin')==bytes.fromhex(ref_terminal['stderr_hex'])==b''
 ref_stdout=json.loads(read(code/'reference-v1/stdout.bin'))
 assert ref_stdout['oracle_lock_released']and ref_stdout['archive_full_readback']and ref_stdout['original_files']==102
 assert pin(read(code/'reference-v1/complete-originals.tar.xz'))=={k:ref_stdout['archive'][k]for k in('bytes','sha256')}
 assert json.loads(read(reference/'actual-v1/report.json'))==ref_stdout['report']
 assert ref_stdout['report']['cases']==ref_stdout['report']['operation_returned']==90 and not ref_stdout['report']['body_failure_cases']
 assert read(reference/'actual-v1/inputs-before.json')==read(reference/'actual-v1/inputs-after.json')
 assert json.loads(read(reference/'actual-v1/environment-after.json'))==json.loads(read(reference/'actual-v1/environment.json'))['input_pins']
 correction=json.loads(read(code/'source-v2/routing-correction.json'))
 assert correction['incorrect_initial_wire_operation']==18 and correction['correct_absolute_value_wire_operation']==26
 assert read(code/'source-v2/Tensor-unary.py')==read(source/'Tensor-unary.py').replace(b'return self._unary(18)',b'return self._unary(26)',1)
 for k,n in [('runtime','runtime.hepta'),('image','heptatorch'),('build','build.json')]:
  profile=json.loads(read(code/'baseline-profile.json'));assert pin(read(root/'products'/n))=={a:profile['products'][k][a]for a in('bytes','sha256')}
 controls={}
 def terminal(label,expected):
  d=root/'controls'/label;t=json.loads(read(d/'terminal.json'))
  assert t['exit_code']==expected and t['stdout_eof']and t['stderr_eof']and not t['timed_out']and t['process_stopped']
  for n in('stdout','stderr'):assert pin(read(d/(n+'.bin')))==t[n]
  if label!='prepare-v1':assert not read(d/'stderr.bin')
  controls[label]=t;return t
 terminal('prepare-v1',1)
 for label in('materialize-v1','materialize-v2','baseline-native','candidate-v1-native','candidate-v2-native','baseline-wire','candidate-v1-wire','candidate-v2-wire'):terminal(label,0)
 for label,code_ in [('baseline-compare',1),('candidate-v1-compare',1),('candidate-v2-compare',0)]:terminal(label,code_)
 children=[]
 def child(label,argv,expected):
  control=out/'controls'/label
  wrapper=[sys.executable,'-I','-S','-B',str(source/'record_process_v1.py'),'--output',str(control),'--timeout','120','--',*map(str,argv)]
  q=subprocess.run(wrapper,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=140)
  write(out/'controllers'/(label+'.stdout.bin'),q.stdout);write(out/'controllers'/(label+'.stderr.bin'),q.stderr)
  assert q.returncode==expected and not q.stderr
  t=json.loads((control/'terminal.json').read_bytes())
  assert t['exit_code']==expected and t['stdout_eof']and t['stderr_eof']and not t['timed_out']
  for n in('stdout','stderr'):assert pin((control/(n+'.bin')).read_bytes())=={'bytes':t[n+'_bytes'],'sha256':t[n+'_sha256']}
  assert t['stderr_bytes']==0;children.append({'label':label,'argv':list(map(str,argv)),'terminal':t})
 M=out/'materialization';baseline=json.loads(read(code/'baseline-profile.json'))
 for name in baseline['modules']:write(M/'baseline/heptatorch'/name,read(code/'baseline/heptatorch'/name))
 write(M/'baseline-profile.json',read(code/'baseline-profile.json'))
 for name in('materialize.py','Tensor-unary.py','functional-unary.py','exports.py'):write(M/'source'/name,read(source/name))
 for name in('materialize.py','Tensor-unary.py'):write(M/'source-v2'/name,read(code/'source-v2'/name))
 for label,path,variant,delta in [('materialize-v1',M/'source/materialize.py','candidate-v1','delta'),('materialize-v2',M/'source-v2/materialize.py','candidate-v2','delta-v2')]:
  child(label,[sys.executable,'-I','-S','-B',path],0)
  assert (M/delta/'report.json').read_bytes()==read(code/delta/'report.json')
  for name in baseline['modules']:assert(M/variant/'heptatorch'/name).read_bytes()==read(code/variant/'heptatorch'/name)
 summaries={};adaptations=[];frames_total=0
 variants=[('baseline','baseline-profile.json','baseline',0,1440,'baseline-comparison-v1'),
           ('candidate-v1','candidate-profile.json','candidate-v1',70,4230,'candidate-comparison-v1'),
           ('candidate-v2','candidate-v2-profile.json','candidate-v2',90,4230,'candidate-comparison-v2')]
 for label,profile_name,binddir,passes,frames,comparison_dir in variants:
  old=json.loads(read(code/profile_name));fresh=json.loads(read(code/profile_name))
  fresh['bindings']=str(code/binddir/'heptatorch')
  for k,prod in fresh['products'].items():prod['path']=str(root/'products'/Path(prod['path']).name)
  inverse=json.loads(enc(fresh));inverse['bindings']=old['bindings']
  for k in inverse['products']:inverse['products'][k]['path']=old['products'][k]['path']
  assert inverse==old;pf=out/'profiles'/(label+'.json');write(pf,enc(fresh))
  native=root/'native'/label;wire=out/'wire'/label
  child(label+'-wire',[sys.executable,'-I','-S','-B',source/'run.py','--profile',pf,'--plan',fixture,'--observer',source/'observer.py','--output',wire,'--replay',native],0)
  wr=json.loads((wire/'report.json').read_bytes())
  assert wr['cases']==wr['sessions']==90 and wr['frames']==frames and wr['all_sessions_clean']
  assert not wr['native_executed']and not wr['Torch_executed']and wr['all_inputs_unchanged']
  assert(wire/'case-results.json').read_bytes()==read(native/'case-results.json')
  comparison=out/'comparisons'/label
  child(label+'-compare',[sys.executable,'-I','-S','-B',source/'compare.py','--reference',reference/'actual-v1','--native',wire,'--plan',fixture,'--output',comparison],0 if passes==90 else 1)
  for name in('report.json','case-comparisons.json'):assert(comparison/name).read_bytes()==read(code/comparison_dir/name)
  cr=json.loads((comparison/'report.json').read_bytes());assert cr['cases']==90 and cr['passed']==passes
  summaries[label]={'passed':passes,'cases':90,'frames':frames,'compared_fields':cr['compared_fields'],'comparison_byte_identical':True}
  frames_total+=frames;adaptations.append({'profile':label,'path_only_inverse':True,'before':pin(read(code/profile_name)),'after':pin(enc(fresh))})
 for name,before in list(stable.items()):read(Path(name));assert stable[name]==before
 write(out/'inputs-after.json',enc(stable));write(out/'children.json',enc(children));write(out/'profile-inverses.json',enc(adaptations))
 report={'status':'PASS_COMPLETE_SOURCE_AND_ALL_UNARY90_HISTORIES','public_files':len(public['files'])+1,
  'restored_files':idx['logical_files'],'restored_bytes':idx['logical_bytes'],'fixed_reference_cases':90,'reference_executed_once':True,
  'native_sessions_replayed':270,'native_frames_replayed':frames_total,'populations':summaries,
  'both_old_failed_populations_retained':True,'case_observer_reference_and_comparison_unchanged':True,
  'whole_source_byte_AST_and_profile_path_inverses':True,'all_original_bytes_modes_verified':True,'all_inputs_physically_unchanged':True,
  'new_native_execution':False,'new_Torch_execution':False,'new_compiler_execution':False,
  'HIA_runtime_limits_default_changed':False,'source33':False,'original35':False,'full_PyTorch_complete':False}
 write(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

