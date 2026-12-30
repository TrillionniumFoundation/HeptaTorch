#!/usr/bin/env python3
"""Local fixed-request, complete inverse and actual linker size-guard checks only."""
import ast,copy,hashlib,io,json,os,sys,tempfile,types
from pathlib import Path
D=Path(__file__).resolve().parent
def need(ok,why):
 if not ok:raise AssertionError(why)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
code=(D/'prepared/DIAGNOSE_COMPLETE128.py').read_bytes()
inverse=json.loads((D/'prepared/COMPLETE_CONTROLLER_INVERSE.json').read_bytes())
raw=inverse['before']['whole_utf8'].encode()
for c in inverse['changes']:
 before=c['before_utf8'].encode();after=c['after_utf8'].encode();at=c['offset']
 need(pin(raw)==c['before']and raw[at:at+len(before)]==before,'entire forward checkpoint')
 raw=raw[:at]+after+raw[at+len(before):];need(pin(raw)==c['after'],'entire forward output')
need(raw==code,'whole controller output')
for c in reversed(inverse['changes']):
 before=c['before_utf8'].encode();after=c['after_utf8'].encode();at=c['offset']
 need(pin(raw)==c['after']and raw[at:at+len(after)]==after,'entire inverse checkpoint')
 raw=raw[:at]+before+raw[at+len(after):]
need(raw==(D/'original/DIAGNOSE_COMPLETE128.py').read_bytes(),'whole original restored')
M=types.ModuleType('full_original_header');exec(compile((D/'original/CHECK_COMPLETE_ORIGINAL_HEADER.py').read_bytes(),'original-header','exec'),M.__dict__)
source=(D/'original/CURRENT_LINKER_SOURCE.hepta').read_bytes()
fs={m[1].decode():M.parse(m[0])for m in M.re.finditer(rb'^fn ([^\s(]+).*?^end\n',source,M.re.M|M.re.S)}
typed=M.validate(fs);need(len(fs)==len(typed)==44,'actual complete44 typed functions')
tree=ast.parse(code);main=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main')
guard=next(x for x in ast.walk(main)if isinstance(x,ast.FunctionDef)and x.name=='size_guard')
guard_source=ast.get_source_segment(code.decode(),guard)
env={'M':M,'functions':fs,'need':need,'struct':M.struct,'align':lambda n,a:(n+a-1)//a*a}
exec(compile(ast.Module(body=[guard],type_ignores=[]),'production-guard','exec'),env)
guard_rows=[]
for end,admit in [(4096,True),(16773120,True),(16777215,True),(16777216,True),(16777217,False),(16781312,False)]:
 r=env['size_guard'](end);need(r['admitted']is admit,'actual original size predicate at boundary')
 guard_rows.append(dict(last_text_end=end,expected_admitted=admit,actual=r))
q_raw=(D/'prepared/REQUEST.json').read_bytes();q=json.loads(q_raw)
need(q['resource']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_bytes=536870912),'frozen original resource')
need(q['limits']['image_bytes']==16777216 and len(q['limits'])==14,'all14 unchanged limits')
old=json.loads((D/'original/ORIGINAL_BUILD.json').read_bytes());new=json.loads((D/'original/FAILED_BUILD.json').read_bytes())
for role,b in [('original',old),('candidate',new)]:
 idx=json.loads((D/'original'/('ORIGINAL_SOURCE_INDEX.json'if role=='original'else'CURRENT_SOURCE_INDEX.json')).read_bytes())
 need(b['limits']==idx['limits']==q['limits'],'all complete original14 limits equal')
 need([x['name']for x in b['units']]==[x['name']for x in old['units']],'same full64 order')
 for u in b['units']:
  s=idx['source82']['tools/current_runtime/source/units/'+u['name']+'.hepta'];o=q['object_rows'][role][u['name']]
  need(q['source_rows'][role][u['name']]=={k:s[k]for k in('bytes','sha256')}and s['sha256']==u['source_sha256'],'exact whole128 source binding')
  need(o==dict(path=q[role]['root']+'/'+u['name']+'.o',bytes=u['object_bytes'],sha256=u['object_sha256']),'exact whole128 object binding')
need(len(q['object_rows']['original'])==len(q['object_rows']['candidate'])==64,'complete128 selected')

# Execute the complete production request guard, before any input read or mkdir.
C=types.ModuleType('complete_production_diagnostic');exec(compile(code,'production-controller','exec'),C.__dict__)
class Stdin:
 def __init__(self,raw):self.buffer=io.BytesIO(raw)
refusals=[]
cases=[]
a=copy.deepcopy(q);a['output']+='-changed';cases.append(('different_output',enc(a)))
a=copy.deepcopy(q);a['limits']['image_bytes']*=2;cases.append(('weakened_image_limit',enc(a)))
a=copy.deepcopy(q);a['object_rows']['candidate'].pop(next(iter(a['object_rows']['candidate'])));cases.append(('missing_original_object',enc(a)))
a=copy.deepcopy(q);n=next(iter(a['object_rows']['candidate']));a['object_rows']['candidate'][n]['sha256']='0'*64;cases.append(('replaced_object_identity',enc(a)))
a=copy.deepcopy(q);a['source_rows']['candidate'][n]['bytes']+=1;cases.append(('changed_complete_source_extent',enc(a)))
a=copy.deepcopy(q);a['original']['native']['sha256']='0'*64;cases.append(('different_prior_native',enc(a)))
cases.append(('noncanonical_request_bytes',q_raw+b' '))
original_stdin=sys.stdin
try:
 for name,raw in cases:
  sys.stdin=Stdin(raw)
  try:C.main()
  except ValueError as e:
   need(str(e)=='entire exact fixed diagnosis request before output creation','exact early refusal')
   refusals.append(dict(name=name,input=pin(raw),exception=type(e).__name__,message=str(e)))
  else:raise AssertionError('invalid request accepted')
finally:sys.stdin=original_stdin
need(not C.watched,'all malformed requests refused before external input read')
report=dict(schema='r54.copy112.complete128-local-preparation-check.v1',status='PASS_LOCAL_BINDING_INVERSES_AND_COMPLETE_CURRENT_SIZE_GUARD',controller=pin(code),request=pin(q_raw),whole_inverse_steps=len(inverse['changes']),whole_inverse_restored=True,source_objects128_fixed=True,complete44_typed_SSA_CFG=typed,actual_original_size_guard_tests=guard_rows,production_guard_whole_utf8=guard_source,whole_production_request_refusals=refusals,external_input_reads_for_refusals=0,H_executed=False,actual128_objects_read=False,actual_current_projection=None,compiler_executed=False,linker_executed=False,native_executed=False)
out=D/'prepared/LOCAL_CHECKS.json';out.write_bytes(enc(report));print(json.dumps({'report':pin(out.read_bytes()),'guard_cases':len(guard_rows),'whole_request_refusals':len(refusals),'actual_projection':None},sort_keys=True))
