"""Restore every original, validate both remote oracles, and replay all recorded reduction transport."""
import argparse,ast,base64,gzip,hashlib,io,json,os,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def safe(name):
 p=PurePosixPath(name);assert p.parts and not p.is_absolute() and p.as_posix()==name and all(x not in ('','..','.') for x in p.parts)
 return p
def jp(p):return json.loads(p.read_bytes())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
def norm(raw):
 if raw.get('status')=='fulfilled':raw=raw['value']
 assert not raw.get('isError',False)
 return raw['structuredContent'] if raw.get('structuredContent') is not None else json.loads(''.join(x['text'] for x in raw['content'] if x['type']=='text'))
def index_archive(root,index,archive):
 with archive.open('xb') as target:
  offset=0
  for row in index['parts']:
   raw=(root/safe(row['path'])).read_bytes();assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
   decoded=base64.b64decode(raw,validate=False)
   assert base64.b64encode(decoded)+b'\n'==raw and pin(decoded)==row['decoded'] and row.get('decoded_offset',offset)==offset
   target.write(decoded);offset+=len(decoded)
 assert pin(archive.read_bytes())==index['archive']
 digest=hashlib.sha256();size=0
 with gzip.open(archive,'rb') as stream:
  for b in iter(lambda:stream.read(65536),b''):digest.update(b);size+=len(b)
 assert {'bytes':size,'sha256':digest.hexdigest()}==index['tar']
def restore(root,output,index):
 archive=output/'complete-originals.tar.gz';index_archive(root,index,archive)
 restored=output/'originals';restored.mkdir();seen=set()
 with tarfile.open(archive,'r|gz') as tf:
  it=iter(tf);first=next(it);assert first.name=='manifest.json' and first.isreg()
  raw=tf.extractfile(first).read();assert pin(raw)==index['manifest'];manifest=json.loads(raw)
  assert manifest['schema']=='heptatorch.functional-reductions.complete-originals.v1'
  rows={safe(r['path']).as_posix():r for r in manifest['files']};assert len(rows)==len(manifest['files'])
  for member in it:
   assert member.isreg() and member.name.startswith('originals/')
   name=safe(member.name[10:]).as_posix();assert name in rows and name not in seen;row=rows[name]
   raw=tf.extractfile(member).read();assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
   assert member.size==row['bytes'] and member.mode==row['mode']
   p=restored/name;save(p,raw);p.chmod(row['mode'])
   assert p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==row['mode'];seen.add(name)
 assert seen==set(rows) and len(rows)==index['logical_files']==manifest['logical_files']==2911
 assert sum(r['bytes'] for r in rows.values())==index['logical_bytes']==manifest['logical_bytes']==10930677
 save(output/'original-manifest.json',enc(manifest))
 return restored,rows
def nested_remote(R,output):
 D=R/'remote-archive-v1';P=D/'recovered-package';idx=jp(P/'archive-index.json')
 downloaded={}
 base='/var/tmp/HeptaTorch-functional-reductions-remote-records-root-v1/'
 for p in sorted(D.glob('small-readback-*.raw-sdk.json')):
  reply=norm(jp(p));assert reply['truncated'] is False
  for row in reply['files']:
   b=row['text'].encode();assert row['eof'] and pin(b)=={'bytes':row['size'],'sha256':row['sha256']}
   assert row['path'].startswith(base);name=safe(row['path'][len(base):]).as_posix()
   if name in downloaded:assert downloaded[name]==b
   else:downloaded[name]=b
   assert (P/name).read_bytes()==b
 archive=output/'nested-H-originals.tar.gz';index_archive(P,idx,archive)
 assert archive.read_bytes()==(P/'complete-originals.tar.gz').read_bytes()
 assert idx['archive']=={'bytes':462623,'sha256':'acdb936748abe047630529a642aed9d58c868bb1d9adaf5f992f78500493a5ea'}
 seen=set()
 with tarfile.open(archive,'r|gz') as tf:
  it=iter(tf);first=next(it);assert first.isreg() and first.name=='manifest.json'
  raw=tf.extractfile(first).read();assert pin(raw)==idx['manifest'];assert raw==(D/'restored-manifest.json').read_bytes()
  manifest=json.loads(raw);rows={safe(r['path']).as_posix():r for r in manifest['files']};assert len(rows)==len(manifest['files'])==1412
  for member in it:
   assert member.isreg() and member.name.startswith('originals/')
   name=safe(member.name[10:]).as_posix();assert name in rows and name not in seen
   row=rows[name];b=tf.extractfile(member).read();target=D/'restored-originals'/name
   assert pin(b)=={k:row[k] for k in ('bytes','sha256')} and b==target.read_bytes()
   assert member.size==row['bytes'] and member.mode==row['mode']==stat.S_IMODE(target.stat().st_mode)
   seen.add(name)
 assert seen==set(rows) and sum(r['bytes'] for r in rows.values())==idx['logical_bytes']==3800569
 return {'files':len(rows),'logical_bytes':idx['logical_bytes'],'downloaded_package_files':len(downloaded),'archive':idx['archive'],'new_physical_ids_not_old_H_ids':True}
