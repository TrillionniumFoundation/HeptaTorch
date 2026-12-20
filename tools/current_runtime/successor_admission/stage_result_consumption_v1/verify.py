"""Verify exact stage sources, restore complete records and replay synthetic controls."""
import argparse,ast,base64,hashlib,importlib.util,json,os,stat,subprocess,sys,time,zlib
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def relative(s):
 p=PurePosixPath(s);need(bool(p.parts) and str(p)==s and not p.is_absolute() and '..' not in p.parts and '\\' not in s,'safe exact relative path');return p
def read_json(p):return json.loads(p.read_bytes())
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'one regular input')
 return [str(x) for x in (s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def save(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n')
def semantics(report):
 rows=[]
 for r in report['results']:
  s=r['stage'];error=s.get('traceback','').strip().splitlines()[-1] if s.get('traceback') else None
  if r['family']=='write_error':
   need(error.startswith('IsADirectoryError:'),'actual result-path directory error');error='IsADirectoryError: actual result path is a directory'
  rows.append(dict(version=r['version'],id=r['id'],family=r['family'],events=r['events'],status=s['status'],result_type=s.get('result_type'),return_value_serialized=s.get('return_value_serialized'),result_bytes=s.get('result_bytes'),result_sha256=s.get('result_sha256'),error_last_line=error,failures=r['failures'],deferred_objects_not_consumed=r['deferred_objects_not_consumed'],result_file_bytes=r['result_file_bytes'],result_file_sha256=r['result_file_sha256']))
 return rows
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--replay-controls',action='store_true');a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated, unoptimized, no-site, no-bytecode interpreter')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 manifest=read_json(ROOT/'publication-manifest.json');watched={};seen=set()
 for row in manifest['members']:
  name=row['path'];relative(name);need(name not in seen,'unique public file');seen.add(name)
  p=ROOT/name;before=physical(p);b=p.read_bytes();need(before==physical(p) and len(b)==row['bytes'] and sha(b)==row['sha256'],'complete immutable public bytes')
  need(('100755' if p.stat().st_mode&0o111 else '100644')==row['git_mode'],'public Git mode');watched[name]=before
 need({str(p.relative_to(ROOT)) for p in ROOT.rglob('*') if p.is_file()}==seen|{'publication-manifest.json'},'exact public file set')
 watched['publication-manifest.json']=physical(ROOT/'publication-manifest.json')
 index=read_json(ROOT/'records/index.json');chunks=[]
 for row in index['parts']:
  text=(ROOT/row['path']).read_bytes();need(len(text)==row['text_bytes'] and sha(text)==row['text_sha256'] and text.endswith(b'\n'),'whole encoded part')
  raw=base64.b64decode(text[:-1],validate=True);need(base64.b64encode(raw)+b'\n'==text and len(raw)==row['bytes'] and sha(raw)==row['sha256'],'canonical whole decoded part');chunks.append(raw)
 packed=b''.join(chunks);need(len(packed)==index['gzip_bytes'] and sha(packed)==index['gzip_sha256'],'whole gzip identity')
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw=decoder.decompress(packed)+decoder.flush()
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(raw)==index['json_bytes'] and sha(raw)==index['json_sha256'],'single complete gzip with CRC and EOF')
 records=json.loads(raw);originals=out/'originals';originals.mkdir();names=set()
 for row in records['directories']:
  name=row['path'];relative(name);need(0<=row['mode']<=0o777,'ordinary directory mode');q=originals/name;q.mkdir(parents=True,exist_ok=True);q.chmod(row['mode'])
 for row in records['files']:
  name=row['path'];relative(name);need(name not in names and 0<=row['mode']<=0o777,'unique regular original');names.add(name)
  b=base64.b64decode(row['data_base64'],validate=True);need(len(b)==row['bytes'] and sha(b)==row['sha256'],'whole original bytes')
  q=originals/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb') as f:f.write(b)
  q.chmod(row['mode']);need(q.read_bytes()==b and stat.S_IMODE(q.stat().st_mode)==row['mode'],'restored original bytes and mode')
 need(len(names)==index['files'] and sum(r['bytes'] for r in records['files'])==index['logical_bytes'],'complete original set')
 spec=importlib.util.spec_from_file_location('exact_stage_applier',ROOT/'apply.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 before=(ROOT/'source/before.py').read_bytes();after=(ROOT/'source/after.py').read_bytes()
 need(module.transform(before)==after and module.transform(after,True)==before,'whole source forward and inverse')
 old,new=ast.parse(before),ast.parse(after)
 assertions=lambda t:[ast.dump(n,include_attributes=False) for n in ast.walk(t) if isinstance(n,ast.Assert)]
 need(assertions(old)==assertions(new) and len(assertions(old))==26,'all original assertions unchanged')
 def statements(t):
  main=next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='main')
  return [ast.dump(n,include_attributes=False) for n in main.body if not isinstance(n,ast.FunctionDef) or n.name!='stage']
 need(statements(old)==statements(new),'all other callbacks and main statements unchanged')
 peer=read_json(ROOT/'peer-review.json');need(peer['subject_sha256']==sha(after),'review binds complete final source')
 recorded=read_json(originals/'recorded-controls-v1/controls/report.json');terminal=read_json(originals/'recorded-controls-v1/terminal.json')
 need(recorded['executed_callbacks']==34 and recorded['new_pass_rows']==5 and recorded['deferred_cases']==9,'recorded case extent')
 for stream in ('stdout','stderr'):
  b=(originals/'recorded-controls-v1'/(stream+'.bin')).read_bytes();need(len(b)==terminal[stream+'_bytes'] and sha(b)==terminal[stream+'_sha256'] and terminal[stream+'_eof'],'recorded complete process stream')
 need(terminal['exit_code']==0 and terminal['stderr_bytes']==0 and not terminal['timed_out'],'successful actual selected process')
 need((originals/'recorded-controls-v1/inputs-before.json').read_bytes()==(originals/'recorded-controls-v1/inputs-after.json').read_bytes(),'original declared physical inputs unchanged')
 replay=None
 if a.replay_controls:
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'run_controls.py'),'--output',str(out/'controls')]
  save(out/'control-request.json',dict(argv=argv,cwd='/',timeout_seconds=30));start=time.monotonic()
  process=subprocess.run(argv,cwd='/',stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
  (out/'controls.stdout').write_bytes(process.stdout);(out/'controls.stderr').write_bytes(process.stderr)
  replay=dict(exit_code=process.returncode,stdout_bytes=len(process.stdout),stderr_bytes=len(process.stderr),stdout_eof=True,stderr_eof=True,elapsed_seconds=time.monotonic()-start)
  save(out/'control-terminal.json',replay);need(process.returncode==0 and not process.stderr,'complete public control process')
  fresh=read_json(out/'controls/report.json');need(semantics(recorded)==semantics(fresh),'all 34 old/new control semantics')
  save(out/'recorded-semantics.json',semantics(recorded));save(out/'fresh-semantics.json',semantics(fresh));replay['semantics_equal']=True
 for name,identity in watched.items():need(physical(ROOT/name)==identity,'public input physical identity unchanged')
 result=dict(status='PASS_COMPLETE_STAGE_RESULT_SOURCE_AND_CONTROLS',public_files=len(watched),original_files=len(names),original_bytes=index['logical_bytes'],old_new_cases=34,source_inverse_exact=True,all26original_asserts_and_other_callbacks_unchanged=True,public_inputs_physically_unchanged=True,controls_replay=replay,synchronous_non_JSON_contract_preserved=True,custom_object_attributes_qualified=False,source33_qualified=False,original35_qualified=False,full33_executed=False,native_executed=False,Torch_executed=False,default_promoted=False,elapsed_seconds=time.monotonic()-started)
 save(out/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
