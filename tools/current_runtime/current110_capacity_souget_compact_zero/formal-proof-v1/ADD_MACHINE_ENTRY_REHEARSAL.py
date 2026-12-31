"""Bind the actual full machine entry predicate to the freshly reconstructed source."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
BLOCK='''
 # Execute the exact machine64 entry condition against the actual complete source context.
 mtree=ast.parse(pairs['machine'][1]);message='fixed canonical compact8 source and original14 limits'
 calls=[n for n in ast.walk(mtree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='need'and len(n.args)==2 and isinstance(n.args[1],ast.Constant)and n.args[1].value==message]
 need(len(calls)==1 and isinstance(calls[0].args[0],ast.BoolOp)and isinstance(calls[0].args[0].op,ast.And)and len(calls[0].args[0].values)==4,'one complete original four-part machine entry condition')
 call=calls[0];helper=next(n for n in mtree.body if isinstance(n,ast.FunctionDef)and n.name=='need')
 def actual_condition(profile,entry_profile):
  namespace=dict(profile=profile,E=types.SimpleNamespace(EXPECTED_PROFILE=entry_profile),EXPECTED_PROFILE=literal(pairs['machine'][1],'EXPECTED_PROFILE'),EXPECTED_LIMITS=literal(pairs['machine'][1],'EXPECTED_LIMITS'))
  exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(helper)],type_ignores=[])),'<actual-machine64-helper>','exec'),namespace)
  bits=[eval(compile(ast.Expression(copy.deepcopy(n)),'<actual-machine64-component>','eval'),namespace)for n in call.args[0].values]
  try:eval(compile(ast.Expression(copy.deepcopy(call)),'<actual-machine64-whole-condition>','eval'),namespace)
  except AssertionError as error:
   need(str(error)==message,'exact original machine rejection');return dict(accepted=False,components=bits,error=str(error))
  return dict(accepted=True,components=bits,error=None)
 positive=actual_condition(copy.deepcopy(source_context['profile']),copy.deepcopy(E.EXPECTED_PROFILE));need(positive['accepted']and positive['components']==[True]*4,'actual complete110 source passes every original machine entry conjunct')
 entry_negatives=[]
 def reject_entry(label,group,key,value,component):
  p=copy.deepcopy(source_context['profile']);entry=copy.deepcopy(E.EXPECTED_PROFILE)
  if group=='entry':entry[key]=value
  elif group=='whole-origin':p['source_origin_index']=value
  else:p[group][key]=value
  actual=actual_condition(p,entry);bits=[True]*4;bits[component]=False
  need(not actual['accepted']and actual['components']==bits,'strict actual machine entry rejection '+label);entry_negatives.append(dict(label=label,component=component,result=actual))
 reject_entry('entry profile bytes','entry','bytes',E.EXPECTED_PROFILE['bytes']+1,0);reject_entry('entry profile digest','entry','sha256','0'*64,0)
 for k,v in source_context['profile']['source_counts'].items():reject_entry('source count '+k,'source_counts',k,v+1,1)
 reject_entry('extra source count','source_counts','extra',0,1)
 origin=source_context['profile']['source_origin_index'];reject_entry('origin bytes','source_origin_index','bytes',origin['bytes']+1,2);reject_entry('origin digest','source_origin_index','sha256','0'*64,2);reject_entry('extra origin key','source_origin_index','extra',0,2)
 reject_entry('previous incorrect complete origin','whole-origin',None,dict(bytes=42712,sha256='b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'),2)
 for k,v in source_context['profile']['original14_limits'].items():reject_entry('original limit '+k,'original14_limits',k,v+1,3)
 reject_entry('extra original limit','original14_limits','extra',0,3);need(len(entry_negatives)==26,'all26 strict source and limit rejection controls')
 condition_proof=dict(machine_controller=pin(pairs['machine'][1]),entry_controller=pin(pairs['entry'][1]),complete_condition=ast.get_source_segment(pairs['machine'][1].decode(),call),positive=positive,negative_controls=entry_negatives,all110_source_context_checked=True,fresh65_report_or_machine_products_executed=False,machine64_qualification=None)
'''
def main():
 files=[ROOT/'CHECK_FORMAL_COMPACT_ZERO.template.py',ROOT/'formal-combined/package/tests/current110_capacity_souget_compact_zero/CHECK_FORMAL.py'];records=[]
 for path in files:
  before=path.read_bytes();source=before.decode();steps=[]
  def edit(a,b):
   nonlocal source
   assert source.count(a)==1;old=source;at=source.index(a);source=source[:at]+b+source[at+len(a):];assert source[:at]+a+source[at+len(b):]==old;steps.append(dict(offset=len(old[:at].encode()),before=pin(old.encode()),after=pin(source.encode()),before_utf8=a,after_utf8=b))
  edit(" checked=E.check(E.load(pp));need(checked['status']=='PASS_COMPLETE110_SOURCE_ONLY'and not checked['native_tools_executed'],'actual complete source gate')"," source_context=E.load(pp);checked=E.check(source_context);need(checked['status']=='PASS_COMPLETE110_SOURCE_ONLY'and not checked['native_tools_executed'],'actual complete source gate')"+BLOCK)
  edit('source_check=checked,complete_inverse_chains=','source_check=checked,machine_entry_condition_rehearsal=condition_proof,complete_inverse_chains=')
  after=source.encode();ast.parse(after);compile(after,str(path),'exec');restored=after
  for row in reversed(steps):
   a,b=row['before_utf8'].encode(),row['after_utf8'].encode();at=row['offset'];assert pin(restored)==row['after']and restored[at:at+len(b)]==b;restored=restored[:at]+a+restored[at+len(b):];assert pin(restored)==row['before']
  assert restored==before;records.append(dict(path=str(path.relative_to(ROOT)),before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=source),steps=steps));path.write_bytes(after)
 report=dict(schema='heptatorch.compact-zero.formal-machine-entry-rehearsal-derivation.v1',files=records,production_controllers_modified=False,native_or_CI_executed=False)
 with (ROOT/'COMPLETE_MACHINE_ENTRY_REHEARSAL_DERIVATION.json').open('xb')as stream:stream.write(enc(report))
 print(json.dumps(dict(status='EXACT_FULL_ENTRY_REHEARSAL_INSTALLED',files=[dict(path=x['path'],bytes=x['after']['bytes'],sha256=x['after']['sha256'])for x in records]),sort_keys=True))
if __name__=='__main__':main()