def sdk_terminal(directory,expected):
 start=norm(jp(directory/'start-sdk.json'));s=norm(jp(directory/'status-sdk.json'));streams=norm(jp(directory/'streams-sdk.json'))
 assert s['exit_code']==expected and s['state']==('succeeded' if expected==0 else 'failed')
 assert start['job']['id']==s['job_id']==streams['job_id']
 assert s['output_complete'] and s['output_durable'] and s['terminal_publication_confirmed'] and not s['timed_out']
 for name in ('stdout','stderr'):
  t=streams[name];b=bytes.fromhex(t['bytes_hex'])
  assert t['offset']==0 and t['eof'] and b==t['text'].encode() and len(b)==t['size']==t['next_offset']
  assert s['log_bytes'][name]['seen']==s['log_bytes'][name]['stored']==len(b)
  assert s['log_synced'][name] and not s['log_truncated'][name] and s['log_errors'][name] is None
 return {'directory':directory.name,'job_id':s['job_id'],'exit_code':expected,'full_streams_verified':True}
def source_contract(root,R):
 merge=jp(root/'binding-merge.json');B=root/'bindings/heptatorch';base=root/'source-basis'
 def gitpin(b):return {**pin(b),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
 for row in merge['changes']:
  name=Path(row['path']).name;assert gitpin((base/name).read_bytes())==row['before'] and gitpin((B/name).read_bytes())==row['after']
 fragment=(root/'exports.fragment.py').read_bytes()
 assert gitpin(fragment)==merge['six_function_fragment']
 assert (B/'__init__.py').read_bytes()==(base/'__init__.py').read_bytes()+fragment
 old=jp(R/'base-bindings.json');old_init=next(x for x in old['complete_Git_source_responses'] if x['display_title']=='__init__.py')
 oldraw=base64.b64decode(old_init['content']);assert gitpin(oldraw)==merge['original_shape_initializer']
 tested=R/'work-v3/bindings/python/heptatorch'
 assert (tested/'__init__.py').read_bytes()==oldraw+fragment
 assert (base/'__init__.py').read_bytes().startswith(oldraw)
 for p in tested.glob('*.py'):
  if p.name!='__init__.py':assert p.read_bytes()==(B/p.name).read_bytes()
 assert (B/'_functional_ops.py').read_bytes()==(base/'_functional_ops.py').read_bytes()
 canonical=jp(R/'canonical-frontend-preparation-v1.json');binding_map=canonical.get('binding_changes',canonical.get('binding_derivations',canonical.get('bindings')))
 for name in ('_tensor.py','_functional.py'):
  text=(tested/name).read_text();row=binding_map[name]
  assert pin(text.encode())=={k:row['after'][k] for k in ('bytes','sha256')}
  for change in reversed(row['regions']):
   assert text.count(change['after'])==1;text=text.replace(change['after'],change['before'])
  assert text.encode()==(R/'work/bindings/python/heptatorch'/name).read_bytes()
  if name=='_tensor.py':
   delta=jp(R/'keepdim-transport-delta.json');assert text.count(delta['new_body_segment'])==1
   text=text.replace(delta['new_body_segment'],delta['old_body_segment']);assert text.encode()==(base/name).read_bytes()
 def funcs(b):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
 old_functions=funcs((base/'_functional.py').read_bytes());new_functions=funcs((B/'_functional.py').read_bytes())
 assert all(new_functions[k]==v for k,v in old_functions.items())
 assert set(new_functions)-set(old_functions)=={'sum','mean','cumsum','cumprod','detach','numel'}
 successor=jp(R/'successor-runner-delta.json');text=(R/'run_native_successor_v1.py').read_text()
 for delta in reversed(successor['changes']):
  assert text.count(delta['after'])==1;text=text.replace(delta['after'],delta['before'])
 assert text.encode()==(R/'run_native.py').read_bytes()
 text=(R/'run_native_canonical_v1.py').read_text()
 for delta in reversed(canonical['runner_edits']):
  assert text.count(delta['after'])==1;text=text.replace(delta['after'],delta['before'])
 assert text.encode()==(R/'run_native_successor_v1.py').read_bytes()
 return merge
def run_child(argv,out):
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
 save(out/'stdout.bin',p.stdout);save(out/'stderr.bin',p.stderr)
 terminal={'argv':argv,'exit_code':p.returncode,'stdout_eof':True,'stderr_eof':True,'stdout':pin(p.stdout),'stderr':pin(p.stderr)}
 save(out/'terminal.json',enc(terminal));assert p.returncode==0 and p.stderr==b'',(argv,p.returncode,p.stderr.decode())
 return terminal
def adapt_reader(R,original,output,new_name,replacements):
 source=(R/original).read_text();new=source;edits=[]
 for before,after in replacements:
  assert new.count(before)==1,(original,before);new=new.replace(before,after);edits.append({'before':before,'after':after})
 undo=new
 for change in reversed(edits):
  assert undo.count(change['after'])==1;undo=undo.replace(change['after'],change['before'])
 assert undo==source
 path=output/new_name;save(path,new.encode());save(output/(new_name+'.path-adaptation.json'),enc({'original':pin(source.encode()),'derived':pin(new.encode()),'complete_inverse':True,'changes':edits,'numerical_oracle_or_assertion_changed':False}))
 return path
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 output=a.output.resolve();output.mkdir(parents=True,exist_ok=False);root=Path(__file__).resolve().parent
 index=jp(root/'archive-index.json');assert index['schema']=='heptatorch.functional-reductions.complete-archive.v1'
 R,rows=restore(root,output,index);remote=nested_remote(R,output);merge=source_contract(root,R)
 terminals=[sdk_terminal(R/name,code) for name,code in [('remote-native-v1',1),('remote-native-v2',0),('remote-keepdim-steps-v1',1),('remote-oracle-v1',1),('remote-oracle-v2',0),('remote-archive-v1',0)]]
 for version in (1,2):
  c=R/('candidate-control-v'+str(version));t=jp(c/'terminal.json')
  assert set(t)=={'elapsed_seconds','exit_code','stderr','stderr_EOF','stdout','stdout_EOF'}
  assert t['exit_code']==1 and t['stdout_EOF'] and t['stderr_EOF']
  for name in ('stdout','stderr'):assert pin((c/name).read_bytes())==t[name]
 # Every actual input is linked to its retained exact source bytes, except the explicitly external ELF.
 actuals=[R/'candidate-actual-v1',R/'candidate-actual-v2',R/'remote-archive-v1/restored-originals/native-d200/actual',R/'remote-archive-v1/restored-originals/native-4fac/actual']
 source_rows=0
 for actual in actuals:
  report=jp(actual/'report.json');assert jp(actual/'inputs-before.json')==jp(actual/'inputs-after.json')
  external=0
  for row in jp(actual/'inputs-before.json'):
   expected={k:row[k] for k in ('bytes','sha256')}
   if expected==report['image']:external+=1;continue
   name=Path(row['path']).name
   candidates=[p for p in (actual/'executed-source').rglob(name) if p.is_file()]
   assert len(candidates)==1 and pin(candidates[0].read_bytes())==expected,(actual,name);source_rows+=1
  assert external==1
 old_literal='R=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/functional-reductions-v1")'
 adapted=output/'adapted-readers';adapted.mkdir()
 oracle=adapt_reader(R,'verify_remote_oracle_originals_v1.py',adapted,'oracle.py',[
  (old_literal,'R=Path('+repr(str(R))+')\nOUT=Path('+repr(str(output))+')'),
  ('(R/"remote-oracle-complete-review-v1.json")','(OUT/"oracle-review.json")')])
 oc=output/'oracle-control';oc.mkdir();run_child([sys.executable,'-I','-S','-B',str(oracle)],oc)
 assert (output/'oracle-review.json').read_bytes()==(R/'remote-oracle-complete-review-v1.json').read_bytes()
 comparison_out=output/'comparison'
 comparison=adapt_reader(R,'compare_native_torch_v1.py',adapted,'comparison.py',[
  (old_literal,'R=Path('+repr(str(R))+')'),
  ('OUT=R/"native-torch-comparison-v1";OUT.mkdir(exist_ok=False)','OUT=Path('+repr(str(comparison_out))+');OUT.mkdir(exist_ok=False)')])
 cc=output/'comparison-control';cc.mkdir();run_child([sys.executable,'-I','-S','-B',str(comparison)],cc)
 for name in ('checks.json','mismatches.json','remote-original-readbacks.json'):
  assert (comparison_out/name).read_bytes()==(R/'native-torch-comparison-v1'/name).read_bytes()
 current=jp(comparison_out/'report.json');old=jp(R/'native-torch-comparison-v1/report.json')
 assert {k:v for k,v in current.items() if k!='elapsed_seconds'}=={k:v for k,v in old.items() if k!='elapsed_seconds'}
 assert current['checks']==1418 and current['mismatches']==0
 current_inputs=jp(comparison_out/'complete-input-identities.json');original_inputs=jp(R/'native-torch-comparison-v1/complete-input-identities.json')
 assert len(current_inputs)==len(original_inputs)
 for name,row in current_inputs.items():
  old_name=name.replace(str(R),index['original_root'],1);before=original_inputs[old_name]
  assert {k:row[k] for k in ('bytes','sha256')}=={k:before[k] for k in ('bytes','sha256')}
 rc=output/'replay-control';rc.mkdir()
 run_child([sys.executable,'-I','-S','-B',str(root/'replay_records.py'),'--originals',str(R),'--merged-bindings',str(root/'bindings/heptatorch'),'--output',str(output/'replay')],rc)
 replay=jp(output/'replay/report.json');assert replay['status']=='PASS_COMPLETE_RECORD_REPLAY'
 result={'schema':'heptatorch.functional-reductions.complete-verification.v1','status':'COMPLETE_ORIGINALS_AND_RECORD_REPLAY_PASS',
  'original_files':len(rows),'original_logical_bytes':index['logical_bytes'],'remote_archive':remote,
  'current_native_cases':74,'current_native_probes':18,'current_native_sessions':92,'current_native_frames':1902,
  'torch_cases':74,'torch_probes':18,'comparison_checks':1418,'comparison_mismatches':0,
  'all_actual_source_inputs_rebound_to_whole_bytes':source_rows,'external_executable_records':4,
  'retained_native_failures':[70,70,70],'retained_original_torch_passed_cases':66,
  'raw_transport_sessions':replay['raw_transport_sessions'],'raw_transport_frames':replay['raw_transport_frames'],
  'unchanged_and_merged_bindings_replayed':True,'all_eight_shape_and_nine_basic_exports_preserved':True,
  'all_native_comparator_checks_identical':True,'complete_two_oracle_review_byte_identical':True,
  'authoritative_remote_terminals':terminals,'original_physical_ids_not_reused_for_recovery':True,
  'native_executed':False,'torch_executed':False,'default_promoted':False,'source33_qualified':False,
  'original35_qualified':False,'global_ownership_qualified':False,'complete_installed_distribution_qualified':False,'full_rewrite_complete':False}
 save(output/'report.json',enc(result));print(json.dumps(result,sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
