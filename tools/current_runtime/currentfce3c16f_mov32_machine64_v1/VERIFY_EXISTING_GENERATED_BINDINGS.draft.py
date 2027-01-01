#!/usr/bin/env python3
"""Read and independently admit already generated bindings; never rerun their producer."""
import ast,hashlib,json,os,stat,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]
OLD=BASE/'machine38b5-mov32-v1'
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
WATCH={}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def ident(b):return {k:pin(b)[k] for k in ('bytes','sha256')}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,wanted=None):
 s=p.lstat();v=tuple(getattr(s,k) for k in FIELDS)
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();assert tuple(getattr(p.lstat(),k) for k in FIELDS)==v
 if wanted is not None:assert ident(b)==wanted,(p,ident(b))
 WATCH[str(p)]={'physical_fields':v,**pin(b)}
 return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {'path':str(p),**pin(b)}
def assignment(text,name):
 row=[x for x in text.splitlines() if x.startswith(name+'=')];assert len(row)==1;return row[0]
def unique_load(raw):
 def pairs(rows):
  d={}
  for k,v in rows:assert k not in d;d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=pairs)
def main():
 start=time.monotonic()
 before=read(OLD/'controls/RUN_MACHINE64_LOCAL.py',{'bytes':15857,'sha256':'bde083462fb6f14596d17943e9c6e10771b10d57b33dd9f6e4f56a6f65caa4740'}).decode()
 after=read(ROOT/'controls/RUN_MACHINE64_LOCAL.py').decode()
 # The original fixed body is checked below by its producer's complete inverse as well.
 candidate=before;edits=[]
 def change(left,right,count=1):
  nonlocal candidate
  assert candidate.count(left)==count and right not in candidate,(left,candidate.count(left))
  candidate=candidate.replace(left,right);edits.append({'before':left,'after':right,'count':count})
 for name in ('PACKAGE','BUILD_ROOT','EXPECTED_COUNTS','EXPECTED_ENTRY','EXPECTED_PROFILE','EXPECTED_REPORT','EXPECTED_BUILD','EXPECTED_IMAGE'):
  change(assignment(candidate,name),assignment(after,name))
 change('new38compactimage','newfce3c16f',5)
 left=' need(profile["original14_limits"]==EXPECTED_LIMITS and profile["source_counts"]=={"functions":4540,"blocks":44504,"instructions":210332,"units_planned":64},"complete new source profile and14 caps")'
 right=left.replace('"blocks":44504','"blocks":44506').replace('"instructions":210332','"instructions":210354')
 change(left,right)
 change('heptatorch.current38b5a8b2-mov32-adam-held-view-root.new-local-original65-diagnostic.v1','heptatorch.currentfce3c16f-adam-f64-inline-state.new-local-original65-diagnostic.v1')
 assert candidate==after,'complete generated wrapper exactly equals approved binding substitutions'
 inverse=after
 for e in reversed(edits):
  assert inverse.count(e['after'])==e['count'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse==before
 def value(text,name):
  return ast.literal_eval(next(n.value for n in ast.parse(text).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)))
 assert value(after,'EXPECTED_COUNTS')=={'functions':4540,'blocks':44506,'instructions':210354,'external_calls':26770,'unit_count':64}
 assert value(after,'BLOCK_SPEC')==value(before,'BLOCK_SPEC')
 assert value(after,'EXPECTED_LIMITS')==value(before,'EXPECTED_LIMITS') and len(value(after,'EXPECTED_LIMITS'))==14
 for name in ('ORIGINAL_MACHINE64_CONTROLLER.py','ORIGINAL_SUPERVISED65.py','CHECK_COMPLETE_ORIGINAL_HEADER.py'):
  assert read(ROOT/'controls'/name)==read(OLD/'controls'/name)
 oldtree,newtree=ast.parse(before),ast.parse(after)
 oldfunc={n.name:ast.get_source_segment(before,n) for n in oldtree.body if isinstance(n,ast.FunctionDef)}
 newfunc={n.name:ast.get_source_segment(after,n) for n in newtree.body if isinstance(n,ast.FunctionDef)}
 assert oldfunc==newfunc
 original=read(ROOT/'controls/ORIGINAL_MACHINE64_CONTROLLER.py').decode()
 for spec in value(after,'BLOCK_SPEC'):
  body=original[spec['offset']:spec['offset']+spec['bytes']].encode()
  assert ident(body)=={k:spec[k] for k in ('bytes','sha256')}
 relation=unique_load(read(ROOT/'COMPLETE_PREPARER_INVERSE.json'))
 p=relation['before_complete_utf8']
 assert p.encode()==read(OLD/'PREPARE_MACHINE64.py')
 for e in relation['edits']:
  assert p.count(e['before'])==e['count'];p=p.replace(e['before'],e['after'])
 assert p==relation['after_complete_utf8'] and p.encode()==read(ROOT/'PREPARE_MACHINE64.py')
 for e in reversed(relation['edits']):
  assert p.count(e['after'])==e['count'];p=p.replace(e['after'],e['before'])
 assert p==relation['before_complete_utf8']
 r=unique_load(read(ROOT/'controls/COMPLETE_CONTROLLER_RELATION.json'))
 p=r['before_utf8']
 assert p.encode()==read(ROOT/'basis/RUN_MACHINE64_LOCAL.py')
 for e in r['edits']:assert p.count(e['before'])==e['count'];p=p.replace(e['before'],e['after'])
 assert p==r['after_utf8']==after
 for e in reversed(r['edits']):assert p.count(e['after'])==e['count'];p=p.replace(e['after'],e['before'])
 assert p==r['before_utf8']
 e=r['entry'];assert e['before_utf8'].replace(e['edit']['before'],e['edit']['after'])==e['after_utf8']
 assert e['after_utf8'].replace(e['edit']['after'],e['edit']['before'])==e['before_utf8']
 assert read(ROOT/'controls/ENTRY.py')==e['after_utf8'].encode()
 prep=unique_load(read(ROOT/'controls/PREPARATION_REPORT.json'))
 assert prep['status']=='PASS_BINDINGS_ONLY' and prep['new_machine_execution'] is False
 for row in prep['files']:read(Path(row['path']),{k:row[k] for k in ('bytes','sha256')})
 for path,row in prep['inputs'].items():
  read(Path(path),{k:row[k] for k in ('bytes','sha256')})
  assert list(WATCH[path]['physical_fields'])==row['physical']
 counts=unique_load(read(ROOT/'controls/COMPLETE_IMPORTED_CALL_CENSUS.json'))
 assert len(counts['all64'])==64 and counts['counts']==value(after,'EXPECTED_COUNTS')
 assert sum(x['imported_call_occurrences'] for x in counts['all64'])==26770
 package=Path(value(after,'PACKAGE')) if isinstance(value(after,'PACKAGE'),str) else None
 # Package uses Path(...) in executable source; require the exact approved literal.
 expected_package=BASE/'owner/adam-f64-state-v1/source-v1/package'
 assert assignment(after,'PACKAGE')=='PACKAGE=Path('+json.dumps(str(expected_package))+')'
 runtime=read(expected_package/'source82/tools/current_runtime/source/runtime.hepta',{'bytes':15868752,'sha256':'fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac'})
 prior=unique_load(read(ROOT/'preparation-process-v1/TERMINAL.json'))
 assert prior['status']=='FAIL' and prior['exit_code']==1 and prior['wait_returned'] is True and prior['stdout_EOF'] is True and prior['stderr_EOF'] is True
 original_error=read(ROOT/'preparation-process-v1/stderr')
 assert b'AssertionError' in original_error and b'blocks' in original_error
 for path,row in WATCH.items():
  s=Path(path).lstat();assert tuple(getattr(s,k) for k in FIELDS)==tuple(row['physical_fields'])
  assert pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256','git_blob_sha')}
 inverse_row=write(ROOT/'admission-v1/COMPLETE_PREVIOUS_EXECUTED_READER_INVERSE.json',enc({'schema':'heptatorch.fce3c16f-machine64.complete-reader-inverse.v1','before_complete_utf8':before,'after_complete_utf8':after,'edits':edits,'before':pin(before.encode()),'after':pin(after.encode()),'whole_forward_and_reverse_equal':True,'all_original_computation_blocks_helpers_and_two_tool_relation_unchanged':True}))
 report={'schema':'heptatorch.fce3c16f-machine64.independent-generated-binding-admission.v1','status':'PASS_EXISTING_FIXED_BINDINGS_ONLY','inputs':WATCH,'whole_reader_inverse':inverse_row,'all5_block_specs_unchanged':True,'whole_runtime':pin(runtime),'counts':counts['counts'],'previous_producer_terminal_preserved':prior,'previous_failure_does_not_claim_success':True,'producer_reexecuted':False,'machine_executed':False,'native_executed':False,'application_models_executed':False,'full_SOURCE_admission':None,'hard_resource_qualification':False,'wall_seconds':time.monotonic()-start}
 row=write(ROOT/'admission-v1/REPORT.json',enc(report))
 print(json.dumps({'status':report['status'],'report':row,'counts':counts['counts'],'reader':pin(after.encode())},sort_keys=True),flush=True)
if __name__=='__main__':main()
