#!/usr/bin/env python3
"""Unchanged raw220 readers; bounded archive-path adapter only."""
from pathlib import Path
import contextlib,hashlib,json,sys,types
BASE=Path('/tmp/heptatorch_runtime_raw220_compact_v1').resolve(strict=True)
RESTORED=BASE/'original-regular';OUT=Path('/dev/shm/heptatorch_runtime_raw220_reader_replay_v1')
OLD_REPO=Path('/home/runner/work/HeptaTorch/HeptaTorch')
OLD_TEMP=Path('/home/runner/work/_temp')
OLD_REFERENCE=OLD_TEMP/'typed-saved-original220-reference-ci/saved-reference'
OLD_SUMMARY=OLD_TEMP/'typed-saved-original220-reference-ci/reference-summary/report.json'
READER_REL='tools/ci/typed_saved_original220_reference_v1/reader'
PINS={'reader_support.py':(2671,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191'),
'reference_records.py':(25837,'8707e6cb9c044b822fe6457f3dc2425fca3162758deecb695d94ea2a3201223e'),
'summarize_reference.py':(3318,'d37af82073a7f87f191bb3b04b6f0aebc9f16add422c94ec04edb96e2a606fa2')}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return {'bytes':len(b),'sha256':sha(b),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def dump(path,value):
 with path.open('x')as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def physical(value):
 p=Path(str(value))
 need(p.is_absolute()and'..'not in p.parts and str(p)==str(value),'canonical original absolute path')
 for old,label in ((OLD_REPO,'workspace'),(OLD_TEMP,'runner-temp')):
  if p==old or old in p.parents:
   dest=RESTORED/label/p.relative_to(old);probe=RESTORED
   for part in dest.relative_to(RESTORED).parts:
    probe=probe/part;need(not probe.is_symlink(),'no archive symlink followed')
   return dest
 raise AssertionError(('outside fixed archive roots',str(p)))
class ArchivePath(type(Path())):
 def resolve(self,strict=False):
  p=physical(self)
  if strict:need(p.exists(),'recovered original path: '+str(self))
  need(p.resolve(strict=strict).is_relative_to(RESTORED),'bounded restored path')
  return self
 def lstat(self):return physical(self).lstat()
 def iterdir(self):
  for p in physical(self).iterdir():yield self/p.name
 def rglob(self,pattern):
  local=physical(self)
  for p in local.rglob(pattern):yield self/p.relative_to(local)
def load_exact(name,filename):
 p=RESTORED/'workspace'/READER_REL/filename;raw=p.read_bytes()
 need((len(raw),sha(raw))==PINS[filename],'frozen whole reader '+filename)
 m=types.ModuleType(name);m.__file__=str(p);m.__package__='';sys.modules[name]=m
 exec(compile(raw,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__)
 return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated replay')
 need(not OUT.exists(),'new independent output');OUT.mkdir()
 support=load_exact('reader_support','reader_support.py')
 records=load_exact('reference_records','reference_records.py')
 # No reader text or predicate is edited. Original receipt path spellings are
 # retained while only filesystem operations read the verified archive bodies.
 records.Path=ArchivePath;records.__file__=str(OLD_REPO/READER_REL/'reference_records.py')
 contexts=[]
 class ArchiveInputs:
  def __init__(self):self.inner=support.Inputs();self.logical={};contexts.append(self)
  def read(self,path,expected=None):
   logical=str(path);local=physical(path);raw=self.inner.read(local,expected)
   row=self.inner.rows[str(local.resolve(strict=True))]
   if logical in self.logical:need(self.logical[logical]==row,'stable logical input')
   self.logical[logical]=row;return raw
  def json(self,path,expected=None):return json.loads(self.read(path,expected))
  def recheck(self):
   old=dict(self.logical);self.inner.recheck()
   for logical,row in old.items():self.read(logical,{'bytes':row['bytes'],'sha256':row['sha256']})
   need(self.logical==old,'all mapped whole inputs physically stable');return dict(self.logical)
 summary=load_exact('raw220_original_summary','summarize_reference.py');summary.Inputs=ArchiveInputs
 argv=[str(OLD_REPO/READER_REL/'summarize_reference.py'),'--reference',str(OLD_REFERENCE),
       '--repository',str(OLD_REPO),'--output',str(OUT/'summary')]
 saved_argv=sys.argv
 try:
  sys.argv=argv
  with (OUT/'original-summary.stdout').open('x')as stdout,(OUT/'original-summary.stderr').open('x')as stderr:
   with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):summary.main()
 finally:sys.argv=saved_argv
 need(len(contexts)==1,'one original Inputs context');fresh=contexts[0]
 before_raw=fresh.read(OLD_SUMMARY);before=json.loads(before_raw)
 after_raw=(OUT/'summary/report.json').read_bytes();after=json.loads(after_raw)
 need(set(before)==set(after),'complete original/current summary schema')
 oldrows=before['complete_inputs'];newrows=after['complete_inputs']
 need(set(oldrows)==set(newrows)and len(oldrows)==32,'all32 original reader inputs')
 comparison={}
 for path,old in oldrows.items():
  new=newrows[path]
  need(set(old)==set(new)=={'bytes','sha256','physical_metadata'},'original input schema')
  identity={k:old[k]for k in ('bytes','sha256')}
  need(identity=={k:new[k]for k in ('bytes','sha256')},('complete original body',path))
  comparison[path]={'identity':identity,'original_physical_metadata':old['physical_metadata'],
   'restored_physical_metadata':new['physical_metadata'],'restored_path':str(physical(path))}
 need({k:v for k,v in before.items()if k!='complete_inputs'}==
      {k:v for k,v in after.items()if k!='complete_inputs'},
      'all original summary values/proof/observations identical')
 lines=fresh.read(OLD_REFERENCE/'reference/observations.jsonl').splitlines(keepends=True)
 observations=[json.loads(line)for line in lines]
 stdout=(OUT/'original-summary.stdout').read_bytes();emitted=[json.loads(s)for s in stdout.splitlines()]
 need(len(emitted)==17,'16 full original UTF8 envelopes plus terminal census')
 for raw,frame,row in zip(lines,emitted,observations):
  need(frame['schema']=='heptatorch.saved-original220.original-line.v1'and frame['case_id']==row['case_id']
   and frame['original_line_utf8'].encode()==raw and frame['bytes']==len(raw)and frame['sha256']==sha(raw),
   'original line unchanged')
 facts=[]
 for row in observations:
  facts.append({'case_id':row['case_id'],'dtype':row['dtype'],'status':row['status'],
   'release_order':row['release_order'],'original_identity':row['original_identity'],
   'timeline':[{k:v for k,v in t.items()if k!='snapshots'}for t in row['timeline']],
   'saved_events':row['saved_events'],'public_accesses':row['public_accesses'],
   'final_tensor_weak_liveness':row['final_tensor_weak_liveness'],'final_storage_expired':row['final_storage_expired']})
 dump(OUT/'complete-identity-lifetime-events.json',facts)
 pairs=sum(len(t['relations'])for r in observations for t in r['timeline'])
 report={'schema':'heptatorch.raw220.compact-original-reader-replay.v1','status':'PASS_COMPLETE_ORIGINAL16_READER',
 'reader_sources':{k:{'bytes':v[0],'sha256':v[1]}for k,v in PINS.items()},
 'original_summary':pin(before_raw),'replayed_summary':pin(after_raw),
 'counts':after['complete_reference_proof']['counts'],'original_reference_proof':after['complete_reference_proof'],
 'whole_summary_equal_except_fresh_physical_metadata':True,'original_input_count':32,
 'whole_input_bodies_equal':True,'input_physical_comparison':comparison,'whole_observations':pin(b''.join(lines)),
 'all_original_lines_preserved':True,'full_raw_identity_lifetime_events':pin((OUT/'complete-identity-lifetime-events.json').read_bytes()),
 'replay_stdout':pin(stdout),'replay_stderr':pin((OUT/'original-summary.stderr').read_bytes()),
 'relationship_pairs':pairs,'relationship_fields':4*pairs,'current_archive_inputs':fresh.recheck(),
 'original_reader_unchanged':True,'adapter_changes_original_record_bytes':False,'historical_inode_recreated':False,
 'private_installed_12567_member_bodies_available':False,'torch_executed':False,'native_executed':False,
 'native_comparison_success':False}
 dump(OUT/'reader-result.json',report)
 print(json.dumps({'status':report['status'],'counts':report['counts'],'original_input_count':32,
 'pairs':pairs,'whole_observations':report['whole_observations'],
 'reader_result':pin((OUT/'reader-result.json').read_bytes())},sort_keys=True))
if __name__=='__main__':main()

