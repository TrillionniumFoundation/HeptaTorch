"""Replay the fixed66 metadata contract using complete records and a pinned HIA dependency."""
import argparse,base64,hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile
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
def git_oid(kind,b):return hashlib.sha1(kind.encode()+b' '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--base',type=Path);a=p.parse_args()
 package=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);stable={}
 def read(p):
  before=physical(p);b=p.read_bytes();assert physical(p)==before
  row={**pin(b),'physical':before};assert str(p)not in stable or stable[str(p)]==row;stable[str(p)]=row;return b
 def check_public(root):
  j=json.loads(read(root/'manifest.json'))
  for row in j['files']:
   f=root/safe(row['path']);assert pin(read(f))=={k:row[k]for k in('bytes','sha256')};assert f.stat().st_mode&0o777==row['mode']
  return j
 def decode_archive(root,idx):
  parts=[]
  for row in idx['parts']:
   b=read(root/safe(row['path']));assert pin(b)==row['encoded']and b.endswith(b'\n')
   z=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(z)+b'\n'==b and pin(z)==row['decoded'];parts.append(z)
  z=b''.join(parts);assert pin(z)==idx['archive'];d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);plain=d.decompress(z)
  assert d.eof and not d.unused_data and d.check==lzma.CHECK_CRC64 and pin(plain)==idx['tar'];return z,plain
 public=check_public(package);dep=json.loads(read(package/'base-reference.json'));base=a.base.resolve()if a.base else package.parent/dep['sibling_directory']
 assert base.resolve()!=package
 base_public=check_public(base);tree={}
 for row in dep['files']:
  b=read(base/safe(row['path']));assert pin(b)=={k:row[k]for k in('bytes','sha256')};assert git_oid('blob',b)==row['git_blob']
  assert (base/row['path']).stat().st_mode&0o777==int(row['mode'],8)&0o777
  node=tree;bits=row['path'].split('/')
  for name in bits[:-1]:node=node.setdefault(name,{})
  assert bits[-1]not in node;node[bits[-1]]={'mode':row['mode'],'sha':row['git_blob']}
 def tree_hash(node):
  rows=[]
  for name,item in node.items():
   mode=item['mode']if'sha'in item else'40000';sha=item['sha']if'sha'in item else tree_hash(item);key=name+('/'if mode=='40000'else'')
   rows.append((key,mode.encode()+b' '+name.encode()+b'\0'+bytes.fromhex(sha)))
  return git_oid('tree',b''.join(b for _,b in sorted(rows)))
 assert len(dep['files'])==len(base_public['files'])+1==126 and tree_hash(tree)==dep['tree']=='98d4c81ce918810bfc5a402e84ab1b360100f499'
 base_idx=json.loads(read(base/'archive-index.json'));base_z,base_plain=decode_archive(base,base_idx)
 assert base_idx['archive']==dep['archive'];external={}
 with tarfile.open(fileobj=io.BytesIO(base_plain),mode='r:')as t:
  mr=t.extractfile('manifest.json').read();assert pin(mr)==base_idx['manifest'];bm=json.loads(mr)
  for row in dep['products']:
   br=next(x for x in bm['files']if x['path']==row['base_logical_path']);assert all(br[k]==row[k]for k in('bytes','sha256','mode'))
   b=t.extractfile('blobs/'+row['sha256']).read();assert pin(b)=={k:row[k]for k in('bytes','sha256')};external[row['sha256']]=b
 assert len(external)==3
 idx=json.loads(read(package/'archive-index.json'));z,plain=decode_archive(package,idx);write(out/'complete-originals.tar.xz',z)
 root=out/'originals';root.mkdir();restored=[];groups={}
 with tarfile.open(fileobj=io.BytesIO(plain),mode='r:')as t:
  members=t.getmembers();assert all(m.isfile()and m.mode==0o644 for m in members);by={m.name:m for m in members};assert len(by)==len(members)
  mr=t.extractfile('manifest.json').read();assert pin(mr)==idx['manifest'];m=json.loads(mr)
  assert len(m['files'])==m['logical_files']==idx['logical_files']and sum(r['bytes']for r in m['files'])==m['logical_bytes']==idx['logical_bytes']
  names=set()
  for row in m['files']:
   safe(row['path']);assert row['path']not in names;names.add(row['path']);groups.setdefault(row['sha256'],[]).append(row)
  assert len(groups)==idx['unique_blobs']and set(external)==set(idx['external_blobs'])
  assert set(by)=={'manifest.json'}|{'blobs/'+h for h in groups if h not in external}
  for h,rows in groups.items():
   b=external[h]if h in external else t.extractfile('blobs/'+h).read();assert pin(b)=={'bytes':rows[0]['bytes'],'sha256':h}
   for row in rows:
    assert row['bytes']==len(b);f=root/row['path'];write(f,b,row['mode']);assert read(f)==b and f.stat().st_mode&0o777==row['mode']
    restored.append({'path':row['path'],'mode':row['mode'],**pin(b),'new_physical':physical(f)})
 assert sum(rows[0]['bytes']for rows in groups.values())==idx['unique_bytes']
 write(out/'original-manifest.json',mr);write(out/'restoration.json',enc({'files':len(restored),'bytes':idx['logical_bytes'],'rows':restored}))
 code=root/'code';source=code/'source';reference=root/'reference';fixture=code/'plans/frozen-plan.json';plan=json.loads(read(fixture))
 assert pin(read(fixture))=={'bytes':21862,'sha256':'2c4aa9cbe248cd5b3bd32947923f6dfc12c4e6b7a2b34386c645cd7357b43f6a'}
 assert len(plan['cases'])==len({r['id']for r in plan['cases']})==66 and read(fixture)==read(source/'frozen-plan.json')
 for name in('observer.py','oracle.py','record_process_v1.py','frozen-plan.json'):assert read(source/name)==read(reference/'source'/name)
 frozen=json.loads(read(code/'frozen-inputs.json'));assert frozen['status']=='FROZEN_BEFORE_ANY_NATIVE_OR_REFERENCE_CAPTURE'
 for row in frozen['files']:assert pin(read(code/safe(row['path'])))=={k:row[k]for k in('bytes','sha256')}
 terminal=json.loads(read(code/'reference-v1/terminal.json'))
 assert terminal['state']=='succeeded'and terminal['exit_code']==0 and not terminal['timed_out']
 assert terminal['output_complete']and terminal['output_durable']and terminal['terminal_publication_confirmed']and terminal['stdout_eof']and terminal['stderr_eof']
 assert read(code/'reference-v1/stdout.bin')==bytes.fromhex(terminal['stdout_hex'])and read(code/'reference-v1/stderr.bin')==bytes.fromhex(terminal['stderr_hex'])==b''
 ref_stdout=json.loads(read(code/'reference-v1/stdout.bin'));assert ref_stdout['oracle_lock_released']and ref_stdout['archive_full_readback']and ref_stdout['original_files']==78
 assert pin(read(code/'reference-v1/complete-originals.tar.xz'))=={k:ref_stdout['archive'][k]for k in('bytes','sha256')}
 assert json.loads(read(reference/'actual-v1/report.json'))==ref_stdout['report']and ref_stdout['report']['cases']==ref_stdout['report']['operation_returned']==66 and not ref_stdout['report']['body_failure_cases']
 assert read(reference/'actual-v1/inputs-before.json')==read(reference/'actual-v1/inputs-after.json')
 assert json.loads(read(reference/'actual-v1/environment-after.json'))==json.loads(read(reference/'actual-v1/environment.json'))['input_pins']
 baseline=json.loads(read(code/'baseline-profile.json'))
 for k,n in [('runtime','runtime.hepta'),('image','heptatorch'),('build','build.json')]:assert pin(read(root/'products'/n))=={a:baseline['products'][k][a]for a in('bytes','sha256')}
 for label,expected in [('materialize',0),('baseline-native',0),('candidate-native',0),('baseline-wire',0),('candidate-wire',0),('baseline-compare',1),('candidate-compare',0)]:
  d=root/'controls'/label;t=json.loads(read(d/'terminal.json'));assert t['exit_code']==expected and t['stdout_eof']and t['stderr_eof']and not t['timed_out']and t['process_stopped']
  for n in('stdout','stderr'):assert pin(read(d/(n+'.bin')))==t[n]
  assert not read(d/'stderr.bin')
 children=[]
 def child(label,argv,expected):
  control=out/'controls'/label;wrapper=[sys.executable,'-I','-S','-B',str(source/'record_process_v1.py'),'--output',str(control),'--timeout','120','--',*map(str,argv)]
  q=subprocess.run(wrapper,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=140);write(out/'controllers'/(label+'.stdout.bin'),q.stdout);write(out/'controllers'/(label+'.stderr.bin'),q.stderr)
  assert q.returncode==expected and not q.stderr;t=json.loads((control/'terminal.json').read_bytes())
  assert t['exit_code']==expected and t['stdout_eof']and t['stderr_eof']and not t['timed_out']
  for n in('stdout','stderr'):assert pin((control/(n+'.bin')).read_bytes())=={'bytes':t[n+'_bytes'],'sha256':t[n+'_sha256']}
  assert t['stderr_bytes']==0;children.append({'label':label,'argv':list(map(str,argv)),'terminal':t})
 M=out/'materialization'
 for name in baseline['modules']:write(M/'baseline/heptatorch'/name,read(code/'baseline/heptatorch'/name))
 write(M/'baseline-profile.json',read(code/'baseline-profile.json'))
 for name in('materialize.py','Tensor-metadata.py','functional-metadata.py','exports.py'):write(M/'source'/name,read(source/name))
 child('materialize',[sys.executable,'-I','-S','-B',M/'source/materialize.py'],0);assert(M/'delta/report.json').read_bytes()==read(code/'delta/report.json')
 for name in baseline['modules']:assert(M/'candidate-v1/heptatorch'/name).read_bytes()==read(code/'candidate-v1/heptatorch'/name)
 summaries={};adaptations=[]
 for label,profile_name,binddir,passes,frames,comparison_dir in [('baseline','baseline-profile.json','baseline',0,1732,'baseline-comparison-v1'),('candidate-v1','candidate-profile.json','candidate-v1',66,2420,'candidate-comparison-v1')]:
  old=json.loads(read(code/profile_name));fresh=json.loads(read(code/profile_name));fresh['bindings']=str(code/binddir/'heptatorch')
  for k,prod in fresh['products'].items():prod['path']=str(root/'products'/Path(prod['path']).name)
  inverse=json.loads(enc(fresh));inverse['bindings']=old['bindings']
  for k in inverse['products']:inverse['products'][k]['path']=old['products'][k]['path']
  assert inverse==old;pf=out/'profiles'/(label+'.json');write(pf,enc(fresh));native=root/'native'/label;wire=out/'wire'/label
  child(label+'-wire',[sys.executable,'-I','-S','-B',source/'run.py','--profile',pf,'--plan',fixture,'--observer',source/'observer.py','--output',wire,'--replay',native],0)
  wr=json.loads((wire/'report.json').read_bytes());assert wr['cases']==wr['sessions']==66 and wr['frames']==frames and wr['all_sessions_clean']and not wr['body_failure_cases']
  assert not wr['native_executed']and not wr['Torch_executed']and wr['all_inputs_unchanged']and(wire/'case-results.json').read_bytes()==read(native/'case-results.json')
  comparison=out/'comparisons'/label;child(label+'-compare',[sys.executable,'-I','-S','-B',source/'compare.py','--reference',reference/'actual-v1','--native',wire,'--plan',fixture,'--output',comparison],0 if passes==66 else 1)
  for name in('report.json','case-comparisons.json'):assert(comparison/name).read_bytes()==read(code/comparison_dir/name)
  cr=json.loads((comparison/'report.json').read_bytes());assert cr['cases']==66 and cr['passed']==passes
  summaries[label]={'passed':passes,'cases':66,'frames':frames,'compared_fields':cr['compared_fields'],'comparison_byte_identical':True}
  adaptations.append({'profile':label,'path_only_inverse':True,'before':pin(read(code/profile_name)),'after':pin(enc(fresh))})
 for name,before in list(stable.items()):read(Path(name));assert stable[name]==before
 write(out/'inputs-after.json',enc(stable));write(out/'children.json',enc(children));write(out/'profile-inverses.json',enc(adaptations))
 report={'status':'PASS_COMPLETE_METADATA66_SOURCE_RECORDS_AND_DEPENDENCY','public_files':len(public['files'])+1,'base_public_files':126,'base_tree':dep['tree'],'external_products':3,
 'restored_files':idx['logical_files'],'restored_bytes':idx['logical_bytes'],'fixed_reference_cases':66,'reference_executed_once':True,'native_sessions_replayed':132,'native_frames_replayed':4152,'populations':summaries,
 'original_failed_baseline_retained':True,'frozen_inputs_and_comparison_unchanged':True,'whole_source_byte_AST_and_profile_path_inverses':True,'all_original_bytes_modes_verified':True,'all_inputs_physically_unchanged':True,
 'new_native_execution':False,'new_Torch_execution':False,'new_compiler_execution':False,'HIA_runtime_limits_default_changed':False,'source33':False,'original35':False,'full_PyTorch_complete':False}
 write(out/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()

