"""Exact source inverses, unbound gates, current aliases and original32 fixtures."""
import ast,copy,hashlib,json,sys,types
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PREPARED=ROOT/'prepared-v2'

def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(name,path):
 raw=path.read_bytes();ast.parse(raw);m=types.ModuleType(name);m.__file__=str(path)
 sys.modules[name]=m;exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 lines=raw.decode().splitlines(keepends=True);tree=ast.parse(raw);out={}
 for n in tree.body:
  if isinstance(n,(ast.FunctionDef,ast.ClassDef)):out[n.name]=''.join(lines[n.lineno-1:n.end_lineno]).encode()
 return out

def main():
 checks=[]
 def check(name,fn):
  result=fn();checks.append(dict(name=name,status='PASS',details=result))
 def refusal(name,fn,fragment):
  try:fn()
  except (ValueError,AssertionError,RuntimeError)as e:
   need(fragment in str(e),'exact expected refusal '+name)
   checks.append(dict(name=name,status='PASS_EXPECTED_REFUSAL',error_type=type(e).__name__,error=str(e)))
  else:raise AssertionError('accepted '+name)
 B=load('_prepared_current_source147_binder',PREPARED/'SOURCE_COLD_BINDING.py')
 X=load('_prepared_current_source147_original32',PREPARED/'EXECUTOR.source147.py')
 D=load('_prepared_current_source147_caller',PREPARED/'RUN_ORIGINAL32.py')
 M=load('_prepared_current_source147_machine',PREPARED/'CI_MACHINE_BINDING.py')
 for name in ('SOURCE_COLD_BINDING.py','EXECUTOR.source147.py','RUN_ORIGINAL32.py'):
  relation=json.loads((PREPARED/(name+'.WHOLE_INVERSE.json')).read_bytes())
  def run_inverse(relation=relation,name=name):
   before=relation['before']['whole_utf8'].encode();after=relation['after']['whole_utf8'].encode()
   need(pin(before)=={k:relation['before'][k]for k in('bytes','sha256')},'whole original inverse preimage')
   need(after==(PREPARED/name).read_bytes()and pin(after)=={k:relation['after'][k]for k in('bytes','sha256')},'whole derived inverse endpoint')
   forward=before
   for e in relation['edits']:
    a,b=e['before'].encode(),e['after'].encode();at=e['offset']
    need(pin(forward)==e['whole_before']and forward.count(a)==1 and forward.index(a)==at,'unique entire forward')
    forward=forward[:at]+b+forward[at+len(a):];need(pin(forward)==e['whole_after'],'whole current intermediate')
   need(forward==after,'full forward identity');reverse=after
   for e in reversed(relation['edits']):
    a,b=e['before'].encode(),e['after'].encode();at=e['offset'];need(reverse[at:at+len(b)]==b,'whole inverse slice')
    reverse=reverse[:at]+a+reverse[at+len(b):];need(pin(reverse)==e['whole_before'],'whole previous intermediate')
   need(reverse==before,'full inverse identity')
   return dict(before=pin(before),after=pin(after),edits=len(relation['edits']))
  check('complete_source_inverse_'+name,run_inverse)
 old=(ROOT/'original/EXECUTOR.original.py').read_bytes();new=(PREPARED/'EXECUTOR.source147.py').read_bytes()
 a,b=functions(old),functions(new)
 protected=('NoEffects','OriginalReads','directory_state','Graph','Variant','frame_chain','refusal_matches','decode_document','update_references')
 for name in protected:
  check('original_whole_'+name,lambda name=name:need(a[name]==b[name],'unchanged entire original '+name))
 oldx=load('_old_original32_for_comparison',ROOT/'original/EXECUTOR.original.py')
 check('all32_original_stage_predicates',lambda:need(X.STAGES==oldx.STAGES and set(X.STAGES)==set(range(1,33)),'all original32 exact stage and refusal tuples'))
 plan=(PREPARED/'ORIGINAL_PLAN.json').read_bytes()
 check('whole9232_original_plan',lambda:need(plan==(ROOT/'original/ORIGINAL_PLAN.json').read_bytes()
  and pin(plan)==X.PLAN and [r['id']for r in json.loads(plan)['controls']]==list(range(1,33)),'entire exact original plan'))
 def no_read(*unused):raise AssertionError('unexpected input read before unbound refusal')
 refusal('unbound_source_before_reads',lambda:B.source(no_read,json.loads((PREPARED/'BINDING_REQUEST.unbound.json').read_bytes())),
         'only an actually bound current SOURCE request')
 refusal('unbound_executor_before_reads',lambda:X.execute(no_read,json.loads((PREPARED/'EXECUTOR_REQUEST.unbound.json').read_bytes())),
         'genuine SOURCE binding request')
 refusal('unbound_caller_before_reads',lambda:D.validate_request(json.loads((PREPARED/'CALLER_REQUEST.unbound.json').read_bytes())),
         'genuine bound original32 caller')
 mq=dict(schema='heptatorch.current110.source147.original32-ci-machine.v1',ready=False,admission=None,controller=None,
  machine_request=None,source_index=None,source_lock=None,actual_lock=None,native=None,actual_proof=None,full_SOURCE_admission=None)
 refusal('unbound_machine_before_reads',lambda:M.verify_machine_only(no_read,mq),'actual current CI machine binding required')
 check('unchanged_original900_1200_1210_2GiB',lambda:need(D.BUDGET==dict(cpu_seconds=900,alarm_seconds=1200,
  timeout_seconds=1210,memory_max_bytes=2147483648),'complete original32 caller resource'))
 check('original14_shared_ci_gate_whole_bytes',lambda:need((PREPARED/'CI_ADMISSION.py').read_bytes()==(ROOT/'original/CI_ADMISSION.py').read_bytes(),
  'whole original common admission including all64 computations'))
 comp=json.loads((PREPARED/'CI_MACHINE_COMPUTATION_RELATION.json').read_bytes());origin=(ROOT/'original/CI_MACHINE64.py').read_bytes()
 check('whole_original_machine_prefix',lambda:need(origin[:comp['complete_original_prefix']['bytes']]==comp['complete_original_prefix']['whole_utf8'].encode(),
  'whole exact current machine prefix'))
 body=comp['complete_original_body'];snippet=body['whole_utf8'].encode()
 check('whole_original_machine_body',lambda:need(origin[body['start']:body['end']]==snippet and pin(snippet)=={k:body[k]for k in('bytes','sha256')},
  'whole original source/ABI/all64/stack/link/startup body'))
 def alias_fixture():
  document_raw=(ROOT/'original/CURRENT_LOCATION_ALIASES.json').read_bytes();document=json.loads(document_raw)
  # The fixed 44 current records are actual complete original bytes.  Original
  # historical records below are synthetic metadata solely for isolated unit IO.
  historical={};input_root=Path('/fixture-original1046');sum_bytes=249582537
  for i in range(1046):
   logical=dict(path='/fixture-legacy/'+str(i),bytes=sum_bytes if i==0 else 0,sha256='0'*64)
   actual=dict(logical,path=str(input_root)+'/logical'+logical['path']);historical[logical['path']]=dict(logical=logical,actual=actual)
  io=types.SimpleNamespace(settings_row=B.AI_SETTINGS_ROW,stage_root=Path(B.AI_STAGE),files=historical,input_root=input_root,
   settings=dict(current_location_aliases=B.CURRENT_LOCATION_ALIASES_ROW),ci147_location_row=B.CURRENT_LOCATION_ALIASES_ROW,
   ci147_location_raw=document_raw,ci147_location_records=document['aliases'],
   current_files={r['logical']['path']:r['actual']for r in document['aliases']})
  canonical_raw=(ROOT.parent/'heptatorch-source32-current147-integration-v1/query147/metadata/SOURCE_INDEX.json').read_bytes()
  reads=[]
  def exact(r):
   reads.append(r)
   if r==B.CURRENT_LOCATION_ALIASES_ROW:return document_raw
   if r==X.CURRENT_CANONICAL_ALIAS:return canonical_raw
   raise AssertionError('unit fixture contains no other input')
  E=B.Evidence(exact);E.bind_ai_io(io)
  need(len(E.ai_aliases)==1046 and len(E.current_aliases)==44,'both complete independent alias populations')
  need(E.complete(X.CURRENT_CANONICAL_ROW)==canonical_raw and reads[-1]==X.CURRENT_CANONICAL_ALIAS,'whole exact current alias routing')
  return E,io,reads,document
 check('actual44_alias_table_and_original1046_separate',lambda:dict(current=44,historical=1046,total=1090) if alias_fixture()else None)
 E,io,reads,document=alias_fixture()
 wrong=dict(X.CURRENT_CANONICAL_ROW,sha256='f'*64)
 refusal('current_alias_wrong_full_pin',lambda:E.complete(wrong),'whole current logical identity')
 E,io,reads,document=alias_fixture();io.current_files[X.CURRENT_CANONICAL_ROW['path']]=dict(X.CURRENT_CANONICAL_ALIAS,path='/outside')
 refusal('current_alias_foreign_target',lambda:B.Evidence(E.read).bind_ai_io(io),'separate complete current logical-to-actual identity')
 E,io,reads,document=alias_fixture();io.ci147_location_records=io.ci147_location_records[:-1]
 refusal('current_alias_missing_member',lambda:B.Evidence(E.read).bind_ai_io(io),'all44 exact current file aliases')
 E,io,reads,document=alias_fixture();io.ci147_location_raw=io.ci147_location_raw+b'\n'
 refusal('current_alias_changed_whole_document',lambda:B.Evidence(E.read).bind_ai_io(io),'entire executed current44 alias bytes')
 # Run the current production original14 constructor against the actual complete
 # canonical index/map bytes.  It creates an in-memory variant only, never SOURCE.
 source_raw=(ROOT.parent/'heptatorch-source32-current147-integration-v1/query147/metadata/SOURCE_INDEX.json').read_bytes()
 map_raw=(ROOT.parent/'heptatorch-source32-current147-integration-v1/query147/metadata/MEMBER_PATH_MAP.json').read_bytes()
 maprow=json.loads((ROOT/'current-controls/CURRENT_INPUTS.json').read_bytes())['current_endpoint']['member_path_map']
 contract=dict(current_endpoint=dict(source_index=X.CURRENT_CANONICAL_ROW,member_path_map=maprow))
 scraw=enc(contract);scrow=dict(path='/fixture-only-original14/CONTRACT.json',**pin(scraw))
 originals={X.CURRENT_CANONICAL_ROW['path']:source_raw,maprow['path']:map_raw,scrow['path']:scraw}
 def original(r):
  raw=originals[r['path']];need(pin(raw)=={k:r[k]for k in('bytes','sha256')},'whole fixture input');return raw
 rows={p:dict(path=p,**pin(raw))for p,raw in originals.items()}
 G=X.Graph(original,rows,scrow,('/fixture-only-original14',),{})
 G.aliases[X.CURRENT_CANONICAL_ROW['path']]=X.CURRENT_CANONICAL_ALIAS
 # The fixture's physical callback is explicit; this is not a native/file read.
 G.original=original
 C=types.SimpleNamespace(g=G,request=dict(source_contract=scrow),scrow=scrow,SC=contract,R={},document=G.document)
 def current14():
  v,q=X.prepare_case(14,C);copy_path=X.CURRENT_CANONICAL_ROW['path']+'.original32-canonical-copy'
  need(v.values[copy_path]==source_raw and v.rows[copy_path]['path']!=X.CURRENT_CANONICAL_ROW['path']
       and pin(v.values[copy_path])=={k:X.CURRENT_CANONICAL_ROW[k]for k in('bytes','sha256')},'complete same-byte isolated wrong-locator mutation')
  return dict(original=X.CURRENT_CANONICAL_ROW,mutated=v.rows[copy_path],source_qualification=None)
 check('actual_full_original14_current_alias_case',current14)
 saved=G.aliases[X.CURRENT_CANONICAL_ROW['path']];G.aliases[X.CURRENT_CANONICAL_ROW['path']]=dict(saved,path='/wrong')
 refusal('original14_wrong_alias_precondition',lambda:X.prepare_case(14,C),'exact current same-host canonical identity')
 G.aliases[X.CURRENT_CANONICAL_ROW['path']]=saved
 report=dict(schema='heptatorch.current110.source147.original32-prepared-checks.v1',status='PASS_PREPARED_SCOPE_ONLY',
  checks=checks,check_count=len(checks),full_SOURCE_admission=None,original32_qualification=None,
  synthetic_fixture_scope='Historical1046 metadata and source-contract shells are unit fixtures only; complete current44/index/map originals are pinned and actual.',
  production_positive_SOURCE_or_full32_executed=False,actual_unknown_SOURCE_replayed=False)
 raw=enc(report);path=ROOT/'PREPARED_CHECKS.actual.json';path.write_bytes(raw)
 print(json.dumps(dict(status=report['status'],checks=len(checks),report=dict(path=str(path),**pin(raw))),sort_keys=True))
 return 0

if __name__=='__main__':raise SystemExit(main())
